import phonenumbers


class InvalidPhoneNumberError(ValueError):
    def __init__(self, raw: str):
        super().__init__(f"Invalid phone number: {raw}")
        self.raw = raw


def normalize_phone(raw: str) -> str:
    cleaned = raw.strip()
    if not cleaned:
        raise InvalidPhoneNumberError(raw)

    try:
        parsed = phonenumbers.parse(cleaned, "US")
    except phonenumbers.NumberParseException as exc:
        raise InvalidPhoneNumberError(raw) from exc

    if not phonenumbers.is_possible_number(parsed):
        raise InvalidPhoneNumberError(raw)

    e164 = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    digits_only = e164.lstrip("+")
    if len(digits_only) < 11:
        raise InvalidPhoneNumberError(raw)

    return e164
