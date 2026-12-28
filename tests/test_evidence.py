"""데이터 항목마다 근거가 적혀 있는지(근거 없는 항목이 슬그머니 들어오는 것 방지)."""
from datetime import date

from krsmallbiz import data, holidays_of


def test_every_special_day_has_basis_and_source():
    for d, sp in data.SPECIAL.items():
        assert sp.basis and sp.source and sp.kind in ("선거일", "임시공휴일"), d
        assert sp.source.startswith("http"), d
        assert sp.verified is True, f"{d}: 미확인 항목이 기본 데이터에 들어 있음"


def test_lunar_table_covers_all_years_and_is_ordered():
    for y, (seol, buddha, chuseok) in data.LUNAR.items():
        assert seol.year in (y,) and buddha.year == y and chuseok.year == y
        assert seol < buddha < chuseok


def test_fixed_holidays_match_national_holiday_act():
    # 「국경일에 관한 법률」 제2조: 3·1절 3/1, 제헌절 7/17, 광복절 8/15, 개천절 10/3, 한글날 10/9
    names = {(m, d): n for m, d, n, _ in data.FIXED}
    for key, n in {(3, 1): "삼일절", (7, 17): "제헌절", (8, 15): "광복절", (10, 3): "개천절", (10, 9): "한글날"}.items():
        assert names[key] == n
    assert names[(5, 1)] == "노동절" and names[(5, 5)] == "어린이날" and names[(6, 6)] == "현충일" and names[(12, 25)] == "기독탄신일"


def test_substitute_not_for_new_year_or_memorial_day():
    assert "신정" not in data.SUBSTITUTE_FROM and "현충일" not in data.SUBSTITUTE_FROM
    assert date(2027, 6, 7) not in holidays_of(2027)       # 현충일 일요일
    assert date(2022, 1, 3) not in holidays_of(2022)       # 신정 토요일(2022-01-01) 대체 없음
