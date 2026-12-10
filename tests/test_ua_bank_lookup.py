# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/ua-bank-lookup)
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for Ukrainian bank lookup via mocked NBU bank.gov.ua data."""

from __future__ import annotations

import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ua_bank_lookup import (
    is_valid_ua_iban,
    lookup_by_edrpou,
    lookup_by_iban,
    lookup_by_mfo,
    search_by_name,
)
from ua_bank_lookup.cli import main

MOCK_NBU_DIRECTORY = [
    {
        "GLMFO": 322313,
        "MFO": "322313",
        "SHORTNAME": 'АТ "УКРЕКСІМБАНК"',
        "N_GOL": 'Акціонерне товариство "Державний експортно-імпортний банк України"',
        "NAME_E": "JSC Ukreximbank",
        "KOD_EDRPOU": "00032112",
        "NP": "Київ",
        "ADRESS": "вул. Антоновича, 127",
        "N_STAN": "Нормальний",
        "D_OPEN": "23.01.1992",
    },
    {
        "GLMFO": 305299,
        "MFO": "305299",
        "SHORTNAME": 'АТ КБ "ПРИВАТБАНК"',
        "N_GOL": 'Акціонерне товариство Комерційний банк "ПриватБанк"',
        "NAME_E": "JSC CB PrivatBank",
        "KOD_EDRPOU": "14360570",
        "NP": "Київ",
        "ADRESS": "вул. Грушевського, 1Д",
        "N_STAN": "Нормальний",
        "D_OPEN": "19.03.1992",
    },
]


class TestUaBankLookup(unittest.TestCase):
    def test_invalid_ua_iban_skips_network(self) -> None:
        with patch("ua_bank_lookup.lookup.fetch_nbu_directory") as mock_fetch:
            res = lookup_by_iban("DE89370400440532013000")
        self.assertFalse(res["is_valid"])
        mock_fetch.assert_not_called()
        self.assertTrue(is_valid_ua_iban("UA213223130000026007233566001"))

    def test_lookup_by_iban_mfo_edrpou_and_name(self) -> None:
        with patch("ua_bank_lookup.lookup.fetch_nbu_directory", return_value=MOCK_NBU_DIRECTORY):
            iban_res = lookup_by_iban("UA21 322313 0000026007233566001")
            mfo_res = lookup_by_mfo("305299")
            edrpou_res = lookup_by_edrpou("14360570")
            name_res = search_by_name("Ukrexim")

        self.assertTrue(iban_res["is_valid"])
        self.assertEqual(iban_res["mfo"], "322313")
        self.assertEqual(iban_res["matches"][0]["edrpou"], "00032112")
        self.assertEqual(mfo_res[0]["name_en"], "JSC CB PrivatBank")
        self.assertEqual(edrpou_res[0]["mfo"], "305299")
        self.assertEqual(name_res[0]["mfo"], "322313")

    def test_cli_json_by_mfo(self) -> None:
        stdout = io.StringIO()
        with patch("ua_bank_lookup.lookup.fetch_nbu_directory", return_value=MOCK_NBU_DIRECTORY), patch(
            "sys.stdout", stdout
        ):
            code = main(["--mfo", "305299", "--json"])
        self.assertEqual(code, 0)
        parsed = json.loads(stdout.getvalue())
        self.assertEqual(parsed[0]["edrpou"], "14360570")


if __name__ == "__main__":
    unittest.main()
