import copy
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_historical_provenance as m
import apex_core2_metadata as core
import apex_foundation_registry as r


class HistoricalProvenanceTests(unittest.TestCase):
    def setUp(self):
        _,self.schemas=r.load_registry()
        self.manifest=core.parse(core.load_bytes(m.MANIFEST,32*1024))
        self.revision=self.manifest["source_revision"]

    def verify(self):
        return m.verify_manifest(self.manifest,self.schemas)

    def test_exact_reference_blobs(self):
        self.assertEqual(set(self.verify()),{"CALENDAR","ROSTER"})

    def test_rights_promotion_rejected(self):
        for key,value in (("rights_state","APPROVED"),("usage","PRODUCTION"),
                          ("distribution","APPROVED"),("runtime_adoption","APPROVED")):
            manifest=copy.deepcopy(self.manifest)
            manifest["entries"][0][key]=value
            with self.assertRaises(ValueError):
                m.verify_manifest(manifest,self.schemas)

    def test_missing_scope_or_reason(self):
        for key in ("entries","blocked_reasons"):
            manifest=copy.deepcopy(self.manifest)
            manifest[key].pop()
            with self.assertRaises(ValueError):
                m.verify_manifest(manifest,self.schemas)

    def test_wrong_blob_and_source_link(self):
        for key,value in (("reference_git_blob","0"*40),
                          ("source_urls",self.manifest["entries"][1]["source_urls"])):
            manifest=copy.deepcopy(self.manifest)
            manifest["entries"][0][key]=value
            with self.assertRaises(ValueError):
                m.verify_manifest(manifest,self.schemas)

    def test_reference_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for entry in self.manifest["entries"]:
                rel=entry["reference_path"]
                target=root/rel
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(m.ROOT/rel,target)
            target=root/self.manifest["entries"][0]["reference_path"]
            target.write_bytes(target.read_bytes()+b"\n")
            with self.assertRaisesRegex(ValueError,"blob digest mismatch"):
                m.verify_manifest(self.manifest,self.schemas,root)

    def outcome(self,ref):
        return {"status":"PASS","source_bytes_verified":True,"revision":self.revision,
                "reference_sha256":core.digest(ref),"body_sha256":"a"*64,"rights_state":"UNVERIFIED",
                "adoption_status":"BLOCKED","execution_authorized":False,"release_authorized":False}

    def test_aggregate_remains_blocked(self):
        refs=self.verify()
        with patch.object(m.calendar,"audit",return_value=self.outcome(refs["CALENDAR"][1])), \
             patch.object(m.roster,"audit",return_value=self.outcome(refs["ROSTER"][1])):
            result=m.audit(self.manifest,{},self.revision,Path("fixture"),self.schemas)
        self.assertEqual(result["status"],"PASS")
        self.assertEqual(result["distribution_status"],"BLOCKED")
        self.assertEqual(result["adoption_status"],"BLOCKED")
        self.assertFalse(result["legal_clearance_verified"])
        self.assertFalse(result["release_authorized"])

    def test_failed_or_inconsistent_underlying_audit(self):
        refs=self.verify()
        for change in ({"status":"FAIL"},{"adoption_status":"APPROVED"},{"body_sha256":"b"*64}):
            with patch.object(m.calendar,"audit",return_value=self.outcome(refs["CALENDAR"][1])), \
                 patch.object(m.roster,"audit",return_value=dict(self.outcome(refs["ROSTER"][1]),**change)):
                with self.assertRaises(ValueError):
                    m.audit(self.manifest,{},self.revision,Path("fixture"),self.schemas)

    def test_wrong_revision(self):
        with self.assertRaises(ValueError):
            m.audit(self.manifest,{},"b"*40,Path("fixture"),self.schemas)


if __name__=="__main__":
    unittest.main()
