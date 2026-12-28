from datetime import date

from krsmallbiz import adjust_deadline


def test_unchanged_on_business_day():
    r = adjust_deadline(date(2025, 6, 25))  # 수요일
    assert r.adjusted == date(2025, 6, 25) and not r.moved and r.reasons == []


def test_weekend_moves_to_monday():
    assert adjust_deadline(date(2025, 5, 31)).adjusted == date(2025, 6, 2)   # 토
    assert adjust_deadline(date(2026, 5, 31)).adjusted == date(2026, 6, 1)   # 일


def test_labor_day_before_2026_is_not_a_holiday_but_still_moves():
    r = adjust_deadline(date(2025, 5, 1))  # 목요일, 근로자의 날
    assert r.adjusted == date(2025, 5, 2) and r.reasons[0][1].startswith("노동절")


def test_seol_chain_2024():
    r = adjust_deadline(date(2024, 2, 9))  # 설 연휴 금~일 + 대체 월
    assert r.adjusted == date(2024, 2, 13) and len(r.reasons) == 4


def test_long_chain_2025_october():
    # 개천절 금(10/3) → 토 → 일 → 추석 전날·당일·다음날(일·월·화) → 대체 수(10/8) → 한글날 목(10/9) → 금 10/10
    r = adjust_deadline(date(2025, 10, 3))
    assert r.adjusted == date(2025, 10, 10)
    assert [d.day for d, _ in r.reasons] == [3, 4, 5, 6, 7, 8, 9]


def test_extra_holiday_is_honored():
    d = date(2027, 4, 14)
    assert adjust_deadline(d).adjusted == d
    assert adjust_deadline(d, extra=[d]).adjusted == date(2027, 4, 15)
