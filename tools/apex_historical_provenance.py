#!/usr/bin/env python3
"""Audit historical reference lineage without granting rights or native authority."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import apex_core2_metadata as core
import apex_foundation_registry as registry
import apex_historical_pilot as calendar
import apex_historical_roster as roster

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/data/historical-provenance.json"
SCOPES = {
    "CALENDAR": ("docs/data/historical-2012-calendar.json", calendar),
    "ROSTER": ("docs/data/historical-2012-roster.json", roster),
}
REASONS = {"RIGHTS_UNVERIFIED", "PUBLIC_DISTRIBUTION_NOT_APPROVED", "NATIVE_ACCEPTANCE_NOT_RUN"}


def blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def verify_manifest(manifest, schemas, root=ROOT):
    registry.check(manifest, schemas["historical-provenance.v1"])
    date.fromisoformat(manifest["reviewed_on"])
    entries = manifest["entries"]
    if (len(entries) != 2 or {x["scope"] for x in entries} != set(SCOPES)
            or set(manifest["blocked_reasons"]) != REASONS):
        raise ValueError("incomplete scope or negative gate coverage")
    loaded = {}
    for entry in entries:
        scope = entry["scope"]
        expected, module = SCOPES[scope]
        if entry["reference_path"] != expected:
            raise ValueError("reference path mismatch")
        path = root / expected
        if any(x.is_symlink() for x in (path.parent, path.parent.parent)):
            raise ValueError("symlink reference directory")
        raw = core.load_bytes(path, module.MAX_REFERENCE)
        if blob_sha(raw) != entry["reference_git_blob"]:
            raise ValueError("reference Git blob digest mismatch")
        ref = core.parse(raw)
        module.validate_reference(ref, schemas[
            "historical-calendar-reference.v1" if scope=="CALENDAR" else "historical-roster-reference.v1"])
        urls = [ref["source_url"]] if scope=="CALENDAR" else ref["source_urls"]
        if (entry["source_urls"] != urls or ref["source_revision"] != manifest["source_revision"]
                or ref["reviewed_on"] != manifest["reviewed_on"]
                or ref["rights_state"] != entry["rights_state"] or ref["usage"] != entry["usage"]):
            raise ValueError("reference provenance mismatch")
        loaded[scope] = (entry, ref)
    return loaded


def audit(manifest, report, revision, source_root, schemas, root=ROOT):
    refs = verify_manifest(manifest, schemas, root)
    if revision != manifest["source_revision"]:
        raise ValueError("unreviewed consumer revision")
    results = []
    body_hashes = set()
    for scope in SCOPES:
        entry, ref = refs[scope]
        outcome = SCOPES[scope][1].audit(report, revision, source_root, ref, schemas)
        if (outcome["status"] != "PASS" or outcome["source_bytes_verified"] is not True
                or outcome["revision"] != revision or outcome["reference_sha256"] != core.digest(ref)
                or outcome["rights_state"] != "UNVERIFIED" or outcome["adoption_status"] != "BLOCKED"
                or outcome["execution_authorized"] is not False or outcome["release_authorized"] is not False):
            raise ValueError("underlying audit or negative gate mismatch: "+scope)
        body_hashes.add(outcome["body_sha256"])
        results.append({"scope":scope,"status":"PASS","reference_git_blob":entry["reference_git_blob"],
                        "reference_sha256":outcome["reference_sha256"],"source_urls":entry["source_urls"],
                        "rights_state":"UNVERIFIED","distribution":"BLOCKED","runtime_adoption":"BLOCKED"})
    if len(body_hashes) != 1:
        raise ValueError("consumer report mismatch between scopes")
    return {"status":"PASS","scope":"historical reference lineage and enforced negative gate only",
            "revision":revision,"manifest_sha256":core.digest(manifest),"entries":results,
            "source_bytes_verified":True,"source_policy_url":manifest["policy_url"],
            "reference_live_verified":False,"legal_clearance_verified":False,
            "rights_state":"UNVERIFIED","distribution_status":"BLOCKED","adoption_status":"BLOCKED",
            "blocked_reasons":sorted(REASONS),"content_imported":False,"runtime_applied":False,
            "execution_authorized":False,"release_authorized":False}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report",type=Path)
    p.add_argument("--revision",required=True)
    p.add_argument("--source-root",type=Path,required=True)
    args=p.parse_args(argv)
    try:
        _,schemas=registry.load_registry()
        manifest=core.parse(core.load_bytes(MANIFEST,32*1024))
        report=core.parse(core.load_bytes(args.report,core.MAX_REPORT))
        print(json.dumps(audit(manifest,report,args.revision,args.source_root,schemas),indent=2))
        return 0
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,subprocess.SubprocessError,RecursionError) as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"execution_authorized":False,
                          "release_authorized":False}),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
