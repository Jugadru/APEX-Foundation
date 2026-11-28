import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_native_evidence_summary as m


class EvidenceSummaryTests(unittest.TestCase):
    def fake(self,receipt,archive,revision,schemas):
        if receipt.get("bad"):
            raise ValueError("invalid digest")
        return {"status":"PASS","revision":revision,"run_id":receipt.get("run_id",1),
                "attempt":1,"artifact_id":receipt.get("artifact_id",1),"test_count":163,
                "release_authorized":False}

    def inputs(self):
        return [({"scope":scope,"artifact_id":i+1},Path("unused.zip"),"a"*40)
                for i,scope in enumerate(m.SCOPES)]

    def summarize(self,inputs):
        with patch.object(m.bridge,"verify",side_effect=self.fake):
            return m.summarize(inputs,{})

    def test_complete_but_not_authorized(self):
        x=self.summarize(self.inputs())
        self.assertEqual(x["status"],"PASS")
        self.assertEqual(x["counts"],{"PASS":4,"FAIL":0,"NOT_RUN":0})
        self.assertTrue(x["foundation_jobs_consistent"])
        for key in ("release_authorized","execution_authorized","merge_authorized",
                    "live_attestation","receipt_authenticity_verified","cross_engine_parity_verified"):
            self.assertFalse(x[key])

    def test_missing_is_not_run(self):
        x=self.summarize(self.inputs()[:1])
        self.assertEqual(x["status"],"NOT_RUN")
        self.assertEqual(x["counts"]["NOT_RUN"],3)
        self.assertIsNone(x["foundation_jobs_consistent"])

    def test_failure_is_not_masked(self):
        rows=self.inputs()
        rows[0][0]["bad"]=True
        x=self.summarize(rows)
        self.assertEqual(x["status"],"FAIL")
        self.assertEqual(x["counts"]["FAIL"],1)

    def test_incompatible_foundation_runs(self):
        rows=self.inputs()
        rows[-1][0]["run_id"]=2
        x=self.summarize(rows)
        self.assertEqual(x["status"],"FAIL")
        self.assertFalse(x["foundation_jobs_consistent"])

    def test_duplicate_or_unknown_scope(self):
        row=self.inputs()[0]
        for inputs in ([row,row],[({"scope":"unknown"},Path("x"),"a"*40)],[]):
            with self.assertRaises(ValueError):
                self.summarize(inputs)


if __name__=="__main__":
    unittest.main()
