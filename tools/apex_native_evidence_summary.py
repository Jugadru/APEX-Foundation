#!/usr/bin/env python3
"""Aggregate explicitly supplied local native artifact evidence, never release gates."""
import argparse
import json
from pathlib import Path
import re
import sys
import zipfile
import zlib

import apex_foundation_registry as registry
from apex_core2_metadata import load_bytes, parse
import apex_native_evidence as bridge

SCOPES = ("HYPER_ISOLATED_LAB", "CORE2_FAST_PR", "FOUNDATION_CONTRACTS", "FOUNDATION_PYTHON310")
ERRORS = (ValueError, TypeError, KeyError, OSError, UnicodeError, ArithmeticError,
          RecursionError, RuntimeError, zipfile.BadZipFile, NotImplementedError, zlib.error)


def summarize(inputs, schemas):
    """Inputs are explicitly named (receipt, ZIP, expected SHA), one per scope."""
    if not 1 <= len(inputs) <= len(SCOPES):
        raise ValueError("one to four explicit evidence inputs required")
    rows = {}
    for receipt, archive, revision in inputs:
        if not isinstance(receipt, dict) or receipt.get("scope") not in SCOPES:
            raise ValueError("unknown evidence scope")
        scope = receipt["scope"]
        if scope in rows:
            raise ValueError("duplicate evidence scope")
        try:
            result = bridge.verify(receipt, archive, revision, schemas)
            rows[scope] = {"scope":scope,"status":"PASS","verification":result}
        except ERRORS as exc:
            rows[scope] = {"scope":scope,"status":"FAIL","error":str(exc)[:250]}
    # Keep the two Foundation jobs bound to a single observed run and revision.
    left = rows.get("FOUNDATION_CONTRACTS")
    right = rows.get("FOUNDATION_PYTHON310")
    compatible = None
    if left and right and left["status"] == right["status"] == "PASS":
        a,b = left["verification"],right["verification"]
        compatible = all(a[k] == b[k] for k in ("revision","run_id","attempt","test_count")) and a["artifact_id"] != b["artifact_id"]
    entries = [rows.get(k, {"scope":k,"status":"NOT_RUN"}) for k in SCOPES]
    counts = {k:sum(row["status"] == k for row in entries) for k in ("PASS","FAIL","NOT_RUN")}
    status = "FAIL" if counts["FAIL"] or compatible is False else "NOT_RUN" if counts["NOT_RUN"] else "PASS"
    return {"status":status,"scope":"aggregate local artifact consistency only",
            "counts":counts,"entries":entries,"foundation_jobs_consistent":compatible,
            "receipt_authenticity_verified":False,"live_attestation":False,
            "cross_engine_parity_verified":False,"merge_authorized":False,
            "execution_authorized":False,"release_authorized":False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",action="append",nargs=3,required=True,
                   metavar=("RECEIPT","ZIP","EXPECTED_SHA"))
    args = p.parse_args(argv)
    try:
        _,schemas = registry.load_registry()
        if not 1 <= len(args.input) <= len(SCOPES):
            raise ValueError("one to four explicit evidence inputs required")
        inputs = [(parse(load_bytes(Path(r),bridge.MAX_RECEIPT)),Path(z),sha) for r,z,sha in args.input]
        result = summarize(inputs,schemas)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result["status"]=="PASS" else 1
    except ERRORS as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"release_authorized":False,
                          "execution_authorized":False}),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
