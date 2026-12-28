"""신고·납부 기한이 쉬는 날이면 다음 날로 미루는 계산.

근거: 「국세기본법」 제5조(기한의 특례) 제1항(시행 2026-10-02 현행 조문, 2025-11-11 개정 반영) —
  이 법 또는 세법에서 규정하는 신고, 신청, 청구, 그 밖에 서류의 제출, 통지, 납부 또는 징수에 관한 기한이
  1. 토요일 및 일요일
  2. 「공휴일에 관한 법률」에 따른 공휴일 및 대체공휴일
  3. 「노동절 제정에 관한 법률」에 따른 노동절
  에 해당하는 경우에는 그 **다음날**을 기한으로 한다.
  (2025-11-11 개정 전 제3호는 「근로자의 날 제정에 관한 법률」에 따른 근로자의 날 — 같은 5월 1일이다. 원문 발췌: docs/law_evidence/)
  · 같은 조 제3항(국세정보통신망 장애로 전자신고·납부를 못 한 경우 복구일의 다음날)은 **다루지 않는다** — 장애 여부는 호출하는 쪽이 판단해 기한을 넣을 것.
  · 지방세는 지방세기본법 제24조(같은 취지), 관세는 관세법 제8조가 따로 있다. 이 함수는 국세기본법 기준이다.
  · 법률 자문이 아니다. 조문은 개정될 수 있으니 국가법령정보센터의 현행 조문을 확인할 것.

이 모듈에는 세목별 기한·세율·금액 같은 **세법 수치가 없다.** 기한 날짜는 호출하는 쪽이 넣는다.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from .calendar_kr import holidays_of


@dataclass(frozen=True)
class AdjustedDeadline:
    original: date
    adjusted: date
    reasons: list = field(default_factory=list)  # 미뤄진 날들의 사유(날짜, 사유)

    @property
    def moved(self) -> bool:
        return self.original != self.adjusted


def _reason(d: date, extra, kw) -> str | None:
    if d.weekday() == 5:
        return "토요일"
    if d.weekday() == 6:
        return "일요일"
    h = holidays_of(d.year, extra, **kw)
    if d in h:
        return f"공휴일({h[d]})"
    if (d.month, d.day) == (5, 1):
        return "노동절(5/1; 2025-11-11 이전 명칭 근로자의 날)"
    return None


def adjust_deadline(due: date, extra=None, **kw) -> AdjustedDeadline:
    """기한 `due` 가 토·일·공휴일·대체공휴일·노동절이면 그 다음 날, 그 날도 쉬는 날이면 또 다음 날로 미룬다.
    kw: holidays_of 의 projected / include_unverified."""
    cur, why = due, []
    while (r := _reason(cur, extra, kw)) is not None:
        why.append((cur, r))
        cur += timedelta(1)
    return AdjustedDeadline(due, cur, why)
