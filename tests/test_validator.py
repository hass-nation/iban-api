"""Pytest tests for the IBAN validator — covers all spec-required cases."""

import sys
import os

# Allow imports from the package root when pytest is run from tests/ or root.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from validator import validate


# ── Valid IBANs ───────────────────────────────────────────────────────────────

class TestValidIBANs:
    def test_de_commerzbank(self):
        r = validate("DE89 3704 0044 0532 0130 00")
        assert r.valid is True
        assert r.iban_normalized == "DE89370400440532013000"
        assert r.country_code == "DE"
        assert r.check_digits == "89"
        assert r.bban == "370400440532013000"
        assert r.error is None
        # Commerzbank prefix 37040044
        assert r.bic == "COBADEFFXXX"
        assert r.bank_name == "Commerzbank"

    def test_gb_natwest(self):
        r = validate("GB29NWBK60161331926819")
        assert r.valid is True
        assert r.iban_normalized == "GB29NWBK60161331926819"
        assert r.country_code == "GB"
        assert r.check_digits == "29"
        assert r.bban == "NWBK60161331926819"
        assert r.error is None
        assert r.bic == "NWBKGB2L"
        assert r.bank_name == "NatWest"

    def test_fr(self):
        r = validate("FR7630006000011234567890189")
        assert r.valid is True
        assert r.iban_normalized == "FR7630006000011234567890189"
        assert r.country_code == "FR"
        assert r.check_digits == "76"
        assert r.error is None

    def test_nl_abn_amro(self):
        r = validate("NL91ABNA0417164300")
        assert r.valid is True
        assert r.iban_normalized == "NL91ABNA0417164300"
        assert r.country_code == "NL"
        assert r.check_digits == "91"
        assert r.bban == "ABNA0417164300"
        assert r.error is None
        assert r.bic == "ABNANL2A"
        assert r.bank_name == "ABN AMRO"

    def test_ch(self):
        r = validate("CH9300762011623852957")
        assert r.valid is True
        assert r.iban_normalized == "CH9300762011623852957"
        assert r.country_code == "CH"
        assert r.check_digits == "93"
        assert r.error is None

    def test_spaces_stripped(self):
        r = validate("DE89 3704 0044 0532 0130 00")
        assert r.valid is True
        assert r.iban_normalized == "DE89370400440532013000"

    def test_all_whitespace_stripped(self):
        r = validate("DE89\t3704\n0044 0532\r0130 00")
        assert r.valid is True
        assert r.iban_normalized == "DE89370400440532013000"

    def test_lowercase_normalised(self):
        r = validate("de89370400440532013000")
        assert r.valid is True
        assert r.iban_normalized == "DE89370400440532013000"


# ── Invalid IBANs ─────────────────────────────────────────────────────────────

class TestInvalidIBANs:
    def test_empty_string(self):
        r = validate("")
        assert r.valid is False
        assert r.error == "empty_input"
        assert r.iban_normalized is None

    def test_whitespace_only(self):
        r = validate("   ")
        assert r.valid is False
        assert r.error == "empty_input"

    def test_too_short(self):
        r = validate("DE")
        assert r.valid is False
        assert r.error == "too_short"

    def test_too_short_four_chars(self):
        r = validate("DE89")
        assert r.valid is False
        assert r.error == "too_short"

    def test_unsupported_country(self):
        r = validate("XX89370400440532013000")
        assert r.valid is False
        assert r.error == "unsupported_country"

    def test_invalid_country_code_digits(self):
        # Country code starts with digits — not a valid ISO code
        r = validate("1289370400440532013000")
        assert r.valid is False
        assert r.error == "invalid_country_code"

    def test_invalid_length_too_short(self):
        # DE expects 22 chars; supply 21
        r = validate("DE8937040044053201300")
        assert r.valid is False
        assert r.error == "invalid_length"

    def test_invalid_length_too_long(self):
        r = validate("DE893704004405320130001")
        assert r.valid is False
        assert r.error == "invalid_length"

    def test_invalid_characters(self):
        r = validate("DE89370400440532013@00")
        assert r.valid is False
        assert r.error == "invalid_characters"

    def test_non_ascii_country_code_rejected(self):
        r = validate("DÉ89370400440532013000")
        assert r.valid is False
        assert r.error == "invalid_country_code"

    def test_non_ascii_body_characters_rejected(self):
        r = validate("DE8937040044053201300０")
        assert r.valid is False
        assert r.error == "invalid_characters"

    def test_checksum_invalid(self):
        r = validate("DE00370400440532013000")
        assert r.valid is False
        assert r.error == "checksum_invalid"
        # Structural fields should still be populated
        assert r.iban_normalized == "DE00370400440532013000"
        assert r.country_code == "DE"
        assert r.check_digits == "00"
        assert r.bban == "370400440532013000"
        assert r.bank_name is None
        assert r.bic is None


# ── Internal helpers ──────────────────────────────────────────────────────────

class TestInternals:
    def test_letters_to_digits(self):
        from validator import _letters_to_digits
        assert _letters_to_digits("A") == "10"
        assert _letters_to_digits("Z") == "35"
        assert _letters_to_digits("GB") == "1611"

    def test_mod97_known(self):
        from validator import _mod97
        # 3214282912345698765432161182 mod 97 = 1 (from GB29NWBK example)
        numeric = "321428291234569876543216118229"
        # We don't hard-code the exact string; just ensure the full GB IBAN gives 1
        from validator import _letters_to_digits
        rearranged = "NWBK60161331926819" + "GB29"
        assert _mod97(_letters_to_digits(rearranged)) == 1

    def test_no_bank_for_unknown_prefix(self):
        from bic_lookup import lookup_bank
        bic, name = lookup_bank("DE", "99999999999999999999")
        assert bic is None
        assert name is None

    def test_bank_lookup_nl(self):
        from bic_lookup import lookup_bank
        bic, name = lookup_bank("NL", "ABNA0417164300")
        assert bic == "ABNANL2A"
        assert name == "ABN AMRO"


# ── HTTP layer (FastAPI TestClient) ──────────────────────────────────────────

class TestHTTPLayer:
    @pytest.fixture(autouse=True)
    def client(self):
        from fastapi.testclient import TestClient
        from main import app
        self.client = TestClient(app)

    def test_valid_iban_returns_200(self):
        resp = self.client.post(
            "/v1/iban/validate",
            json={"iban": "DE89370400440532013000"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["valid"] is True
        assert body["error"] is None

    def test_invalid_iban_still_returns_200(self):
        resp = self.client.post(
            "/v1/iban/validate",
            json={"iban": "DE00370400440532013000"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["valid"] is False
        assert body["error"] == "checksum_invalid"

    def test_missing_iban_field_returns_400(self):
        resp = self.client.post(
            "/v1/iban/validate",
            json={"foo": "bar"},
        )
        assert resp.status_code == 400

    def test_response_shape(self):
        resp = self.client.post(
            "/v1/iban/validate",
            json={"iban": "GB29NWBK60161331926819"},
        )
        body = resp.json()
        expected_keys = {
            "valid", "iban_normalized", "country_code", "check_digits",
            "bban", "bank_name", "bic", "error",
        }
        assert expected_keys == set(body.keys())
