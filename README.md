# IBAN Validation API

A FastAPI service that validates International Bank Account Numbers against the ISO 13616 country rules for 64 countries and, where the BBAN encodes it, resolves the bank name and BIC.

```
POST /v1/iban/validate
```

## Request

```json
{ "iban": "DE89 3704 0044 0532 0130 00" }
```

Spaces are ignored and input is case-insensitive.

## Response

```json
{
  "valid": true,
  "iban_normalized": "DE89370400440532013000",
  "country_code": "DE",
  "check_digits": "89",
  "bban": "370400440532013000",
  "bank_name": "Commerzbank",
  "bic": "COBADEFFXXX",
  "error": null
}
```

A well-formed request with an invalid IBAN still returns `200`, with `valid: false` and an `error` code:

| `error` | Meaning |
| :-- | :-- |
| `empty_input` | Blank or whitespace-only input |
| `too_short` | Fewer than 5 characters after normalisation |
| `invalid_country_code` | The first two characters are not letters |
| `unsupported_country` | A valid country code that is not in the ISO 13616 table |
| `invalid_length` | Wrong length for that country |
| `invalid_characters` | Contains characters outside `A–Z0–9` |
| `checksum_invalid` | mod-97 check failed |

A malformed request body returns `400` with a single explanatory message.

## Run locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Interactive docs: <http://127.0.0.1:8000/docs>

## Tests

```bash
pytest
```

The suite covers valid IBANs across DE, GB, FR and others, each individual failure mode, and the bank/BIC lookup.

## Design

| File | Responsibility |
| :-- | :-- |
| `validator.py` | Pure validation — no FastAPI imports, no side effects, returns a `ValidationResult` dataclass |
| `bic_lookup.py` | Bank and BIC table keyed by country and BBAN prefix, longest prefix first |
| `main.py` | HTTP layer: Pydantic models, error mapping, request-shape handler |

The checksum rearranges the IBAN, expands letters to digits (`A=10 … Z=35`) and reduces mod 97 one digit at a time, so no big-integer conversion is needed for any input length.

## Deploy

`render.yaml` describes a Render web service:

```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port $PORT
```
