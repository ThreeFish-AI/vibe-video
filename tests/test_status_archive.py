"""status 的「归档」行（I-053）：归档到第几版、那一版是哪天的、之后旁白改了几句，全部现算。

每条都在 tmp_path 里建真的 Git 仓库：提交时间用 GIT_*_DATE 定，归档文件的时间用 os.utime 定。
status 只读：查不到时退出码仍是 0，写出原因，不许说成「还没归档过」或「没改」。
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

import deliver  # conftest 已把 scripts/ 注入 sys.path
import pipeline
from helpers import lines_with

TITLE = "测试集"
EP = "episodes/demo/ep1"
#: 初稿三句。刻意不写 `## Pn` 标题：归档行只认句行，不要求整份旁白过得了 build。
DRAFT = {"p0-01": "这是第一句。", "p0-02": "这是第二句。", "p0-03": "这是第三句。"}


def write_narration(ep: Path, lines: dict[str, str], name: str = "narration.md"):
    body = "".join(f"- [{sid}] {text}\n" for sid, text in lines.items())
    (ep / "script" / name).write_text(f"# 旁白\n\n{body}", encoding="utf-8")


def git(ws: Path, day: str, *args: str) -> None:
    """提交时间定在 day 正午；不读本机的 git 配置和环境，免得签名和钩子串进来。"""
    at = f"{day}T12:00:00"
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {
        "GIT_AUTHOR_DATE": at,
        "GIT_COMMITTER_DATE": at,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    who = ["-c", "user.name=x", "-c", "user.email=x@example.com"]
    subprocess.run(
        ["git", *who, *args], cwd=ws, env=env, check=True, capture_output=True
    )


def commit(ws: Path, day: str) -> None:
    git(ws, day, "add", "-A")
    git(ws, day, "commit", "-qm", day)


def register(ws: Path, **changes) -> None:
    """把这一集登记进 series.json；changes 改条目字段，值为 None 即删掉该字段。"""
    entry = {"slug": "ep1", "path": EP, "title": TITLE} | changes
    entry = {k: v for k, v in entry.items() if v is not None}
    data = {"seriesList": [{"id": "demo", "episodes": [entry]}]}
    (ws / "series.json").write_text(
        json.dumps(data, ensure_ascii=False), encoding="utf-8"
    )


@pytest.fixture(scope="module")
def seed(tmp_path_factory) -> Path:
    """登记好的一集，初稿 2026-03-01 提交。只建一次，每条用例拷一份：起 git 进程慢。"""
    ws = tmp_path_factory.mktemp("seed") / "ws"
    (ws / EP / "script").mkdir(parents=True)
    (ws / ".vibe-video-root").touch()
    register(ws)
    write_narration(ws / EP, DRAFT)
    git(ws, "2026-03-01", "init", "-q")
    commit(ws, "2026-03-01")
    return ws


@pytest.fixture()
def box(seed, tmp_path, monkeypatch) -> SimpleNamespace:
    """本条用例自己的工作区；归档目录配好了，里面还没有成片。"""
    for key in [k for k in os.environ if k.startswith(("VIBE_VIDEO_", "GIT_"))]:
        monkeypatch.delenv(key)
    ws, archive = tmp_path / "ws", tmp_path / "archive"
    shutil.copytree(seed, ws)
    archive.mkdir()
    monkeypatch.setenv("VIBE_VIDEO_WORKSPACE", str(ws))
    monkeypatch.setenv(deliver.ENV_ROOT, str(archive))
    return SimpleNamespace(ws=ws, ep=ws / EP, archive=archive)


def put_archive(box, name: str, day: str) -> None:
    """往归档目录放一个成片，修改时间定在 day 零点（本地时区）。"""
    f = box.archive / "demo" / name
    f.parent.mkdir(exist_ok=True)
    f.write_bytes(b"x")
    at = time.mktime(time.strptime(day, "%Y-%m-%d"))
    os.utime(f, (at, at))


def archive_rows(box, capsys, *langs: str) -> list[str]:
    """跑一次 status：退出码必须是 0，每种语言正好一行「归档」。"""
    langs = langs or ("zh",)
    assert pipeline.cmd_status(box.ep, {}, list(langs)) == 0
    rows = lines_with(capsys.readouterr().out, "归档")
    assert len(rows) == len(langs), rows
    return rows


# ---------------- 查得到 ----------------


def test_latest_version_its_date_and_changed_sentences(box, capsys):
    """v10 排在 v2 后面；拿归档前最后一稿比；新增、删除、改字各算一句，没提交的也算。"""
    put_archive(box, f"{TITLE} v1.mp4", "2026-03-02")
    put_archive(box, f"{TITLE} v2.mp4", "2026-03-05")
    put_archive(box, f"{TITLE} v10.mp4", "2026-03-07")
    (box.archive / "demo" / f"{TITLE} v11.mp4").mkdir()  # 同名目录不是成片
    third = {"p0-03": "归档前就改过的第三句。"}
    write_narration(box.ep, DRAFT | third)
    commit(box.ws, "2026-03-06")
    now = {"p0-02": "第二句改过了。"} | third  # 删了 p0-01
    write_narration(box.ep, now)
    commit(box.ws, "2026-03-09")
    write_narration(box.ep, now | {"p0-04": "新加的第四句，还没提交。"})
    want = "  归档  v10（2026-03-07），之后旁白改了 3 句"
    assert archive_rows(box, capsys) == [want]


@pytest.mark.parametrize(
    "second", ["这是第二句。", "这是第<二|ER4>句。"], ids=["untouched", "marks-only"]
)
def test_same_wording_counts_as_unchanged(box, capsys, second):
    """一字没动，或只加了发音标注，都算没改。"""
    put_archive(box, f"{TITLE} v1.mp4", "2026-03-07")
    write_narration(box.ep, DRAFT | {"p0-02": second})
    assert archive_rows(box, capsys) == ["  归档  v1（2026-03-07），之后旁白没改"]


def test_each_language_is_counted_on_its_own(box, capsys):
    """双语集：版本号、日期、句数各算各的，中文改稿不算到英文头上。"""
    en = {"p0-01": "One.", "p0-02": "Two.", "p0-03": "Three."}
    write_narration(box.ep, en, "narration.en.md")
    commit(box.ws, "2026-03-02")
    put_archive(box, f"{TITLE} v3.mp4", "2026-03-07")
    put_archive(box, f"{TITLE} v1.en.mp4", "2026-03-08")
    write_narration(box.ep, DRAFT | {"p0-01": "第一句改过了。"})
    changed = en | {"p0-01": "First.", "p0-02": "Second."}
    write_narration(box.ep, changed, "narration.en.md")
    assert archive_rows(box, capsys, "zh", "en") == [
        "  归档  v3（2026-03-07），之后旁白改了 1 句",
        "  归档  v1（2026-03-08），之后旁白改了 2 句",
    ]


def test_bad_bytes_in_history_and_worktree(box, capsys):
    """历史里和工作区里的旁白都有坏字节：照样按句比，不崩。"""
    md = box.ep / "script" / "narration.md"
    md.write_bytes(md.read_bytes() + b"- [p0-04] \xff\xfe\n")
    commit(box.ws, "2026-03-02")
    put_archive(box, f"{TITLE} v1.mp4", "2026-03-07")
    md.write_bytes(md.read_bytes() + b"- [p0-05] \xff\n")
    assert archive_rows(box, capsys) == ["  归档  v1（2026-03-07），之后旁白改了 1 句"]


def test_never_archived_is_said_plainly(box, capsys):
    """归档目录在、没有这个标题的成片：说没归档过，提一句旧版本可能在旧名下，不出现版本号。"""
    put_archive(box, "旧标题 v3.mp4", "2026-03-07")
    (row,) = archive_rows(box, capsys)
    assert "还没归档过" in row and "旧名" in row
    assert not re.search(r"v\d", row)


# ---------------- 查不到：照实写原因 ----------------


def series_text(raw: bytes):
    return lambda box, mp: (box.ws / "series.json").write_bytes(raw)


def vanish(box, mp) -> None:
    """列目录时还在、取时间时没了：让列举返回一个已经不存在的文件名。"""
    (box.archive / "demo").mkdir()
    mp.setattr(deliver, "list_versions", lambda *_: [(1, f"{TITLE} v1.mp4")])


@pytest.mark.parametrize(
    "breakage, reason",
    [
        pytest.param(
            lambda box, mp: mp.delenv(deliver.ENV_ROOT),
            "未配置交付归档根路径",
            id="no-root",
        ),
        pytest.param(
            lambda box, mp: mp.setenv(deliver.ENV_ROOT, "~no-such-user-x/video"),
            "出错",
            id="bad-home",
        ),
        pytest.param(
            lambda box, mp: box.archive.rmdir(), "可能没挂载", id="root-missing"
        ),
        pytest.param(
            lambda box, mp: (box.ws / "series.json").unlink(),
            "series.json 不存在",
            id="no-series",
        ),
        pytest.param(series_text(b"{"), "不是合法 JSON", id="bad-json"),
        pytest.param(series_text(b"\xff{}"), "出错", id="not-utf8"),
        pytest.param(series_text(b'{"seriesList": []}'), "无 seriesList", id="no-list"),
        pytest.param(
            lambda box, mp: register(box.ws, path="episodes/demo/ep2"),
            "未登记",
            id="unregistered",
        ),
        pytest.param(
            lambda box, mp: register(box.ws, title=None), "缺 title", id="no-title"
        ),
        pytest.param(vanish, "出错", id="file-vanished"),
    ],
)
def test_cannot_find_archive_says_why(box, capsys, monkeypatch, breakage, reason):
    breakage(box, monkeypatch)
    (row,) = archive_rows(box, capsys)
    assert row.startswith("  归档  查不到：") and reason in row
    assert "还没归档过" not in row


def timeout(*args, **kwargs):
    raise subprocess.TimeoutExpired("git", 1)


@pytest.mark.parametrize(
    "breakage, archived_on, reason",
    [
        pytest.param(
            lambda box, mp: shutil.rmtree(box.ws / ".git"),
            "2026-03-07",
            "不在 Git 仓库",
            id="not-a-repo",
        ),
        pytest.param(
            lambda box, mp: mp.setenv("PATH", ""),
            "2026-03-07",
            "读不到提交历史",
            id="git-missing",
        ),
        pytest.param(
            lambda box, mp: mp.setattr(pipeline.subprocess, "run", timeout),
            "2026-03-07",
            "读不到提交历史",
            id="git-timeout",
        ),
        pytest.param(
            lambda box, mp: None,
            "2026-02-20",
            "Git 历史里找不到归档前的旁白",
            id="archived-before-first-commit",
        ),
        pytest.param(
            lambda box, mp: (box.ep / "script" / "narration.md").unlink(),
            "2026-03-07",
            "现在没有 narration.md",
            id="no-narration-now",
        ),
    ],
)
def test_cannot_compare_narration_says_why(
    box, capsys, monkeypatch, breakage, archived_on, reason
):
    """版本号和日期照报，只有句数查不出：写原因，不许写成「没改」或「没提交过」。"""
    put_archive(box, f"{TITLE} v1.mp4", archived_on)
    breakage(box, monkeypatch)
    (row,) = archive_rows(box, capsys)
    assert row.startswith(f"  归档  v1（{archived_on}），") and reason in row
    assert "没改" not in row and "没提交过" not in row


def test_status_does_not_talk_about_delivering(box, capsys):
    """登记的 slug 与目录名不一致时，deliver 会提醒「继续交付」；status 不交付，不该印这句。"""
    register(box.ws, slug="other-name")
    put_archive(box, f"{TITLE} v1.mp4", "2026-03-07")
    assert pipeline.cmd_status(box.ep, {}, ["zh"]) == 0
    out = capsys.readouterr().out
    assert "归档  v1（2026-03-07）" in out and "继续交付" not in out
