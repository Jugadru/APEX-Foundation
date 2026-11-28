#!/usr/bin/env python3
"""Check disposable Godot probes, not sporting behavior or save compatibility."""
import argparse
import json
from pathlib import Path
import sys

import apex_core2_metadata as core

CONSUMERS = ("core2", "hyper")
PHASES = ("write", "read")
EXPECTED = {
    "application/config/use_custom_user_dir": True,
    "application/config/custom_user_dir_name": "APEX_0650_SOUL_STAFF",
    "display/window/size/viewport_width": 1920,
    "display/window/size/viewport_height": 1080,
    "display/window/size/window_width_override": 1600,
    "display/window/size/window_height_override": 900,
}
FIELDS = {"consumer","phase","version","status","settings","controller","user_dir",
          "marker_existed","marker_value"}
PREFIX = "APEX_ISOLATION_RESULT "


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read_probe(log):
    require(not any(x in log for x in ("APEX_ISOLATION_FAIL","SCRIPT ERROR:","Parse Error:")),
            "native failure marker")
    rows = [line[len(PREFIX):] for line in log.splitlines() if line.startswith(PREFIX)]
    require(len(rows)==1,"missing or duplicate native probe")
    return core.parse(rows[0].encode("utf-8"))


def verify(probes, root):
    root = Path(root).resolve()
    require(set(probes)=={(c,p) for c in CONSUMERS for p in PHASES},"probe coverage")
    observed = {}
    for consumer in CONSUMERS:
        expected_dir = root / consumer / "data" / "APEX_0650_SOUL_STAFF"
        for phase in PHASES:
            row = probes[consumer,phase]
            require(type(row) is dict and set(row)==FIELDS,"unexpected probe shape")
            require(row["consumer"]==consumer and row["phase"]==phase,"scope mismatch")
            require(row["version"]==[4,7,2] and row["status"]=="stable","Godot version mismatch")
            settings = row["settings"]
            require(type(settings) is dict and set(settings)==set(EXPECTED)
                    and all(type(settings[k]) is type(v) and settings[k]==v for k,v in EXPECTED.items()),
                    "native project setting mismatch")
            require(row["controller"] is (True if consumer=="hyper" else None),"controller scope mismatch")
            require(type(row["user_dir"]) is str and Path(row["user_dir"]).is_absolute()
                    and Path(row["user_dir"]).resolve()==expected_dir,"unexpected user directory")
            require(row["marker_existed"] is (phase=="read") and
                    row["marker_value"]=="foundation-probe-v080-"+consumer,"marker isolation mismatch")
        observed[consumer] = expected_dir
    require(observed["core2"]!=observed["hyper"],"user directories collide")
    return {"status":"PASS","scope":"Godot project settings and disposable user marker under isolated HOME/XDG only",
            "godot_version":"4.7.2","native_probes":4,"common_settings_per_probe":len(EXPECTED),
            "distinct_user_directories":True,"marker_roundtrip_verified":True,
            "native_controller_setting_verified":True,"shared_environment_safety_verified":False,
            "profile_binding_verified":False,"save_compatibility_between_engines_verified":False,
            "runtime_adoption":"BLOCKED","player_save_accessed":False,"execution_authorized":False,
            "release_authorized":False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs",required=True,type=Path)
    parser.add_argument("--sandbox",required=True,type=Path)
    args = parser.parse_args(argv)
    try:
        probes={(c,p):read_probe(core.load_bytes(args.logs/(c+"-"+p+".log"),256*1024).decode("utf-8"))
                for c in CONSUMERS for p in PHASES}
        print(json.dumps(verify(probes,args.sandbox),indent=2))
        return 0
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,RecursionError) as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"execution_authorized":False}),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
