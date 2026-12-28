"""공휴일 데이터를 공개 원천과 대조한다(네트워크 필요, CI 에서는 돌리지 않음).  python scripts/verify_sources.py

대조 대상
 1) 한국천문연구원(KASI) 음양력 변환 API  https://astro.kasi.re.kr/life/lunc  — 설날·부처님오신날·추석의 양력 날짜
 2) KASI 「달력자료(월력요항)」 txt 파일 — 2023–2028 의 「국경일과 공휴일」 목록
    (공식 발표 자료가 아니라 월력요항 공표 전·후의 참고 자료이고, 생성 시점이 파일마다 다르다. 차이는 아래 KNOWN_DIFFS 로 설명한다.)
 3) 국가법령정보센터의 「관공서의 공휴일에 관한 규정」 현행 조문의 핵심 문구
결과는 docs/data_verification.md 에 사람이 옮겨 적는다.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from krsmallbiz import data  # noqa: E402
from krsmallbiz.calendar_kr import holidays_of  # noqa: E402

UA = {"User-Agent": "Mozilla/5.0 (verify_sources.py)"}


def fetch(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def kasi_lunar_to_solar(y: int, m: int, d: int) -> date:
    rows = json.loads(fetch(f"https://astro.kasi.re.kr/life/lunc?yyyy={y}&mm={m:02d}&dd={d:02d}"))
    row = next(r for r in rows if r["LUNC_LEAP_MM"] == "평")  # 평달(윤달 아님)
    return date(int(row["SOLC_YYYY"]), int(row["SOLC_MM"]), int(row["SOLC_DD"]))


def check_lunar() -> int:
    bad = 0
    for y in range(2021, 2031):
        got = tuple(kasi_lunar_to_solar(y, m, d) for m, d in ((1, 1), (4, 8), (8, 15)))
        ok = got == data.LUNAR[y]
        bad += not ok
        print(f"[음양력] {y} {'OK' if ok else 'DIFF'} KASI={[str(x) for x in got]}")
    return bad


def kasi_calendar_file(year: int) -> str | None:
    page = fetch(f"https://astro.kasi.re.kr/kor/life/post/calendarData?year={year}")
    m = re.search(r"downLocation\('([^']+)'", page)
    if not m:
        return None
    try:
        return fetch(f"https://astro.kasi.re.kr/file/{m.group(1)}")
    except Exception:
        return None


def parse_holiday_block(txt: str, year: int) -> dict:
    """「국경일과 공휴일」 블록 → {날짜: 이름}. 「국경일이지만 공휴일 아님(**)」 은 뺀다."""
    block = txt.split("국경일과 공휴일", 1)[1].split("*  국경일", 1)[0]
    out = {}
    for line in block.splitlines():
        m = re.match(r"^(\S.*?)\s{2,}(\d+)월\s*(\d+)일(?:~\s*(\d+)월\s*(\d+)일)?\s", line)
        if not m or "**" in m.group(1):
            continue
        name = m.group(1).strip()
        a = date(year, int(m.group(2)), int(m.group(3)))
        b = date(year, int(m.group(4)), int(m.group(5))) if m.group(4) else a
        d = a
        while d <= b:
            out[d] = name
            d += timedelta(1)
    return out


# KASI 파일이 만들어진 뒤에 법령·지정이 바뀌어 생긴 정당한 차이(원문 근거는 data.py·docs/law_evidence).
KNOWN_DIFFS = {
    2023: {"+": {date(2023, 5, 29), date(2023, 10, 2)}},  # 부처님오신날 대체(2023-05-04 규정 개정), 임시공휴일(2023-09-05 의결)
    2024: {"+": {date(2024, 10, 1)}},                      # 임시공휴일(2024-09-03 의결)
    2025: {"+": {date(2025, 1, 27), date(2025, 6, 3)}},    # 임시공휴일(2025-01-14 의결), 대통령 선거일(2025-04-08 지정)
    2026: {"+": {date(2026, 5, 1), date(2026, 7, 17)}},    # 노동절(규정 시행 2026-05-01), 제헌절(시행 2026-05-11)
}


def check_calendar_files() -> int:
    bad = 0
    for y in range(2023, 2029):
        txt = kasi_calendar_file(y)
        if not txt:
            print(f"[달력자료] {y} 파일 없음"); bad += 1; continue
        gen = re.search(r"자료생성\(V[\w.]+\):\s*([^\n]+)", txt)
        theirs = set(parse_holiday_block(txt, y))
        mine = set(holidays_of(y))
        extra = KNOWN_DIFFS.get(y, {}).get("+", set())
        only_mine, only_theirs = mine - theirs - extra, theirs - mine
        ok = not only_mine and not only_theirs
        bad += not ok
        print(f"[달력자료] {y} {'OK' if ok else 'DIFF'} (파일 생성 {gen.group(1).strip() if gen else '?'}), 설명된 차이 {sorted(str(d) for d in extra)}"
              + ("" if ok else f" 우리만 {sorted(map(str, only_mine))} KASI만 {sorted(map(str, only_theirs))}"))
    return bad


def check_law() -> int:
    page = fetch("https://www.law.go.kr/lsInfoR.do?lsiSeq=285779&efYd=20260511&mode=20")
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    need = ["노동절(5월 1일)", "「국경일에 관한 법률」 에 따른 국경일", "2026년 5월 1일부터 시행한다", "2026년 5월 11일부터 시행한다"]
    missing = [n for n in need if n not in text]
    print(f"[법령] 관공서의 공휴일에 관한 규정(시행 2026-05-11) {'OK' if not missing else '문구 없음: ' + str(missing)}")
    return len(missing)


if __name__ == "__main__":
    bad = check_lunar() + check_calendar_files() + check_law()
    print("문제", bad, "건")
    raise SystemExit(1 if bad else 0)
