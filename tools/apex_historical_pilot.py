#!/usr/bin/env python3
"""Research-only comparison of an exact Core 2 catalog and historical calendar."""
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
import sys

import apex_core2_metadata as core
import apex_foundation_registry as registry

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs/data/historical-2012-calendar.json"
MAX_REFERENCE = 32 * 1024


def validate_reference(reference, schema):
    registry.check(reference, schema)
    if reference["season"] != 2012 or len(reference["rounds"]) != 20:
        raise ValueError("expected 20 rounds in 2012")
    rows = reference["rounds"]
    dates = [date.fromisoformat(x["date"]) for x in rows]
    date.fromisoformat(reference["reviewed_on"])
    if ([x["round"] for x in rows] != list(range(1, 21))
            or len({x["code"] for x in rows}) != 20
            or dates != sorted(set(dates))
            or any(not 1 <= x["winner_laps"] <= 200 for x in rows)):
        raise ValueError("invalid round ordering, code, date or lap count")
    return rows


def audit(report, revision, source_root, reference, schemas):
    rounds = validate_reference(reference, schemas["historical-calendar-reference.v1"])
    if revision != reference["source_revision"]:
        raise ValueError("historical pilot requires reviewed exact Core 2 revision")
    verified = core.verify(report, schemas["core2-metadata.v1"], revision, source_root)
    catalog = report["body"]["catalog"]
    checks = []
    for actual, expected in zip(catalog["circuits"], rounds):
        checks.append({"round": expected["round"], "reference_code": expected["code"],
                       "native_code": actual["code"], "date": expected["date"],
                       "native_laps": actual["laps"], "winner_completed_laps": expected["winner_laps"],
                       "code_matches": actual["code"] == expected["code"],
                       "laps_match": actual["laps"] == expected["winner_laps"]})
    equal = all(x["code_matches"] and x["laps_match"] for x in checks)
    return {"status": "PASS" if equal else "FAIL",
            "scope": "exact source projection and manually recorded historical calendar facts only",
            "revision": revision, "source_bytes_verified": verified["source_bytes_verified"],
            "body_sha256": verified["body_sha256"], "reference_sha256": core.digest(reference),
            "source_url": reference["source_url"], "reference_kind": reference["source_kind"],
            "reference_live_verified": False,
            "counts": verified["counts"], "rounds_matching": sum(x["code_matches"] and x["laps_match"] for x in checks),
            "rounds": checks, "roster_historical_verified": False,
            "scheduled_laps_verified": False, "host_country_verified": False,
            "rights_state": "UNVERIFIED", "usage": "RESEARCH_ONLY",
            "adoption_status": "BLOCKED", "adoption_reasons": ["RIGHTS_UNVERIFIED","NATIVE_ACCEPTANCE_NOT_RUN"],
            "persistent_identity_mapped": False, "content_imported": False,
            "native_runtime_verified": False, "runtime_applied": False,
            "execution_authorized": False, "release_authorized": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    p.add_argument("--revision", required=True)
    p.add_argument("--source-root", type=Path, required=True)
    args = p.parse_args(argv)
    try:
        _, schemas = registry.load_registry()
        reference = core.parse(core.load_bytes(REFERENCE, MAX_REFERENCE))
        report = core.parse(core.load_bytes(args.report, core.MAX_REPORT))
        result = audit(report, args.revision, args.source_root, reference, schemas)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "PASS" else 1
    except (ValueError, TypeError, KeyError, OSError, UnicodeError, subprocess.SubprocessError, RecursionError) as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"execution_authorized":False,
                          "release_authorized":False}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
