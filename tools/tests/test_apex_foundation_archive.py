import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import warnings
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_native_evidence as bridge
import apex_foundation_archive as m
import apex_foundation_registry as r


class FoundationArchiveTests(unittest.TestCase):
    def setUp(self):
        _,self.schemas=r.load_registry()
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"ci.zip"
        self.receipt={"contract":"foundation-ci-artifact-receipt.v1",
            "repository":"Jugadru/APEX-Foundation","scope":"FOUNDATION_PYTHON310",
            "revision":"a"*40,"run_id":1,"attempt":1,"artifact_id":2,"size_bytes":1,
            "sha256":"b"*64,"test_count":2,"python":"3.10.22"}
        self.files={k:"{}" for k in m.MINIMUM}
        self.files.update({"python.log":"Python 3.10.22\n",
            "tests.log":"test_one (fixture.Case.test_one) ... ok\ntest_two (fixture.Case.test_two) ... ok\n\nRan 2 tests in 0.1s\n\nOK\n"})
        self.write()

    def write(self,extra=()):
        with zipfile.ZipFile(self.path,"w",compression=zipfile.ZIP_DEFLATED) as z:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",UserWarning)
                for k,v in list(self.files.items())+list(extra):
                    z.writestr(k,v)
        raw=self.path.read_bytes()
        self.receipt.update(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

    def check(self,**changes):
        return bridge.verify(dict(self.receipt,**changes),self.path,self.receipt["revision"],self.schemas)

    def test_minimum_archive(self):
        x=self.check()
        self.assertEqual(x["test_count"],2)
        self.assertTrue(x["crc_verified"])
        for key in ("embedded_revision_verified","receipt_authenticity_verified","live_attestation",
                    "execution_authorized","release_authorized"):
            self.assertFalse(x[key])

    def test_contract_archive(self):
        self.receipt.update(scope="FOUNDATION_CONTRACTS",python="3.14.4")
        self.files.update({k:"{}" for k in m.CONTRACTS if k not in self.files})
        self.files["python.log"]="Python 3.14.4\n"
        for k in ("core2-adapter-verification.json","hyper-adapter-verification.json"):
            self.files[k]=json.dumps({"status":"PASS","source_bytes_verified":True,"execution_authorized":False})
        self.write()
        self.assertEqual(self.check()["status"],"PASS")
        self.files["hyper-adapter-verification.json"]="{}"
        self.write()
        with self.assertRaises(ValueError):
            self.check()

    def test_digest_and_identity(self):
        for change in ({"revision":"b"*40},{"sha256":"c"*64},{"size_bytes":1},{"test_count":3},{"scope":"FOUNDATION_CONTRACTS"}):
            with self.assertRaises(ValueError):
                self.check(**change)

    def test_incomplete_test_log(self):
        original=self.files["tests.log"]
        for log in (original.replace(" ... ok"," ... skipped 'x'",1),
                    original.replace("test_two (fixture.Case.test_two)","test_one (fixture.Case.test_one)"),
                    original+"FAILED (failures=1)\n", "Ran 2 tests in 0.1s\nOK\n"):
            self.files["tests.log"]=log
            self.write()
            with self.assertRaises(ValueError):
                self.check()

    def test_missing_members_and_paths(self):
        for name in ("../secret.log","tests.log","unknown.log"):
            self.write(extra=[(name,"bad")])
            with self.assertRaises(ValueError):
                self.check()

    def test_minimum_interpreter(self):
        self.files["python.log"]="Python 3.14.4\n"
        self.write()
        with self.assertRaises(ValueError):
            self.check(python="3.14.4")


if __name__=="__main__":
    unittest.main()
