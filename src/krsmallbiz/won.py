"""원 단위 금액의 한글 표기.

 won_to_korean(1234567)                      → '백이십삼만사천오백육십칠 원'   (일상 표기: 십·백·천 앞의 「일」 생략)
 won_to_korean(1234567, style="legal")       → '일백이십삼만사천오백육십칠 원' (「일」을 붙여 위·변조를 어렵게)
 won_to_korean(1234567, style="legal", gold=True) → '금 일백이십삼만사천오백육십칠원정'
단위: 만·억·조·경·해(최대 10^24 − 1). 정수만 받는다(소수·부동소수점 금지).
"""
from __future__ import annotations

_DIG = "영일이삼사오육칠팔구"
_SMALL = ("", "십", "백", "천")
_BIG = ("", "만", "억", "조", "경", "해")


def _group(n: int, legal: bool) -> str:
    """0 < n < 10000 을 한글로(단위 없이)."""
    s = ""
    for i in range(3, -1, -1):
        d = (n // 10**i) % 10
        if d == 0:
            continue
        if d == 1 and i > 0 and not legal:
            s += _SMALL[i]
        else:
            s += _DIG[d] + _SMALL[i]
    return s


def won_to_korean(amount: int, style: str = "plain", gold: bool = False, sep: bool = True) -> str:
    """style: 'plain' | 'legal'.  gold=True 면 '금 …원정' (계약서·영수증 관행). sep: 숫자와 '원' 사이를 띄움."""
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError("금액은 정수(원 단위)여야 합니다")
    if style not in ("plain", "legal"):
        raise ValueError("style 은 'plain' 또는 'legal'")
    legal = style == "legal"
    neg, n = amount < 0, abs(amount)
    if n >= 10**24:
        raise ValueError("10^24 원 이상은 지원하지 않습니다")
    if n == 0:
        body = "영"
    else:
        parts = []
        for i in range(5, -1, -1):
            g = (n // 10 ** (4 * i)) % 10000
            if g:
                parts.append(_group(g, legal) + _BIG[i])
        body = "".join(parts)
    if neg:
        body = "마이너스 " + body if sep else "마이너스" + body
    if gold:
        return f"금 {body}원정"
    return f"{body} 원" if sep else f"{body}원"


def format_won(amount: int) -> str:
    """1234567 → '1,234,567원'"""
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError("금액은 정수(원 단위)여야 합니다")
    return f"{amount:,}원"
