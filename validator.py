"""Pure IBAN validation logic — no FastAPI imports, no side effects."""

from dataclasses import dataclass
from typing import Optional

from bic_lookup import lookup_bank

# ISO 13616 country length table
COUNTRY_LENGTHS: dict[str, int] = {
    "AL": 28, "AD": 24, "AT": 20, "AZ": 28, "BH": 22, "BE": 16, "BA": 20,
    "BR": 29, "BG": 22, "CR": 22, "HR": 21, "CY": 28, "CZ": 24, "DK": 18,
    "DO": 28, "EE": 20, "FI": 18, "FR": 27, "GE": 22, "DE": 22, "GI": 23,
    "GR": 27, "GT": 28, "HU": 28, "IS": 26, "IE": 22, "IL": 23, "IT": 27,
    "JO": 30, "KZ": 20, "KW": 30, "LV": 21, "LB": 28, "LI": 21, "LT": 20,
    "LU": 20, "MK": 19, "MT": 31, "MR": 27, "MU": 30, "MD": 24, "MC": 27,
    "ME": 22, "NL": 18, "NO": 15, "PK": 24, "PS": 29, "PL": 28, "PT": 25,
    "QA": 29, "RO": 24, "SM": 27, "SA": 24, "RS": 22, "SK": 24, "SI": 19,
    "ES": 24, "SE": 24, "CH": 21, "TN": 24, "TR": 26, "AE": 23, "GB": 22,
    "VG": 24,
}

_IBAN_ALPHANUMERIC = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")


@dataclass
class ValidationResult:
    valid: bool
    iban_normalized: Optional[str]
    country_code: Optional[str]
    check_digits: Optional[str]
    bban: Optional[str]
    bank_name: Optional[str]
    bic: Optional[str]
    error: Optional[str]


def _letters_to_digits(s: str) -> str:
    """Replace each letter with its numeric equivalent (A=10 … Z=35)."""
    return "".join(str(ord(c) - 55) if c.isalpha() else c for c in s)


def _mod97(numeric_str: str) -> int:
    """Compute a large integer string modulo 97 in chunks to avoid int overflow."""
    remainder = 0
    for ch in numeric_str:
        remainder = (remainder * 10 + int(ch)) % 97
    return remainder


def _is_ascii_country_code(value: str) -> bool:
    return len(value) == 2 and all("A" <= ch <= "Z" for ch in value)


def _is_ascii_alphanumeric(value: str) -> bool:
    return all(ch in _IBAN_ALPHANUMERIC for ch in value)


def validate(raw: str) -> ValidationResult:
    """Validate an IBAN string and return a structured result."""

    # ── Step 0: empty / missing input ────────────────────────────────────────
    if not raw or not raw.strip():
        return ValidationResult(
            valid=False,
            iban_normalized=None,
            country_code=None,
            check_digits=None,
            bban=None,
            bank_name=None,
            bic=None,
            error="empty_input",
        )

    # ── Step 1: strip spaces, uppercase ──────────────────────────────────────
    normalized = raw.replace(" ", "").upper()

    if len(normalized) < 5:
        return ValidationResult(
            valid=False,
            iban_normalized=normalized,
            country_code=None,
            check_digits=None,
            bban=None,
            bank_name=None,
            bic=None,
            error="too_short",
        )

    country_code = normalized[:2]
    check_digits = normalized[2:4]
    bban = normalized[4:]

    # ── Step 2a: both characters must be ASCII letters ───────────────────────
    if not _is_ascii_country_code(country_code):
        return ValidationResult(
            valid=False,
            iban_normalized=normalized,
            country_code=country_code,
            check_digits=check_digits,
            bban=bban,
            bank_name=None,
            bic=None,
            error="invalid_country_code",
        )

    # ── Step 2b: supported IBAN country? (unknown alpha codes → unsupported) ─
    if country_code not in COUNTRY_LENGTHS:
        return ValidationResult(
            valid=False,
            iban_normalized=normalized,
            country_code=country_code,
            check_digits=check_digits,
            bban=bban,
            bank_name=None,
            bic=None,
            error="unsupported_country",
        )

    # ── Step 3: length check ──────────────────────────────────────────────────
    expected = COUNTRY_LENGTHS[country_code]
    if len(normalized) != expected:
        return ValidationResult(
            valid=False,
            iban_normalized=normalized,
            country_code=country_code,
            check_digits=check_digits,
            bban=bban,
            bank_name=None,
            bic=None,
            error="invalid_length",
        )

    # ── Step 4: character set check (A-Z, 0-9 only) ──────────────────────────
    if not _is_ascii_alphanumeric(normalized):
        return ValidationResult(
            valid=False,
            iban_normalized=normalized,
            country_code=country_code,
            check_digits=check_digits,
            bban=bban,
            bank_name=None,
            bic=None,
            error="invalid_characters",
        )

    # ── Steps 5-7: ISO 13616 checksum ────────────────────────────────────────
    rearranged = normalized[4:] + normalized[:4]
    numeric_str = _letters_to_digits(rearranged)
    if _mod97(numeric_str) != 1:
        return ValidationResult(
            valid=False,
            iban_normalized=normalized,
            country_code=country_code,
            check_digits=check_digits,
            bban=bban,
            bank_name=None,
            bic=None,
            error="checksum_invalid",
        )

    # ── Valid — do bank lookup ────────────────────────────────────────────────
    bic, bank_name = lookup_bank(country_code, bban)

    return ValidationResult(
        valid=True,
        iban_normalized=normalized,
        country_code=country_code,
        check_digits=check_digits,
        bban=bban,
        bank_name=bank_name,
        bic=bic,
        error=None,
    )
