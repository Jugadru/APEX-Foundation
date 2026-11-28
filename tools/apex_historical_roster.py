#!/usr/bin/env python3
"""Read-only research identity reconciliation for the 2012 opening roster."""
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
import sys

import apex_core2_metadata as core
import apex_foundation_registry as registry

REFERENCE = Path(__file__).resolve().parents[1] / "docs/data/historical-2012-roster.json"
MAX_REFERENCE = 32 * 1024


def validate_reference(ref, schema):
    registry.check(ref, schema)
    date.fromisoformat(ref["reviewed_on"])
    if ref["season"] != 2012 or len(ref["teams"]) != 12 or len(ref["source_urls"]) != 4:
        raise ValueError("invalid historical scope")
    team_ids, team_names, official_names = set(), set(), set()
    driver_ids, driver_names, codes = set(), set(), set()
    driver_teams = {}
    for team in ref["teams"]:
        name = core.name(team["native_name"])
        official = core.name(team["reference_name"])
        if (team["id"] in team_ids or name in team_names or official in official_names
                or len(team["drivers"]) != 2):
            raise ValueError("duplicate team or wrong opening slot count")
        team_ids.add(team["id"]); team_names.add(name); official_names.add(official)
        for driver in team["drivers"]:
            label = core.name(driver["native_name"])
            if driver["id"] in driver_ids or label in driver_names or driver["reference_code"] in codes:
                raise ValueError("duplicate driver identity or code")
            driver_ids.add(driver["id"]); driver_names.add(label); codes.add(driver["reference_code"])
            driver_teams[driver["id"]] = team["id"]
    if len(ref["additional_participants"]) != 1:
        raise ValueError("expected one separately observed additional participant")
    for row in ref["additional_participants"]:
        label = core.name(row["name"])
        if (row["id"] in driver_ids or label in driver_names or row["reference_code"] in codes
                or row["team_id"] not in team_ids
                or driver_teams.get(row["replaces_driver_id"]) != row["team_id"]
                or not 2 <= row["observed_round"] <= 20):
            raise ValueError("invalid additional participant relationship")
    return ref["teams"]


def audit(report, revision, source_root, ref, schemas):
    teams = validate_reference(ref, schemas["historical-roster-reference.v1"])
    if revision != ref["source_revision"]:
        raise ValueError("unreviewed Core 2 revision")
    verified = core.verify(report, schemas["core2-metadata.v1"], revision, source_root)
    catalog = report["body"]["catalog"]
    by_name = {x["native_name"]:x for x in teams}
    native_teams = {x["index"]:x["name"] for x in catalog["teams"]}
    team_rows, driver_rows = [], []
    for index, name in sorted(native_teams.items()):
        expected = by_name.get(name)
        team_rows.append({"native_index":index,"native_name":name,
                          "historical_id":expected["id"] if expected else None})
    for row in catalog["drivers"]:
        team = by_name.get(native_teams[row["team_index"]])
        candidates = {x["native_name"]:x for x in team["drivers"]} if team else {}
        expected = candidates.get(row["name"])
        driver_rows.append({"native_team_index":row["team_index"],"native_slot":row["slot"],
                            "native_name":row["name"],"historical_id":expected["id"] if expected else None,
                            "reference_code":expected["reference_code"] if expected else None})
    team_matches = sum(x["historical_id"] is not None for x in team_rows)
    driver_matches = sum(x["historical_id"] is not None for x in driver_rows)
    equal = (team_matches == 12 and driver_matches == 24
             and len({x["historical_id"] for x in team_rows}) == 12
             and len({x["historical_id"] for x in driver_rows}) == 24)
    return {"status":"PASS" if equal else "FAIL",
            "scope":"exact source projection against manually reviewed opening qualifying identities only",
            "revision":revision,"source_bytes_verified":verified["source_bytes_verified"],
            "body_sha256":verified["body_sha256"],"reference_sha256":core.digest(ref),
            "opening_scope":ref["opening_scope"],"teams_matching":team_matches,
            "opening_drivers_matching":driver_matches,"teams":team_rows,"drivers":driver_rows,
            "additional_participants":ref["additional_participants"],
            "reference_participant_count":25,"reference_live_verified":False,
            "full_season_roster_verified":False,"research_identity_mapped":equal,
            "persistent_native_identity_mapped":False,"rights_state":"UNVERIFIED","usage":"RESEARCH_ONLY",
            "adoption_status":"BLOCKED","content_imported":False,"runtime_applied":False,
            "native_runtime_verified":False,"execution_authorized":False,"release_authorized":False}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report",type=Path)
    p.add_argument("--revision",required=True)
    p.add_argument("--source-root",type=Path,required=True)
    args=p.parse_args(argv)
    try:
        _,schemas=registry.load_registry()
        ref=core.parse(core.load_bytes(REFERENCE,MAX_REFERENCE))
        report=core.parse(core.load_bytes(args.report,core.MAX_REPORT))
        result=audit(report,args.revision,args.source_root,ref,schemas)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result["status"]=="PASS" else 1
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,subprocess.SubprocessError,RecursionError) as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"execution_authorized":False,
                          "release_authorized":False}),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
