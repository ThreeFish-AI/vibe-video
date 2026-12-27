"""deliver 归档的字幕随版带出契约（I-130）：成片与 captions.srt/.vtt 三件套同名并存。

形态沿 test_deliver.py 先例：subprocess + cwd=ws + 剥 VIBE_VIDEO_* env
（防集成模式 env 残留锚走别的树）；纯函数（caption_sidecars 命名派生）
in-process 直测。交付根一律落 tmp_path。覆盖面：三件套同版带出 / en 后缀
随 --lang / 缺失提示不阻塞 / 字幕目的地占名拒绝覆写（dry-run 即拦）/
同字节跳过分支补档（稿子或配音更新过的不补）/ 已在档不重写 / dry-run 零写入 / 字幕写入失败的涟漪面。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from helpers import vibe_video_stripped_env

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
DELIVER = SCRIPTS / "deliver.py"

import deliver  # noqa: E402 - conftest 已注入 scripts/；纯函数 in-process 直测

SLUG = "blueprint-video"
TITLE = "Context Layer Blueprint"
SID = "context-layer"


def build_ws(
    tmp_path: Path, *, captions: bool = True, en_captions: bool = False
) -> Path:
    """最小可交付工作区：哨兵 + series.json + out/final.mp4 [+ captions 两格式]。"""
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / ".vibe-video-root").write_text("# sentinel\n", encoding="utf-8")
    data = {
        "seriesList": [
            {
                "id": SID,
                "title": "Context Layer 系列",
                "episodes": [
                    {
                        "episode": 1,
                        "slug": SLUG,
                        "title": TITLE,
                        "path": f"episodes/{SLUG}",
                    }
                ],
            }
        ]
    }
    (ws / "series.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    out = ws / "episodes" / SLUG / "out"
    out.mkdir(parents=True)
    (out / "final.mp4").write_bytes(b"fake-final-A")
    if captions:
        (out / "captions.srt").write_bytes(b"srt-zh-A")
        (out / "captions.vtt").write_bytes(b"vtt-zh-A")
    if en_captions:
        (out / "final.en.mp4").write_bytes(b"fake-final-en")
        (out / "captions.en.srt").write_bytes(b"srt-en-A")
        (out / "captions.en.vtt").write_bytes(b"vtt-en-A")
    return ws


def run_deliver(
    ws: Path, *extra: str, project: Path | None = None
) -> subprocess.CompletedProcess[str]:
    """按真实调用形态驱动 deliver.py；剥 VIBE_VIDEO_* 防外层 env 改变锚走向。"""
    env = vibe_video_stripped_env()
    return subprocess.run(
        [
            sys.executable,
            str(DELIVER),
            "--project",
            str(project or ws / "episodes" / SLUG),
            *extra,
        ],
        cwd=ws,
        env=env,
        capture_output=True,
        text=True,
    )


def out_text(r: subprocess.CompletedProcess[str]) -> str:
    return r.stdout + r.stderr


# ---------------- 纯函数：命名派生 ----------------


def make_caption_src(tmp_path: Path, *, files: tuple[str, ...]) -> Path:
    """工程 out/ 只放指定字幕源，返回工程根（langs.captions 的锚形态）。"""
    project = tmp_path / "proj"
    (project / "out").mkdir(parents=True)
    for name in files:
        (project / "out" / name).write_bytes(b"s")
    return project


def test_caption_sidecars_names_follow_mp4_version(tmp_path: Path):
    """归档名随成片版本 stem（<标题> vN.srt/.vtt），源路径派生自 langs.captions。"""
    project = make_caption_src(tmp_path, files=("captions.srt", "captions.vtt"))
    dest_mp4 = tmp_path / "arc" / f"{TITLE} v2.mp4"
    plan, missing = deliver.caption_sidecars(project, "zh", dest_mp4)
    assert missing == []
    assert [(src.name, dst.name) for src, dst in plan] == [
        ("captions.srt", f"{TITLE} v2.srt"),
        ("captions.vtt", f"{TITLE} v2.vtt"),
    ]


def test_caption_sidecars_en_slot_follows_lang(tmp_path: Path):
    """en 槽位：源 captions.en.*、目的地 vN.en.srt/.vtt——后缀随 lang 一体。"""
    project = make_caption_src(tmp_path, files=("captions.en.srt",))
    dest_mp4 = tmp_path / "arc" / f"{TITLE} v1.en.mp4"
    plan, missing = deliver.caption_sidecars(project, "en", dest_mp4)
    assert missing == ["vtt"]
    assert [(src.name, dst.name) for src, dst in plan] == [
        ("captions.en.srt", f"{TITLE} v1.en.srt")
    ]


def test_caption_sidecars_dotted_title_keeps_stem(tmp_path: Path):
    """标题自带点号：stem 只去 .mp4 尾段，「GPT-5.1 v1」不吃掉点号后段。"""
    project = make_caption_src(tmp_path, files=("captions.srt",))
    dest_mp4 = tmp_path / "arc" / "GPT-5.1 v1.mp4"
    plan, missing = deliver.caption_sidecars(project, "zh", dest_mp4)
    assert missing == ["vtt"]
    assert plan[0][1].name == "GPT-5.1 v1.srt"


def test_caption_sidecars_absent_reports_missing(tmp_path: Path):
    """工程无字幕：清单为空、fmt 全量上报（调用方提示，不阻塞）。"""
    project = make_caption_src(tmp_path, files=())
    plan, missing = deliver.caption_sidecars(project, "zh", tmp_path / "a/T v1.mp4")
    assert plan == []
    assert missing == ["srt", "vtt"]


# ---------------- 三件套随版带出（subprocess） ----------------


def test_delivery_archives_caption_trio(tmp_path: Path):
    """成片 + srt + vtt 三件套同名并存（同名不同扩展名），字节一致、源保留。"""
    ws = build_ws(tmp_path)
    root = tmp_path / "dv"
    r = run_deliver(ws, "--root", str(root))
    assert r.returncode == 0, out_text(r)
    arc = root / SID
    assert (arc / f"{TITLE} v1.mp4").read_bytes() == b"fake-final-A"
    assert (arc / f"{TITLE} v1.srt").read_bytes() == b"srt-zh-A"
    assert (arc / f"{TITLE} v1.vtt").read_bytes() == b"vtt-zh-A"
    out = ws / "episodes" / SLUG / "out"
    assert (out / "captions.srt").is_file()  # 源保留
    assert "字幕已带出" in r.stdout


def test_en_captions_follow_en_suffix_not_zh(tmp_path: Path):
    """--lang en：带出 captions.en.*（v1.en.srt/.vtt），zh 字幕不混入 en 交付。"""
    ws = build_ws(tmp_path, captions=False, en_captions=True)
    root = tmp_path / "dv"
    r = run_deliver(ws, "--root", str(root), "--lang", "en")
    assert r.returncode == 0, out_text(r)
    arc = root / SID
    assert (arc / f"{TITLE} v1.en.mp4").is_file()
    assert (arc / f"{TITLE} v1.en.srt").read_bytes() == b"srt-en-A"
    assert (arc / f"{TITLE} v1.en.vtt").read_bytes() == b"vtt-en-A"
    assert not (arc / f"{TITLE} v1.srt").exists()  # zh captions 缺席也不拦 en 字幕


def test_missing_captions_hint_but_mp4_delivered(tmp_path: Path):
    """字幕缺失：成片照常交付（不阻塞），打印带修复路径的提示、归档无字幕。"""
    ws = build_ws(tmp_path, captions=False)
    root = tmp_path / "dv"
    r = run_deliver(ws, "--root", str(root))
    assert r.returncode == 0, out_text(r)
    assert (root / SID / f"{TITLE} v1.mp4").is_file()
    assert not (root / SID / f"{TITLE} v1.srt").exists()
    assert "captions.srt 不存在" in r.stdout
    assert "captions.vtt 不存在" in r.stdout
    assert "pipeline.py captions" in r.stdout  # 修复路径点名


def test_caption_dest_collision_refuses_before_mp4_write(tmp_path: Path):
    """字幕目的地占名（升号后的新版本号不该有既存字幕）：拒绝覆写大声退出，
    成片也未落位（字幕守卫在写入段之前）。"""
    ws = build_ws(tmp_path)
    sdir = tmp_path / "dv" / SID
    sdir.mkdir(parents=True)
    (sdir / f"{TITLE} v1.srt").write_bytes(b"archived-old")
    r = run_deliver(ws, "--root", str(tmp_path / "dv"))
    assert r.returncode != 0
    assert "字幕目的地已存在" in out_text(r)
    assert (sdir / f"{TITLE} v1.srt").read_bytes() == b"archived-old"
    assert not (sdir / f"{TITLE} v1.mp4").exists()


def test_caption_dest_collision_refused_in_dry_run(tmp_path: Path):
    """dry-run 即拦字幕占名（计划必须真实可落地，与成片守卫同一原则）。"""
    ws = build_ws(tmp_path)
    sdir = tmp_path / "dv" / SID
    sdir.mkdir(parents=True)
    (sdir / f"{TITLE} v1.srt").write_bytes(b"archived-old")
    r = run_deliver(ws, "--root", str(tmp_path / "dv"), "--dry-run")
    assert r.returncode != 0
    assert "字幕目的地已存在" in out_text(r)
    assert not (sdir / f"{TITLE} v1.mp4").exists()


def test_dry_run_prints_caption_plan_writes_nothing(tmp_path: Path):
    """dry-run 列字幕计划行、零写入（连目录都不建）。"""
    ws = build_ws(tmp_path)
    root = tmp_path / "dv"
    before = {str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*")}
    r = run_deliver(ws, "--root", str(root), "--dry-run")
    assert r.returncode == 0, out_text(r)
    assert f"字幕 → {TITLE} v1.srt" in r.stdout
    assert f"字幕 → {TITLE} v1.vtt" in r.stdout
    assert {str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*")} == before


# ---------------- 同字节跳过分支：补档与在档 ----------------


def test_identical_rerun_backfills_late_captions(tmp_path: Path):
    """首投无字幕 → 后补 captions → 重跑（成片同字节跳过）：字幕按 v1 名补档。"""
    ws = build_ws(tmp_path, captions=False)
    root = tmp_path / "dv"
    assert run_deliver(ws, "--root", str(root)).returncode == 0
    assert not (root / SID / f"{TITLE} v1.srt").exists()
    out = ws / "episodes" / SLUG / "out"
    (out / "captions.srt").write_bytes(b"srt-late")
    (out / "captions.vtt").write_bytes(b"vtt-late")
    r = run_deliver(ws, "--root", str(root))
    assert r.returncode == 0, out_text(r)
    assert "跳过" in r.stdout  # 成片同字节不升号
    assert (root / SID / f"{TITLE} v1.srt").read_bytes() == b"srt-late"
    assert (root / SID / f"{TITLE} v1.vtt").read_bytes() == b"vtt-late"
    assert not (root / SID / f"{TITLE} v2.mp4").exists()


@pytest.mark.parametrize(
    "stamps, carried, why",
    [
        # (配音清单, timing.json, srt, vtt) 的修改时间 → 带出哪几个、原因里点哪一个
        pytest.param((1000, 4000, 3000, 3000), [], "比 timing.json 旧", id="retimed"),
        pytest.param((4000, 1000, 3000, 3000), [], "比配音清单旧", id="redubbed"),
        pytest.param((1000, 4000, 6000, 3000), ["srt"], "比 timing.json 旧", id="one"),
        pytest.param((1000, 2000, 3000, 3000), ["srt", "vtt"], "", id="fresh"),
    ],
)
def test_captions_older_than_the_pacing_are_left_behind(tmp_path, stamps, carried, why):
    """只调了 timing.json 的停顿、没重配音：字幕的时间还是旧的，升版和补档都不带。"""
    ws = build_ws(tmp_path, captions=False)
    ep, root = ws / "episodes" / SLUG, tmp_path / "deliver"
    film = ep / "out/final.mp4"
    assert run_deliver(ws, "--root", str(root)).returncode == 0  # v1，没有字幕
    inputs = [ep / "video/public/audio/manifest.json", ep / "video/src/timing.json"]
    subs = [ep / "out/captions.srt", ep / "out/captions.vtt"]
    for p, at in zip([*inputs, *subs], stamps):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"[]")
        os.utime(p, (at, at))
    for version, content in (("v1", None), ("v2", b"fake-final-B")):  # 补档，再升版
        if content:
            film.write_bytes(content)
        os.utime(film, (5000, 5000))
        r = run_deliver(ws, "--root", str(root))
        assert r.returncode == 0, out_text(r)
        have = [
            f
            for f in ("srt", "vtt")
            if (root / SID / f"{TITLE} {version}.{f}").exists()
        ]
        assert have == carried and (why in r.stdout if why else "旧" not in r.stdout), (
            out_text(r)
        )


@pytest.mark.parametrize("moved", ["narration.md", "manifest.json"])
@pytest.mark.parametrize("extra", [(), ("--dry-run",)], ids=["deliver", "dry-run"])
def test_backfill_refused_when_script_or_dubbing_moved_on(tmp_path, moved, extra):
    """成片之后又改过稿、配过音：这时导出的字幕是新一版念的，不补给旧成片，说明原因（I-053）。"""
    ws = build_ws(tmp_path, captions=False)
    ep, root = ws / "episodes" / SLUG, tmp_path / "deliver"
    film = ep / "out/final.mp4"
    inputs = [ep / "script/narration.md", ep / "video/public/audio/manifest.json"]
    for p in inputs:
        p.parent.mkdir(parents=True)
        p.write_text("[]", encoding="utf-8")
        os.utime(p, (1000, 1000))
    os.utime(film, (2000, 2000))
    assert run_deliver(ws, "--root", str(root)).returncode == 0
    late = next(p for p in inputs if p.name == moved)
    os.utime(late, (3000, 3000))
    (ep / "out/captions.srt").write_bytes(b"srt-B")
    r = run_deliver(ws, "--root", str(root), *extra)
    assert r.returncode == 0 and moved in out_text(r), out_text(r)
    assert [p.name for p in (root / SID).iterdir()] == [f"{TITLE} v1.mp4"]
    # 稿子和配音都没再动、只是字幕导得晚：照样补
    os.utime(late, (1000, 1000))
    assert run_deliver(ws, "--root", str(root)).returncode == 0
    assert (root / SID / f"{TITLE} v1.srt").read_bytes() == b"srt-B"


@pytest.mark.parametrize(
    "stamps, carried",
    [
        # (成片, 稿子, 配音清单, srt, vtt) 的修改时间 → 带出哪几个
        pytest.param((5000, 1000, 1000, 6000, 6000), ["srt", "vtt"], id="fresh"),
        pytest.param(
            (5000, 1000, 1000, 2000, 2000), ["srt", "vtt"], id="captions-before-film"
        ),
        pytest.param(
            (5000, 1000, 4000, 3000, 3000), [], id="captions-older-than-dubbing"
        ),
        pytest.param((5000, 1000, 4000, 6000, 3000), ["srt"], id="one-of-two-stale"),
        pytest.param((5000, 6000, 1000, 7000, 7000), [], id="script-newer-than-film"),
        pytest.param((5000, 1000, 6000, 7000, 7000), [], id="dubbing-newer-than-film"),
    ],
)
@pytest.mark.parametrize("extra", [(), ("--dry-run",)], ids=["deliver", "dry-run"])
def test_new_version_only_takes_captions_of_that_film(tmp_path, stamps, carried, extra):
    """升版那一支和同字节补档认同一条：字幕不是这一版成片念的就不带，写明原因。"""
    ws = build_ws(tmp_path, captions=False)
    ep, root = ws / "episodes" / SLUG, tmp_path / "deliver"
    film = ep / "out/final.mp4"
    assert run_deliver(ws, "--root", str(root)).returncode == 0  # v1
    film.write_bytes(b"fake-final-B")
    inputs = [ep / "script/narration.md", ep / "video/public/audio/manifest.json"]
    for p in inputs:
        p.parent.mkdir(parents=True)
        p.write_text("[]", encoding="utf-8")
    subs = [ep / "out/captions.srt", ep / "out/captions.vtt"]
    for p in subs:
        p.write_bytes(b"sub")
    for p, at in zip([film, *inputs, *subs], stamps):
        os.utime(p, (at, at))
    r = run_deliver(ws, "--root", str(root), *extra)
    assert r.returncode == 0, out_text(r)
    planned = [f for f in ("srt", "vtt") if f"字幕 → {TITLE} v2.{f}" in r.stdout]
    assert planned == carried, out_text(r)
    if not extra:
        have = [f for f in ("srt", "vtt") if (root / SID / f"{TITLE} v2.{f}").exists()]
        assert have == carried and (root / SID / f"{TITLE} v2.mp4").exists()
    if len(carried) < 2:
        assert "字幕不带" in r.stdout and "不存在" not in r.stdout, out_text(r)


def test_identical_rerun_with_captions_in_archive_no_rewrite(tmp_path: Path):
    """重跑且字幕已在档：不动归档件、不重复写（版本快照语义）。"""
    ws = build_ws(tmp_path)
    root = tmp_path / "dv"
    assert run_deliver(ws, "--root", str(root)).returncode == 0
    arc_srt = root / SID / f"{TITLE} v1.srt"
    st = arc_srt.stat()
    r = run_deliver(ws, "--root", str(root))
    assert r.returncode == 0, out_text(r)
    assert "字幕已在档" in r.stdout
    assert arc_srt.read_bytes() == b"srt-zh-A"
    assert arc_srt.stat().st_mtime_ns == st.st_mtime_ns  # 未重写


def test_dry_run_identical_rerun_plans_backfill_writes_nothing(tmp_path: Path):
    """dry-run + 同字节重投 + 后补字幕：只打补档计划行、归档零写入——
    --dry-run「不写入」契约不因跳过分支豁免（变异锚点：删 dry-run 分支本测试必红）。"""
    ws = build_ws(tmp_path, captions=False)
    root = tmp_path / "dv"
    assert run_deliver(ws, "--root", str(root)).returncode == 0
    out = ws / "episodes" / SLUG / "out"
    (out / "captions.srt").write_bytes(b"srt-late")
    (out / "captions.vtt").write_bytes(b"vtt-late")
    before = {str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*")}
    r = run_deliver(ws, "--root", str(root), "--dry-run")
    assert r.returncode == 0, out_text(r)
    assert "跳过" in r.stdout  # 成片同字节不升号
    assert f"字幕 → {TITLE} v1.srt" in r.stdout  # 补档只打计划
    assert f"字幕 → {TITLE} v1.vtt" in r.stdout
    assert {str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*")} == before


# ---------------- 字幕写入失败的涟漪面 ----------------


def test_caption_write_failure_keeps_mp4_and_no_part(tmp_path, monkeypatch):
    """字幕写入失败：成片已交付、无 .part 残留、退出文案点名「成片已交付」。
    （变异锚点：删 atomic_copy 的 .part 清理本测试必红。）"""
    ws = build_ws(tmp_path)
    root = tmp_path / "dv"
    monkeypatch.setenv("VIBE_VIDEO_WORKSPACE", str(ws))
    real_copy = deliver.shutil.copy2
    calls = {"n": 0}

    def flaky(src, dst, *a, **k):
        calls["n"] += 1
        if calls["n"] > 1:  # 第 1 次 = 成片 copy2；第 2 次 = 首个字幕
            raise OSError("caption copy failed (simulated)")
        return real_copy(src, dst, *a, **k)

    monkeypatch.setattr(deliver.shutil, "copy2", flaky)
    monkeypatch.setattr(
        deliver.sys,
        "argv",
        ["deliver.py", "--project", str(ws / "episodes" / SLUG), "--root", str(root)],
    )
    with pytest.raises(SystemExit) as ei:
        deliver.main()
    assert ei.value.code
    assert (root / SID / f"{TITLE} v1.mp4").is_file()  # 成片已交付
    assert not list(root.rglob("*.part"))  # 中转段无残留
    msg = str(ei.value.code)
    assert "字幕写入失败" in msg
    assert "成片已交付" in msg
    assert not (root / SID / f"{TITLE} v1.srt").exists()  # 失败字幕未落半写文件
