"""status 的「归档」行（I-053）：归档到第几版、那一版是哪天的、之后旁白改了几句，全部现算。

句数只跟最新那一版带出的字幕（`<标题> vN.srt`，一句一条）比，归档文件的时间用 os.utime 定。
status 只读：查不到、比不出时退出码仍是 0，写出原因，不许说成没归档或「没改」，也不给数字。
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

import captions  # conftest 已把 scripts/ 注入 sys.path
import deliver
import pipeline
from helpers import lines_with, timing_constants

TITLE = "测试集"
EP = "episodes/demo/ep1"
#: 初稿三句。刻意不写 `## Pn` 标题：归档行只认句行，不要求整份旁白过得了 build。
DRAFT = {"p0-01": "这是第一句。", "p0-02": "这是第二句。", "p0-03": "这是第三句。"}
UNCHANGED = "之后旁白没改"
CANNOT = "比不出之后旁白改了几句"


def write_narration(ep: Path, lines: dict[str, str], name: str = "narration.md"):
    body = "".join(f"- [{sid}] {text}\n" for sid, text in lines.items())
    (ep / "script" / name).write_text(f"# 旁白\n\n{body}", encoding="utf-8")


def register(ws: Path, **changes) -> None:
    """把这一集登记进 series.json；changes 改条目字段，值为 None 即删掉该字段。"""
    entry = {"slug": "ep1", "path": EP, "title": TITLE} | changes
    entry = {k: v for k, v in entry.items() if v is not None}
    data = {"seriesList": [{"id": "demo", "episodes": [entry]}]}
    (ws / "series.json").write_text(
        json.dumps(data, ensure_ascii=False), encoding="utf-8"
    )


@pytest.fixture()
def box(tmp_path, monkeypatch) -> SimpleNamespace:
    """登记好的一集，旁白是初稿；归档目录配好了，里面还没有成片。"""
    for key in [k for k in os.environ if k.startswith("VIBE_VIDEO_")]:
        monkeypatch.delenv(key)
    ws, archive = tmp_path / "ws", tmp_path / "archive"
    (ws / EP / "script").mkdir(parents=True)
    (ws / ".vibe-video-root").touch()
    register(ws)
    write_narration(ws / EP, DRAFT)
    archive.mkdir()
    monkeypatch.setenv("VIBE_VIDEO_WORKSPACE", str(ws))
    monkeypatch.setenv(deliver.ENV_ROOT, str(archive))
    return SimpleNamespace(ws=ws, ep=ws / EP, archive=archive)


def put_archive(box, name: str, when: str) -> None:
    """往归档目录放一个成片，修改时间定在 when（本地时区；只写日期就是那天零点）。"""
    f = box.archive / "demo" / name
    f.parent.mkdir(exist_ok=True)
    f.write_bytes(b"x")
    at = datetime.fromisoformat(when).timestamp()
    os.utime(f, (at, at))


def srt(*said: str) -> str:
    """→ 一句一条的字幕文件全文，由 captions 自己的渲染函数写；said 照原样写进去。"""
    return captions.render_srt([(i, i + 0.9, t) for i, t in enumerate(said, 1)])


def put_captions(box, name: str, *said: str) -> Path:
    """往归档目录放一份字幕；不给 said 就是初稿那三句，句尾的「。」已经剥掉。"""
    f = box.archive / "demo" / name
    said = said or [captions.strip_tail(t, "zh") for t in DRAFT.values()]
    f.write_text(srt(*said), encoding="utf-8")
    return f


def archive_rows(box, capsys, *langs: str) -> list[str]:
    """跑一次 status：退出码必须是 0，每种语言正好一行「归档」。"""
    langs = langs or ("zh",)
    assert pipeline.cmd_status(box.ep, {}, list(langs)) == 0
    rows = lines_with(capsys.readouterr().out, "归档")
    assert len(rows) == len(langs), rows
    return rows


# ---------------- 查得到 ----------------


def test_latest_version_its_date_and_changed_sentences(box, capsys):
    """v10 排在 v2 后面；只跟 v10 的字幕比；新增、删除、改字各算一句，合计 3 句。"""
    put_archive(box, f"{TITLE} v2.mp4", "2026-03-05")
    put_archive(box, f"{TITLE} v10.mp4", "2026-03-07")
    (box.archive / "demo" / f"{TITLE} v11.mp4").mkdir()  # 同名目录不是成片
    put_captions(box, f"{TITLE} v2.srt", "旧版第一句")
    put_captions(box, f"{TITLE} v10.srt")
    now = {"p0-02": "第二句改过了。", "p0-03": DRAFT["p0-03"], "p0-04": "新加的一句。"}
    write_narration(box.ep, now)  # 删了 p0-01
    assert archive_rows(box, capsys) == ["  归档  v10（2026-03-07），之后旁白改了 3 句"]


@pytest.mark.parametrize(
    "said, now, since",
    [
        pytest.param("甲乙丙", "甲。 乙。 丙。", UNCHANGED, id="untouched"),
        pytest.param("甲乙丙", "甲。 <乙|YI3>。 丙", UNCHANGED, id="marks-and-tail"),
        # 2026-09-14 以前导出的字幕，句尾的「。」还在
        pytest.param(
            ("甲。", "乙。"), "甲。 乙。", UNCHANGED, id="tail-kept-in-captions"
        ),
        pytest.param("甲乙丙", "甲。 丁。 丙。", "之后旁白改了 1 句", id="reworded"),
        pytest.param("甲乙丙", "甲。 丁。 乙。 丙。", "之后旁白改了 1 句", id="added"),
        pytest.param("甲乙丙", "乙。 丙。", "之后旁白改了 1 句", id="first-deleted"),
        pytest.param("甲乙丙", "丁。 甲。 乙。", "之后旁白改了 2 句", id="both-ends"),
        pytest.param("甲乙丙", "乙。 甲。 丙。", "之后旁白改了 2 句", id="swapped"),
        pytest.param("甲甲", "甲。", "之后旁白改了 1 句", id="one-of-two-alike"),
        pytest.param("甲乙丙", "丁。 戊。", "之后旁白改了 3 句", id="all-new"),
    ],
)
def test_counts_the_fewest_edits_in_order(box, capsys, said, now, since):
    """按顺序比，改字、加一句、删一句各算一句，取最少的改法；读音标注和句尾的「。」不算。

    句 id 不参与：重排过编号、字没变的不算改；两句换先后算两句。
    """
    put_archive(box, f"{TITLE} v1.mp4", "2026-03-07")
    put_captions(box, f"{TITLE} v1.srt", *said)
    write_narration(box.ep, {f"p0-{i:02}": t for i, t in enumerate(now.split(), 1)})
    assert archive_rows(box, capsys) == [f"  归档  v1（2026-03-07），{since}"]


def test_each_language_is_compared_with_its_own_captions(box, capsys):
    """双语集各比各的；英文句尾只剥单个「.」，省略号留着，和导出字幕时一样。"""
    en = {"p0-01": "One.", "p0-02": "Wait...", "p0-03": "Three?"}
    write_narration(box.ep, en, "narration.en.md")
    put_archive(box, f"{TITLE} v3.mp4", "2026-03-07")
    put_captions(box, f"{TITLE} v3.srt")
    put_archive(box, f"{TITLE} v1.en.mp4", "2026-03-08")
    put_captions(box, f"{TITLE} v1.en.srt", "One", "Wait...", "Three?")
    write_narration(box.ep, DRAFT | {"p0-01": "第一句改过了。"})
    assert archive_rows(box, capsys, "zh", "en") == [
        "  归档  v3（2026-03-07），之后旁白改了 1 句",
        "  归档  v1（2026-03-08），之后旁白没改",
    ]


def test_what_deliver_brings_out_is_what_status_reads(box, capsys, monkeypatch):
    """从旁白一路真跑 build 的解析、captions 导出、deliver 归档：刚归档完是没改，改一句是 1 句。"""
    from build_narration import parse_md

    md = box.ep / "script" / "narration.md"
    md.write_text(
        "# 旁白\n\n## P0 开场\n\n- [p0-01] 这是<行|HANG2>业惯例。\n"
        "- [p0-02] 数字是 3.5%，对吗？\n\n## P1 收尾\n\n- [p1-01] 完了……\n",
        encoding="utf-8",
    )
    items = [it | {"durationSec": 1.5} for it in parse_md(md, None)[0]]
    audio = box.ep / "video" / "public" / "audio"
    audio.mkdir(parents=True)
    (audio / "manifest.json").write_text(json.dumps(items), encoding="utf-8")
    timing = box.ep / "video" / "src" / "timing.json"
    timing.parent.mkdir()
    timing.write_text(json.dumps(timing_constants()), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["captions.py", "--project", str(box.ep)])
    captions.main()
    (box.ep / "out" / "final.mp4").write_bytes(b"film")
    monkeypatch.setattr(sys, "argv", ["deliver.py", "--project", str(box.ep)])
    assert deliver.main() == 0
    capsys.readouterr()
    assert archive_rows(box, capsys)[0].endswith("），之后旁白没改")
    md.write_text(md.read_text(encoding="utf-8").replace("对吗", "是吗"), "utf-8")
    assert archive_rows(box, capsys)[0].endswith("），之后旁白改了 1 句")


def test_dates_are_in_the_local_timezone(box, capsys, monkeypatch):
    """归档日期按本地时区：时钟比 UTC 快 14 小时的地方，零点在 UTC 还是前一天。"""
    try:
        with monkeypatch.context() as mp:
            mp.setenv("TZ", "UTC-14")  # POSIX 写法，正负号和平常相反
            time.tzset()
            put_archive(box, f"{TITLE} v1.mp4", "2026-03-07")
            put_captions(box, f"{TITLE} v1.srt")
            rows = archive_rows(box, capsys)
    finally:
        time.tzset()
    assert rows == ["  归档  v1（2026-03-07），之后旁白没改"]


@pytest.mark.parametrize("other", ["旧标题 v3.mp4", None], ids=["renamed", "empty"])
def test_not_found_names_the_directory_it_looked_in(box, capsys, other):
    """目录里没有这个标题的成片：说在哪个目录里没找到、找的是什么名字，不说死「没归档过」。

    用 --root 归档到别处、改过标题或系列 id 的也会走到这里。
    """
    if other:
        put_archive(box, other, "2026-03-07")
    looked_in = str(box.archive / "demo")
    for row, name in zip(
        archive_rows(box, capsys, "zh", "en"),
        [f"{TITLE} vN.mp4", f"{TITLE} vN.en.mp4"],
        strict=True,
    ):
        assert row.startswith(
            f"  归档  没找到这一集的成片：{looked_in} 里没有「{name}」"
        )
        assert "归档到了别处" in row and "旧版本在旧名下" in row
        assert "还没归档过" not in row
        assert not re.search(r"v\d", row.replace(looked_in, "")), row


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


needs_permission_bits = pytest.mark.skipif(
    os.geteuid() == 0, reason="root 不受读权限位约束"
)


@needs_permission_bits
@pytest.mark.parametrize(
    "where, mode",
    [
        pytest.param(".", 0o000, id="root-shut"),
        pytest.param(".", 0o444, id="root-list-only"),
        pytest.param("demo", 0o000, id="series-shut"),
        pytest.param("demo", 0o444, id="series-list-only"),
        pytest.param("demo", 0o311, id="series-enter-only"),
    ],
)
def test_no_permission_is_not_called_missing(box, capsys, where, mode):
    """归档根或系列目录没有权限读：点名那个目录，不说成没找到或不存在。

    Python 3.14 起 is_dir() 和 is_file() 遇到权限错误返回 False，不再抛。
    """
    put_archive(box, f"{TITLE} v1.mp4", "2026-03-07")
    locked = box.archive / where
    locked.chmod(mode)
    try:
        rows = archive_rows(box, capsys)
    finally:
        locked.chmod(0o755)
    assert rows == [f"  归档  查不到：没有权限读 {locked}"]


@needs_permission_bits
def test_parent_without_permission_is_not_called_missing(box, capsys, monkeypatch):
    """归档根的上级进不去：看不出归档根在不在，说没权限，不说「不存在」。"""
    root = box.archive / "video"
    root.mkdir()
    monkeypatch.setenv(deliver.ENV_ROOT, str(root))
    box.archive.chmod(0o000)
    try:
        rows = archive_rows(box, capsys)
    finally:
        box.archive.chmod(0o755)
    assert rows == [f"  归档  查不到：没有权限读 {root}"]


@needs_permission_bits
def test_root_that_can_only_be_entered_is_enough(box, capsys):
    """归档根列不出、但进得去：系列目录照样能查，不报没权限。"""
    put_archive(box, f"{TITLE} v1.mp4", "2026-03-07")
    put_captions(box, f"{TITLE} v1.srt")
    box.archive.chmod(0o311)
    try:
        rows = archive_rows(box, capsys)
    finally:
        box.archive.chmod(0o755)
    assert rows == ["  归档  v1（2026-03-07），之后旁白没改"]


def compare_says_why(box, capsys, *reason: str) -> None:
    """版本号和日期照报，只有句数比不出：写原因，一个句数都不给，也不说「没改」。"""
    (row,) = archive_rows(box, capsys)
    assert row.startswith("  归档  v10（2026-03-07），") and CANNOT in row, row
    assert all(r in row for r in reason), row
    assert "没改" not in row and not re.search(r"\d+\s*句", row), row


def test_version_without_captions_is_not_compared_with_an_older_one(box, capsys):
    """那一版没带字幕：照实说比不出。v2 的字幕就在旁边，也不拿来凑。"""
    put_archive(box, f"{TITLE} v2.mp4", "2026-03-05")
    put_captions(box, f"{TITLE} v2.srt")
    put_archive(box, f"{TITLE} v10.mp4", "2026-03-07")
    put_captions(box, f"{TITLE} v10.en.srt")  # 英文版的字幕也不算
    want = "  归档  v10（2026-03-07），这一版没带字幕，比不出之后旁白改了几句"
    assert archive_rows(box, capsys) == [want]


@pytest.mark.parametrize(
    "content",
    [
        pytest.param(b"", id="empty"),
        pytest.param(b"WEBVTT\n\n00:01.000 --> 00:02.000\n\xe7\x94\xb2\n", id="vtt"),
        pytest.param(srt("甲", "乙").encode()[:-5], id="cut-short"),
    ],
)
def test_captions_that_are_not_one_per_sentence(box, capsys, content):
    """字幕是空的、不是 srt、写到一半断了：说读不全，不拿认出来的那几条去数。"""
    put_archive(box, f"{TITLE} v10.mp4", "2026-03-07")
    put_captions(box, f"{TITLE} v10.srt").write_bytes(content)
    compare_says_why(box, capsys, f"{TITLE} v10.srt 读不全")


def test_captions_not_in_utf8(box, capsys):
    put_archive(box, f"{TITLE} v10.mp4", "2026-03-07")
    put_captions(box, f"{TITLE} v10.srt").write_bytes(srt("甲").encode("gbk"))
    compare_says_why(box, capsys, f"{TITLE} v10.srt 读不出", "utf-8")


@needs_permission_bits
def test_captions_without_permission(box, capsys):
    """没权限读字幕，和「没带字幕」分开说。"""
    put_archive(box, f"{TITLE} v10.mp4", "2026-03-07")
    put_captions(box, f"{TITLE} v10.srt").chmod(0o000)
    compare_says_why(box, capsys, f"没有权限读 {TITLE} v10.srt")


@pytest.mark.parametrize(
    "breakage, reason",
    [
        pytest.param(Path.unlink, "没有 narration.md", id="missing"),
        pytest.param(
            lambda md: md.write_bytes(b"- [p0-01] \xff\n"),
            "narration.md 读不出",
            id="not-utf8",
        ),
    ],
)
def test_narration_that_cannot_be_read(box, capsys, breakage, reason):
    """现在的旁白没有了或读不出：同样只写原因。"""
    put_archive(box, f"{TITLE} v10.mp4", "2026-03-07")
    put_captions(box, f"{TITLE} v10.srt")
    breakage(box.ep / "script" / "narration.md")
    compare_says_why(box, capsys, reason)


def test_status_does_not_talk_about_delivering(box, capsys):
    """登记的 slug 与目录名不一致时，deliver 会提醒「继续交付」；status 不交付，不该印这句。"""
    register(box.ws, slug="other-name")
    put_archive(box, f"{TITLE} v1.mp4", "2026-03-07")
    assert pipeline.cmd_status(box.ep, {}, ["zh"]) == 0
    out = capsys.readouterr().out
    assert "归档  v1（2026-03-07）" in out and "继续交付" not in out
