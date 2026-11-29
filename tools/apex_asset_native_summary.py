#!/usr/bin/env python3
"""Audit a pinned historical native summary, without executing or authenticating its artifacts."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import apex_core2_metadata as core
import apex_foundation_registry as registry
import apex_asset_producer as producer
from apex_asset_archive import verify_archive

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs/assets/native-summary-reference.json"
SOURCE_PATHS = set(["tools/apex_asset_build.py","tools/apex_foundation.py","tools/apex_lab_graphics.py","tools/asset_factory/build.py","tools/asset_factory/validate_glb.py","tools/asset_factory/secure_run.py","tools/asset_factory/request_v7.schema.json","tools/asset_factory/request_v8.schema.json","tools/asset_factory/staging.gd","tools/asset_factory/lod_switch.gd","tools/asset_factory/material_factory.py","tools/asset_factory/stage_pbr.py","tools/asset_factory/pbr_blender.py","tools/asset_factory/pbr_godot.gd","tools/asset_factory/uv_repair.py","tools/asset_factory/demo_wheel_2012.json","tools/asset_factory/normal_detail.py","tools/tests/test_material_factory.py","tools/tests/test_uv_repair.py","tools/tests/test_normal_detail.py"])
EXPECTED = {"2012-lod0-soft":[11804,8,256,13440,True],"2012-lod1-soft":[6844,8,256,8496,False],"2012-lod2-soft-final":[4252,8,256,5760,False],"gt-lod0-soft":[15080,10,256,14890,True],"endurance-lod0-soft":[15116,10,256,14864,True],"gt-lod2-512-soft":[4904,10,512,4954,False]}
SHA1 = re.compile(r"[0-9a-f]{40}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
VARIANT_FIELDS = {"name","status","triangles","materials","maps","resolution","blender_tangents",
                  "godot_tangents","bytes","asset_sha256","report_sha256","capture_sha256","uv_degenerate_triangles"}
LIMITS = {"baking","production_atlas","physical_gpu","game_integration","artist_approval"}
FIELDS = {"schema","source_revision","source_blobs","scope","variants","totals","lod_switch",
          "local_tests","history","promotion","private_zip"} | LIMITS


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def hash_ok(value, pattern):
    return type(value) is str and pattern.fullmatch(value) is not None


def positive(value):
    return type(value) is int and value > 0


def validate_summary(data, reference):
    require(type(data) is dict and set(data)==FIELDS and type(data["schema"]) is int
            and data["schema"]==1, "summary shape")
    require(data["source_revision"]==reference["tested_revision"], "tested revision mismatch")
    blobs=data["source_blobs"]
    require(type(blobs) is dict and set(blobs)==SOURCE_PATHS
            and all(hash_ok(x,SHA1) for x in blobs.values()), "source coverage")
    require(data["promotion"]=="BLOCKED" and all(data[x]=="NOT_RUN" for x in LIMITS),
            "unsupported approval or acceptance claim")
    rows=data["variants"]
    require(type(rows) is list and len(rows)==len(EXPECTED)
            and all(type(x) is dict and set(x)==VARIANT_FIELDS for x in rows), "variant shape")
    require({x["name"] for x in rows}==set(EXPECTED), "variant coverage")
    for row in rows:
        name=row["name"]
        triangles,materials,resolution,tangents,captured=EXPECTED[name]
        require(row["status"]=="PASS" and all(type(row[k]) is int for k in
                ("triangles","materials","maps","resolution","blender_tangents","godot_tangents",
                 "uv_degenerate_triangles")), "variant status or numeric types")
        require([row["triangles"],row["materials"],row["resolution"],row["godot_tangents"]]
                ==[triangles,materials,resolution,tangents], "pinned variant counts")
        require(row["maps"]==3*materials and row["blender_tangents"]==3*triangles
                and row["uv_degenerate_triangles"]==0 and positive(row["bytes"]), "native count consistency")
        require(hash_ok(row["asset_sha256"],SHA256) and hash_ok(row["report_sha256"],SHA256),
                "asset/report hash shape")
        require(hash_ok(row["capture_sha256"],SHA256) if captured else row["capture_sha256"] is None,
                "capture coverage")
    for key in ("asset_sha256","report_sha256"):
        require(len({x[key] for x in rows})==len(rows), "duplicate variant identity")
    totals={k:sum(row[k] for row in rows) for k in ("triangles","blender_tangents","godot_tangents","maps")}
    require(data["totals"]==totals, "aggregate totals mismatch")
    require(totals=={"triangles":58000,"blender_tangents":174000,"godot_tangents":62404,"maps":162},
            "pinned totals mismatch")
    lod=data["lod_switch"]
    require(type(lod) is dict and set(lod)=={"status","steps","identical_map_hashes","log_sha256"}
            and lod["status"]=="PASS" and lod["steps"]==11 and lod["identical_map_hashes"]==24
            and hash_ok(lod["log_sha256"],SHA256), "LOD claim mismatch")
    require(data["local_tests"]=={"new":4,"prior_regressions":8,"status":"PASS"}, "test count mismatch")
    archive=data["private_zip"]
    require(type(archive) is dict and set(archive)=={"files","bytes","sha256","summary_sha256"}
            and archive["files"]==105 and archive["bytes"]==6502658
            and hash_ok(archive["sha256"],SHA256) and hash_ok(archive["summary_sha256"],SHA256),
            "archive metadata mismatch")
    return totals


def checkout(root, revision):
    root=Path(root).resolve(strict=True)
    require(Path(core.git(root,"rev-parse","--show-toplevel").decode().strip()).resolve()==root
            and core.git(root,"rev-parse","HEAD^{commit}").decode().strip()==revision,
            "checkout identity mismatch")
    return root


def read_exact(root, revision, rel, expected, limit):
    path=root/rel
    require(not any(p.is_symlink() for p in path.parents if root in p.parents), "symlink directory")
    raw=core.load_bytes(path,limit)
    require(producer.blob_sha(raw)==expected and core.committed_blob(root,revision,rel)==expected,
            "source blob mismatch: "+rel)
    return raw


def audit(reference,schema,tested,candidate,archive=None):
    registry.check(reference,schema)
    tested=checkout(tested,reference["tested_revision"])
    candidate=checkout(candidate,reference["candidate_revision"])
    raw=read_exact(candidate,reference["candidate_revision"],reference["summary_path"],
                   reference["summary_git_blob"],64*1024)
    data=core.parse(raw)
    totals=validate_summary(data,reference)
    for rel,expected in data["source_blobs"].items():
        left=read_exact(tested,reference["tested_revision"],rel,expected,2*1024*1024)
        right=read_exact(candidate,reference["candidate_revision"],rel,expected,2*1024*1024)
        require(left==right,"source bytes differ")
    result = {"status":"PASS","scope":"historical summary consistency and exact source blobs only",
            "tested_revision":reference["tested_revision"],"candidate_revision":reference["candidate_revision"],
            "summary_git_blob":reference["summary_git_blob"],"summary_sha256":hashlib.sha256(raw).hexdigest(),
            "matching_source_blobs_per_revision":len(SOURCE_PATHS),"reported_variants":len(EXPECTED),
            "reported_totals":totals,"reported_captures":3,"reported_lod_steps":11,
            "private_zip_sha256_reported":data["private_zip"]["sha256"],
            "raw_artifacts_verified":False,"native_execution_repeated":False,"visual_qa_verified":False,
            "uv2_acceptance_verified":False,"physical_gpu_verified":False,"promotion":"BLOCKED",
            "execution_authorized":False,"release_authorized":False}
    if archive is not None:
        result.update(verify_archive(archive,data))
        result["scope"] = "historical summary, exact source blobs and archive byte integrity only"
    return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tested",required=True,type=Path)
    p.add_argument("--candidate",required=True,type=Path)
    p.add_argument("--archive",type=Path,help="optional original historical ZIP; never authorizes release")
    a=p.parse_args(argv)
    try:
        _,schemas=registry.load_registry()
        ref=core.parse(core.load_bytes(REFERENCE,16384))
        print(json.dumps(audit(ref,schemas["asset-native-summary-reference.v1"],a.tested,a.candidate,a.archive),indent=2))
        return 0
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,subprocess.SubprocessError,RecursionError) as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"execution_authorized":False}),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
