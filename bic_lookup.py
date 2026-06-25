# BIC-to-bank-name mapping keyed by BBAN prefix (first 8 chars of IBAN after country+check digits).
# Each entry: (bic, bank_name). Lookup is longest-prefix-first within a country block.

from typing import Optional

# Structure: country_code -> list of (bban_prefix, bic, bank_name), longest prefix first.
_BIC_TABLE: dict[str, list[tuple[str, str, str]]] = {
    "DE": [
        ("37040044", "COBADEFFXXX", "Commerzbank"),
        ("50040000", "COBADEFFXXX", "Commerzbank"),
        ("20040000", "COBADEFFXXX", "Commerzbank"),
        ("37020090", "DEUTDEDB",    "Deutsche Bank"),
        ("50070010", "DEUTDEDB",    "Deutsche Bank"),
        ("20070000", "DEUTDEDB",    "Deutsche Bank"),
        ("70070010", "DEUTDEDB",    "Deutsche Bank"),
        ("10070000", "DEUTDEDB",    "Deutsche Bank"),
        ("30070010", "DEUTDEDB",    "Deutsche Bank"),
        ("20050550", "HAMSDE22",    "Hamburger Sparkasse"),
        ("25050180", "NOLADE21",    "Norddeutsche Landesbank"),
        ("10050000", "BELADEBE",    "Berliner Sparkasse"),
        ("43060967", "GENODEM1GLS", "GLS Gemeinschaftsbank"),
        ("50010517", "INGDDEFF",    "ING-DiBa"),
        ("50060400", "DAAEDED1",    "Deutsche Apotheker- und Ärztebank"),
        ("20080000", "DRESDEFF",    "Commerzbank (ex-Dresdner)"),
        ("37080040", "DRESDEFF",    "Commerzbank (ex-Dresdner)"),
        ("70080000", "DRESDEFF",    "Commerzbank (ex-Dresdner)"),
        ("10080000", "DRESDEFF",    "Commerzbank (ex-Dresdner)"),
        ("30080000", "DRESDEFF",    "Commerzbank (ex-Dresdner)"),
        ("50080000", "DRESDEFF",    "Commerzbank (ex-Dresdner)"),
        ("10010010", "PBNKDEFF",    "Postbank"),
        ("20010020", "PBNKDEFF",    "Postbank"),
        ("44010046", "PBNKDEFF",    "Postbank"),
        ("67010111", "SSKMDEMM",    "Stadtsparkasse München"),
        ("70150000", "SSKMDEMMXXX", "Stadtsparkasse München"),
    ],
    "NL": [
        ("ABNA", "ABNANL2A",  "ABN AMRO"),
        ("INGB", "INGBNL2A",  "ING"),
        ("RABO", "RABONL2U",  "Rabobank"),
        ("TRIO", "TRIONL2U",  "Triodos Bank"),
        ("SNSB", "SNSBNL2A",  "SNS Bank"),
        ("KNAB", "KNABNL2H",  "Knab"),
        ("BUNQ", "BUNQNL2A",  "bunq"),
        ("ASNB", "ASNBNL21",  "ASN Bank"),
        ("RBRB", "RBRBNL21",  "RegioBank"),
    ],
    "FR": [
        ("30006", "BNPAFRPP",  "BNP Paribas"),
        ("30004", "BNPAFRPP",  "BNP Paribas"),
        ("30002", "CRLYFRPP",  "Crédit Lyonnais (LCL)"),
        ("30003", "SOGEFRPP",  "Société Générale"),
        ("30056", "CMCIFRPP",  "CIC"),
        ("15589", "CMCIFRPP",  "CIC"),
        ("17569", "CEPAFRPP",  "Caisse d'Épargne"),
        ("30027", "CEPAFRPP",  "Caisse d'Épargne"),
        ("13106", "AGRIFRPP",  "Crédit Agricole"),
        ("11706", "AGRIFRPP",  "Crédit Agricole"),
        ("18206", "AGRIFRPP",  "Crédit Agricole"),
        ("10278", "CCBPFRPP",  "Banque Populaire"),
        ("42559", "BOUSFRPP",  "Boursorama Banque"),
        ("20041", "CCFRFRPP",  "HSBC France"),
        ("30076", "BRED",       "BRED Banque Populaire"),
    ],
    "GB": [
        ("NWBK", "NWBKGB2L", "NatWest"),
        ("BARC", "BARCGB22", "Barclays"),
        ("HSBC", "HBUKGB4B", "HSBC UK"),
        ("LLOY", "LLOYGB2L", "Lloyds Bank"),
        ("SORT", "SRLGGB2L", "Santander UK"),
        ("MONZ", "MONZGB2L", "Monzo"),
        ("REVO", "REVOGB21", "Revolut"),
        ("STAR", "STBKGB2L", "Starling Bank"),
        ("HLFX", "HLFXGB21", "Halifax"),
        ("MIDL", "MIDLGB22", "HSBC (ex-Midland)"),
        ("RBOS", "RBOSGB2L", "Royal Bank of Scotland"),
        ("CITI", "CITIGB2L", "Citibank UK"),
        ("DEUT", "DEUTGB2L", "Deutsche Bank UK"),
        ("ULSB", "ULSBGB2B", "Ulster Bank"),
        ("INVE", "INVEGB2L", "Investec"),
    ],
    "ES": [
        ("0049", "BSCHESMM", "Banco Santander"),
        ("0075", "BBVAESBB", "BBVA"),
        ("2100", "CAIXESBB", "CaixaBank"),
        ("0182", "BBVAESBB", "BBVA"),
        ("1465", "INGDESMM", "ING España"),
        ("0081", "BSABESBB", "Sabadell"),
        ("0128", "BKBKESMM", "Bankinter"),
        ("2038", "CAHMESM1", "CaixaBank (ex-Bankia)"),
        ("0019", "DEUTESBB", "Deutsche Bank España"),
        ("0234", "TRIOES2B", "Triodos Bank España"),
        ("1000", "CASDESBB", "Banco Popular (Santander)"),
    ],
    "IT": [
        ("0200", "UNCRITMM",  "UniCredit"),
        ("0306", "BCITITMM",  "Banca Intesa (Intesa Sanpaolo)"),
        ("0760", "BPMOIT22",  "Banco BPM"),
        ("0103", "MPSITMM",   "Monte dei Paschi di Siena"),
        ("0342", "BPKIITMM",  "Banca Popolare di Milano"),
        ("0868", "BNLIITRR",  "BNL (BNP Paribas Italy)"),
        ("0503", "CRPPIT2P",  "Cassa di Risparmio di Parma"),
        ("0301", "ICRAITRRBT","Cassa di Risparmio di Torino"),
        ("1030", "INGBITMMXXX","ING Bank Italy"),
        ("0200", "UNCRITMM",  "UniCredit"),
    ],
    "BE": [
        ("539", "NICA",      "AXA Bank"),
        ("068", "GKCC",      "Belfius"),
        ("000", "GEBABEBB",  "BNP Paribas Fortis"),
        ("001", "GEBABEBB",  "BNP Paribas Fortis"),
        ("002", "GEBABEBB",  "BNP Paribas Fortis"),
        ("310", "BBRU",      "ING Belgium"),
        ("311", "BBRUBEBB",  "ING Belgium"),
        ("363", "NICA",      "Nagelmackers"),
        ("775", "KREDBEBB",  "KBC"),
        ("734", "AXABBE22",  "Argenta"),
        ("979", "TRIOBEBB",  "Triodos Bank Belgium"),
        ("523", "CPHA",      "Bpost Bank"),
    ],
    "CH": [
        ("00762", "UBSWCHZH80A", "UBS"),
        ("00230", "UBSWCHZH80A", "UBS"),
        ("00234", "CRESCHZZ",    "Credit Suisse"),
        ("00835", "BCGECHGG",    "Banque Cantonale de Genève"),
        ("00773", "ZKBKCHZZ",    "Zürcher Kantonalbank"),
        ("00256", "ZKBKCHZZ",    "Zürcher Kantonalbank"),
        ("00614", "POFICHBE",    "PostFinance"),
        ("09000", "POFICHBE",    "PostFinance"),
        ("06300", "RAIFCH22",    "Raiffeisen Switzerland"),
        ("00292", "BSLJCH22",    "Banque Cantonale du Jura"),
        ("00174", "LUKBCH2260A", "Luzerner Kantonalbank"),
    ],
}

# For NL IBANs the BBAN starts with the 4-letter bank code; for others numeric prefixes.
_NL_ALPHA_MATCH = True


def lookup_bank(country_code: str, bban: str) -> tuple[Optional[str], Optional[str]]:
    """Return (bic, bank_name) for the given country and BBAN, or (None, None) if unknown."""
    entries = _BIC_TABLE.get(country_code)
    if not entries:
        return None, None

    for prefix, bic, bank_name in entries:
        if bban.startswith(prefix):
            return bic, bank_name

    return None, None
