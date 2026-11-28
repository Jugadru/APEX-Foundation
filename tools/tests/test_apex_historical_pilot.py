import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import apex_historical_pilot as m
import apex_foundation_registry as r
import apex_core2_metadata as core
import apex_sdk


class HistoricalPilotTests(unittest.TestCase):
    def setUp(self):
        _, self.schemas = r.load_registry()
        self.reference = core.parse(core.load_bytes(m.REFERENCE,m.MAX_REFERENCE))
        self.revision = self.reference["source_revision"]
        self.report = {"body":{"catalog":{"circuits":[{"code":x["code"],"laps":x["winner_laps"]}
                      for x in self.reference["rounds"]]}}}
        self.verified = {"source_bytes_verified":True,"body_sha256":"a"*64,
                         "counts":{"teams":12,"drivers":24,"circuits":20}}

    def audit(self,revision=None):
        with patch.object(m.core,"verify",return_value=self.verified) as verify:
            result=m.audit(self.report,revision or self.revision,Path("fixture"),self.reference,self.schemas)
            verify.assert_called_once_with(self.report,self.schemas["core2-metadata.v1"],
                                           revision or self.revision,Path("fixture"))
            return result

    def test_reference_shape_and_order(self):
        rows=m.validate_reference(self.reference,self.schemas["historical-calendar-reference.v1"])
        self.assertEqual(len(rows),20)
        self.assertEqual((rows[0]["code"],rows[-1]["code"]),("AUS","BRA"))

    def test_full_match_without_adoption(self):
        result=self.audit()
        self.assertEqual((result["status"],result["rounds_matching"]),("PASS",20))
        self.assertEqual(result["adoption_status"],"BLOCKED")
        for key in ("roster_historical_verified","scheduled_laps_verified","host_country_verified",
                    "reference_live_verified","persistent_identity_mapped","content_imported",
                    "native_runtime_verified","runtime_applied","execution_authorized","release_authorized"):
            self.assertFalse(result[key])

    def test_lap_and_order_mismatch(self):
        self.report["body"]["catalog"]["circuits"][0]["laps"]=1
        self.report["body"]["catalog"]["circuits"][1]["code"]="ZZZ"
        result=self.audit()
        self.assertEqual((result["status"],result["rounds_matching"]),("FAIL",18))

    def test_rights_cannot_be_promoted(self):
        for change in ({"rights_state":"APPROVED"},{"usage":"PRODUCTION"},{"season":2026},
                       {"source_url":"https://example.invalid"},{"extra":True}):
            with self.assertRaises(ValueError):
                m.validate_reference(dict(self.reference,**change),self.schemas["historical-calendar-reference.v1"])

    def test_invalid_rounds(self):
        for change in ({"round":2},{"date":"2012-02-30"},{"winner_laps":0},{"code":"MAL"}):
            ref=copy.deepcopy(self.reference)
            ref["rounds"][0].update(change)
            with self.assertRaises(ValueError):
                m.validate_reference(ref,self.schemas["historical-calendar-reference.v1"])

    def test_unreviewed_revision(self):
        with self.assertRaises(ValueError):
            self.audit("b"*40)

    def test_verification_failure_propagates(self):
        with patch.object(m.core,"verify",side_effect=ValueError("source bytes mismatch")):
            with self.assertRaisesRegex(ValueError,"source bytes mismatch"):
                m.audit(self.report,self.revision,Path("fixture"),self.reference,self.schemas)

    def test_gateway_denies_local_source_inputs(self):
        sdk=apex_sdk.FoundationSDK()
        for profile in ("reader","planner"):
            self.assertEqual(sdk.call("data.historical-pilot",profile=profile)["response"]["status"],"BLOCKED")


if __name__ == "__main__":
    unittest.main()
