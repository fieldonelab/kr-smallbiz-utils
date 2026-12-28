"""공휴일 시험. 기대값은 달력에서 손으로 확인한 것(요일 포함)."""
from datetime import date

import pytest

from krsmallbiz import SUPPORTED_YEARS, business_days_between, holidays_of, is_business_day, is_holiday, next_business_day


def H(y):
    return set(holidays_of(y))


def test_2024_seol_and_childrens_day():
    # 설날 2024-02-10(토): 연휴 2/9(금)·10(토)·11(일) → 일요일이 끼므로 2/12(월) 대체
    assert {date(2024, 2, d) for d in (9, 10, 11, 12)} <= H(2024)
    assert not is_holiday(date(2024, 2, 13))
    # 어린이날 5/5(일) → 5/6(월)
    assert is_holiday(date(2024, 5, 6)) and "대체" in holidays_of(2024)[date(2024, 5, 6)]
    assert is_holiday(date(2024, 4, 10))  # 국회의원 선거일


def test_2025_overlap_and_chuseok():
    h = holidays_of(2025)
    assert date(2025, 1, 27) in h                       # 임시공휴일
    assert date(2025, 3, 3) in h                        # 삼일절 3/1(토) → 3/3(월)
    assert date(2025, 5, 5) in h and date(2025, 5, 6) in h and date(2025, 5, 7) not in h  # 부처님오신날=어린이날 → 대체 하루
    assert {date(2025, 10, d) for d in (5, 6, 7, 8, 9)} <= set(h) and date(2025, 10, 3) in h
    assert date(2025, 10, 10) not in h
    assert date(2025, 5, 1) not in h                    # 2025 년 5/1 은 공휴일이 아님(근로자의 날은 deadline 에서 처리)


def test_substitute_start_dates():
    assert date(2021, 8, 16) in H(2021)                 # 광복절(일) 대체 — 2021 시행
    assert date(2022, 5, 9) not in H(2022)              # 부처님오신날 5/8(일): 2023-05-04 시행 전이라 대체 없음
    assert date(2023, 5, 29) in H(2023)                 # 부처님오신날 5/27(토) → 5/29: 시행 후
    assert date(2022, 9, 12) in H(2022)                 # 추석 9/9~9/11 에 일요일 → 9/12


def test_2026_new_holidays():
    h = holidays_of(2026)
    assert date(2026, 5, 1) in h and date(2026, 7, 17) in h
    assert date(2026, 2, 16) in h and date(2026, 2, 18) in h and date(2026, 2, 19) not in h  # 설 연휴 월~수, 대체 없음
    assert date(2026, 3, 2) in h and date(2026, 5, 25) in h and date(2026, 8, 17) in h and date(2026, 10, 5) in h


def test_2027_substitutes_and_no_substitute_for_memorial_day():
    h = H(2027)
    for d in [(5, 3), (7, 19), (8, 16), (10, 4), (10, 11), (12, 27)]:
        assert date(2027, *d) in h
    assert date(2027, 6, 7) not in h                    # 현충일 6/6(일): 대체 없음
    assert date(2027, 2, 9) in h                        # 설 연휴 2/6(토)~2/8(월) 에 일요일(2/7) → 2/9


def test_2028_chuseok_overlaps_foundation_day_single_substitute():
    h = H(2028)
    assert {date(2028, 10, d) for d in (2, 3, 4, 5)} <= h and date(2028, 10, 6) not in h


def test_extra_holidays():
    d = date(2027, 4, 14)  # 평일(수)
    assert not is_holiday(d)
    assert is_holiday(d, extra=[d]) and holidays_of(2027, {d: "임시공휴일"})[d] == "임시공휴일"


def test_business_day_helpers():
    assert is_business_day(date(2024, 2, 13)) and not is_business_day(date(2024, 2, 12))
    assert next_business_day(date(2024, 2, 9)) == date(2024, 2, 13)
    assert next_business_day(date(2024, 2, 13)) == date(2024, 2, 13)
    assert next_business_day(date(2024, 2, 13), include_self=False) == date(2024, 2, 14)
    assert business_days_between(date(2024, 2, 8), date(2024, 2, 14)) == 2  # 2/9~2/12 는 쉬고 2/13·2/14 만 영업일


def test_range_and_projection_guard():
    with pytest.raises(ValueError):
        holidays_of(2020)
    with pytest.raises(ValueError):
        holidays_of(2029)                       # 전망은 명시해야만
    assert date(2029, 2, 13) in holidays_of(2029, projected=True)
    assert date(2030, 5, 9) in holidays_of(2030, projected=True)


def test_effective_dates_from_statute_history():
    # 노동절: 2026-05-01 시행 → 2025-05-01 은 공휴일이 아니고 2026-05-01 은 공휴일
    assert date(2025, 5, 1) not in H(2025) and date(2026, 5, 1) in H(2026)
    # 제헌절: 2026-05-11 시행 → 2026-07-17 은 공휴일, 2025-07-17 은 아님
    assert date(2026, 7, 17) in H(2026) and date(2025, 7, 17) not in H(2025)
    # 2021-08-04 이전에는 국경일 대체공휴일이 없었음(2021-03-01 월요일이라 영향 없음), 이후 8/16 은 대체
    assert date(2021, 8, 16) in H(2021) and date(2021, 8, 17) not in H(2021)
    # 2021-12-25(토) 기독탄신일: 대체공휴일은 2023-05-04 부터 → 2021-12-27 은 평일
    assert date(2021, 12, 27) not in H(2021) and date(2027, 12, 27) in H(2027)


def test_election_and_temporary_days_do_not_trigger_substitute():
    # 선거일·임시공휴일이 다른 공휴일과 겹쳐도(규정 제3조 제1항 제3호의 「다른 공휴일」은 제2조 제2호~제10호) 대체공휴일을 만들지 않는다.
    from krsmallbiz import data
    assert all(d in H(d.year) for d in data.SPECIAL)
    assert date(2025, 6, 4) not in H(2025) and date(2026, 6, 4) not in H(2026)


def test_unverified_special_days_are_excluded_by_default(monkeypatch):
    from dataclasses import replace
    from krsmallbiz import calendar_kr, data
    d = date(2024, 10, 1)
    monkeypatch.setitem(data.SPECIAL, d, replace(data.SPECIAL[d], verified=False))
    calendar_kr._year_table.cache_clear()
    try:
        assert d not in holidays_of(2024)
        assert d in holidays_of(2024, include_unverified=True)
    finally:
        calendar_kr._year_table.cache_clear()
