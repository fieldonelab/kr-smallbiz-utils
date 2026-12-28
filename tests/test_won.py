import pytest

from krsmallbiz import format_won, won_to_korean as w


def test_basic():
    assert w(0) == "영 원"
    assert w(1) == "일 원"
    assert w(10) == "십 원" and w(10, "legal") == "일십 원"
    assert w(100) == "백 원" and w(100, "legal") == "일백 원"
    assert w(1000) == "천 원" and w(1000, "legal") == "일천 원"
    assert w(11) == "십일 원"


def test_units():
    assert w(10_000) == "일만 원"
    assert w(100_000_000) == "일억 원"
    assert w(1_000_000_000_000) == "일조 원"
    assert w(100_000_001) == "일억일 원"
    assert w(1_234_567) == "백이십삼만사천오백육십칠 원"
    assert w(1_234_567, "legal") == "일백이십삼만사천오백육십칠 원"
    assert w(123_456_789_012) == "천이백삼십사억오천육백칠십팔만구천십이 원"
    assert w(10_000_0000_0000_0000) == "일경 원"
    assert w(10**24 - 1).endswith("구천구백구십구 원")


def test_zero_group_skipped():
    assert w(10_000_000) == "천만 원"      # 일천만 → plain 은 「천만」
    assert w(10_000_000, "legal") == "일천만 원"
    assert w(100_000_100) == "일억백 원"


def test_gold_and_sep_and_negative():
    assert w(1_234_567, "legal", gold=True) == "금 일백이십삼만사천오백육십칠원정"
    assert w(5000, sep=False) == "오천원"
    assert w(-3000) == "마이너스 삼천 원"


def test_errors():
    for bad in (1.5, "100", True, None):
        with pytest.raises(TypeError):
            w(bad)
    with pytest.raises(ValueError):
        w(10**24)
    with pytest.raises(ValueError):
        w(1, style="x")


def test_format_won():
    assert format_won(1234567) == "1,234,567원" and format_won(0) == "0원" and format_won(-1500) == "-1,500원"
