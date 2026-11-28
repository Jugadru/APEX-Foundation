#!/usr/bin/env python3
"""Read-only exact external asset producer inventory; never execute producer code."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import apex_core2_metadata as core
import apex_foundation_registry as registry

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs/assets/producer-reference.json"
PINS = {"0.1.5":("bfcbe2f6231007ec29a4ace89dd0d98fffb43b9a",46061181641,"MAIN_REFERENCE"),"0.3.0.2":("79a44ec7f99d4a453a1936f89ec3825bbc4720d9",46085964299,"UNMERGED_CANDIDATE")}
COMMON = set(["VERSION",".github/workflows/contracts.yml","tools/asset_factory/build.py","tools/asset_factory/validate_glb.py","tools/asset_factory/bridge.py","tools/asset_factory/registry.py","tools/asset_factory/staging.gd"])
EXTRA = set(["tools/asset_factory/stage_pbr.py","tools/asset_factory/pbr_blender.py","tools/asset_factory/pbr_godot.gd","tools/asset_factory/lod.py","tools/asset_factory/uv_repair.py","tools/asset_factory/normal_detail.py","tools/asset_factory/material_factory.py","tools/asset_factory/request_v7.schema.json","tools/asset_factory/request_v8.schema.json"])
LIMIT = 2 * 1024 * 1024


def validate_reference(ref, schema):
    registry.check(ref, schema)
    rows = ref["entries"]
    if len(rows) != 2 or {x["version"] for x in rows} != set(PINS):
        raise ValueError("incomplete producer coverage")
    for row in rows:
        version = row["version"]
        if (row["revision"], row["run_id"], row["classification"]) != PINS[version]:
            raise ValueError("unreviewed producer identity")
        expected = COMMON | (EXTRA if version == "0.3.0.2" else set())
        if len(row["files"]) != len(expected) or {x["path"] for x in row["files"]} != expected:
            raise ValueError("incomplete or duplicate source coverage")
    return {x["version"]: x for x in rows}


def blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def audit(ref, schema, version, source_root):
    row = validate_reference(ref, schema)[version]
    root = Path(source_root).resolve(strict=True)
    top = Path(core.git(root,"rev-parse","--show-toplevel").decode().strip()).resolve()
    revision = core.git(root,"rev-parse","HEAD^{commit}").decode().strip()
    if root != top or revision != row["revision"]:
        raise ValueError("checkout identity mismatch")
    results = []
    for item in row["files"]:
        rel = item["path"]
        path = root / rel
        if any(p.is_symlink() for p in path.parents if root in p.parents):
            raise ValueError("symlink producer directory")
        raw = core.load_bytes(path,LIMIT)
        if (blob_sha(raw) != item["git_blob"] or
                core.committed_blob(root,revision,rel) != item["git_blob"]):
            raise ValueError("producer blob mismatch: " + rel)
        if rel == "VERSION" and raw.decode("ascii").strip() != version:
            raise ValueError("producer version mismatch")
        results.append({"path":rel,"git_blob":item["git_blob"],"sha256":hashlib.sha256(raw).hexdigest()})
    return {"status":"PASS","scope":"exact external producer source inventory only",
            "version":version,"revision":revision,"classification":row["classification"],
            "source_files_verified":len(results),"files":results,"historical_ci_run_id":row["run_id"],
            "historical_ci_independently_verified":False,"excluded_revision":ref["excluded_revision"],
            "native_export_verified":False,"native_import_verified":False,"visual_qa_verified":False,
            "uv2_acceptance_verified":False,"asset_imported":False,"promotion":"BLOCKED",
            "execution_authorized":False,"release_authorized":False}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("version",choices=tuple(PINS))
    p.add_argument("--source-root",required=True,type=Path)
    args=p.parse_args(argv)
    try:
        _,schemas=registry.load_registry()
        ref=core.parse(core.load_bytes(REFERENCE,64*1024))
        print(json.dumps(audit(ref,schemas["asset-producer-reference.v1"],args.version,args.source_root),indent=2))
        return 0
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,subprocess.SubprocessError,RecursionError) as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"execution_authorized":False}),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
