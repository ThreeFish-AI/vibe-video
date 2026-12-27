"""真建一集、真跑脚本，只有往外够的几样是假的：uv、remotion、edge-tts、pnpm。

用例照文档抄命令，经这里的假 uv 用当前解释器跑仓库里的脚本；配音写一段能测出时长的空 MP3，
渲染写一个小文件，都不联网、不起服务。一份样板建好以后，每个用例各拷一份，互不影响。
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from helpers import vibe_video_stripped_env

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
ZH = [
    "这是第一句，讲清楚今天要说什么。",
    "这是第二句，举 3 个例子。",
    "这是第三句，收个尾。",
]
EN = ["This is line one.", "Line two gives 3 examples.", "Line three wraps it up."]
REF = "voices/x.wav"

FAKES = {
    # uv run --no-project [--with X]… <脚本> …：去掉自己的旗标，剩下的交给当前解释器
    "uv": f"""#!{sys.executable}
import os, sys
args = sys.argv[3:]
while args[:1] == ["--with"]:
    args = args[2:]
os.execv(sys.executable, [sys.executable, *(a for a in args if a != "python")])
""",
    "pnpm": "#!/bin/sh\nexit 0\n",
}
#: 记下每次调用；FAKE_RENDER 是渲染途中要做的事（改代码、失败退出）。
REMOTION = """#!/bin/sh
echo "$*" >> "$FAKE_LOG.render"
[ -z "$FAKE_RENDER" ] || eval "$FAKE_RENDER" || exit 1
mkdir -p ../out && echo "$$ $(date)" > "$3"
"""
EDGE_TTS = '''"""假的 edge-tts：写一段 2 秒的空 MP3（MPEG-2 Layer III 48 kbps 24 kHz，每帧 144 字节）。"""
import os


class Communicate:
    def __init__(self, text, voice, rate="+0%"):
        self.text = text

    async def save(self, dst):
        with open(os.environ["FAKE_LOG"] + ".tts", "a", encoding="utf-8") as f:
            f.write(self.text + "\\n")
        with open(dst, "wb") as f:
            f.write((b"\\xff\\xf3\\x64\\xc4" + b"\\x00" * 140) * 84)
'''


def make_seed(root: Path) -> Path:
    """→ 样板目录：scaffold 建出来的一集，三句旁白，场景和分镜都齐，过得了 check。"""
    for name, text in FAKES.items():
        _executable(root / "bin" / name, text)
    _write(root / "lib" / "edge_tts.py", EDGE_TTS)
    ws = root / "seed"
    env = vibe_video_stripped_env()
    for args, cwd in (
        (["--init-workspace", str(ws)], root),
        (["ep1", "--title", "测试集"], ws),
    ):
        cmd = [sys.executable, str(SCRIPTS / "scaffold.py"), *args]
        subprocess.run(cmd, cwd=cwd, env=env, check=True, capture_output=True)
    ep = ws / "episodes/demo/ep1"
    ep.parent.mkdir()
    shutil.move(ws / "episodes/ep1", ep)
    entry = {"slug": "ep1", "path": "episodes/demo/ep1", "title": "测试集"}
    entry["cardSub"] = "示例 · 测试"
    series = {"id": "demo", "title": "示例", "episodes": [entry]}
    _write(ws / "series.json", json.dumps({"seriesList": [series]}, ensure_ascii=False))
    _write(ws / REF, "RIFF0000WAVE")
    _write(
        ep / "script/storyboard.md",
        "| 镜号 | 句区间 | 画面 | 动效 |\n| --- | --- | --- | --- |\n"
        "| 0-A | p0-01..p0-03 | 词卡错峰入场 | FadeUp |\n",
    )
    shutil.copy(REPO / "assets/quickstart/P0.tsx", ep / "video/src/scenes/P0.tsx")
    main = ep / "video/src/Main.tsx"
    slot = "React.FC<{scene: SceneRange}>> = {\n"
    text = main.read_text(encoding="utf-8")
    assert text.count(slot) == 1, "Main.tsx 的场景注册表换了写法"
    text = text.replace(slot, slot + "  P0: P0,\n")
    _write(main, "import {P0} from './scenes/P0';\n" + text)
    _executable(ep / "video/node_modules/.bin/remotion", REMOTION)
    _executable(ep / "video/node_modules/.bin/tsc", "#!/bin/sh\n")
    return root


class Episode:
    """样板的一份拷贝。tier=None 是没有 planning.md，空串是没写档位。"""

    def __init__(
        self,
        seed: Path,
        home: Path,
        *,
        tier: str | None = "正集",
        en: bool = False,
        engine: str = "edge",
    ):
        self.home, self.ws = home, home / "ws"
        shutil.copytree(seed / "seed", self.ws, symlinks=True)
        self.P = self.ws / "episodes/demo/ep1"
        self.archive = home / "归档"
        self.env = vibe_video_stripped_env() | {
            "PATH": f"{seed / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "PYTHONPATH": str(seed / "lib"),
            "PYTHONDONTWRITEBYTECODE": "1",
            # 用例里真跑 git commit：本机开了提交签名、全局 hook 也不受影响
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "FAKE_LOG": str(home / "log"),
            "VIBE_VIDEO_HOME": str(REPO),
            "VIBE_VIDEO_DELIVER_ROOT": str(self.archive),
            "VIBE_VIDEO_TTS_STORE": str(home / "store"),
        }
        toml = self.P / "pipeline.toml"
        s = toml.read_text(encoding="utf-8")
        s, n = re.subn(
            r"(?m)^target_minutes = .*",
            "target_minutes = [0.0, 2.0]" + ('\nlangs = ["zh", "en"]' if en else ""),
            s,
        )
        assert n == 1
        if engine != "edge":
            sha = hashlib.sha1((self.ws / REF).read_bytes()).hexdigest()[:12]
            own = f'engine = "{engine}"\nref = "{REF}"\nref_sha1 = "{sha}"'
            s = s.replace('engine = "edge"', own)
        toml.write_text(s, encoding="utf-8")
        if tier is not None:
            head = f"成本档位: {tier}\n\n" if tier else ""
            _write(self.P / "script/planning.md", head + "## 定位表\n")
        self.say(ZH)
        if en:
            self.say(EN, "en")
        assert self.pl("build").ok

    def md(self, lang: str = "zh") -> Path:
        return self.P / f"script/narration{'' if lang == 'zh' else '.' + lang}.md"

    def say(self, lines: list[str], lang: str = "zh") -> None:
        self.script({f"p0-{i:02d}": x for i, x in enumerate(lines, 1)}, lang)

    def script(self, lines: dict[str, str], lang: str = "zh") -> None:
        body = "".join(f"- [{i}] {x}\n" for i, x in lines.items())
        self.md(lang).write_text("## P0 开场\n\n" + body, encoding="utf-8")

    def edit(self, lines: list[str], lang: str = "zh") -> None:
        """改稿并 build；narration.json 的修改时间不会比稿子旧。"""
        self.say(lines, lang)
        assert self.pl("build").ok

    # ---------------- 跑命令 ----------------

    def run(self, *cmd, cwd: Path | None = None, **env) -> Ran:
        r = subprocess.run(
            [str(c) for c in cmd],
            cwd=cwd or self.ws,
            env=self.env | env,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        return Ran(r.returncode, r.stdout + r.stderr)

    def pl(self, *args, **env) -> Ran:
        cmd = ("uv", "run", "--no-project", SCRIPTS / "pipeline.py")
        return self.run(*cmd, "--project", self.P, *args, **env)

    def git(self, *args) -> Ran:
        who = ("-c", "user.name=x", "-c", "user.email=x@example.com")
        return self.run("git", *who, *args)

    def approve_all(self, lang: str = "zh") -> None:
        """一路走到可以终渲：文案点头、配音、草渲、草渲点头。"""
        for cmd in (
            ("approve", "script", "--said", "可以"),
            ("tts",),
            ("render",),
            ("approve", "draft", "--said", "出终版"),
        ):
            r = self.pl(*cmd, "--lang", lang)
            assert r.ok, r.out

    # ---------------- 发生过什么 ----------------

    def _log(self, kind: str) -> list[str]:
        p = Path(f"{self.env['FAKE_LOG']}.{kind}")
        return p.read_text(encoding="utf-8").splitlines() if p.exists() else []

    @property
    def dubbed(self) -> list[str]:
        """真送去合成的句子。"""
        return self._log("tts")

    @property
    def finals(self) -> int:
        """渲染器出过几次终版。"""
        return sum("out/final" in ln for ln in self._log("render"))

    @property
    def record(self) -> Path:
        return self.P / "script/approvals.json"


class Ran:
    """一次命令的结果。"""

    def __init__(self, code: int, out: str):
        self.code, self.out, self.ok = code, out, code == 0

    def stopped_for(self, what: str) -> bool:
        """拦住了，而且给了记点头的命令。"""
        return self.code != 0 and f"approve {what} --said" in self.out


def _write(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _executable(p: Path, text: str) -> None:
    _write(p, text)
    p.chmod(0o755)
