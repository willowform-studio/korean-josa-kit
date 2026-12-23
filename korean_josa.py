"""Korean particle (조사) helper for game/app developers.

Chooses the correct form of a Korean particle pair based on whether the
preceding word ends in a final consonant (받침, batchim).

Supported pairs (batchim form / no-batchim form):
    은/는, 이/가, 을/를, 과/와, 아/야, 이다/다, 이에요/예요,
    이나/나, 이란/란, 이랑/랑, 이며/며, 이고/고, 이든/든,
    이라도/라도, 이야말로/야말로, 이여/여, 이시여/시여,
    이었/였 (stem), 이겠/겠 (stem)
Special pair:
    으로/로  -- 로 after no batchim AND after ㄹ batchim; 으로 otherwise.

Limitations (read before shipping):
- Decision is based on the last meaningful character only.
- Hangul syllables: exact.
- Digits: uses the standard Sino-Korean reading of the final digit
  (0 영, 1 일, 2 이, 3 삼, 4 사, 5 오, 6 육, 7 칠, 8 팔, 9 구).
  This gives the right particle for ordinary cardinal readings, but not
  for digit-by-digit readings (e.g. phone numbers read 하나/둘 or
  공/일) or native Korean numerals written as digits.
- English letters: uses a common Korean pronunciation of the letter name
  (e.g. L 엘, M 엠, F 에프). It cannot know how an English *word* is
  pronounced in Korean (e.g. "apple" 애플 vs. a spelling-based guess),
  and Z (지 vs 제트) is ambiguous; this module treats Z as 제트.
  For English words, pass the Korean transliteration instead.
- Other scripts / emoji / symbols: treated as no batchim.
- Trailing punctuation and closing quotes/brackets are ignored for the
  decision, and attach()/format_josa() insert the particle before them.
"""

from __future__ import annotations

import re
from typing import Dict, Optional, Tuple

__all__ = [
    "has_batchim",
    "batchim_type",
    "choose",
    "attach",
    "format_josa",
    "PAIRS",
]

# pair name -> (form after batchim, form after no batchim)
PAIRS: Dict[str, Tuple[str, str]] = {
    "은/는": ("은", "는"),
    "이/가": ("이", "가"),
    "을/를": ("을", "를"),
    "과/와": ("과", "와"),
    "아/야": ("아", "야"),
    "이다/다": ("이다", "다"),
    "이에요/예요": ("이에요", "예요"),
    "이나/나": ("이나", "나"),
    "이란/란": ("이란", "란"),
    "이랑/랑": ("이랑", "랑"),
    "이며/며": ("이며", "며"),
    "이고/고": ("이고", "고"),
    "이든/든": ("이든", "든"),
    "이라도/라도": ("이라도", "라도"),
    "이야말로/야말로": ("이야말로", "야말로"),
    "이여/여": ("이여", "여"),
    "이시여/시여": ("이시여", "시여"),
    "이었/였": ("이었", "였"),
    "이겠/겠": ("이겠", "겠"),
    # 으로/로 is handled specially (ㄹ exception); listed for discovery.
    "으로/로": ("으로", "로"),
    "으로써/로써": ("으로써", "로써"),
    "으로서/로서": ("으로서", "로서"),
    "으로부터/로부터": ("으로부터", "로부터"),
}

# Pairs that follow the 으로/로 ㄹ exception.
_EURO_PAIRS = {"으로/로", "으로써/로써", "으로서/로서", "으로부터/로부터"}

# Final-consonant index of ㄹ in a Hangul syllable block:
# (code - 0xAC00) % 28 == 8  ->  받침 ㄹ
_RIEUL_INDEX = 8

# Sino-Korean reading of each digit -> batchim type
# 0 영(ㅇ) 1 일(ㄹ) 2 이 3 삼(ㅁ) 4 사 5 오 6 육(ㄱ) 7 칠(ㄹ) 8 팔(ㄹ) 9 구
_DIGIT_TYPE = {
    "0": "other", "1": "rieul", "2": "none", "3": "other", "4": "none",
    "5": "none", "6": "other", "7": "rieul", "8": "rieul", "9": "none",
}

# Common Korean pronunciation of English letter names -> batchim type
# A 에이 B 비 C 씨 D 디 E 이 F 에프(ㅍ) G 지 H 에이치 I 아이 J 제이
# K 케이 L 엘(ㄹ) M 엠(ㅁ) N 엔(ㄴ) O 오 P 피 Q 큐 R 알(ㄹ) S 에스(ㅅ)
# T 티 U 유 V 브이 W 더블유 X 엑스(ㅅ) Y 와이 Z 제트(ㅌ, ambiguous)
_LETTER_TYPE = {
    "a": "none", "b": "none", "c": "none", "d": "none", "e": "none",
    "f": "none", "g": "none", "h": "none", "i": "none", "j": "none",
    "k": "none", "l": "rieul", "m": "other", "n": "other", "o": "none",
    "p": "none", "q": "none", "r": "rieul", "s": "none", "t": "none",
    "u": "none", "v": "none", "w": "none", "x": "none", "y": "none",
    "z": "none",
}

# Characters ignored at the end of a word when deciding (punctuation,
# closing quotes/brackets, whitespace).
_TRAILING = set(" \t\r\n.!?~,;:…·\"'”’」』)]}>》〉")
_CLOSERS = set("\"'”’」』)]}>》〉")


def _split_trailing(word: str) -> Tuple[str, str]:
    """Split word into (core, trailing punctuation)."""
    i = len(word)
    while i > 0 and word[i - 1] in _TRAILING:
        i -= 1
    return word[:i], word[i:]


def batchim_type(word: str) -> str:
    """Return 'none', 'rieul' (ㄹ 받침), or 'other' (any other 받침).

    Raises ValueError for an empty / punctuation-only word.
    Unknown endings (other scripts, emoji, symbols) return 'none'.
    """
    if not isinstance(word, str):
        raise TypeError("word must be a string")
    core, _ = _split_trailing(word)
    if not core:
        raise ValueError("word is empty")
    ch = core[-1]
    code = ord(ch)
    if 0xAC00 <= code <= 0xD7A3:  # Hangul syllable
        final = (code - 0xAC00) % 28
        if final == 0:
            return "none"
        if final == _RIEUL_INDEX:
            return "rieul"
        return "other"
    if ch in _DIGIT_TYPE:
        return _DIGIT_TYPE[ch]
    if ch.isascii() and ch.isalpha():
        return _LETTER_TYPE[ch.lower()]
    return "none"


def _is_known_ending(word: str) -> bool:
    core, _ = _split_trailing(word)
    if not core:
        return False
    ch = core[-1]
    return (0xAC00 <= ord(ch) <= 0xD7A3) or ch in _DIGIT_TYPE or (ch.isascii() and ch.isalpha())


def has_batchim(word: str) -> bool:
    """True if the word ends in a final consonant (받침)."""
    return batchim_type(word) != "none"


def _resolve_pair(pair: str) -> Tuple[str, str]:
    pair = pair.strip()
    if pair in PAIRS:
        return PAIRS[pair]
    if "/" in pair:
        first, _, second = pair.partition("/")
        if first and second:
            # Generic pair: first form is the batchim form by convention,
            # e.g. choose(word, "이든가/든가").
            return (first, second)
    raise ValueError(
        "unknown particle pair %r; use one of %s or 'batchimForm/noBatchimForm'"
        % (pair, ", ".join(sorted(PAIRS)))
    )


def choose(word: str, pair: str) -> str:
    """Return only the correct particle for `word`, e.g. choose('책', '은/는') == '은'.

    으로/로 follows the ㄹ exception: 로 after no batchim or ㄹ batchim.
    """
    batchim_form, plain_form = _resolve_pair(pair)
    kind = batchim_type(word)
    if pair.strip() in _EURO_PAIRS:
        return plain_form if kind in ("none", "rieul") else batchim_form
    return batchim_form if kind != "none" else plain_form


def attach(word: str, pair: str, tolerance: bool = False) -> str:
    """Return word + correct particle, e.g. attach('서울', '으로/로') == '서울로'.

    The particle is inserted before trailing punctuation:
    attach('책!', '을/를') == '책을!'.
    """
    core, trailing = _split_trailing(word)
    if not core:
        raise ValueError("word is empty")
    # Closing quotes/brackets stay with the word: 「사과」는, not 「사과는」.
    cut = 0
    for i, ch in enumerate(trailing):
        if ch in _CLOSERS:
            cut = i + 1
    head, tail = core + trailing[:cut], trailing[cut:]
    if tolerance and not _is_known_ending(core):
        batchim_form, plain_form = _resolve_pair(pair)
        return "%s%s(%s)%s" % (head, batchim_form, plain_form, tail)
    return head + choose(core, pair) + tail


_PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]+))?\}")
# {name}은/는  -- particle pair written right after the placeholder
_PAIR_AFTER = re.compile(
    r"(" + "|".join(re.escape(p) for p in sorted(PAIRS, key=len, reverse=True)) + r")"
)


def format_josa(template: str, **values: object) -> str:
    """Fill placeholders and pick particles automatically.

    Two styles, both supported:

        format_josa("{name:은/는} 왔다.", name="민준")   -> "민준은 왔다."
        format_josa("{name}은/는 왔다.", name="민준")    -> "민준은 왔다."
        format_josa("{name}이/가 {item:을/를} 샀다.", name="지우", item="책")
                                                         -> "지우가 책을 샀다."

    A bare {name} with no pair is replaced by the value as-is.
    Raises KeyError if a placeholder has no matching value.
    """
    out = []
    pos = 0
    for m in _PLACEHOLDER.finditer(template):
        out.append(template[pos:m.start()])
        name, pair = m.group(1), m.group(2)
        if name not in values:
            raise KeyError("missing value for placeholder {%s}" % name)
        value = str(values[name])
        end = m.end()
        if pair is None:
            after = _PAIR_AFTER.match(template, end)
            if after:
                pair = after.group(1)
                end = after.end()
        if pair is not None:
            value = attach(value, pair.strip())
        out.append(value)
        pos = end
    out.append(template[pos:])
    return "".join(out)
