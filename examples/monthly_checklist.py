"""신고·납부 날짜를 직접 넣어 쉬는 날이면 다음 날로 미루고, 견적 금액을 한글로 적어 보는 예.
(세목별 기한·세율은 이 저장소에 없다 — 날짜와 금액은 사용자가 넣는다.)  python examples/monthly_checklist.py"""
from datetime import date

from krsmallbiz import adjust_deadline, complete_brn, format_brn, format_won, validate_brn, won_to_korean

due_dates = {"예시 신고 A": date(2025, 5, 31), "예시 납부 B": date(2025, 10, 3), "예시 신고 C": date(2026, 5, 31)}
for name, d in due_dates.items():
    r = adjust_deadline(d)
    note = ", ".join(f"{x:%m/%d} {why}" for x, why in r.reasons) or "그대로"
    print(f"{name}: {d} → {r.adjusted}  ({note})")

amount = 3_850_000
print(format_won(amount), "=", won_to_korean(amount), "|", won_to_korean(amount, "legal", gold=True))

fake = format_brn(complete_brn("999123456"))
print(fake, "검증:", validate_brn(fake))
