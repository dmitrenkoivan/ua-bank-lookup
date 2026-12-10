# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/ua-bank-lookup)
# SPDX-License-Identifier: Apache-2.0
"""Live Ukrainian bank directory queries against NBU bank.gov.ua (no local DB)."""

from __future__ import annotations

import json
import re
from typing import Any
from urllib.request import Request, urlopen

NBU_BANKS_URL = "https://bank.gov.ua/NBU_BankInfo/get_data_branch?json"
_UA_IBAN_RE = re.compile(r"^UA[0-9]{2}[A-Z0-9]{25}$")


def normalize_iban(raw: str) -> str:
    """Remove whitespace and uppercase a candidate UA IBAN."""
    return "".join(raw.split()).upper()


def is_valid_ua_iban(raw: str) -> bool:
    """Validate a 29-character Ukrainian IBAN (ISO 13616 / Mod 97-10)."""
    iban = normalize_iban(raw)
    if not _UA_IBAN_RE.match(iban):
        return False
    rearranged = f"{iban[4:]}{iban[:4]}"
    numeric = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in rearranged)
    return int(numeric) % 97 == 1


def fetch_nbu_directory(timeout: float = 15.0) -> list[dict[str, Any]]:
    """Fetch the live NBU Banks & Branches JSON directory."""
    req = Request(
        NBU_BANKS_URL,
        headers={"Accept": "application/json", "User-Agent": "ua-bank-lookup/0.1"},
        method="GET",
    )
    with urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not isinstance(data, list):
        raise ValueError("Unexpected NBU BankInfo response format")
    return data


def _format_record(rec: dict[str, Any]) -> dict[str, Any]:
    mfo = str(rec.get("MFO", "")).zfill(6) if rec.get("MFO") is not None else None
    glmfo = str(rec.get("GLMFO", "")).zfill(6) if rec.get("GLMFO") is not None else None
    return {
        "mfo": mfo,
        "glmfo": glmfo,
        "edrpou": rec.get("KOD_EDRPOU"),
        "name": rec.get("SHORTNAME") or rec.get("N_GOL"),
        "full_name": rec.get("N_GOL"),
        "name_en": rec.get("NAME_E"),
        "city": rec.get("NP"),
        "address": rec.get("ADRESS"),
        "status": rec.get("N_STAN"),
        "open_date": rec.get("D_OPEN"),
    }


def lookup_by_mfo(mfo: str, timeout: float = 15.0) -> list[dict[str, Any]]:
    """Find Ukrainian bank records matching a 6-digit MFO."""
    target = mfo.strip().zfill(6)
    records = fetch_nbu_directory(timeout=timeout)
    exact = [
        _format_record(r)
        for r in records
        if str(r.get("MFO", "")).zfill(6) == target
    ]
    if exact:
        return exact
    return [
        _format_record(r)
        for r in records
        if str(r.get("GLMFO", "")).zfill(6) == target
    ]


def lookup_by_edrpou(edrpou: str, timeout: float = 15.0) -> list[dict[str, Any]]:
    """Find Ukrainian bank records matching an 8-digit EDRPOU."""
    target = edrpou.strip().zfill(8)
    records = fetch_nbu_directory(timeout=timeout)
    return [
        _format_record(r)
        for r in records
        if str(r.get("KOD_EDRPOU", "")).strip().zfill(8) == target
    ]


def search_by_name(query: str, timeout: float = 15.0) -> list[dict[str, Any]]:
    """Search Ukrainian bank records by Ukrainian or English name substring."""
    q = query.strip().casefold()
    if not q:
        return []
    records = fetch_nbu_directory(timeout=timeout)
    matches: list[dict[str, Any]] = []
    for r in records:
        haystack = " ".join(
            str(r.get(k) or "") for k in ("SHORTNAME", "N_GOL", "NAME_E")
        ).casefold()
        if q in haystack:
            matches.append(_format_record(r))
    return matches


def lookup_by_iban(raw: str, timeout: float = 15.0) -> dict[str, Any]:
    """Validate a UA IBAN and return matching NBU bank records for its MFO."""
    iban = normalize_iban(raw)
    if not is_valid_ua_iban(iban):
        return {
            "iban": iban,
            "is_valid": False,
            "error": "Invalid 29-character Ukrainian IBAN or Mod 97-10 check digits",
            "matches": [],
        }

    mfo = iban[4:10]
    matches = lookup_by_mfo(mfo, timeout=timeout)
    return {
        "iban": iban,
        "is_valid": True,
        "mfo": mfo,
        "matches": matches,
    }
