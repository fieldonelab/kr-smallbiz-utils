import pytest

from krsmallbiz import brn_check_digit, complete_brn, format_brn, validate_brn

FAKE = "999-12-34561"  # 세무서 코드 999(쓰이지 않는 값) + 검증 숫자만 맞춘 가짜


def test_hand_computed_check_digit():
    # 999123456: 9+27+63+1+6+21+4+15+30 = 176, + (6*5)//10 = 3 → 179 → (10 - 9) % 10 = 1
    assert brn_check_digit("999123456") == 1
    assert validate_brn(FAKE)


@pytest.mark.parametrize("s", [FAKE, "9991234561", "999 12 34561", " 999-12-34561 ", "999-1234561"])
def test_valid_formats(s):
    assert validate_brn(s)


@pytest.mark.parametrize("s", ["999-12-34562", "999-12-3456", "99912345612", "abc-de-fghij", "", "999-12-3456a", "９９９-12-34561"])
def test_invalid(s):
    assert not validate_brn(s)


def test_complete_and_format():
    assert complete_brn("999123456") == "9991234561"
    assert format_brn("9991234561") == FAKE
    with pytest.raises(ValueError):
        format_brn("12345")
    with pytest.raises(ValueError):
        brn_check_digit("12345")


def test_every_completed_number_validates():
    for i in range(0, 1_000_000, 7919):
        assert validate_brn(complete_brn(f"{i:09d}"))
