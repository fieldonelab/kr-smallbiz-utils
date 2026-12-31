[English](README.en.md) | [한국어](README.md)

# kr-smallbiz-utils (`krsmallbiz`)

[Repository diagram](docs/구조도.md)

[![test](https://github.com/fieldonelab/kr-smallbiz-utils/actions/workflows/test.yml/badge.svg)](https://github.com/fieldonelab/kr-smallbiz-utils/actions/workflows/test.yml)
[![license: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)

Small Python utilities and examples for small businesses in Korea. The package uses only the standard library.

| Task | Functions | Details |
|---|---|---|
| Business registration numbers | `validate_brn`, `format_brn`, `complete_brn` | Check the digit using the public checksum algorithm. |
| Public and substitute holidays | `holidays_of`, `is_business_day`, `next_business_day`, `business_days_between` | Source-checked dates for 2021–2028, rule-based substitute holidays and an `extra` argument for newly designated dates. |
| Filing deadlines | `adjust_deadline` | Roll a deadline forward past weekends, public holidays, substitute holidays and Labor Day under Article 5 of the Framework Act on National Taxes. |
| Amounts in Korean words | `won_to_korean`, `format_won` | Render `3850000` as `삼백팔십오만 원`, including contract wording such as `금 …원정`. |

This demonstration is for reference and offers no legal or tax advice. Users supply dates and amounts. The package does not supply tax rates or tax-specific filing schedules.

![Example showing deadline adjustment, Korean currency wording and a registration number check](docs/smallbiz-example.png)

## Quick start

```sh
pip install -e ".[dev]"
pytest -q --cov=krsmallbiz
python examples/monthly_checklist.py
```

```python
from datetime import date
from krsmallbiz import adjust_deadline, holidays_of, won_to_korean, validate_brn

adjust_deadline(date(2025, 10, 3)).adjusted  # date(2025, 10, 10)
holidays_of(2027)[date(2027, 5, 3)]  # '노동절 대체공휴일'
won_to_korean(1_234_567, "legal", gold=True)  # '금 일백이십삼만사천오백육십칠원정'
validate_brn("999-12-34561")
```

```sh
pip install -e ".[dev]" && pytest -q
krsmallbiz holiday 2026
krsmallbiz deadline 2025-10-03
krsmallbiz won 3850000 --legal --gold
python examples/monthly_checklist.py
```

## Sources and date coverage

The project checked the source texts on December 28, 2026. See the [statutory excerpts](docs/law_evidence/법령_발췌.md) and [verification record](docs/data_verification.md). Run `python scripts/verify_sources.py` with network access to repeat the checks.

- Public holiday rules come from Articles 2–3 of the Act on Public Holidays and Articles 2–4 of the Regulations on Holidays of Government Offices. National celebration days are listed in Article 2 of the Act on National Celebration Days.
- The public holiday provisions for Labor Day (May 1) took effect on May 1, 2026, under Decree 36290 and Act 21543. For Constitution Day (July 17), they took effect on May 11, 2026, under the supplementary provisions of that decree and Act 21338. Neither was a public holiday immediately before the respective change.
- Substitute holiday rules took effect on November 5, 2013 for Lunar New Year, Chuseok and Children’s Day, August 4, 2021 for March First Movement Day, Liberation Day, National Foundation Day and Hangeul Day, and May 4, 2023 for Buddha’s Birthday and Christmas. The 2026 effective dates above apply to Labor Day and Constitution Day.
- Gregorian dates for lunar holidays match the Korea Astronomy and Space Science Institute (KASI) conversion API for 2021–2030. Annual lists were checked against KASI calendar text files for 2023–2028. The Korea AeroSpace Administration publishes the official calendar information. The project did not obtain the original PDFs or gazette editions.
- The sources for the special holidays of October 2, 2023, October 1, 2024 and January 27, 2025 are Ministry of Personnel Management releases. June 3, 2025 is supported by a Ministry of the Interior and Safety briefing. Regular election dates follow Article 2, item 10-2 of the regulations and Article 34 of the Public Official Election Act. See `data.SPECIAL` for individual sources.
- Deadline adjustments follow Article 5(1) of the Framework Act on National Taxes, in the version effective October 2, 2026. The Korean statutory name for Labor Day changed on November 11, 2025. Article 5(3), concerning outages of the national tax information network, is outside scope. Check the current statutory text before use.
- The default range is 2021–2028. Because official annual calendar information was unavailable for 2029–2030, those years require `projected=True`. Other years raise an error.

## Limitations

- `SPECIAL` includes only designated special holidays and elections with individual sources. Add new dates via `extra=` or update `data.py`. Election dates for 2029–2030 are omitted.
- Cross-checks used KASI calendar text, press releases and legislative history. Entries marked `verified=False` are excluded by default.
- Coverage excludes bank business days, local taxes (Article 24 of the Framework Act on Local Taxes), customs (Article 8 of the Customs Act) and special rules for tax network outages.
- Registration checks validate format and checksum only. The National Tax Service must be consulted to establish registration, suspension or closure. Example numbers are synthetic.
- Korean currency wording supports whole won amounts below 10²⁴.

## Benchmarks and license

The project used the MIT-licensed `holidays` and `korean-lunar-calendar` packages only to compare values. No code was copied. The LGPL package num2words was not used. See the [benchmark notes](docs/benchmark.md).

[MIT License](LICENSE) · [Scope of license](NOTICE) · contact@fieldonelab.com · https://fieldonelab.com

When updating the Korean README, update README.en.md in the same change.
