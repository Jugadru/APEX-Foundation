#!/usr/bin/env python3
"""Verify pinned Godot project declarations; never execute or apply engine settings."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import apex_core2_metadata as core
import apex_foundation_registry as registry

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs/config/native-config-reference.json"
LIMIT = 64 * 1024
IDENTITIES = {
    "core2": ("Jugadru/APEX-Simulation", "project.godot",
              "561b19d105b3c1c4d19254ee158538095bf5b30f"),
    "hyper": ("Jugadru/APEX-Hyper-Engine", "game/project.godot",
              "67c0f449e31e181a8bcbc8d47040d799463b3cd5"),
}
COMMON = {
    "config_version", "application/config/use_custom_user_dir",
    "application/config/custom_user_dir_name", "application/config/features",
    "display/window/size/viewport_width", "display/window/size/viewport_height",
    "display/window/size/window_width_override", "display/window/size/window_height_override",
    "display/window/stretch/mode", "physics/2d/default_gravity",
    "rendering/renderer/rendering_method", "rendering/renderer/rendering_method.mobile",
}


def validate_reference(ref, schema):
    registry.check(ref, schema)
    rows = ref["entries"]
    if len(rows) != 2 or {x["consumer"] for x in rows} != set(IDENTITIES):
        raise ValueError("incomplete consumer coverage")
    for row in rows:
        consumer = row["consumer"]
        if (row["repository"], row["path"], row["revision"]) != IDENTITIES[consumer]:
            raise ValueError("unreviewed consumer identity")
        settings = row["settings"]
        expected = COMMON | ({"apex2/primary_controller"} if consumer == "hyper" else set())
        if len(settings) != len(expected) or {x["key"] for x in settings} != expected:
            raise ValueError("incomplete or duplicate setting coverage")
    return {x["consumer"]: x for x in rows}


def declarations(raw):
    # Limited parser for the observed single-line declarations, NOT a general Variant parser.
    # Reject unsupported structures rather than infer a default or evaluate a value.
    text = raw.decode("utf-8")
    if "\x00" in text or len(raw) > LIMIT:
        raise ValueError("invalid project bytes")
    section = ""
    sections = set()
    result = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("["):
            if not re.fullmatch(r"\[[a-zA-Z0-9_]+\]", line):
                raise ValueError("unsupported section")
            section = line[1:-1]
            if section in sections:
                raise ValueError("duplicate section")
            sections.add(section)
            continue
        key, sep, literal = line.partition("=")
        key, literal = key.strip(), literal.strip()
        if not sep or not re.fullmatch(r"[a-zA-Z0-9_./-]+",key) or not literal:
            raise ValueError("unsupported project declaration")
        full = section + "/" + key if section else key
        if full in result:
            raise ValueError("duplicate project declaration")
        result[full] = literal
    return result


def verify_bytes(raw, row):
    actual = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    if actual != row["git_blob"]:
        raise ValueError("project blob mismatch")
    values = declarations(raw)
    expected = {x["key"]:x["literal"] for x in row["settings"]}
    if any(values.get(k) != v for k,v in expected.items()):
        raise ValueError("native setting declaration mismatch")
    return expected


def audit(ref, schema, consumer, source_root):
    row = validate_reference(ref, schema)[consumer]
    root = Path(source_root).resolve(strict=True)
    top = Path(core.git(root,"rev-parse","--show-toplevel").decode("utf-8").strip()).resolve()
    revision = core.git(root,"rev-parse","--verify","HEAD^{commit}").decode("ascii").strip()
    if top != root or revision != row["revision"]:
        raise ValueError("checkout revision mismatch")
    path = root / row["path"]
    if path.parent.is_symlink():
        raise ValueError("symlink project directory")
    raw = core.load_bytes(path,LIMIT)
    if core.committed_blob(root,revision,row["path"]) != row["git_blob"]:
        raise ValueError("committed project identity mismatch")
    values = verify_bytes(raw,row)
    return {"status":"PASS","scope":"exact static project declarations only",
            "consumer":consumer,"revision":revision,"path":row["path"],"git_blob":row["git_blob"],
            "sha256":hashlib.sha256(raw).hexdigest(),"source_bytes_verified":True,
            "declared_settings":values,"settings_count":len(values),
            "custom_user_dir_literal":values["application/config/custom_user_dir_name"],
            "shared_user_dir_review_required":True,"effective_runtime_settings_verified":False,
            "simulation_tick_rate_verified":False,"save_compatibility_verified":False,
            "profile_binding_verified":False,"runtime_adoption":"BLOCKED",
            "runtime_applied":False,"save_accessed":False,"execution_authorized":False,"release_authorized":False}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("consumer",choices=tuple(IDENTITIES))
    p.add_argument("--source-root",required=True,type=Path)
    args=p.parse_args(argv)
    try:
        _,schemas=registry.load_registry()
        ref=core.parse(core.load_bytes(REFERENCE,LIMIT))
        print(json.dumps(audit(ref,schemas["native-config-reference.v1"],args.consumer,args.source_root),indent=2))
        return 0
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,subprocess.SubprocessError,RecursionError) as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"execution_authorized":False}),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
