from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator
from typing import Optional

from validator import validate

app = FastAPI(title="IBAN Validation API", version="1.0.0")


class IBANRequest(BaseModel):
    iban: str

    @field_validator("iban")
    @classmethod
    def must_be_string(cls, v: str) -> str:
        return v


class IBANResponse(BaseModel):
    valid: bool
    iban_normalized: Optional[str]
    country_code: Optional[str]
    check_digits: Optional[str]
    bban: Optional[str]
    bank_name: Optional[str]
    bic: Optional[str]
    error: Optional[str]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/iban/validate", response_model=IBANResponse)
def validate_iban(body: IBANRequest) -> IBANResponse:
    result = validate(body.iban)
    return IBANResponse(
        valid=result.valid,
        iban_normalized=result.iban_normalized,
        country_code=result.country_code,
        check_digits=result.check_digits,
        bban=result.bban,
        bank_name=result.bank_name,
        bic=result.bic,
        error=result.error,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={"detail": "Request body must be JSON with an 'iban' string field."},
    )
