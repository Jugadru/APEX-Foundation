import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_asset_native_summary as m
import apex_core2_metadata as core
import apex_foundation_registry as registry


class AssetNativeSummaryTests(unittest.TestCase):
    def setUp(self):
        self.ref=core.parse(core.load_bytes(m.REFERENCE,16384))
        self.data={"schema":1,"source_revision":self.ref["tested_revision"],
                   "source_blobs":{p:"a"*40 for p in m.SOURCE_PATHS},"scope":"synthetic",
                   "variants":[],"totals":{"triangles":58000,"blender_tangents":174000,"godot_tangents":62404,"maps":162},
                   "lod_switch":{"status":"PASS","steps":11,"identical_map_hashes":24,"log_sha256":"b"*64},
                   "local_tests":{"new":4,"prior_regressions":8,"status":"PASS"},"history":"synthetic",
                   "promotion":"BLOCKED","private_zip":{"files":105,"bytes":6502658,"sha256":"c"*64,"summary_sha256":"d"*64}}
        self.data.update({k:"NOT_RUN" for k in m.LIMITS})
        for i,(name,(t,n,r,g,cap)) in enumerate(m.EXPECTED.items(),1):
            self.data["variants"].append({"name":name,"status":"PASS","triangles":t,"materials":n,
                "maps":3*n,"resolution":r,"blender_tangents":3*t,"godot_tangents":g,"bytes":100,
                "asset_sha256":str(i)*64,"report_sha256":str(i)*64,
                "capture_sha256":"e"*64 if cap else None,"uv_degenerate_triangles":0})

    def verify(self):
        return m.validate_summary(self.data,self.ref)

    def test_synthetic_summary_consistency(self):
        self.assertEqual(self.verify()["triangles"],58000)

    def test_duplicate_or_missing_variant(self):
        self.data["variants"][-1]=copy.deepcopy(self.data["variants"][0])
        with self.assertRaises(ValueError):
            self.verify()

    def test_tangent_uv_and_capture_mismatch(self):
        for key,value in (("blender_tangents",0),("godot_tangents",1),("uv_degenerate_triangles",1),
                          ("capture_sha256",None)):
            old=self.data["variants"][0][key]
            self.data["variants"][0][key]=value
            with self.assertRaises(ValueError):
                self.verify()
            self.data["variants"][0][key]=old

    def test_totals_and_lod_mismatch(self):
        self.data["totals"]["maps"]=1
        with self.assertRaises(ValueError):
            self.verify()
        self.data["totals"]["maps"]=162
        self.data["lod_switch"]["steps"]=10
        with self.assertRaises(ValueError):
            self.verify()

    def test_approval_claim_not_accepted(self):
        for key in m.LIMITS|{"promotion"}:
            old=self.data[key]
            self.data[key]="PASS"
            with self.assertRaises(ValueError):
                self.verify()
            self.data[key]=old

    def test_source_coverage_and_revision(self):
        self.data["source_revision"]="b"*40
        with self.assertRaises(ValueError):
            self.verify()
        self.data["source_revision"]=self.ref["tested_revision"]
        self.data["source_blobs"].pop(next(iter(m.SOURCE_PATHS)))
        with self.assertRaises(ValueError):
            self.verify()

    def test_reference_schema_rejects_unapproved_candidate(self):
        _,schemas=registry.load_registry()
        schema=schemas["asset-native-summary-reference.v1"]
        registry.check(self.ref,schema)
        with self.assertRaises(ValueError):
            registry.check(dict(self.ref,promotion="APPROVED"),schema)


if __name__=="__main__":
    unittest.main()
