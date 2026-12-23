"""Tests for korean_josa. Run: python3 -m pytest test_korean_josa.py
or plain: python3 test_korean_josa.py
"""
from korean_josa import attach, batchim_type, choose, format_josa, has_batchim

CASES = [
    ("S", "을/를", "S를"), ("F", "으로/로", "F로"), ("「사과」", "은/는", "「사과」는"),
    # (word, pair, expected attach result)
    # 은/는
    ("책", "은/는", "책은"),
    ("사과", "은/는", "사과는"),
    ("민준", "은/는", "민준은"),
    ("지우", "은/는", "지우는"),
    # 이/가
    ("학생", "이/가", "학생이"),
    ("친구", "이/가", "친구가"),
    ("서울", "이/가", "서울이"),          # ㄹ 받침 still takes 이
    ("부산", "이/가", "부산이"),
    ("제주", "이/가", "제주가"),
    # 을/를
    ("책", "을/를", "책을"),
    ("사과", "을/를", "사과를"),
    ("물", "을/를", "물을"),
    ("커피", "을/를", "커피를"),
    # 과/와
    ("책", "과/와", "책과"),
    ("사과", "과/와", "사과와"),
    ("친구", "과/와", "친구와"),
    # 으로/로 incl. ㄹ exception
    ("집", "으로/로", "집으로"),
    ("학교", "으로/로", "학교로"),
    ("서울", "으로/로", "서울로"),        # ㄹ exception
    ("길", "으로/로", "길로"),            # ㄹ exception
    ("부산", "으로/로", "부산으로"),
    ("바다", "으로/로", "바다로"),
    # 아/야 (vocative)
    ("민준", "아/야", "민준아"),
    ("지우", "아/야", "지우야"),
    ("철수", "아/야", "철수야"),
    # 이다/다, 이에요/예요
    ("책", "이다/다", "책이다"),
    ("사과", "이다/다", "사과다"),
    ("학생", "이에요/예요", "학생이에요"),
    ("친구", "이에요/예요", "친구예요"),
    # extra pairs
    ("책", "이나/나", "책이나"),
    ("사과", "이나/나", "사과나"),
    ("민준", "이랑/랑", "민준이랑"),
    ("지우", "이랑/랑", "지우랑"),
    ("책", "이라도/라도", "책이라도"),
    ("사과", "이라도/라도", "사과라도"),
    # digits (Sino-Korean reading of final digit)
    ("3", "은/는", "3은"),                # 삼
    ("2", "은/는", "2는"),                # 이
    ("1", "으로/로", "1로"),              # 일, ㄹ exception
    ("6", "으로/로", "6으로"),            # 육
    ("10", "으로/로", "10으로"),          # 십
    ("7", "을/를", "7을"),                # 칠
    # English letter names
    ("L", "으로/로", "L로"),              # 엘, ㄹ exception
    ("M", "은/는", "M은"),                # 엠
    ("A", "은/는", "A는"),                # 에이
    # trailing punctuation: particle goes before it
    ("책!", "을/를", "책을!"),
    ("사과.", "은/는", "사과는."),
]


def test_attach_cases():
    for word, pair, expected in CASES:
        got = attach(word, pair)
        assert got == expected, f"attach({word!r}, {pair!r}) = {got!r}, want {expected!r}"


def test_batchim():
    assert has_batchim("책") is True
    assert has_batchim("사과") is False
    assert batchim_type("서울") == "rieul"
    assert batchim_type("집") == "other"
    assert batchim_type("학교") == "none"
    assert batchim_type("값") == "other"   # 겹받침 ㅄ
    assert batchim_type("앉") == "other"   # 겹받침 ㄵ
    assert choose("서울", "으로/로") == "로"


def test_format_josa():
    assert format_josa("{name:은/는} 왔다.", name="민준") == "민준은 왔다."
    assert format_josa("{name:은/는} 왔다.", name="지우") == "지우는 왔다."
    assert format_josa("{name}은/는 왔다.", name="민준") == "민준은 왔다."
    assert format_josa("{name}이/가 {item:을/를} 샀다.", name="지우", item="책") == "지우가 책을 샀다."
    assert format_josa("{name}이/가 {item:을/를} 샀다.", name="민준", item="사과") == "민준이 사과를 샀다."
    assert format_josa("{place:으로/로} 가자.", place="서울") == "서울로 가자."
    assert format_josa("{place:으로/로} 가자.", place="부산") == "부산으로 가자."
    assert format_josa("{name}!", name="민준") == "민준!"


def test_errors():
    for bad in ("", "   ", "!!!"):
        try:
            attach(bad, "은/는")
        except ValueError:
            pass
        else:
            raise AssertionError(f"attach({bad!r}) should raise ValueError")
    try:
        format_josa("{name:은/는} 왔다.")
    except KeyError:
        pass
    else:
        raise AssertionError("missing placeholder value should raise KeyError")


if __name__ == "__main__":
    test_attach_cases()
    test_batchim()
    test_format_josa()
    test_errors()
    assert attach("서울", "으로써/로써") == "서울로써"
    assert attach("부산", "으로부터/로부터") == "부산으로부터"
    assert attach("학교", "으로서/로서") == "학교로서"
    assert attach("별⭐", "은/는", tolerance=True) == "별⭐은(는)"
    assert attach("책", "은/는", tolerance=True) == "책은"
    print(f"OK: {len(CASES)} attach cases + batchim/format/error tests passed")
