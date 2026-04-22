import pytest

from app.utils.phone import normalize_phone, InvalidPhoneNumberError


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("2125551234", "+12125551234"),
        ("212-555-1234", "+12125551234"),
        ("(212) 555-1234", "+12125551234"),
        ("212.555.1234", "+12125551234"),
        ("+1 212 555 1234", "+12125551234"),
        ("+12125551234", "+12125551234"),
        ("1-212-555-1234", "+12125551234"),
        ("  212-555-1234  ", "+12125551234"),
        ("(9171231234)", "+19171231234"),
        ("9171231234", "+19171231234"),
    ],
)
def test_normalize_phone_valid_formats(raw: str, expected: str):
    assert normalize_phone(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "abc",
        "123",
        "555-1234",
        "00000000000000",
    ],
)
def test_normalize_phone_invalid_formats(raw: str):
    with pytest.raises(InvalidPhoneNumberError):
        normalize_phone(raw)
