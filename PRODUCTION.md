# Production Notes

## Phone Validation

The phone normalization in `backend/app/utils/phone.py` currently uses `phonenumbers.is_possible_number()` which only validates digit count and format. This was chosen for MVP because `is_valid_number()` rejects numbers with uncommon but real exchange codes (e.g. 917-123-1234).

Before going to production, switch back to `is_valid_number()` to enforce stricter validation against the actual North American Numbering Plan. This prevents users from entering structurally correct but non-existent phone numbers.
