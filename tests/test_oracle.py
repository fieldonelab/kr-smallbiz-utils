"""다른 오픈소스(holidays, korean-lunar-calendar; 둘 다 MIT)와 대조하는 시험. 설치돼 있을 때만 돈다.
코드를 가져온 것이 아니라 **값만 대조**한다."""
from datetime import date

import pytest

from krsmallbiz import SUPPORTED_YEARS, data, holidays_of

FUTURE_ELECTIONS = set()  # 2028 까지는 모두 법령 근거로 data.py 에 있음(2029–2030 은 대조하지 않는다)


def test_lunar_table_matches_korean_lunar_calendar():
    klc = pytest.importorskip("korean_lunar_calendar")
    c = klc.KoreanLunarCalendar()
    for y in list(SUPPORTED_YEARS) + [2029, 2030]:
        got = []
        for m, d in ((1, 1), (4, 8), (8, 15)):
            c.setLunarDate(y, m, d, False)
            got.append(date(c.solarYear, c.solarMonth, c.solarDay))
        assert tuple(got) == data.LUNAR[y], y


@pytest.mark.parametrize("year", list(SUPPORTED_YEARS))  # 2021–2028 (2029–2030 전망은 holidays 버전마다 달라 대조하지 않음)
def test_dates_match_holidays_library(year):
    lib = pytest.importorskip("holidays")
    theirs = set(lib.SouthKorea(years=year)) - FUTURE_ELECTIONS
    assert set(holidays_of(year)) == theirs
