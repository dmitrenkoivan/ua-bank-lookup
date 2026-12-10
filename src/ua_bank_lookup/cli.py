# Copyright (c) 2026 Ivan Dmytrenko (https://github.com/dmitrenkoivan/ua-bank-lookup)
# SPDX-License-Identifier: Apache-2.0
"""CLI for live Ukrainian bank lookup via NBU bank.gov.ua."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from .lookup import lookup_by_edrpou, lookup_by_iban, lookup_by_mfo, search_by_name


def _print_records(records: list[dict]) -> None:
    if not records:
        print("  No matching bank records found.")
        return
    for rec in records[:10]:
        print(
            f"  - {rec.get('name') or '-'} | MFO: {rec.get('mfo')} "
            f"| EDRPOU: {rec.get('edrpou') or '-'} | Status: {rec.get('status') or '-'}"
        )
        if rec.get("name_en"):
            print(f"    English: {rec['name_en']}")
        if rec.get("city") or rec.get("address"):
            print(f"    Address: {rec.get('city') or ''}, {rec.get('address') or ''}".strip(", "))
    if len(records) > 10:
        print(f"  ... ({len(records) - 10} more records; use --json to view all)")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ua-bank-lookup",
        description="Look up Ukrainian banks live via NBU (bank.gov.ua) by IBAN, MFO, EDRPOU, or name.",
    )
    parser.add_argument("iban", nargs="?", help="29-character UA IBAN")
    parser.add_argument("--mfo", help="6-digit MFO bank code")
    parser.add_argument("--edrpou", help="8-digit EDRPOU legal entity code")
    parser.add_argument("--name", help="Bank name substring (Ukrainian or English)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")
    parser.add_argument("--timeout", type=float, default=15.0, help="HTTP timeout in seconds")
    args = parser.parse_args(argv)

    if not any((args.iban, args.mfo, args.edrpou, args.name)):
        parser.print_help(sys.stderr)
        return 2

    if args.iban:
        res = lookup_by_iban(args.iban, timeout=args.timeout)
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"=== {res['iban']} ({'VALID' if res['is_valid'] else 'INVALID'}) ===")
            if not res["is_valid"]:
                print(f"  Error: {res['error']}")
            else:
                print(f"  MFO: {res['mfo']}")
                _print_records(res["matches"])
        return 0 if res["is_valid"] else 1

    if args.mfo:
        records = lookup_by_mfo(args.mfo, timeout=args.timeout)
    elif args.edrpou:
        records = lookup_by_edrpou(args.edrpou, timeout=args.timeout)
    else:
        records = search_by_name(args.name, timeout=args.timeout)

    if args.as_json:
        print(json.dumps(records, indent=2, ensure_ascii=False))
    else:
        _print_records(records)
    return 0
