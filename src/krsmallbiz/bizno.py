"""사업자등록번호(10자리) 형식·검증 숫자.

검증식(공개 알고리즘): 앞 9자리에 1,3,7,1,3,7,1,3,5 를 곱해 더하고, 9번째 자리 × 5 를 10 으로 나눈 몫을 더한 뒤
(10 − 합 mod 10) mod 10 이 마지막(10번째) 자리와 같아야 한다.
「형식이 맞다」는 뜻이지 「실제로 등록된 번호다」는 뜻이 아니다(실제 등록·휴폐업 여부는 국세청 조회로만 알 수 있다).
"""
from __future__ import annotations

import re

_W = (1, 3, 7, 1, 3, 7, 1, 3, 5)


def _digits(s: str) -> str | None:
    """하이픈·공백만 허용하고 숫자 10자리로 만든다. 그 밖의 문자가 있으면 None."""
    s = s.strip()
    if not re.fullmatch(r"[0-9]{3}[- ]?[0-9]{2}[- ]?[0-9]{5}", s):
        return None
    return re.sub(r"[^0-9]", "", s)


def brn_check_digit(first9: str) -> int:
    """앞 9자리로 검증 숫자를 계산한다."""
    if not (len(first9) == 9 and first9.isdigit()):
        raise ValueError("앞 9자리 숫자가 필요합니다")
    total = sum(int(c) * w for c, w in zip(first9, _W)) + (int(first9[8]) * 5) // 10
    return (10 - total % 10) % 10


def validate_brn(s: str) -> bool:
    d = _digits(s)
    return d is not None and brn_check_digit(d[:9]) == int(d[9])


def complete_brn(first9: str) -> str:
    """앞 9자리에 검증 숫자를 붙여 10자리를 만든다(시험·예제용 가짜 번호 생성)."""
    return first9 + str(brn_check_digit(first9))


def format_brn(s: str) -> str:
    """000-00-00000 형태로. 형식이 안 맞으면 ValueError."""
    d = _digits(s)
    if d is None:
        raise ValueError("사업자등록번호는 숫자 10자리(하이픈·공백 허용)여야 합니다")
    return f"{d[:3]}-{d[3:5]}-{d[5:]}"
