"""两道门：文案没点头不配音，草渲没点头不终渲（I-147）。

真建一集、真跑 pipeline.py / tts.py / tts_resume.py，只有 uv、渲染器和 edge-tts 是假的（见 gates.py）。
只认行为：拦没拦住、有没有真去合成和渲染、报错里有没有句 id、文件和命令；不比对整句措辞。
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
from pathlib import Path

import pytest

import approvals
import numerals
from gates import EN, REPO, SCRIPTS, ZH, Episode, make_seed


@pytest.fixture(scope="module")
def seed(tmp_path_factory):
    return make_seed(tmp_path_factory.mktemp("gates"))


@pytest.fixture
def ep(seed, tmp_path):
    """→ 建一集的函数，参数见 gates.Episode。"""
    n = iter(range(9))
    return lambda **kw: Episode(seed, tmp_path / f"e{next(n)}", **kw)


def _changed(e: Episode, i: int, text: str) -> list[str]:
    return [text if k == i else x for k, x in enumerate(ZH)]


# ---------------- 文案 ----------------


def test_unapproved_script_is_not_dubbed(ep):
    e = ep()
    r = e.pl("tts")
    assert r.stopped_for("script"), r.out
    assert str(e.P / "script/narration.md") in r.out
    assert str(e.P / "script/planning.md") in r.out
    assert e.dubbed == [] and not (e.P / "video/public/audio").exists()


def test_the_command_in_the_message_runs_as_is(ep):
    """报错里那条命令换上原话就能跑，跑完配音放行。"""
    e = ep()
    line = next(x for x in e.pl("tts").out.splitlines() if "approve script" in x)
    cmd = [a.replace("<用户原话>", "可以，就这版") for a in shlex.split(line)]
    assert e.run(*cmd).ok
    assert e.pl("tts").ok and e.dubbed == ZH
    assert "可以，就这版" in e.pl("status").out


@pytest.mark.parametrize(
    "args",
    [
        pytest.param((), id="no-quote"),
        pytest.param(("--said", "  "), id="blank"),
        pytest.param(("--said", "<用户原话>"), id="placeholder"),
        pytest.param(("--minor", "\t"), id="blank-minor"),
        pytest.param(("--said", "行", "--minor", "减字"), id="both"),
    ],
)
def test_approval_needs_what_the_user_said(ep, args):
    e = ep()
    assert not e.pl("approve", "script", *args).ok
    assert not e.record.exists() and e.pl("tts").stopped_for("script")


def test_editing_a_sentence_after_approval_names_it(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok
    e.edit(_changed(e, 1, "第二句换了说法，举 3 个例子。"))
    r = e.pl("tts")
    assert r.stopped_for("script") and e.dubbed == []
    assert "p0-02" in r.out and "p0-01" not in r.out and "p0-03" not in r.out
    assert ZH[1] in r.out and "第二句换了说法" in r.out  # 改前改后都给
    assert "p0-02" in e.pl("status").out
    e.edit(ZH)  # 改回原样，点过的头又有效
    assert e.pl("tts").ok


def test_added_removed_and_moved_sentences_are_named(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok
    for lines, sid in (
        ({"p0-01": ZH[0], "p0-02": ZH[1], "p0-03": ZH[2], "p0-04": "新句。"}, "p0-04"),
        ({"p0-01": ZH[0], "p0-02": ZH[1]}, "p0-03"),
        ({"p0-01": ZH[0], "p0-03": ZH[2], "p0-02": ZH[1]}, "p0-0[23]"),
    ):
        e.script(lines)
        assert e.pl("build").ok
        r = e.pl("tts")
        assert r.stopped_for("script") and re.search(sid, r.out), r.out
        assert "p0-01" not in r.out
        assert not e.pl("approve", "script", "--minor", "超时减字").ok


def test_reading_marks_do_not_need_a_new_approval(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok
    e.edit(_changed(e, 1, "这是第二<句|JV4>，举 3 个例子。"))
    assert e.pl("tts").ok and "p0-02" not in e.pl("status").out
    assert e.pl("approve", "script", "--said", "行").ok  # 带着标注的稿子也能点头


def test_approval_travels_with_git(ep):
    e = ep()
    assert e.git("init", "-q").ok
    assert e.pl("approve", "script", "--said", "行").ok
    assert "approvals.json" in e.git("status", "--porcelain", "-uall").out
    assert e.git("add", "-A").ok and e.git("commit", "-qm", "一稿").ok
    assert e.git("clone", "-q", ".", "../换机器").ok
    e.P = e.home / "换机器/episodes/demo/ep1"
    assert e.pl("build").ok and e.pl("tts").ok


def test_git_in_tests_ignores_the_machine_config(ep, tmp_path, monkeypatch):
    """维护者的机器开了提交签名、全局 hook，用例里的 git commit 照样过。"""
    cfg = tmp_path / "gitconfig"
    cfg.write_text(
        "[commit]\n\tgpgsign = true\n[gpg]\n\tprogram = /usr/bin/false\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(cfg))
    e = ep()
    assert e.git("init", "-q").ok and e.git("add", "-A").ok
    r = e.git("commit", "-qm", "一稿")
    assert r.ok, r.out


def test_approving_an_unbuilt_script_is_refused(ep):
    """用户看的是 narration.md，配音读的是 narration.json：对不上就不记。"""
    e = ep()
    e.say(_changed(e, 0, "刚改的第一句。"))
    r = e.pl("approve", "script", "--said", "行")
    assert not r.ok and " build" in r.out and not e.record.exists()


@pytest.mark.parametrize("junk", ["[]", "<<<<<<< HEAD", '{"script": {"said": "行"}}'])
def test_unreadable_record_counts_as_not_approved(ep, junk):
    e = ep()
    e.record.write_text(junk, encoding="utf-8")
    r = e.pl("tts")
    assert r.stopped_for("script") and str(e.record) in r.out and e.dubbed == []
    assert e.pl("status").ok


# ---------------- 机器门逼出来的小改 ----------------


def test_small_edit_goes_through_and_is_shown_with_the_draft(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok
    e.edit(_changed(e, 1, "这是第二句，举三个例子。"))
    assert e.pl("approve", "script", "--minor", "3 个会读错").ok
    assert e.pl("tts").ok and e.pl("render").ok
    for r in (e.pl("status"), e.pl("render", "--final")):
        assert "p0-02" in r.out and ZH[1] in r.out and "3 个会读错" in r.out
    r = e.pl("approve", "draft", "--said", "出终版")
    assert r.ok and "p0-02" in r.out
    out = e.pl("status").out
    assert "p0-02" in out  # 看过了还列着
    assert "给用户看过" not in out  # 脚本认不出补没补说，不替谁记一笔
    assert "shown" not in e.record.read_text(encoding="utf-8")


def test_small_edits_are_measured_from_what_the_user_saw(ep):
    """分两次改，每次都不大，合起来动了数字：第二次拦住。"""
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok
    e.edit(_changed(e, 1, "第二句，举 3 个例子。"))
    assert e.pl("approve", "script", "--minor", "减字").ok
    e.edit(_changed(e, 1, "第二句，举 5 个例子。"))
    r = e.pl("approve", "script", "--minor", "减字")
    assert not r.ok and "p0-02" in r.out and "approve 完成" not in r.out
    assert ZH[1] in e.pl("tts").out  # 拿用户看过的那版比，不拿上一次小改比
    e.edit(ZH)
    assert e.pl("tts").ok  # 改回用户看过的原样，不用再问
    e.edit(_changed(e, 1, "第二句，举 5 个例子。"))
    assert e.pl("tts").stopped_for("script")


def test_small_edit_needs_an_approval_to_compare_with(ep):
    e = ep()
    assert not e.pl("approve", "script", "--minor", "减字").ok
    assert not e.pl("approve", "draft", "--minor", "减字").ok
    assert not e.record.exists()


def _items(chars: str) -> list[str]:
    """→ 一串不带数字的句子，只有序号那个字不同。"""
    return [f"这是第{c}条，讲清楚今天要说什么。" for c in chars]


@pytest.mark.parametrize(
    "was, now",
    [
        pytest.param(  # 盲测改的那句：换个更顺的说法，不是超时或读错逼的
            "Git 把文件内容算成一串指纹，拿指纹当名字存起来。",
            "Git 不看文件叫什么，只把内容算成一串指纹，拿它当名字存。",
            id="reworded",
        ),
        pytest.param("再举个例子。", "这里换掉整段内容。", id="short-replaced"),
    ],
)
def test_a_rewrite_is_not_a_small_edit(ep, was, now):
    e = ep()
    e.edit([was, *ZH[1:]])
    assert e.pl("approve", "script", "--said", "行").ok
    e.edit([now, *ZH[1:]])
    r = e.pl("approve", "script", "--minor", "顺一下")
    assert not r.ok and "p0-01" in r.out and "--said" in r.out, r.out
    assert e.pl("tts").stopped_for("script")


def test_small_edits_have_a_sentence_limit(ep):
    """分两次记也一样：数的是和用户点头那版比改了几句。"""
    e = ep()
    lines = _items("甲乙丙丁戊己")
    e.edit(lines)
    assert e.pl("approve", "script", "--said", "行").ok
    trimmed = [x.replace("今天", "这次") for x in lines]
    e.edit(trimmed[:3] + lines[3:])
    assert e.pl("approve", "script", "--minor", "超时减字").ok
    e.edit(trimmed[:5] + lines[5:])
    assert e.pl("approve", "script", "--minor", "超时减字").ok  # 五句还行
    e.edit(trimmed)
    r = e.pl("approve", "script", "--minor", "超时减字")
    assert not r.ok and "6" in r.out and "5" in r.out and "--said" in r.out, r.out
    assert e.pl("tts").stopped_for("script")


def test_status_lists_every_change_and_approval_says_what_it_covers(ep):
    """报错一次只列十来句；status 全列，带改前改后；点头时说清一并同意了哪几句。"""
    e = ep()
    lines = _items("甲乙丙丁戊己庚辛壬癸子丑寅卯")
    e.edit(lines)
    first = e.pl("approve", "script", "--said", "第一次点头")
    assert first.ok and "p0-01" not in first.out  # 头一回没有可比的
    e.edit([x.replace("今天", "这次") for x in lines])
    ids = [f"p0-{i:02d}" for i in range(1, 15)]
    assert "p0-14" not in e.pl("tts").out  # 报错照旧截断
    out = e.pl("status").out
    assert all(i in out for i in ids), out
    assert "哪些不用再问，见 02" in out
    assert lines[13] in out and "这次要说什么" in out
    r = e.pl("approve", "script", "--said", "第二次点头")
    assert r.ok and all(i in r.out for i in ids), r.out
    assert "第一次点头" in r.out and lines[13] in r.out
    # 看着草渲说过「改完这处就出终版」的算看过；记早了说得出怎么撤
    assert "改完这处就出终版" in r.out, r.out
    assert "script/approvals.json" in r.out and "git 还原" in r.out
    assert "删掉它，重新给用户看" in r.out


def test_what_a_new_approval_covers_includes_earlier_small_edits(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok
    e.edit(_changed(e, 1, "这是第二句，举三个例子。"))
    assert e.pl("approve", "script", "--minor", "读错").ok
    r = e.pl("approve", "script", "--said", "再行")
    assert r.ok and "p0-02" in r.out and ZH[1] in r.out, r.out


# ---------------- 用户派活时的话，只在两种情况下能给文案点头 ----------------


def _archived(e: Episode, *lines: str) -> Path:
    """归档过一版：成片和它带出的字幕（句尾的句号已剥）。→ 归档里那份字幕。"""
    d = e.archive / "demo"
    d.mkdir(parents=True)
    (d / "测试集 v2.mp4").write_bytes(b"film")
    srt = d / "测试集 v2.srt"
    srt.write_text(
        "".join(
            f"{i}\n00:00:0{i},000 --> 00:00:0{i},900\n{x.rstrip('。')}\n\n"
            for i, x in enumerate(lines, 1)
        ),
        encoding="utf-8",
    )
    return srt


def test_old_episode_reuses_the_redub_request_only_if_unchanged_since_archive(ep):
    """旧集没有记录：归档过、之后旁白没改，才说重配那句话可以记；改过、比不出的照常给看。"""
    e = ep()
    srt = _archived(e, *ZH)
    r = e.pl("tts")
    assert r.stopped_for("script") and "之后旁白没改" in r.out, r.out
    assert "重配" in r.out and "发给用户看" not in r.out
    assert "亲自" not in r.out  # 没点过头，用户给的那一句顶不了整稿

    e.edit(_changed(e, 1, "第二句换了说法，举 3 个例子。"))
    r = e.pl("tts")
    assert "之后旁白改了 1 句" in r.out and "发给用户看" in r.out, r.out
    assert "可以直接" not in r.out
    out = e.pl("approve", "script", "--said", "行").out
    assert "之后旁白改了 1 句" in out and "git 还原" in out and "删掉它" in out

    e.record.unlink()
    srt.unlink()
    e.edit(ZH)
    r = e.pl("tts")
    assert "比不出" in r.out and "发给用户看" in r.out and "可以直接" not in r.out


def test_a_new_episode_is_not_told_about_the_old_episode_exception(ep):
    r = ep().pl("tts")
    assert r.stopped_for("script") and "归档" not in r.out and "发给用户看" in r.out


def test_a_sentence_the_user_gave_is_mentioned_only_after_an_approval(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok
    e.edit(_changed(e, 1, "第二句换了说法，举 3 个例子。"))
    r = e.pl("tts")
    assert r.stopped_for("script") and "亲自" in r.out, r.out


@pytest.mark.parametrize(
    "was, now",
    [
        ("提速 3-5 倍", "提速三到五倍"),
        ("误差 ±3%", "误差正负百分之三"),
        ("快 10x", "快十倍"),
        ("版本 2.5.1", "版本二点五点一"),
        ("输出 1080P", "输出一零八零 P"),
        ("发表于 2026 年六月", "发表于2026年六月"),
        ("1,200 个，3 万人，1.5 亿", "一千二百个，三万人，一点五亿"),
        ("一万二，三百零五", "12000，305"),
        ("占 3/4", "占四分之三"),
        ("第 1 步", "第一步"),
        ("举一个例子，十分重要", "举例子，很重要"),
        ("three examples in one go", "3 examples in a go"),
    ],
)
def test_rewording_a_number_is_not_changing_it(was, now):
    assert numerals.same_numbers(was, now)


@pytest.mark.parametrize(
    "was, now",
    [
        ("举 3 个例子", "举 5 个例子"),
        ("三个例子", "例子"),
        ("第一步", "第二步"),
        ("提升 1%", "提升了"),
        ("一个例子", "两个例子"),
        ("3 到 5 倍", "5 到 3 倍"),
        ("3 倍", "30 倍"),
        ("一百", "一千"),
        ("2.5", "25"),
        ("twenty", "thirty"),
        ("3 hundred", "3 thousand"),
    ],
)
def test_a_changed_number_is_caught(was, now):
    assert not numerals.same_numbers(was, now)


# ---------------- 哪些要拦 ----------------


def test_every_way_into_dubbing_is_guarded(ep):
    e = ep()
    direct = ("uv", "run", "--no-project", "--with", "mutagen", e.P / "scripts/tts.py")
    assert e.run(*direct, cwd=e.P).stopped_for("script")
    assert e.pl("tts", "--skip-pre-tts").stopped_for("script")
    assert e.pl("tts", "--force").stopped_for("script")
    assert e.pl("all").stopped_for("script")
    assert e.dubbed == []


def test_long_run_wrapper_stops_before_touching_the_server(ep):
    e = ep()
    dead = "http://127.0.0.1:9"
    own = ("--server", dead, "--server-cmd", "/usr/bin/false", "--index-tts-root", e.ws)
    fwd = ("--project", e.P, "--engine", "indextts", "--final-voice", "--ref", "x.wav")
    r = e.run("uv", "run", "--no-project", SCRIPTS / "tts_resume.py", *own, "--", *fwd)
    assert r.stopped_for("script"), r.out
    assert dead not in r.out and "/usr/bin/false" not in r.out  # 没去探活，也没起服务


def test_looking_without_dubbing_is_not_guarded(ep):
    e = ep(engine="indextts")
    r = e.pl("tts", "--plan")
    assert r.ok, r.out
    assert e.pl("check").ok


def test_sketch_runs_through_without_asking(ep):
    e = ep(tier="草集")
    for cmd in (("tts",), ("render",), ("render", "--final")):
        r = e.pl(*cmd)
        assert r.ok and "approve" not in r.out, r.out
    assert e.dubbed == ZH and e.finals == 1


@pytest.mark.parametrize("tier", ["", None, "正集", "大集", "草集 | 正集 | 大集"])
def test_anything_else_is_treated_as_a_full_episode(ep, tier):
    assert ep(tier=tier).pl("tts").stopped_for("script")


@pytest.mark.parametrize(
    "line, sketch",
    [
        ("成本档位：草集（单语，3 分钟）", True),
        ("**成本档位**: 草集", True),
        ("> 成本档位: `草集`", True),
        ("成本档位: 草集。不按正集做", False),  # 这一行还提到正集，按正集拦
        ("成本档位: 草集（已升正集）", False),
        ("成本档位: 草集，后来升大集", False),
        ("成本档位: 草集（已升档）", False),
        ("成本档位: 草集 → 正集", False),
        ("成本档位: 大集（原来是草集）", False),
        ("成本档位: 草集\n成本档位: 正集", False),
        ("## 定位表\n\n成本档位: 草集", False),
    ],
)
def test_tier_line(tmp_path, line, sketch):
    (tmp_path / "script").mkdir()
    head = f"# 策划案\n\n> 说明\n\n{line}\n"
    (tmp_path / "script/planning.md").write_text(head, encoding="utf-8")
    assert approvals.is_sketch(tmp_path) is sketch


@pytest.mark.parametrize(
    "tier, said",
    [
        ("草集（edge 草声，不升档）", True),
        ("草集（够不上正集）", True),
        ("草集", False),
        ("正集", False),
    ],
)
def test_a_tier_line_that_missed_the_sketch_rule_says_so(ep, tier, said):
    """写着草集却按正集拦的，报错里说是这一行的写法造成的，不然只能停下来问人。"""
    out = ep(tier=tier).pl("tts").out
    assert ("真是草集就只写「草集」" in out) is said, out


def test_sketch_tier_does_not_cover_english(ep):
    """中文按草集放行；英文要单独点头，中文点过的不算。"""
    e = ep(tier="草集", en=True)
    assert e.pl("approve", "script", "--said", "中文可以").ok  # 不给 --lang 就是主语言
    r = e.pl("tts", "--lang", "en")
    assert r.stopped_for("script") and "narration.en.md" in r.out
    assert shlex.join(["--lang", "en"]) in r.out
    assert e.pl("approve", "script", "--said", "英文也行", "--lang", "en").ok
    assert e.pl("tts", "--lang", "en").ok and e.dubbed == EN
    assert not e.pl("approve", "script", "--said", "都行", "--lang", "zh,en").ok


def test_sketch_tier_does_not_cover_a_cloned_voice(ep):
    e = ep(tier="草集", engine="indextts")
    assert e.pl("tts", "--final-voice").stopped_for("script")
    assert e.pl("render", "--final").stopped_for("draft") and e.finals == 0


def test_cloned_audio_is_not_a_sketch_even_if_config_went_back_to_edge(ep):
    e = ep(tier="草集")
    assert e.pl("tts").ok and e.pl("render").ok
    marker = e.P / "video/public/audio/.engine"
    marker.write_text("indextts|indextts|sunny|0123456789ab\n", encoding="utf-8")
    assert e.pl("render", "--final").stopped_for("draft") and e.finals == 0


# ---------------- 草渲 ----------------


def test_unapproved_draft_is_not_final_rendered(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok and e.pl("tts").ok
    r = e.pl("approve", "draft", "--said", "出终版")
    assert not r.ok and " render" in r.out  # 还没有草渲可看
    assert e.pl("render").ok
    r = e.pl("render", "--final")
    assert r.stopped_for("draft") and str(e.P / "out/draft.mp4") in r.out
    assert e.finals == 0
    assert e.pl("approve", "draft", "--said", "出终版").ok
    assert "出终版" in e.pl("status").out
    assert e.pl("render", "--final").ok and e.finals == 1


def test_rerendering_the_same_sources_keeps_the_approval(ep):
    e = ep()
    e.approve_all()
    assert e.pl("render").ok and e.pl("render", "--final").ok
    board = e.P / "script/storyboard.md"
    board.write_text(board.read_text(encoding="utf-8") + "\n补一句说明。\n")
    assert e.pl("render", "--final").ok and e.finals == 2


def _scene(e: Episode):
    p = e.P / "video/src/scenes/P0.tsx"
    p.write_text(p.read_text(encoding="utf-8") + "\n// 改了画面\n", encoding="utf-8")
    return p


def _asset(e: Episode):
    p = e.P / "video/public/archify/demo.webm"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"new recording")
    return p


def _intro(e: Episode):
    p = e.P / "video/public/audio/series-intro.mp3"
    p.write_bytes(b"new take")
    return p


def _removed(e: Episode):
    p = e.P / "video/src/scenes/P0.tsx"
    p.unlink()
    return p


def _old_mtime(e: Episode):
    """换成一份修改时间更老的文件（从别处拷来的素材）：比时间看不出来。"""
    p = _scene(e)
    os.utime(p, (1, 1))
    return p


def _another_take(e: Episode):
    """重录一句，时长碰巧一样：清单逐字没变，合成摘要变了。"""
    audio = e.P / "video/public/audio"
    (audio / "p0-02.sha").write_text("f" * 40, encoding="utf-8")
    return audio / "manifest.json"


@pytest.mark.parametrize(
    "change", [_scene, _asset, _intro, _removed, _old_mtime, _another_take]
)
def test_changed_sources_void_the_draft_approval(ep, change):
    e = ep()
    e.approve_all()
    name = change(e).name
    r = e.pl("render", "--final")
    assert r.stopped_for("draft") and name in r.out and e.finals == 0, r.out
    assert name in e.pl("status").out
    # 手里那份草渲是改之前渲的，不能拿去点头；重出一份才行
    r = e.pl("approve", "draft", "--said", "改完就出终版")
    assert not r.ok and " render" in r.out
    assert e.pl("render").ok
    assert e.pl("approve", "draft", "--said", "改完就出终版").ok
    assert e.pl("render", "--final").ok and e.finals == 1


def test_code_edited_while_the_draft_renders_is_not_in_the_draft(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok and e.pl("tts").ok
    midway = "echo '// 渲染途中改的' >> src/scenes/P0.tsx"
    assert e.pl("render", FAKE_RENDER=midway).ok
    r = e.pl("approve", "draft", "--said", "行")
    assert not r.ok and "P0.tsx" in r.out


def test_failed_render_leaves_no_draft_to_approve(ep):
    e = ep()
    e.approve_all()
    assert not e.pl("render", FAKE_RENDER="exit 1").ok
    assert (e.P / "out/draft.mp4").is_file()  # 上一份还在，但不再算数
    assert not e.pl("approve", "draft", "--said", "行").ok


def test_a_draft_not_made_by_the_pipeline_cannot_be_approved(ep):
    e = ep()
    assert e.pl("approve", "script", "--said", "行").ok and e.pl("tts").ok
    (e.P / "out").mkdir(exist_ok=True)
    (e.P / "out/draft.mp4").write_bytes(b"hand made")
    r = e.pl("approve", "draft", "--said", "行")
    assert not r.ok and " render" in r.out


def test_draft_approval_does_not_need_the_script_one(ep):
    """旧集没有文案记录，也能只为草渲点头。"""
    e = ep(tier="草集")
    assert e.pl("tts").ok and e.pl("render").ok
    (e.P / "script/planning.md").unlink()
    assert e.pl("render", "--final").stopped_for("draft")
    assert e.pl("approve", "draft", "--said", "出终版").ok
    assert e.pl("render", "--final").ok


def test_redubbing_on_another_machine_keeps_the_draft_approval(ep):
    """音频不进 Git：换一份 clone 照原样重配，来源没变，点过的头还有效。"""
    e = ep()
    assert e.git("init", "-q").ok
    e.approve_all()
    assert e.git("add", "-A").ok and e.git("commit", "-qm", "点过头").ok
    assert e.git("clone", "-q", ".", "../换机器").ok
    old, e.P = e.P, e.home / "换机器/episodes/demo/ep1"
    deps = "video/node_modules"
    shutil.copytree(old / deps, e.P / deps, dirs_exist_ok=True)
    r = e.pl("render", "--final")
    assert r.stopped_for("draft")  # 配音还没重做，说清楚先重配，不用急着再问用户
    assert " tts" in r.out and " tts" in e.pl("status").out
    for cmd in (("build",), ("tts",), ("render", "--final")):
        r = e.pl(*cmd)
        assert r.ok, r.out


def test_english_final_is_blocked_before_the_skeleton_check(ep):
    """中文草渲点了头不算英文的；先拦点头，再查英文骨架。"""
    e = ep(en=True)
    e.approve_all()
    r = e.pl("render", "--final", "--lang", "en")
    assert r.stopped_for("draft") and "draft.en.mp4" in r.out and e.finals == 0
    assert "i18n" not in r.out


def test_adding_english_keeps_the_chinese_approval(ep):
    """中文点过头再补英文稿、英文幕标题、英文配音：中文版没变，不用再点；英文版认自己的。"""
    e = ep(en=True)
    en = e.md("en").read_text(encoding="utf-8")
    e.md("en").unlink()
    assert e.pl("build", "--lang", "zh").ok
    e.approve_all()
    e.md("en").write_text(en.replace("开场", "Opening"), encoding="utf-8")
    assert e.pl("build", "--lang", "en").ok
    before = approvals.sources(e.P, "en")
    assert "Opening" in (e.P / "video/src/chapters.json").read_text(encoding="utf-8")
    assert e.pl("approve", "script", "--said", "行", "--lang", "en").ok
    assert e.pl("tts", "--lang", "en").ok
    r = e.pl("render", "--final", "--lang", "zh")
    assert r.ok, r.out
    after = approvals.sources(e.P, "en")
    assert set(after) - set(before) == {"video/public/audio/en/manifest.json"}
    assert "video/public/audio/manifest.json" not in after
    e.md("en").write_text(en.replace("开场", "Intro"), encoding="utf-8")
    assert e.pl("build", "--lang", "en").ok
    assert approvals.moved_files(after, approvals.sources(e.P, "en")) == [
        "video/src/chapters.json"
    ]


def test_adding_english_series_titles_keeps_the_chinese_approval(ep):
    """给系列补英文标题，中文画面没变；英文版认自己的。"""
    e = ep(en=True)
    e.approve_all()
    layers = e.P / "video/src/series-layers.json"
    series = e.ws / "series.json"

    def title(text: str) -> None:
        data = json.loads(series.read_text(encoding="utf-8"))
        data["seriesList"][0]["episodes"][0]["i18n"] = {"en": text}
        series.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        assert e.pl("build").ok
        assert text in layers.read_text(encoding="utf-8")

    title("Demo episode")
    r = e.pl("render", "--final", "--lang", "zh")
    assert r.ok, r.out
    before = approvals.sources(e.P, "en")
    title("Another title")
    assert approvals.moved_files(before, approvals.sources(e.P, "en")) == [
        "video/src/series-layers.json"
    ]


def test_clone_of_an_episode_with_recordings_says_the_draft_must_be_redone(ep):
    """录屏不进 Git，重录出来和原来的不一样：照实说要重出草渲再给用户看。"""
    e = ep()
    assert e.git("init", "-q").ok
    shots = e.P / "video/public/archify"
    shots.mkdir(parents=True)
    (shots / "demo.json").write_text('{"story_sec": 6.0}', encoding="utf-8")
    (shots / "demo.webm").write_bytes(b"first take")
    e.approve_all()
    assert e.git("add", "-A").ok and e.git("commit", "-qm", "点过头").ok
    assert e.git("clone", "-q", ".", "../换机器").ok
    old, e.P = e.P, e.home / "换机器/episodes/demo/ep1"
    deps = "video/node_modules"
    shutil.copytree(old / deps, e.P / deps, dirs_exist_ok=True)
    assert not (e.P / "video/public/archify/demo.webm").exists()

    def told(out: str) -> bool:
        return "录屏" in out and "重出草渲" in out and "点过的头就还算数" not in out

    assert told(e.pl("render", "--final").out)  # 还没重配、重录
    assert told(e.pl("status").out)
    assert e.pl("build").ok and e.pl("tts").ok
    shots = e.P / "video/public/archify"
    (shots / "demo.webm").write_bytes(b"second take")
    (shots / "demo.json").write_text('{"story_sec": 6.2}', encoding="utf-8")
    r = e.pl("render", "--final")
    assert r.stopped_for("draft") and told(r.out) and "demo.webm" in r.out, r.out
    assert e.pl("render").ok
    assert e.pl("approve", "draft", "--said", "看过了，出终版").ok
    assert e.pl("render", "--final").ok


def test_hyperframes_final_render_is_guarded_too(tmp_path, monkeypatch, capsys):
    """HF 集同一道门；每次渲染都重编的 index.html 和 .hyperframes/ 不算来源。"""
    import hf_compile
    import pipeline
    from test_hf_skeleton import hf_episode

    root = hf_episode(tmp_path)
    (root / "script").mkdir()
    (root / "video/node_modules").mkdir()
    (tmp_path / "ffmpeg").touch()
    (tmp_path / "ffprobe").touch()
    monkeypatch.setenv("VIBE_VIDEO_FFMPEG", str(tmp_path / "ffmpeg"))
    seen: list[list[str]] = []

    def run(cmd, cwd=None, env=None):
        seen.append(cmd)
        if "render" in cmd:
            (root / "video/index.html").write_text(f"第 {len(seen)} 次编译")
            (root / "video/.hyperframes").mkdir(exist_ok=True)
            (root / "video/.hyperframes/cache").write_text(str(len(seen)))
            (root / "out").mkdir(exist_ok=True)
            (root / "out" / os.path.basename(cmd[cmd.index("--output") + 1])).touch()
        return 0

    monkeypatch.setattr(pipeline, "run", run)
    monkeypatch.setattr(hf_compile, "write_index", lambda _root: 0)
    assert pipeline.cmd_render(root, {}, final=True, langs=["zh"]) != 0
    assert seen == [] and "approve draft" in capsys.readouterr().out
    assert pipeline.cmd_render(root, {}, final=False, langs=["zh"]) == 0
    approvals.approve_draft(root, "zh", "出终版")
    assert pipeline.cmd_render(root, {}, final=False, langs=["zh"]) == 0
    assert pipeline.cmd_render(root, {}, final=True, langs=["zh"]) == 0
    scene = next((root / "video/compositions").glob("*.html"))
    scene.write_text(scene.read_text(encoding="utf-8") + "<!-- 改 -->")
    assert pipeline.cmd_render(root, {}, final=True, langs=["zh"]) != 0
    assert scene.name in capsys.readouterr().out


# ---------------- 文档照着抄，走得到两道门 ----------------


def _readme_commands(e: Episode) -> str:
    """→ 工程 README「复现流水线」那段命令，变量换成真路径。"""
    text = (e.P / "README.md").read_text(encoding="utf-8")
    return re.search(r"```bash\n(.*?)```", text, re.S)[1]


def test_project_readme_commands_stop_at_both_gates(ep):
    """照工程 README 从头抄到尾：停在配音前；点了头再抄，停在终渲前，不会接着归档。"""
    e = ep()
    toml = e.P / "pipeline.toml"
    e.env |= {"T": str(REPO), "W": str(e.ws)}
    script = _readme_commands(e)
    script = re.sub(r"(?m)^P=.*$", f"P={shlex.quote(str(e.P))}", script)
    keep = [
        ln for ln in script.splitlines() if not re.search(r"source_ledger|\bqa\b", ln)
    ]
    (e.home / "照抄.sh").write_text("\n".join(keep), encoding="utf-8")
    assert toml.is_file() and sum("render --final" in ln for ln in keep) == 1
    r = e.run("bash", e.home / "照抄.sh")
    assert "approve script" in r.out and e.dubbed == []
    assert e.pl("approve", "script", "--said", "行").ok
    r = e.run("bash", e.home / "照抄.sh")
    assert e.dubbed == ZH and (e.P / "out/draft.mp4").is_file()
    assert "approve draft" in r.out and e.finals == 0
    assert not e.archive.exists()  # 终渲没过，归档那条不该跑
    assert e.pl("approve", "draft", "--said", "出终版").ok
    r = e.run("bash", e.home / "照抄.sh")
    assert e.finals == 1 and (e.archive / "demo/测试集 v1.mp4").is_file(), r.out
    assert (e.archive / "demo/测试集 v1.srt").is_file()


def test_no_document_teaches_a_way_around_the_gate():
    """文档和骨架里没有绕开 pipeline.py 直接出终版的命令（I-147）。"""
    direct = re.compile(
        r"(?:remotion|hyperframes) render\b[^\n`]*final|(?:pnpm(?: run)?|npm run) render(?![:\w-])"
    )
    files = [REPO / "SKILL.md", REPO / "README.md"]
    files += sorted((REPO / "references").rglob("*.md"))
    files += sorted((REPO / "assets").rglob("*.tmpl"))
    assert len(files) > 20
    hits = [
        f"{f.relative_to(REPO)}:{n}"
        for f in files
        for n, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
        if direct.search(ln)
    ]
    assert not hits
    pkg = (REPO / "assets/video-skeleton/video/package.json.tmpl").read_text("utf-8")
    assert "out/" not in json.dumps(json.loads(pkg)["scripts"])
