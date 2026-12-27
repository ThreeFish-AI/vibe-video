#!/usr/bin/env python3
"""配音整体提速（atempo 后处理）：把 tts 产出的逐句 mp3 按 timing.json 的 narrationTempo 加速。

`tts` 的产物恒为 1.0× raw take（合成与缓存回收都不感知提速），整集提速是独立的
后期步骤：本脚本逐句从 tts-store 的 raw take 重算 atempo（保音高）并回写 manifest。
流水线位置：`tts` 之后、`render` / `check` / `captions` 之前；`tts` 复跑或换 worktree
会把 1.0× raw 恢复进 public/audio，须在其后重跑本脚本（`--check` 可作渲染前门）。

用法（mutagen 经 vibe-tts 的 mp3_duration 间接使用，须随 --with 注入）：

    uv run --no-project --with mutagen $T/scripts/tempo_audio.py --project $P
    uv run --no-project --with mutagen $T/scripts/tempo_audio.py --project $P --check

设计要点：

* 速率 SSOT = `<集>/video/src/timing.json` 的 `narrationTempo`（仅本脚本读取；timing.ts 与
  skill 的 timeline.py 按名取键，多余键无副作用）。缺省或 1.0 = 不加速。edge 引擎的
  `--rate` 在合成时已内置加速，产物即目标速率，无需本脚本。
* 源恒为 tts-store 里的 raw take（`<store>/<slug>/<id>.<digest12>.mp3`），不读 public/audio
  当前内容：改速率可重算、重复运行幂等、raw 缺失则拒绝覆盖。
* 提速和 `--check` 都先把每一句的 raw 和集里的 mp3 读一遍，坏的、缺的一次列全，一个文件一行
  ERROR，写明怎么修；提速这时整体拒绝，public/audio 一个文件不动。整集的 raw 都摸不到，多半是
  找错了库或集目录改过名，只叫人核对。截断的、开头完好后面乱码的，照样读得出时长，认不出来。
* `<id>.sha` 不动，`tts` 复跑仍判本地命中并保留加速结果；新 worktree 会把 1.0× 的 raw 恢复回来，
  须在 `tts` 后重跑本脚本（`--check` 可作渲染前门）。`tts --force` 之后标记还对得上，要先删掉
  全部 `.tempo` 再重跑，否则本脚本会跳过。
* `tts` 对 store 缺档句会把本地（已加速）mp3 按 raw digest 回填入库顶替 raw，`--plan` 命中句又
  不查 store、探测不到。故 store 缺档时别直接跑非 `--plan` 的 `tts`，先跑 `--check`，照它列的修。
  别的句子不用重配；但 story 档按故事块配音，缺一句就整块重录、覆盖同块的 raw，修完要重听整块。
* 回写 manifest.json 的 durationSec（mutagen 实测），TS 与 Python 两侧 timeline、captions、
  qa 自动一致；其余字段与排版同 tts.py（indent=1）。
* ffmpeg 取 Remotion 自带二进制（`video/node_modules/.bin/remotion ffmpeg`，含 atempo/libmp3lame）。
  HyperFrames 集取 `VIBE_VIDEO_FFMPEG` 指向的完整构建（engines.tool 按引擎分派）。

收编溯源（I-144）：实现取自维护者内容工作区的实测可用版本（CC harness 系列
1.25× 提速同款），store 原语与时长读数改经本仓 `tts.py` 的 vibe-tts 再导出复用，不另拷副本。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple

# tts.py 与本脚本同目录：显式注入 sys.path，令任意 cwd / 调用方式（含 python -m）均可导入
sys.path.insert(0, str(Path(__file__).resolve().parent))

import engines  # noqa: E402 - HF 集的 ffmpeg 取完整构建
from tts import (  # noqa: E402 - 必须在 sys.path 注入之后导入
    DEFAULT_STORE,
    ENGINE_MARKER,
    mp3_duration,
    store_entry,
    store_has,
)

ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
#: MPEG-2 Layer III（22.05kHz）合法码率档，源 take 的均值码率向上取最近档
STD_KBPS = (8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)
RATE_RANGE = (0.5, 2.0)  # atempo 单级滤镜的合法域
DUR_TOL = 0.002  # manifest 与实测时长容差（秒；manifest 取 3 位小数）
RAW_TOL = 0.1  # 实测 ≈ raw/rate 的容差（秒；编码器首尾填充）
SHA_RE = re.compile(r"[0-9a-f]{12,}")
#: 三种毛病。打不开是系统不让读（权限、磁盘），文件多半好好的，不能叫人删
BROKEN, GONE, SHUT = "坏了", "缺了", "打不开"


class TempoError(Exception):
    """可操作的失败：消息直接给用户看。"""


class Fault(NamedTuple):
    """哪个文件出了什么毛病。"""

    state: str
    path: Path
    why: str = ""

    def __str__(self) -> str:
        return f"{self.state}：{self.path}" + (f"（{self.why}）" if self.why else "")


@dataclass
class Take:
    """一句的现场，survey 一次读齐；*_bad 没毛病是 None，raw 是 None 表示没有摘要、查不了库。"""

    item: dict
    mp3: Path
    mark: Path
    digest: str = ""
    want: str = ""
    raw: Path | None = None
    raw_sec: float = 0.0
    now_sec: float = 0.0  # public/audio 里现在这份
    fresh: bool = False  # mp3 在，.tempo 跟速率、摘要也对得上
    sha_bad: Fault | None = None
    raw_bad: Fault | None = None
    now_bad: Fault | None = None
    #: 没有摘要可查时，这一句在库里存过的每一份；好的是 None
    old: list[Fault | None] = field(default_factory=list)

    @property
    def no_raw(self) -> bool:
        """raw 本身用不了（不算它的 .sha 邻档），得靠 `tts` 补。"""
        return self.raw_bad is not None and self.raw_bad.path == self.raw

    @property
    def on_shelf(self) -> bool:
        """库里找得到这一句，坏的也算；没有摘要就看存没存过。"""
        if self.raw is None:
            return bool(self.old)
        return not self.no_raw or self.raw_bad.state == BROKEN


def read_rate(project: Path) -> float:
    path = project / "video" / "src" / "timing.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise TempoError(f"读不到 {path}：{e}") from e
    rate = data.get("narrationTempo", 1.0)
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TempoError(f"narrationTempo 应为数字，实际 {rate!r}")
    lo, hi = RATE_RANGE
    if not lo <= rate <= hi:
        raise TempoError(f"narrationTempo 应落在 [{lo}, {hi}]，实际 {rate}")
    return float(rate)


def store_root() -> Path:
    env = os.environ.get("VIBE_VIDEO_TTS_STORE")
    if env == "":
        raise TempoError(
            "VIBE_VIDEO_TTS_STORE 置空：无 tts-store 即无 raw 源，拒绝加速"
        )
    return Path(env or DEFAULT_STORE).expanduser()


def find_ffmpeg(project: Path, override: str | None) -> list[str]:
    if override:
        return [override]
    t = engines.tool(project)  # 按本集引擎取：内置 CLI 或完整构建
    if t is None:
        raise TempoError(
            f"缺 {engines.bundled_cli(project)}：先在 {project / 'video'} 下 `pnpm install`，"
            "或用 --ffmpeg 指路径"
        )
    return t.argv


def measure(
    path: Path, duration_fn: Callable[[Path], float] = mp3_duration
) -> tuple[float, Fault | None]:
    """实测时长（秒）和毛病；读不出时长回 0。"""
    from mutagen import MutagenError  # 惰性：没装时照旧报缺模块，不误报成文件坏了

    try:
        if path.stat().st_size == 0 and path.is_file():
            return 0.0, Fault(BROKEN, path, "空文件")
        return duration_fn(path), None
    except FileNotFoundError:
        return 0.0, Fault(GONE, path)
    except (MutagenError, OSError, EOFError, struct.error) as e:
        if any(isinstance(x, OSError) for x in (e, *e.args)):  # mutagen 会包一层
            return 0.0, Fault(SHUT, path, str(e))
        return 0.0, Fault(BROKEN, path, f"读不出时长：{e}")


def read_seconds(
    path: Path, duration_fn: Callable[[Path], float] = mp3_duration
) -> float:
    """动手之后才读的时长；这时出毛病，重跑一次由 survey 给处置。"""
    sec, bad = measure(path, duration_fn)
    if bad:
        raise TempoError(f"{bad}。重跑本脚本，会列出怎么修")
    return sec


def read_digest(sha: Path) -> tuple[str, Fault | None]:
    """`.sha` 里的摘要和毛病。要拿它拼路径，不是十六进制的不认。"""
    try:
        text = sha.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return "", Fault(GONE, sha)
    except OSError as e:
        return "", Fault(SHUT, sha, str(e))
    except UnicodeError:
        text = ""
    if not SHA_RE.fullmatch(text):
        return "", Fault(BROKEN, sha, "内容不是摘要")
    return text, None


def pick_kbps(src: Path) -> int:
    """源 take 的均值码率（字节数÷时长）向上取最近合法档，变速输出保持同量级。"""
    duration = read_seconds(src)
    kbps = src.stat().st_size * 8 / 1000 / max(duration, 1e-6)
    return next((k for k in STD_KBPS if k >= kbps - 0.5), STD_KBPS[-1])


def stretch(src: Path, dst: Path, rate: float, ffmpeg: list[str]) -> None:
    """src → dst：atempo=rate（保音高）；rate=1.0 直拷。dst 由调用方保证是临时文件。"""
    if abs(rate - 1.0) < 1e-9:
        dst.write_bytes(src.read_bytes())
        return
    cmd = [
        *ffmpeg, "-y", "-v", "error", "-i", str(src),
        "-filter:a", f"atempo={rate:g}",
        "-c:a", "libmp3lame", "-b:a", f"{pick_kbps(src)}k", "-f", "mp3", str(dst),
    ]  # fmt: skip
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not dst.is_file() or dst.stat().st_size == 0:
        raise TempoError(f"ffmpeg 失败（{src.name}）：{proc.stderr.strip()[-300:]}")


def marker_text(rate: float, digest: str) -> str:
    return f"{rate:g}:{digest[:12]}"


def _safe_audio_path(audio_dir: Path, name: str) -> Path:
    p = (audio_dir / name).resolve()
    if p.parent != audio_dir.resolve():
        raise TempoError(f"路径越界：{name}")
    return p


def _raw_take(
    store: Path, slug: str, sid: str, digest: str, duration_fn: Callable[[Path], float]
) -> tuple[Path, float, Fault | None]:
    """库里 raw 的路径、时长和毛病；认不认得以 store_has 为准（同 store_restore 读端口径）。"""
    raw = store_entry(store, slug, sid, digest)
    assert raw is not None  # store 非 None ⇒ 条目路径可构造
    sec, bad = measure(raw, duration_fn)
    if bad is None and not store_has(store, slug, sid, digest):
        side = raw.with_suffix(".sha")  # mp3 读得出，没对上的是存整条摘要的邻档
        bad = read_digest(side)[1] or Fault(BROKEN, side, "跟集里的 .sha 对不上")
    return raw, sec, bad


def load_manifest(audio_dir: Path) -> list[dict]:
    path = audio_dir / "manifest.json"
    try:
        items = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise TempoError(f"读不到 {path}（先跑 tts）：{e}") from e
    if not isinstance(items, list) or not all(
        isinstance(i, dict) and "id" in i for i in items
    ):
        raise TempoError(f"{path} 形态异常：应为含 id 的对象数组")
    for i in items:
        if not isinstance(i["id"], str) or not ID_RE.fullmatch(i["id"]):
            raise TempoError(f"非法句 id：{i['id']!r}")
    return items


def survey(
    project: Path, rate: float, store: Path, duration_fn: Callable[[Path], float]
) -> list[Take]:
    """每一句的 raw 和集里的 mp3 全读一遍，只读；有坏的、缺的就一次列全，抛 TempoError。"""
    audio_dir, shelf = project / "video" / "public" / "audio", store / project.name
    engine = audio_dir / ENGINE_MARKER
    if engine.is_file() and engine.read_text("utf-8", "replace").startswith("edge|"):
        raise TempoError(
            "这一集是 edge 配的，不用本脚本：edge 不进素材库，语速在合成时用 tts 的 --rate 调"
        )
    takes = []
    for it in load_manifest(audio_dir):
        sha, mp3, mark = (
            _safe_audio_path(audio_dir, f"{it['id']}.{ext}")
            for ext in ("sha", "mp3", "tempo")
        )
        t = Take(it, mp3, mark)
        t.digest, t.sha_bad = read_digest(sha)
        if t.sha_bad:  # 不知道 `tts` 会拿哪一份 raw，这一句存过的都看一眼
            try:
                kept = sorted(shelf.glob(f"{it['id']}.*.mp3"))
            except OSError:  # 库根进不去时，Python 3.12 及以前会抛
                kept = []
            t.old = [measure(p, duration_fn)[1] for p in kept]
        else:
            t.want = want = marker_text(rate, t.digest)
            t.raw, t.raw_sec, t.raw_bad = _raw_take(
                store, project.name, it["id"], t.digest, duration_fn
            )
            try:
                t.fresh = (
                    mp3.is_file()
                    and mark.is_file()
                    and mark.read_text(encoding="utf-8") == want
                )
            except UnicodeDecodeError:  # 标记是乱码，算对不上，重算时会盖掉
                pass
        t.now_sec, t.now_bad = measure(mp3, duration_fn)
        takes.append(t)
    if msg := refusal(takes, shelf):
        raise TempoError(msg)
    return takes


def refusal(takes: list[Take], shelf: Path) -> str:
    """坏的、缺的一次列全，一个文件一行，附照做就能修好的处置；都好回空串。

    raw 用不了就得重跑 `tts`，有三样不先删会越修越糟：
    * 库里坏的那份：`tts` 只看大小和 .sha，会把乱码原样拷回来；
    * 这几句在集里已加速的 mp3：`tts` 会当成 raw 存进库，再加速就成了两次，--check 看不出来；
    * 全部 .tempo：story 档缺一句就整块重录，同块别的句子也换成新的 1.0×，标记却还对得上，
      本脚本会跳过。标记不是录音，删了只是从 raw 重算一遍。
    别的句子的 mp3 不用删。还是 1.0× 的更要留：`tts` 拿它补库，这句就不用重录。
    """
    if not any(t.sha_bad or t.raw_bad or t.now_bad for t in takes):
        return ""
    if not any(t.on_shelf for t in takes):
        return _lost_shelf(takes, shelf)

    need_tts = any(t.sha_bad or t.no_raw for t in takes)
    rows: list[tuple[Fault, str]] = []
    bare = all(t.sha_bad and t.sha_bad.state == GONE for t in takes)
    if bare:  # 整集都没有就合成一行
        why = f"{len(takes)} 句一个都没有，多半还没跑过 tts"
        rows.append((Fault(GONE, takes[0].mp3.with_name("*.sha"), why), ""))
    for t in takes:
        faults = [None if bare else t.sha_bad, t.raw_bad, *t.old]
        # 集里的 mp3 坏了：标记对得上、或要重跑 `tts`（它会读）才碍事，否则重算时就换掉了
        if t.now_bad and t.now_bad.state != GONE and (t.fresh or need_tts):
            faults.append(t.now_bad)
        for bad in filter(None, faults):
            todo = "删掉它" if bad.state == BROKEN else ""
            if bad is t.raw_bad:
                todo = _raw_todo(t, todo)
            rows.append((bad, todo))
    if not rows:
        return ""

    shut = any(bad.state == SHUT for bad, _ in rows)
    lines = [f"{bad}。{todo}" if todo and not shut else str(bad) for bad, todo in rows]
    if shut:
        lines.append("先查权限和磁盘，再重跑本脚本")
    elif not need_tts:
        lines.append("再不带 --check 重跑本脚本，会从 raw 重算")
    else:
        marked = any(t.mark.is_file() for t in takes)
        lines.append(
            ("删掉 public/audio 里全部 .tempo，" if marked else "")
            + "重跑 tts，再重跑本脚本。没点名的 mp3 别删；"
            "story 档一重录就是整块，重录过的要整块重听"
        )
        if any(t.no_raw or any(t.old) for t in takes):
            lines.insert(
                0,
                "动手前先确认不是找错了地方："
                f"VIBE_VIDEO_TTS_STORE {_store_env()}，集目录改过名要先迁库里的键。"
                "原库或备份里有好的，先拷回来再重跑本脚本；确实要重录的再照下面删",
            )
    return ("。" if len(lines) == 2 else "\n").join(lines)


def sped_up(t: Take) -> bool:
    """集里这份加过速没有。标记跟摘要对不上就看先后：`tts` 先写 mp3 再写 .sha，加速只换 mp3。"""
    if not t.mp3.is_file():
        return False
    mark = ""
    if t.mark.is_file():
        mark = t.mark.read_text(encoding="utf-8", errors="replace")
    rate, _, digest = mark.partition(":")
    if digest == t.digest[:12]:
        return rate != "1"
    return t.mp3.stat().st_mtime_ns > t.mp3.with_suffix(".sha").stat().st_mtime_ns


def _raw_todo(t: Take, drop: str) -> str:
    """raw 有毛病时，这一句在集里的那份是删是留。drop＝raw 自己要不要删。"""
    name = f"public/audio/{t.mp3.name}"
    if not t.no_raw:
        sha = t.mp3.with_suffix(".sha").name
        return f"raw 还在，把 public/audio/{sha} 抄过去补上"
    if t.now_bad:  # 集里那份也没有或坏了，坏的另起一行
        return drop
    if sped_up(t):
        return f"{drop}和 {name}" if drop else f"删掉 {name}"
    return (f"{drop}，" if drop else "") + f"{name} 还是 1.0×，留着给 tts 补库"


def _store_env() -> str:
    env = os.environ.get("VIBE_VIDEO_TTS_STORE")
    return f"现在是 {env}" if env else "现在没设，用的是默认目录"


def _lost_shelf(takes: list[Take], shelf: Path) -> str:
    """这一集在库里一句都找不到：多半是找错了地方，录音还在。只叫人核对，不叫人删。"""
    shut = [t.raw_bad.why for t in takes if t.raw_bad and t.raw_bad.state == SHUT]
    try:
        os.scandir(shelf).close()
        why = f"读不了：{shut[0]}" if shut else f"{len(takes)} 句一份都没有"
    except FileNotFoundError:
        why = "目录不存在"
    except OSError as e:
        why = f"读不了：{e}"
    torn = [t.sha_bad.path for t in takes if t.sha_bad and t.sha_bad.state != GONE]
    return (
        f"tts-store 里找不到这一集的 raw：{shelf}（{why}）\n"
        f"先核对两处：VIBE_VIDEO_TTS_STORE（{_store_env()}）"
        "指的是不是存这一集的库，盘挂没挂上、读不读得了；"
        f"集目录名 {shelf.name} 改没改过，改过就照 references/07-tts-voice.md 的"
        "「tts-store 键与集目录改名迁移」迁\n"
        + (
            f"集里的 {'、'.join(p.name for p in torn)} 读不出，tts 碰到会崩，先挪到别处\n"
            if torn
            else ""
        )
        + (
            "核对完直接重跑本脚本，不再报这一条才算对上。"
            "对上之前别跑 tts：它会整句重录，或者把集里已加速的 mp3 当成 raw 存进库。"
            "也别拿 tts --plan 当准：集里的 mp3 和 .sha 都在时它不查库，没修好也回 0 句"
            if any(t.mark.is_file() if t.sha_bad else sped_up(t) for t in takes)
            else "核对完先跑 tts --plan 对账，再重跑本脚本。"
            "两处都没错、只是没配过或没存进去过，跑一遍 tts 就会补上"
        )
    )


def apply_tempo(
    project: Path,
    rate: float,
    store: Path,
    ffmpeg: list[str],
    *,
    stretch_fn: Callable[[Path, Path, float, list[str]], None] = stretch,
    duration_fn: Callable[[Path], float] = mp3_duration,
) -> dict:
    """逐句从 raw 重算加速并回写 manifest；返回统计。幂等：标记匹配且文件在则跳过。"""
    audio_dir = project / "video" / "public" / "audio"
    takes = survey(project, rate, store, duration_fn)  # 有一句不行就停在这，不留半成品
    done = skipped = 0
    raw_total = new_total = 0.0
    for t in takes:
        it, mp3, raw, new_sec = t.item, t.mp3, t.raw, t.now_sec
        if t.fresh:
            skipped += 1
        else:
            fd, tmp_name = tempfile.mkstemp(
                dir=audio_dir, prefix=f".{it['id']}.", suffix=".tmp"
            )
            os.close(fd)
            tmp = Path(tmp_name)
            try:
                stretch_fn(raw, tmp, rate, ffmpeg)
                os.replace(tmp, mp3)
            finally:
                tmp.unlink(missing_ok=True)
            t.mark.write_text(t.want, encoding="utf-8")
            done += 1
            new_sec = read_seconds(mp3, duration_fn)
        it["durationSec"] = round(new_sec, 3)
        raw_total += t.raw_sec
        new_total += it["durationSec"]

    items = [t.item for t in takes]
    (audio_dir / "manifest.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    return {
        "sentences": len(items),
        "stretched": done,
        "skipped": skipped,
        "raw_sec": raw_total,
        "new_sec": new_total,
    }


def check_tempo(
    project: Path,
    rate: float,
    store: Path,
    *,
    duration_fn: Callable[[Path], float] = mp3_duration,
) -> list[str]:
    """只读核验：标记齐全、manifest 时长=实测、实测≈raw/rate。返回问题清单（空=通过）。"""
    problems: list[str] = []
    for t in survey(project, rate, store, duration_fn):
        sid, want, actual = t.item["id"], t.want, t.now_sec
        got = None
        if t.mark.is_file():
            got = t.mark.read_text(encoding="utf-8", errors="replace")
        if got != want:
            problems.append(
                f"{sid}: 标记 {got!r} ≠ {want!r}（未加速或速率已变，重跑本脚本）"
            )
            continue
        if t.now_bad:
            problems.append(f"{sid}: 缺 {t.mp3.name}（重跑本脚本可从 raw 重建）")
            continue
        if abs(t.item.get("durationSec", -1) - actual) > DUR_TOL:
            problems.append(
                f"{sid}: manifest {t.item.get('durationSec')} ≠ 实测 {actual:.3f}"
            )
        expect = t.raw_sec / rate
        if abs(actual - expect) > RAW_TOL:
            problems.append(f"{sid}: 实测 {actual:.3f} 偏离 raw/{rate:g}={expect:.3f}")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--project", required=True, help="集目录（含 video/ 与 pipeline.toml）"
    )
    ap.add_argument(
        "--check", action="store_true", help="只读核验，不改任何文件；有问题 exit 1"
    )
    ap.add_argument(
        "--ffmpeg", help="覆盖 ffmpeg 可执行路径（缺省用集内 Remotion 自带）"
    )
    args = ap.parse_args(argv)
    try:
        project = Path(args.project).resolve()
        if not (project / "video" / "src" / "timing.json").is_file():
            raise TempoError(f"{project} 不是集目录（缺 video/src/timing.json）")
        rate = read_rate(project)
        store = store_root()
        if args.check:
            problems = check_tempo(project, rate, store)
            for p in problems:
                print(f"FAIL {p}", file=sys.stderr)
            print(
                f"{'FAIL' if problems else 'OK'}：narrationTempo={rate:g}，{len(problems)} 个问题"
            )
            return 1 if problems else 0
        stats = apply_tempo(project, rate, store, find_ffmpeg(project, args.ffmpeg))
    except TempoError as e:
        for line in str(e).splitlines():
            print(f"ERROR {line}", file=sys.stderr)
        return 1
    print(
        f"narrationTempo={rate:g}：{stats['sentences']} 句（加速 {stats['stretched']}、跳过 {stats['skipped']}），"
        f"语音 {stats['raw_sec']:.1f}s → {stats['new_sec']:.1f}s"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
