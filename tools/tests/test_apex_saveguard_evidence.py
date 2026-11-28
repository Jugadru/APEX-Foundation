import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_saveguard_evidence as m
import apex_core2_metadata as core
import apex_foundation_registry as registry


class SaveGuardEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.hashes={k:"a"*64 for k in m.NAMES}
        self.native={"status":"PASS","test":"apex_saveguard_cross_revision","errors":[],"checks":52,
                     "observations":{"source_sha256":self.hashes.copy(),
                     "career":{"schema":1,"final_serial":20,"final_round":20,"drivers":24,"constructors":12,
                     "invalid_json_rejected":True,"unknown_schema_rejected":True,"round_mismatch_rejected":True},
                     "garage":{"historic_budget":6500000,"updated_budget":6500123,"backup_budget":6500000,
                     "engineer_level":2,"aero_level":2,"inventory_migrated":True,"invalid_json_not_deserialized":True},
                     "replay":{"archive":"APEX_REPLAY_0660","ticks":350,"sporting_hash":"fixture",
                     "hash_corruption_rejected":True,"other_simulation_revision_rejected":True}},
                     "limits":[]}
        self.logs={"baseline_career":'CAREER_20_SEASON_STRESS {"pass":true,"seasons":20,"races_committed":400}',
                   "baseline_garage":"APEX 0642 SAVE MIGRATION PASS","baseline_replay":"LEGACY_RECORD_PASS",
                   "candidate_replay":"LEGACY_REPLAY_PASS"}
        self.sync()

    def sync(self):
        self.logs["candidate_saveguard"]="APEX_SAVEGUARD_RESULT "+json.dumps(self.native)
        self.report=dict(copy.deepcopy(self.native),baseline_files_unchanged=True,
                         baseline_source_sha256=self.hashes.copy(),replay_cross_version_verified=True,
                         baseline_administrative_records=400)

    def check(self):
        return m.check_report(self.report,self.logs,self.hashes)

    def test_valid_fixture(self):
        self.assertEqual(self.check(),52)

    def test_missing_duplicate_or_failed_marker(self):
        for value in ("", "LEGACY_REPLAY_PASS\nLEGACY_REPLAY_PASS","LEGACY_REPLAY_PASS\nSCRIPT ERROR: failure"):
            self.logs["candidate_replay"]=value
            with self.assertRaises(ValueError):
                self.check()

    def test_report_forgery_and_changed_snapshot(self):
        self.report["checks"]=99
        with self.assertRaises(ValueError):
            self.check()
        self.sync()
        self.hashes["garage"]="b"*64
        with self.assertRaises(ValueError):
            self.check()

    def test_failed_corruption_checks(self):
        for scope,key in (("career","invalid_json_rejected"),("garage","inventory_migrated"),
                          ("replay","hash_corruption_rejected")):
            old=self.native["observations"][scope][key]
            self.native["observations"][scope][key]=False
            self.sync()
            with self.assertRaises(ValueError):
                self.check()
            self.native["observations"][scope][key]=old

    def test_native_fail_not_promoted(self):
        self.native["status"]="FAIL"
        self.sync()
        with self.assertRaises(ValueError):
            self.check()

    def test_pin_schema(self):
        _,schemas=registry.load_registry()
        ref=core.parse(core.load_bytes(m.REFERENCE,16384))
        schema=schemas["saveguard-native-pair.v1"]
        registry.check(ref,schema)
        for change in ({"baseline_revision":"0"*40},{"runtime_adoption":"APPROVED"},{"godot_version":"4.6"}):
            with self.assertRaises(ValueError):
                registry.check(dict(ref,**change),schema)


if __name__=="__main__":
    unittest.main()
