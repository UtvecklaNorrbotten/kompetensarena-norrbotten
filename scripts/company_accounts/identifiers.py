"""Validation for Swedish legal-entity identifiers."""
import re


def legal_org_number(value):
    """Return a checksummed Swedish organisation number, excluding person IDs."""
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]{6}-?[0-9]{4}', value.strip()):
        return None
    digits = value.strip().replace('-', '')
    if digits[2] < '2':
        return None
    checksum = sum(sum(divmod(int(digit) * (2 if index % 2 == 0 else 1), 10))
                   for index, digit in enumerate(digits))
    return digits if checksum % 10 == 0 else None
