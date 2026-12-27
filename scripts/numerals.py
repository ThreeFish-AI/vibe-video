"""两句话里的数字一样不一样：「3-5 倍」和「三到五倍」一样，「三个」和「五个」不一样。

approvals.py 用它判断一处小改有没有动数字。只比阿拉伯数字不行：读法陷阱（check_script.py 的
READING_TRAPS）会逼作者把 `±3%`、`10x`、`2.5.1`、`1080P` 改写成汉字，那不算改数字；反过来
「三个」改成「五个」得认出来。单位和百分号不比。拿不准的当成变了，代价是多问用户一次。
"""

from __future__ import annotations

import re
import unicodedata
from decimal import Decimal

_HAN = {c: v for v, c in enumerate("零一二三四五六七八九")} | {"〇": 0, "两": 2}
_UNIT = {"十": 10, "百": 100, "千": 1000, "万": 10**4, "亿": 10**8}
#: 英文数词逐个词比，不合并（twenty-five 是 20 和 5）：两边写法不同就当变了。
_EN = dict(
    zip(
        "zero one two three four five six seven eight nine ten eleven twelve thirteen"
        " fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty"
        " fifty sixty seventy eighty ninety hundred thousand million billion".split(),
        [*range(21), *range(30, 100, 10), 100, 1000, 10**6, 10**9],
    )
)
_D = "".join(_HAN)
_H = _D + "".join(_UNIT)

#: 字面像数字、其实不是的几个词；百分之、千分之、万分之是单位。
_NOT_NUMBER = re.compile(
    rf"十分(?![钟之制])(?=[一-鿿])|万一|千万(?=[别不要记])"
    rf"|(?<![{_H}])一一(?![{_H}])|[百千万]分之"
)
_FRACTION = re.compile(rf"([{_H}]+)分之([{_H}]+)")
_TOKEN = re.compile(
    rf"(?P<num>\d+(?:\.\d+)*)\s*(?P<unit>[十百千万亿]*)"
    rf"|(?P<han>[{_H}]+)(?P<tail>(?:点[{_D}]+)*)(?P<han_unit>[万亿]*)"
    rf"|\b(?P<en>{'|'.join(sorted(_EN, key=len, reverse=True))})\b",
    re.IGNORECASE,
)


def _digits(s: str) -> str:
    return "".join(str(_HAN[c]) for c in s)


def _han_int(s: str) -> int:
    if not any(c in _UNIT for c in s):  # 一零八零：逐位念
        return int(_digits(s))
    total = section = digit = 0
    for c in s:
        if c in _HAN:
            digit = digit * 10 + _HAN[c]
            continue
        u = _UNIT[c]
        if u < 10**4:
            section += (digit or 1) * u
        else:
            part = section + digit or (0 if total else 1)
            total = (total + part) * u if u == 10**8 else total + part * u
            section = 0
        digit = 0
    if s[-1] in _HAN and _UNIT.get(s[-2], 0) >= 100:  # 一万二、三百五
        digit *= _UNIT[s[-2]] // 10
    return total + section + digit


def _scaled(value: str, units: str) -> str:
    """→ 归一后的十进制串；2.5.1 这种三段版本号原样返回。"""
    if value.count(".") > 1:
        return value
    v = Decimal(value)
    for u in units:
        v *= _UNIT[u]
    return format(v.normalize(), "f")


def numbers(text: str, *, lone_one: bool = True) -> list[str]:
    """→ 句子里的数字，按出现顺序，值相同的写法归一成同一个串。

    lone_one=False 时不算单独的「一」和 one：它们多半不是在数数（一个例子、一起）。"""
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)  # 1,200；全角逗号是断句，不连
    s = unicodedata.normalize("NFKC", s)
    s = _FRACTION.sub(r"\2 \1 ", _NOT_NUMBER.sub(" ", s))  # 四分之三 = 3/4
    out = []
    for m in _TOKEN.finditer(s):
        if m["num"]:
            out.append(_scaled(m["num"], m["unit"]))
        elif lone_one or m[0].lower() not in ("一", "one"):
            if m["en"]:
                out.append(str(_EN[m["en"].lower()]))
            else:
                tail = "".join("." + _digits(t) for t in m["tail"].split("点")[1:])
                out.append(_scaled(f"{_han_int(m['han'])}{tail}", m["han_unit"]))
    return out


def same_numbers(a: str, b: str) -> bool:
    """「第 1 步」改「第一步」、「一个例子」减成「例子」都算没动；删掉「1%」算动了。"""
    return numbers(a) == numbers(b) or (
        numbers(a, lone_one=False) == numbers(b, lone_one=False)
    )
