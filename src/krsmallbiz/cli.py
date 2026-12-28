"""krsmallbiz brn <번호> | holiday <날짜> | deadline <날짜> | won <금액>"""
from __future__ import annotations

import argparse
from datetime import date

from . import adjust_deadline, format_brn, holidays_of, is_business_day, validate_brn, won_to_korean


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="krsmallbiz")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("brn").add_argument("number")
    sub.add_parser("holiday").add_argument("date", help="YYYY-MM-DD 또는 YYYY(그 해 공휴일 목록)")
    sub.add_parser("deadline").add_argument("date", help="YYYY-MM-DD")
    w = sub.add_parser("won"); w.add_argument("amount", type=int); w.add_argument("--legal", action="store_true"); w.add_argument("--gold", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "brn":
        ok = validate_brn(a.number)
        print(f"{format_brn(a.number) if ok else a.number}: {'검증 숫자 일치' if ok else '형식 또는 검증 숫자 불일치'}")
        return 0 if ok else 1
    if a.cmd == "holiday":
        if len(a.date) == 4:
            for d, n in sorted(holidays_of(int(a.date)).items()):
                print(d, "월화수목금토일"[d.weekday()], n)
            return 0
        d = date.fromisoformat(a.date)
        print(d, "월화수목금토일"[d.weekday()], "영업일" if is_business_day(d) else "쉬는 날", holidays_of(d.year).get(d, ""))
        return 0
    if a.cmd == "deadline":
        r = adjust_deadline(date.fromisoformat(a.date))
        print(f"{r.original} → {r.adjusted}" + ("".join(f"\n  {d} {why}" for d, why in r.reasons)))
        return 0
    print(won_to_korean(a.amount, "legal" if a.legal else "plain", gold=a.gold))
    return 0
