#!/usr/bin/env python3
"""Check native SaveGuard reports from fixed CI-generated fixtures, never player saves."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

import apex_core2_metadata as core
import apex_foundation_registry as registry

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs/persistence/native-saveguard-pair.json"
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
NAMES = {"career", "garage", "replay"}
LOGS = ("baseline_career", "baseline_garage", "baseline_replay", "candidate_replay", "candidate_saveguard")
MAX_LOG = 20 * 1024 * 1024


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def marker(log, prefix):
    rows = [line[len(prefix):] for line in log.splitlines() if line.startswith(prefix)]
    require(len(rows) == 1, "missing or duplicate marker: " + prefix)
    result = core.parse(rows[0].encode("utf-8"))
    require(type(result) is dict, "marker not an object")
    return result


def check_report(report, logs, snapshots):
    require(set(logs) == set(LOGS), "log coverage")
    require(set(snapshots) == NAMES and all(isinstance(h,str) and SHA256.fullmatch(h) for h in snapshots.values()),
            "invalid snapshot identity")
    for name, log in logs.items():
        require(not any(x in log for x in ("APEX_SAVEGUARD_CHECK_FAIL", "SCRIPT ERROR:", "Parse Error:")),
                "native failure marker: " + name)
    stress = marker(logs["baseline_career"], "CAREER_20_SEASON_STRESS ")
    require(stress.get("pass") is True and stress.get("seasons")==20 and stress.get("races_committed")==400,
            "career producer failure")
    for label, token in (("baseline_garage","APEX 0642 SAVE MIGRATION PASS"),
                         ("baseline_replay","LEGACY_RECORD_PASS"),("candidate_replay","LEGACY_REPLAY_PASS")):
        require(sum(token in line for line in logs[label].splitlines())==1, "missing or duplicate native marker: "+label)
    native = marker(logs["candidate_saveguard"], "APEX_SAVEGUARD_RESULT ")
    require(native.get("status")=="PASS" and native.get("test")=="apex_saveguard_cross_revision"
            and native.get("errors")==[] and type(native.get("checks")) is int and native["checks"]>=30,
            "native SaveGuard checks failed")
    require(set(report)==set(native)|{"baseline_files_unchanged","baseline_source_sha256",
            "replay_cross_version_verified","baseline_administrative_records"}
            and all(report.get(k)==v for k,v in native.items()), "report and native marker diverge")
    require(report["baseline_files_unchanged"] is True and report["replay_cross_version_verified"] is True
            and report["baseline_administrative_records"]==400 and report["baseline_source_sha256"]==snapshots,
            "producer post-check failed")
    obs=native["observations"]
    require(obs["source_sha256"]==snapshots, "source hashes diverge")
    career,garage,replay=obs["career"],obs["garage"],obs["replay"]
    require(all(career.get(k)==v for k,v in {"schema":1,"final_serial":20,"final_round":20,"drivers":24,
            "constructors":12}.items()) and all(career.get(k) is True for k in
            ("invalid_json_rejected","unknown_schema_rejected","round_mismatch_rejected")), "career observations")
    require(all(garage.get(k)==v for k,v in {"historic_budget":6500000,"updated_budget":6500123,
            "backup_budget":6500000,"engineer_level":2,"aero_level":2}.items()) and all(garage.get(k) is True for k in
            ("inventory_migrated","invalid_json_not_deserialized")), "garage observations")
    require(replay.get("archive")=="APEX_REPLAY_0660" and replay.get("ticks")==350
            and isinstance(replay.get("sporting_hash"),str) and bool(replay["sporting_hash"])
            and all(replay.get(k) is True for k in ("hash_corruption_rejected","other_simulation_revision_rejected")),
            "replay observations")
    return native["checks"]


def exact_checkout(root, revision):
    root=Path(root).resolve(strict=True)
    require(Path(core.git(root,"rev-parse","--show-toplevel").decode().strip()).resolve()==root
            and core.git(root,"rev-parse","HEAD^{commit}").decode().strip()==revision, "checkout mismatch")
    return root


def audit(reference, schema, baseline, candidate, output):
    registry.check(reference,schema)
    exact_checkout(baseline,reference["baseline_revision"])
    root=exact_checkout(candidate,reference["candidate_revision"])
    for path,key in ((".github/workflows/apex-saveguard-ci.yml","producer_workflow_blob"),
                     ("tools/apex_saveguard_ci.py","producer_script_blob")):
        require(core.committed_blob(root,reference["candidate_revision"],path)==reference[key],
                "producer blob mismatch")
    output=Path(output)
    report=core.parse(core.load_bytes(output/"report.json",256*1024))
    logs={name:core.load_bytes(output/(name+".log"),MAX_LOG).decode("utf-8") for name in LOGS}
    snapshots={name:core.load_bytes(output/(name+".sha"),128).decode("ascii").strip() for name in NAMES}
    checks=check_report(report,logs,snapshots)
    return {"status":"PASS","scope":"exact Core 2 generated fixture cross-revision evidence",
            "baseline_revision":reference["baseline_revision"],"candidate_revision":reference["candidate_revision"],
            "checks":checks,"baseline_administrative_records":400,"replay_ticks":350,
            "baseline_source_sha256":snapshots,"baseline_files_unchanged_reported":True,
            "native_report_consistent":True,"automatic_recovery_verified":False,
            "hyper_save_compatibility_verified":False,"all_revisions_verified":False,
            "runtime_adoption":"BLOCKED","save_payload_exported":False,"execution_authorized":False,
            "release_authorized":False}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("baseline","candidate","output"):
        p.add_argument("--"+flag,required=True,type=Path)
    a=p.parse_args(argv)
    try:
        _,schemas=registry.load_registry()
        ref=core.parse(core.load_bytes(REFERENCE,16384))
        print(json.dumps(audit(ref,schemas["saveguard-native-pair.v1"],a.baseline,a.candidate,a.output),indent=2))
        return 0
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,subprocess.SubprocessError,RecursionError) as exc:
        print(json.dumps({"status":"FAIL","error":str(exc)[:250],"execution_authorized":False}),file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
