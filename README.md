[English](README.en.md) | [한국어](README.md)

# kr-smallbiz-utils (`krsmallbiz`)

[저장소 구조도](docs/구조도.md)

[![test](https://github.com/fieldonelab/kr-smallbiz-utils/actions/workflows/test.yml/badge.svg)](https://github.com/fieldonelab/kr-smallbiz-utils/actions/workflows/test.yml)
[![license: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)

한국 소규모 사업자용 **작은 Python 유틸·예제**입니다(표준 라이브러리만).

| 기능 | 함수 | 한 줄 |
|---|---|---|
| 사업자등록번호 | `validate_brn` `format_brn` `complete_brn` | 검증 숫자 확인(공개 알고리즘) |
| 공휴일·대체공휴일 | `holidays_of` `is_business_day` `next_business_day` `business_days_between` | 2021–2028(원문 확인), 대체공휴일 규칙으로 계산, 새 임시공휴일은 `extra` 로 추가 |
| 신고 기한 이월 | `adjust_deadline` | 기한이 토·일·공휴일·대체공휴일·노동절이면 다음 날로(국세기본법 제5조) |
| 원 단위 한글 표기 | `won_to_korean` `format_won` | `3850000` → `삼백팔십오만 원`, 계약서식 `금 …원정` |

> 소개용 **견본**이며 법률·세무 자문이 아닙니다. **세율·세목별 기한 같은 세법 수치는 넣지 않았습니다** — 기한 날짜와 금액은 사용자가 넣습니다.

![예제 실행 결과: 신고 기한 이월·금액 한글 표기·사업자등록번호 검증](docs/smallbiz-example.png)

**3줄로 재현**

```sh
pip install -e ".[dev]"
pytest -q --cov=krsmallbiz   # 시험 + 커버리지
python examples/monthly_checklist.py
```

```python
from datetime import date
from krsmallbiz import adjust_deadline, holidays_of, won_to_korean, validate_brn

adjust_deadline(date(2025, 10, 3)).adjusted        # date(2025, 10, 10)  개천절→토→일→추석 연휴·대체→한글날→금
holidays_of(2027)[date(2027, 5, 3)]                # '노동절 대체공휴일'
won_to_korean(1_234_567, "legal", gold=True)       # '금 일백이십삼만사천오백육십칠원정'
validate_brn("999-12-34561")                       # True  (검증식만 맞춘 가짜 번호)
```

```sh
pip install -e ".[dev]" && pytest -q                       # 52개
krsmallbiz holiday 2026        # 그 해 공휴일 목록
krsmallbiz deadline 2025-10-03
krsmallbiz won 3850000 --legal --gold
python examples/monthly_checklist.py
```

## 근거와 출처 (2026-12-28 원문 확인)

원문 발췌와 대조 기록: [docs/law_evidence/법령_발췌.md](docs/law_evidence/법령_발췌.md) · [docs/data_verification.md](docs/data_verification.md). 재확인: `python scripts/verify_sources.py`(네트워크).

- **공휴일**: 「공휴일에 관한 법률」 제2조·제3조, 「관공서의 공휴일에 관한 규정」(대통령령, 인사혁신처) 제2조·제3조·제4조. 국경일은 「국경일에 관한 법률」 제2조.
- **노동절(5/1)**: 2026-05-01 시행(규정 제36290호·공휴일법 제21543호). **제헌절(7/17)**: 2026-05-11 시행(규정 제36290호 부칙 단서·공휴일법 제21338호). 그 전에는 공휴일이 아니었다.
- **대체공휴일 시행 시점**: 설날·추석·어린이날 2013-11-05 / 3·1절·광복절·개천절·한글날 2021-08-04 / 부처님오신날·기독탄신일 2023-05-04 / 노동절 2026-05-01·제헌절 2026-05-11.
- **음력 공휴일의 양력 날짜**: 한국천문연구원 음양력 변환 API 와 2021–2030 전부 일치. 연도별 목록은 KASI 「달력자료(월력요항)」 txt(2023–2028)와 대조(월력요항은 우주항공청 공표 — 원문 PDF·관보는 받지 못함).
- **임시공휴일·선거일**: 2023-10-02·2024-10-01·2025-01-27 은 인사혁신처 보도자료, 2025-06-03 은 행정안전부 브리핑, 임기만료 선거일은 규정 제2조 제10호의2 + 공직선거법 제34조(날짜 공식). 항목별 근거는 `data.SPECIAL`.
- **신고 기한**: 「국세기본법」 제5조(기한의 특례) 제1항(시행 2026-10-02 현행) — 기한이 토·일, 공휴일법의 공휴일·대체공휴일, **노동절**(2025-11-11 개정으로 「근로자의 날」에서 명칭 변경)이면 그 다음날. 제3항(국세정보통신망 장애)은 다루지 않음. 조문은 개정될 수 있으니 현행 조문을 확인하세요.
- 연도 범위: 기본 **2021–2028**. 2029–2030 은 월력요항 미공표라 `projected=True` 로만 전망 계산. 범위 밖은 **오류**를 냅니다(조용히 틀린 답을 내지 않기 위해).

## 한계

- **임시공휴일·선거일**은 이미 지정된 것만 `SPECIAL` 에 있고(근거 항목별 명시), 새로 지정되면 `extra=` 로 더하거나 `data.py` 를 고쳐야 합니다. 2029–2030 의 선거일은 넣지 않았습니다.
- 관보 게재본·월력요항 원문 PDF 는 직접 받지 못했습니다(KASI 달력자료 txt·보도자료·법령 연혁으로 대조). 데이터 항목에 `verified=False` 를 달면 기본 계산에서 빠집니다.
- 은행 영업일·지방세(지방세기본법 제24조)·관세(관세법 제8조)·국세정보통신망 장애 특례는 다루지 않습니다.
- 사업자번호 검증은 형식·검증 숫자만 봅니다. 실제 등록·휴폐업 여부는 국세청 조회로만 알 수 있습니다. 예제·시험 번호는 검증식만 맞춘 가짜입니다.
- 금액 한글 표기는 정수 원 단위만(10^24 미만).

## 벤치마킹

[docs/benchmark.md](docs/benchmark.md) — `holidays`(MIT)·`korean-lunar-calendar`(MIT)는 **값 대조에만** 쓰고 코드를 가져오지 않았습니다. LGPL 인 num2words 는 쓰지 않았습니다.

## 라이선스

[MIT](LICENSE)(적용 범위 안내: [NOTICE](NOTICE)). 문의: contact@fieldonelab.com · https://fieldonelab.com

한국어 README를 고치면 README.en.md도 함께 고칩니다.
