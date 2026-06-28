# IBAN Validation API

FastAPI service for validating International Bank Account Numbers (IBANs). It normalizes input, checks country length rules, verifies the ISO 13616 mod-97 checksum, and returns optional bank metadata for known BIC prefixes.

## API

### `POST /v1/iban/validate`

Request:

```json
{
  "iban": "GB29NWBK60161331926819"
}
```

Response:

```json
{
  "valid": true,
  "iban_normalized": "GB29NWBK60161331926819",
  "country_code": "GB",
  "check_digits": "29",
  "bban": "NWBK60161331926819",
  "bank_name": "NatWest",
  "bic": "NWBKGB2L",
  "error": null
}
```

Invalid IBANs still return `200` with `valid: false` and a machine-readable `error` code. Malformed request bodies return `400`.

### `GET /health`

Returns `{"status": "ok"}` for uptime checks.

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API docs.

## Test

```bash
python -m pytest
```

## Deploy

The repository includes `render.yaml` for Render. The service starts with:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```
