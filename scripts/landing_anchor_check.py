"""词级落点核对：whisper 词级时间戳实测关键词起点 vs 场景 r 值推算时点（voiceStart + r × 发声区间）。

口径与触发条件见 references/DIRECTING-CRAFT.md §5.1「词级落点核对」（发声区间由同节
「定锚取值」「定锚取值的存放与重测」量出；换 take、改稿重配音或音频被后处理之后必须重跑）。
只读：不改任何工程文件；输出逐锚偏差表与未定位清单，|Δ| 大的锚点由人工决定是否改 r。

用法（依赖由 uv --with 逐个声明，不进 pyproject；首次运行 whisper 会下载模型权重）：
    uv run --no-project --with openai-whisper --with librosa --with torch --with pypinyin \
        python scripts/landing_anchor_check.py \
        --workspace <集目录> --anchors <对照.json> [--model medium] [--language zh] [--json out.json]

对照文件是非空 JSON 数组，每项 {"id": "p0-01", "kw": "答对", "r": 0.54}；r 值须与场景代码
word(id, r) 同步手抄（r 为句内落定时点比例，口径见 references/DIRECTING-CRAFT.md §5.1
「词级落点核对」）。发声区间读
<集目录>/video/src/design/voiced.json（{"<句id>": {"voiceStart": s, "voiceEnd": e}}，§5.1
「定锚取值」量出），逐句 mp3 在 <集目录>/video/public/audio/<句id>.mp3。

单测 tests/test_landing_anchor_check.py 以合成转写与拼音映射注入，不加载真实模型。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

#: 偏差阈值（秒）：|r 推算时点 − 实测起点| 超限即标记，人工决定是否改 r。
DELTA_LIMIT_S = 0.25

_SID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def units(s: str, to_pinyin=None) -> list[str]:
    """汉字 → 无调拼音；ASCII 字母数字逐个成单位；其余（标点、空白）丢弃。

    to_pinyin 是汉字→拼音的注入点（签名同 pypinyin.lazy_pinyin，取 [0] 默认读音）；
    缺省时函数内 lazy import pypinyin——测试以合成映射注入，不经重依赖。
    """
    if to_pinyin is None:
        from pypinyin import lazy_pinyin

        to_pinyin = lazy_pinyin
    out: list[str] = []
    for ch in s:
        if ch.isascii():
            if ch.isalnum():
                out.append(ch.lower())
        elif "一" <= ch <= "鿿":
            out.append(to_pinyin(ch)[0])
    return out


def word_units_seq(words: list[dict], to_pinyin=None) -> list[tuple[str, float]]:
    """whisper 词级时间戳 → [(单位, 起点秒)]：每个词的 [start, end] 按单位数均分。"""
    seq: list[tuple[str, float]] = []
    for w in words:
        u = units(w["word"], to_pinyin=to_pinyin)
        if not u:
            continue
        step = (w["end"] - w["start"]) / len(u)
        seq += [(x, w["start"] + i * step) for i, x in enumerate(u)]
    return seq


def locate(k: list[str], flat: list[str]) -> tuple[int | None, str | None]:
    """关键词单位序列定位：全词子串匹配 → 近音容错退首两单位（单词关键词无容错）。"""
    hit = next(
        (i for i in range(len(flat) - len(k) + 1) if flat[i : i + len(k)] == k),
        None,
    )
    if hit is not None:
        return hit, "全词"
    if len(k) > 1:
        hit = next((i for i in range(len(flat) - 1) if flat[i : i + 2] == k[:2]), None)
        if hit is not None:
            return hit, "首2单位"
    return None, None


def load_anchors(path: Path) -> list[dict]:
    """读对照文件并校验：id 形态（防路径拼接逃逸）、kw 非空、r 是 [0,1] 内数值。"""
    items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(items, list) or not items:
        sys.exit(f"ABORT: 对照文件须是非空 JSON 数组：{path}")
    out: list[dict] = []
    for it in items:
        if not isinstance(it, dict) or not it.get("id") or not it.get("kw"):
            sys.exit(f"ABORT: 锚点项缺 id/kw：{it!r}")
        sid = str(it["id"])
        if not _SID_RE.fullmatch(sid) or ".." in sid:
            sys.exit(f"ABORT: 句 id 含路径或非常规字符：{sid!r}")
        r = it.get("r")
        if isinstance(r, bool) or not isinstance(r, (int, float)) or not 0 <= r <= 1:
            sys.exit(f"ABORT: {sid} 的 r 须是 [0,1] 内数值：{r!r}")
        out.append({"id": sid, "kw": str(it["kw"]), "r": float(r)})
    return out


def load_voiced(path: Path) -> dict:
    """读发声区间数据并校验：每句须有数值 voiceStart/voiceEnd 且区间为正。"""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not data:
        sys.exit(f"ABORT: voiced 数据须是非空 JSON 对象：{path}")
    for sid, v in data.items():
        if not isinstance(v, dict):
            sys.exit(f"ABORT: voiced[{sid!r}] 不是对象：{v!r}")
        st, en = v.get("voiceStart"), v.get("voiceEnd")
        if isinstance(st, bool) or isinstance(en, bool) or not isinstance(
            st, (int, float)
        ) or not isinstance(en, (int, float)):
            sys.exit(f"ABORT: voiced[{sid!r}] 缺数值 voiceStart/voiceEnd")
        if en <= st:
            sys.exit(f"ABORT: voiced[{sid!r}] 区间非正：{st}..{en}")
    return data


def check_rows(
    anchors: list[dict],
    voiced: dict,
    seq_by_id: dict[str, list[tuple[str, float]]],
    to_pinyin=None,
    limit: float = DELTA_LIMIT_S,
) -> list[dict]:
    """纯核对逻辑：pred = voiceStart + r × span，与实测起点比偏差；不触重依赖。"""
    rows: list[dict] = []
    for a in anchors:
        sid, kw, r = a["id"], a["kw"], a["r"]
        seq = seq_by_id.get(sid, [])
        flat = [x for x, _ in seq]
        k = units(kw, to_pinyin=to_pinyin)
        v = voiced[sid]
        span = v["voiceEnd"] - v["voiceStart"]
        pred = v["voiceStart"] + r * span
        hit, how = locate(k, flat)
        row = {
            "id": sid,
            "kw": kw,
            "r": r,
            "pred": round(pred, 2),
            "asr": None,
            "flat": "".join(flat),
        }
        if hit is not None:
            t = seq[hit][1]
            row.update(
                asr=round(t, 2),
                delta=round(pred - t, 2),
                r_meas=round((t - v["voiceStart"]) / span, 2),
                how=how,
                over=abs(pred - t) > limit,
            )
        rows.append(row)
    return rows


def format_report(rows: list[dict], limit: float = DELTA_LIMIT_S) -> str:
    lines = []
    for x in rows:
        if x["asr"] is None:
            lines.append(f"{x['id']}\t{x['kw']}\tr={x['r']}\t未定位\t（转写：{x['flat']}）")
        else:
            flag = "  <--" if x["over"] else ""
            lines.append(
                f"{x['id']}\t{x['kw']}\tr={x['r']}\tr_meas={x['r_meas']:.2f}"
                f"\tΔ={x['delta']:+.2f}s [{x['how']}]{flag}"
            )
    hit = [x for x in rows if x["asr"] is not None]
    big = [x for x in hit if x["over"]]
    avg = sum(abs(x["delta"]) for x in hit) / max(1, len(hit))
    lines.append(
        f"定位 {len(hit)}/{len(rows)}；|Δ|>{limit}s：{len(big)}；平均 |Δ| {avg:.2f}s"
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    import librosa
    import torch
    import whisper

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workspace", required=True, help="集目录（含 video/）")
    ap.add_argument("--anchors", required=True, help="对照文件（JSON 数组，见 docstring）")
    ap.add_argument("--model", default="medium", help="whisper 模型名（默认 medium）")
    ap.add_argument("--language", default="zh", help="转写语言（默认 zh；en 集传 en）")
    ap.add_argument("--json", default="", help="偏差表另存 JSON 的路径（缺省只打印）")
    args = ap.parse_args(argv)

    ep = Path(args.workspace)
    anchors = load_anchors(Path(args.anchors))
    voiced = load_voiced(ep / "video" / "src" / "design" / "voiced.json")
    missing = sorted({a["id"] for a in anchors} - set(voiced))
    if missing:
        sys.exit(f"ABORT: voiced.json 缺句（§5.1 定锚取值先量）：{', '.join(missing)}")

    torch.set_num_threads(8)
    model = whisper.load_model(args.model, download_root=str(Path.home() / ".cache/whisper"))
    seq_by_id: dict[str, list[tuple[str, float]]] = {}
    for sid in sorted({a["id"] for a in anchors}):
        audio = ep / "video" / "public" / "audio" / f"{sid}.mp3"
        if not audio.is_file():
            sys.exit(f"ABORT: 缺逐句 mp3：{audio}")
        y, _ = librosa.load(str(audio), sr=16000, mono=True)
        result = model.transcribe(
            y,
            language=args.language,
            temperature=0.0,
            fp16=False,
            condition_on_previous_text=False,
            word_timestamps=True,
        )
        words = [w for seg in result.get("segments", []) for w in seg.get("words", [])]
        seq_by_id[sid] = word_units_seq(words)

    rows = check_rows(anchors, voiced, seq_by_id)
    print(format_report(rows))
    if args.json:
        Path(args.json).write_text(
            json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
