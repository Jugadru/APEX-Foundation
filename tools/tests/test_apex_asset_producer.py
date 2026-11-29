import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_asset_producer as m
import apex_core2_metadata as core
import apex_foundation_registry as registry


class AssetProducerTests(unittest.TestCase):
    def setUp(self):
        _,schemas=registry.load_registry()
        self.schema=schemas["asset-producer-reference.v1"]
        self.ref=core.parse(core.load_bytes(m.REFERENCE,64*1024))

    def test_exact_scope(self):
        rows=m.validate_reference(self.ref,self.schema)
        self.assertEqual(len(rows["0.1.5"]["files"]),7)
        self.assertEqual(len(rows["0.3.0.2"]["files"]),16)
        self.assertEqual(rows["0.3.0.2"]["classification"],"UNMERGED_CANDIDATE")

    def test_stale_or_promoted_reference(self):
        for key,value in (("revision","a"*40),("classification","MAIN_REFERENCE"),("run_id",0)):
            ref=copy.deepcopy(self.ref)
            ref["entries"][1][key]=value
            with self.assertRaises(ValueError):
                m.validate_reference(ref,self.schema)

    def test_missing_duplicate_or_wrong_scope(self):
        for change in ("missing","duplicate","cross"):
            ref=copy.deepcopy(self.ref)
            rows=ref["entries"][1]["files"]
            if change=="missing": rows.pop()
            elif change=="duplicate": rows[-1]=copy.deepcopy(rows[0])
            else: ref["entries"][0]["files"].append(copy.deepcopy(rows[-1]))
            with self.assertRaises(ValueError):
                m.validate_reference(ref,self.schema)

    def test_unapproved_uv2_and_adoption(self):
        for change in ({"adoption":"APPROVED"},{"excluded_revision":"a"*40}):
            with self.assertRaises(ValueError):
                m.validate_reference(dict(self.ref,**change),self.schema)

    def test_wrong_checkout(self):
        with patch.object(m.core,"git",side_effect=[str(Path(".").resolve()).encode(),b"a"*40]):
            with self.assertRaisesRegex(ValueError,"checkout identity mismatch"):
                m.audit(self.ref,self.schema,"0.1.5",Path("."))


if __name__=="__main__":
    unittest.main()
