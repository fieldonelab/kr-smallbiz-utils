"""공휴일·대체공휴일 계산. 데이터와 근거·확인일은 data.py, 원문 발췌는 docs/law_evidence/.

대체공휴일 규칙 = 「관공서의 공휴일에 관한 규정」 제3조(시행 2026-05-01 조문):
 ① 제2조 제2호~제10호의 공휴일이 다음에 해당하면 그 공휴일 다음의 첫 번째 비공휴일(제2조 각 호의 공휴일이 아닌 날)을 대체공휴일로 한다.
   1. 국경일(제2호)·부처님오신날·노동절·어린이날·기독탄신일이 토요일이나 일요일과 겹침
   2. 설날·추석 연휴(제4호·제9호)가 일요일과 겹침
   3. 위 공휴일(2·4·5·6·7·9·10호)이 평일에 「제2조 제2호~제10호」의 다른 공휴일과 겹침  (※ 임기만료 선거일(10의2)·임시공휴일(11호)은 여기서 말하는 「다른 공휴일」이 아니다)
 ② 대체공휴일이 같은 날에 겹치면 그 다음 첫 비공휴일까지 대체공휴일로 한다.
 ③ 대체공휴일이 토요일이면 그 다음 첫 비공휴일을 대체공휴일로 한다.
 · 신정·현충일은 대체공휴일 대상이 아니다. 시행 시점은 data.SUBSTITUTE_FROM.
 · 해석: 두 공휴일이 같은 날에 겹치는 「겹침 한 건」은 대체공휴일 하루로 운영한다(예: 2025-05-05 부처님오신날=어린이날 → 5/6 하루,
   KASI 달력자료 2025 와 일치). 규정 문언만으로는 ②와 헷갈릴 수 있어 달력자료에 맞췄다.
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache
from typing import Iterable, Mapping

from . import data

SUPPORTED_YEARS = range(data.VERIFIED_RANGE[0], data.VERIFIED_RANGE[1] + 1)          # 기본(월력요항·달력자료 대조 범위)
PROJECTED_YEARS = range(data.PROJECTED_RANGE[0], data.PROJECTED_RANGE[1] + 1)      # projected=True 로만(전망)


def _check_year(y: int, projected: bool = False):
    if y in SUPPORTED_YEARS or (projected and y in PROJECTED_YEARS):
        return
    hint = f"; 2029–2030 은 projected=True 로 전망 계산만 가능" if y in PROJECTED_YEARS else ""
    raise ValueError(f"{y}년은 지원하지 않습니다(기본 {SUPPORTED_YEARS.start}–{SUPPORTED_YEARS.stop - 1}{hint}). 근거를 확인해 data.py 에 더하세요.")


@lru_cache(maxsize=None)
def _year_table(year: int, include_unverified: bool) -> dict:
    seol, buddha, chuseok = data.LUNAR[year]
    days: dict[date, list] = {}      # 날짜 → 이름들 (제2조 제2호~제10호의 공휴일만: 대체공휴일 「겹침」 판단에 쓰임)
    others: dict[date, str] = {}     # 임기만료 선거일(10의2)·임시공휴일(11호)

    def add(d, name):
        days.setdefault(d, []).append(name)

    groups = []  # (대표 이름, [날짜들])  — 대체공휴일 판단 단위
    for name, center in (("설날", seol), ("추석", chuseok)):
        ds = [center - timedelta(1), center, center + timedelta(1)]
        add(ds[0], f"{name} 전날"); add(ds[1], name); add(ds[2], f"{name} 다음날")
        groups.append((name, ds))
    add(buddha, "부처님오신날"); groups.append(("부처님오신날", [buddha]))
    for m, d, name, since in data.FIXED:
        dt = date(year, m, d)
        if dt >= since:
            add(dt, name); groups.append((name, [dt]))
    for dt, sp in data.SPECIAL.items():
        if dt.year == year and (sp.verified or include_unverified):
            others[dt] = sp.name

    subs: dict[date, str] = {}

    def is_off(x: date) -> bool:
        return x.weekday() >= 5 or x in days or x in others or x in subs

    triggered: set = set()  # 이미 대체공휴일을 만든 공휴일 날짜(겹친 두 공휴일은 대체 하루만)
    for name, ds in sorted(groups, key=lambda g: (g[1][0], -len(g[1]))):
        start = data.SUBSTITUTE_FROM.get(name)
        if start is None or ds[-1] < start:
            continue
        multi = len(ds) > 1
        overlaps = any(len(days.get(x, [])) > 1 for x in ds)
        if multi:      # 설날·추석: 일요일이 끼거나 다른 공휴일과 겹칠 때(토요일만으로는 대체 없음)
            need = any(x.weekday() == 6 for x in ds) or overlaps
        else:          # 단일 공휴일: 토·일 또는 겹침
            need = ds[0].weekday() >= 5 or overlaps
        if need and not (not multi and ds[0] in triggered):
            triggered.update(ds)
            cand = ds[-1] + timedelta(1)
            while is_off(cand):
                cand += timedelta(1)
            subs[cand] = f"{name} 대체공휴일"
    out = {d: "; ".join(n) for d, n in days.items()}
    for dt, nm in {**others, **subs}.items():
        out[dt] = f"{out[dt]}; {nm}" if dt in out else nm
    return out


def holidays_of(year: int, extra: Mapping[date, str] | Iterable[date] | None = None, *,
                projected: bool = False, include_unverified: bool = False) -> dict:
    """그 해의 공휴일 {날짜: 이름}(일요일은 제외 — 일요일도 공휴일이지만 목록에는 넣지 않는다).
    extra: 직접 더할 임시공휴일(날짜 목록 또는 {날짜: 이름}).
    projected: 2029–2030 전망 계산 허용.  include_unverified: 근거 확인이 안 된(verified=False) 항목도 포함."""
    _check_year(year, projected)
    t = dict(_year_table(year, include_unverified))
    if extra:
        items = extra.items() if isinstance(extra, Mapping) else ((d, "추가 공휴일") for d in extra)
        for d, n in items:
            if d.year == year:
                t[d] = n
    return t


def is_holiday(d: date, extra=None, **kw) -> bool:
    return d in holidays_of(d.year, extra, **kw)


def is_business_day(d: date, extra=None, **kw) -> bool:
    """토·일·공휴일(대체공휴일 포함)이 아니면 영업일."""
    return d.weekday() < 5 and not is_holiday(d, extra, **kw)


def next_business_day(d: date, extra=None, include_self: bool = True, **kw) -> date:
    cur = d if include_self else d + timedelta(1)
    while not is_business_day(cur, extra, **kw):
        cur += timedelta(1)
    return cur


def business_days_between(start: date, end: date, extra=None, **kw) -> int:
    """start 다음 날부터 end 까지(end 포함)의 영업일 수. start > end 면 0."""
    n, cur = 0, start + timedelta(1)
    while cur <= end:
        n += is_business_day(cur, extra, **kw)
        cur += timedelta(1)
    return n
