"""landing_anchor_check 纯逻辑单测：拼音单位化、全词与首两单位匹配容错、偏差表输出。

全部用合成输入：拼音映射与转写词窗注入，不加载 whisper/librosa/torch/pypinyin
（machine_checks 的 --with 清单不含它们——重依赖只在实际核对时经 docstring 的
uv --with 用法引入，模块顶层零 import）。机制分派是本仓代码，pypinyin/whisper
自身的正确性由其上游与真实使用保证。
"""

from __future__ import annotations

import json

import pytest

from landing_anchor_check import (
    DELTA_LIMIT_S,
    check_rows,
    format_report,
    load_anchors,
    load_voiced,
    locate,
    units,
    word_units_seq,
)

#: 合成拼音映射（覆盖用例所需汉字；未登记字回落自身，便于断言注入生效）。
FAKE_PY = {
    "答": "da",
    "对": "dui",
    "错": "cuo",
    "今": "jin",
    "天": "tian",
    "起": "qi",
    "不": "bu",
    "堆": "dui",
}


def pin(ch: str) -> list[str]:
    return [FAKE_PY.get(ch, ch)]


def test_units_pinyin_ascii_and_punct():
    """汉字按注入映射转无调拼音、ASCII 字母数字逐个成单位、标点空白丢弃。"""
    assert units("答对", to_pinyin=pin) == ["da", "dui"]
    assert units("V8", to_pinyin=pin) == ["v", "8"]
    assert units("API", to_pinyin=pin) == ["a", "p", "i"]
    assert units("答错，今天！", to_pinyin=pin) == ["da", "cuo", "jin", "tian"]
    assert units("答Corpus对", to_pinyin=pin) == ["da", "c", "o", "r", "p", "u", "s", "dui"]
    assert units("  ……", to_pinyin=pin) == []


def test_word_units_seq_splits_word_span_evenly():
    """词窗 [start,end] 按单位数均分出逐单位起点。"""
    words = [{"word": "今天", "start": 1.0, "end": 2.0}]
    assert word_units_seq(words, to_pinyin=pin) == [("jin", 1.0), ("tian", 1.5)]
    # 无可单位化词（纯标点）不产出
    assert word_units_seq([{"word": "……", "start": 0.0, "end": 1.0}], to_pinyin=pin) == []


def test_locate_full_word_then_first_two_fallback():
    flat = ["jin", "tian", "da", "dui"]
    assert locate(["da", "dui"], flat) == (2, "全词")
    # 同音异字仍是全词命中（无调拼音匹配的意义）
    assert locate(["da", "cuo"], ["jin", "tian", "da", "cuo"]) == (2, "全词")
    # 近音容错：第三单位起转写失配——全词失配，首两单位命中
    assert locate(["jin", "tian", "cuo"], flat) == (0, "首2单位")
    # 单位关键词无首两单位回退
    assert locate(["dui"], ["bu", "qi"]) == (None, None)
    # 完全失配
    assert locate(["wen", "dang"], flat) == (None, None)
    # 转写比关键词短
    assert locate(["da", "dui"], ["da"]) == (None, None)


def _fixture_state():
    voiced = {"p0-01": {"voiceStart": 1.0, "voiceEnd": 5.0}}  # span=4
    anchors = [
        {"id": "p0-01", "kw": "答对", "r": 0.5},  # pred=3.0，与实测同点
        {"id": "p0-01", "kw": "今天错", "r": 0.4},  # 全词失配，首两单位 @1.0
        {"id": "p0-01", "kw": "文档", "r": 0.9},  # 转写无「文档」→ 未定位
    ]
    words = [
        {"word": "今天", "start": 1.0, "end": 2.0},
        {"word": "答对", "start": 3.0, "end": 4.0},
    ]
    seq = word_units_seq(words, to_pinyin=pin)
    return anchors, voiced, {"p0-01": seq}


def test_check_rows_delta_table_values():
    anchors, voiced, seq_by_id = _fixture_state()
    rows = check_rows(anchors, voiced, seq_by_id, to_pinyin=pin)
    by_kw = {r["kw"]: r for r in rows}

    hit = by_kw["答对"]
    assert (hit["pred"], hit["asr"], hit["delta"], hit["r_meas"], hit["how"]) == (
        3.0,
        3.0,
        0.0,
        0.5,
        "全词",
    )
    assert hit["over"] is False

    late = by_kw["今天错"]  # 全词 [jin,tian,cuo] 失配，首两单位 [jin,tian] 命中 @1.0
    assert (late["asr"], late["how"]) == (1.0, "首2单位")
    assert late["delta"] == pytest.approx(2.6 - 1.0)  # pred = 1.0 + 0.4×4 = 2.6
    assert late["r_meas"] == pytest.approx(0.0, abs=0.01)
    assert late["over"] is True

    miss = by_kw["文档"]
    assert miss["asr"] is None and miss["pred"] == pytest.approx(4.6)


def test_format_report_marks_over_limit_and_summary():
    anchors, voiced, seq_by_id = _fixture_state()
    rows = check_rows(anchors, voiced, seq_by_id, to_pinyin=pin)
    report = format_report(rows)
    assert "未定位" in report and "（转写：" in report
    assert "<--" in report  # 超阈标记（|Δ|>DELTA_LIMIT_S 行）
    assert f"|Δ|>{DELTA_LIMIT_S}s" in report
    assert "定位 2/3" in report


def test_load_anchors_rejects_path_like_id_and_bad_r(tmp_path):
    good = tmp_path / "a.json"
    good.write_text(
        json.dumps([{"id": "p0-01", "kw": "答对", "r": 0.54}]), encoding="utf-8"
    )
    assert load_anchors(good) == [{"id": "p0-01", "kw": "答对", "r": 0.54}]

    bad_id = tmp_path / "b.json"
    bad_id.write_text(json.dumps([{"id": "../x", "kw": "答", "r": 0.1}]), encoding="utf-8")
    with pytest.raises(SystemExit, match="路径或非常规字符"):
        load_anchors(bad_id)

    bad_r = tmp_path / "c.json"
    bad_r.write_text(json.dumps([{"id": "p0-01", "kw": "答", "r": 1.5}]), encoding="utf-8")
    with pytest.raises(SystemExit, match=r"r 须是"):
        load_anchors(bad_r)

    empty = tmp_path / "d.json"
    empty.write_text("[]", encoding="utf-8")
    with pytest.raises(SystemExit, match="非空 JSON 数组"):
        load_anchors(empty)


def test_load_voiced_rejects_missing_or_inverted_span(tmp_path):
    good = tmp_path / "v.json"
    good.write_text(json.dumps({"p0-01": {"voiceStart": 1.0, "voiceEnd": 5.0}}), encoding="utf-8")
    assert load_voiced(good) == {"p0-01": {"voiceStart": 1.0, "voiceEnd": 5.0}}

    missing = tmp_path / "m.json"
    missing.write_text(json.dumps({"p0-01": {"voiceStart": 1.0}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="voiceStart/voiceEnd"):
        load_voiced(missing)

    inverted = tmp_path / "i.json"
    inverted.write_text(json.dumps({"p0-01": {"voiceStart": 5.0, "voiceEnd": 1.0}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="区间非正"):
        load_voiced(inverted)
