# Ukrainian Bank Lookup (NBU `bank.gov.ua`)

A lightweight, zero-dependency Python tool that queries the **National Bank of Ukraine (NBU) Open Data API** (`https://bank.gov.ua/NBU_BankInfo/get_data_branch?json`) live—with **no local bank database stored**—to look up Ukrainian banks by:

- **29-character `UA` IBAN** (validates ISO 13616 Mod 97-10 locally and extracts the 6-digit MFO)
- **6-digit MFO** (`--mfo 305299`)
- **8-digit EDRPOU** (`--edrpou 14360570`)
- **Bank name** (`--name Privat` / `--name "Приват"`)

## Fields Returned

- `name` (`SHORTNAME` / `N_GOL`) and `name_en` (`NAME_E`)
- `mfo` (`MFO`) and head-office `glmfo` (`GLMFO`)
- `edrpou` (`KOD_EDRPOU`)
- `status` (`N_STAN`, e.g., active vs. in liquidation) and `open_date` (`D_OPEN`)
- `city` (`NP`) and `address` (`ADRESS`)

## Quickstart

```bash
# Look up by UA IBAN
PYTHONPATH=src python3 -m ua_bank_lookup UA213223130000026007233566001

# Look up by MFO, EDRPOU, or bank name
PYTHONPATH=src python3 -m ua_bank_lookup --mfo 305299
PYTHONPATH=src python3 -m ua_bank_lookup --edrpou 14360570
PYTHONPATH=src python3 -m ua_bank_lookup --name "Ukrexim" --json
```

### Use as a Python library

```python
from ua_bank_lookup import lookup_by_iban, lookup_by_mfo, lookup_by_edrpou

res = lookup_by_iban("UA213223130000026007233566001")
print(res["mfo"], res["matches"][0]["name_en"])

by_mfo = lookup_by_mfo("305299")
by_edrpou = lookup_by_edrpou("14360570")
```

### Run Tests

```bash
python3 -m unittest discover -s tests -v
```

## License & Legal Notice

- **Code License:** Released under the [Apache-2.0 License](./LICENSE) (see [NOTICE](./NOTICE) for required attribution to Ivan Dmytrenko and this repository).
- **Data Source:** Bank directory records are queried live from the [National Bank of Ukraine Open Data API](https://bank.gov.ua/en/about/open-data) (`bank.gov.ua`). No NBU database is stored or redistributed in this repository.
- **Disclaimer:** Provided for engineering and operational reference only; verify critical payment or regulatory decisions against official NBU publications.

## Related Projects

- [nbu-fx-rates](https://github.com/dmitrenkoivan/nbu-fx-rates) — Live NBU (`bank.gov.ua`) official exchange rates importer (EN/UA)
- [iban-bank-lookup](https://github.com/dmitrenkoivan/iban-bank-lookup) — Multi-country live IBAN bank lookup (OpenIBAN + NBU)
- [iban-validator](https://github.com/dmitrenkoivan/iban-validator) — Offline Python library & CLI for ISO 13616 IBAN validation (91 countries)
- [isin-enricher](https://github.com/dmitrenkoivan/isin-enricher) — Live ISIN enrichment via OpenFIGI & GLEIF APIs
- [isin-validator](https://github.com/dmitrenkoivan/isin-validator) — Offline Python library & CLI for ISO 6166 ISIN validation
