import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_historical_roster as m
import apex_foundation_registry as r
import apex_core2_metadata as core


class HistoricalRosterTests(unittest.TestCase):
    def setUp(self):
        _,self.schemas=r.load_registry()
        self.ref=core.parse(core.load_bytes(m.REFERENCE,m.MAX_REFERENCE))
        self.revision=self.ref["source_revision"]
        self.report={"body":{"catalog":{
            "teams":[{"index":i,"name":t["native_name"]} for i,t in enumerate(self.ref["teams"])],
            "drivers":[{"team_index":i,"slot":j,"name":d["native_name"]}
                       for i,t in enumerate(self.ref["teams"]) for j,d in enumerate(t["drivers"])]}}}
        self.verification={"source_bytes_verified":True,"body_sha256":"a"*64}

    def audit(self):
        with patch.object(m.core,"verify",return_value=self.verification):
            return m.audit(self.report,self.revision,Path("fixture"),self.ref,self.schemas)

    def test_opening_and_additional_participant_distinct(self):
        x=self.audit()
        self.assertEqual((x["status"],x["teams_matching"],x["opening_drivers_matching"]),("PASS",12,24))
        self.assertEqual(x["reference_participant_count"],25)
        self.assertEqual(x["additional_participants"][0]["observed_round"],13)
        self.assertNotIn(x["additional_participants"][0]["id"],[d["historical_id"] for d in x["drivers"]])
        self.assertEqual(x["adoption_status"],"BLOCKED")
        for key in ("full_season_roster_verified","persistent_native_identity_mapped","content_imported",
                    "runtime_applied","execution_authorized","release_authorized"):
            self.assertFalse(x[key])

    def test_native_slot_order_not_historical_identity(self):
        rows=self.report["body"]["catalog"]["drivers"]
        rows[0]["name"],rows[1]["name"]=rows[1]["name"],rows[0]["name"]
        x=self.audit()
        self.assertEqual(x["status"],"PASS")
        self.assertEqual(x["drivers"][0]["historical_id"],self.ref["teams"][0]["drivers"][1]["id"])

    def test_wrong_team_and_unknown_identity(self):
        rows=self.report["body"]["catalog"]["drivers"]
        rows[0]["name"],rows[2]["name"]=rows[2]["name"],rows[0]["name"]
        self.assertEqual(self.audit()["status"],"FAIL")

    def test_duplicate_ids_codes_and_names(self):
        for key in ("id","native_name","reference_code"):
            ref=copy.deepcopy(self.ref)
            ref["teams"][1]["drivers"][0][key]=ref["teams"][0]["drivers"][0][key]
            with self.assertRaises(ValueError):
                m.validate_reference(ref,self.schemas["historical-roster-reference.v1"])

    def test_wrong_replacement_team(self):
        self.ref["additional_participants"][0]["team_id"]=self.ref["teams"][0]["id"]
        with self.assertRaises(ValueError):
            self.audit()

    def test_rights_remain_unverified(self):
        self.ref["rights_state"]="APPROVED"
        with self.assertRaises(ValueError):
            self.audit()

    def test_revision_and_source_failure(self):
        with patch.object(m.core,"verify",side_effect=ValueError("source mismatch")):
            with self.assertRaisesRegex(ValueError,"source mismatch"):
                m.audit(self.report,self.revision,Path("fixture"),self.ref,self.schemas)
        with self.assertRaises(ValueError):
            m.audit(self.report,"b"*40,Path("fixture"),self.ref,self.schemas)


if __name__=="__main__":
    unittest.main()
