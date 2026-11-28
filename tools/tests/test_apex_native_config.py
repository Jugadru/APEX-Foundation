import copy
import hashlib
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_native_config as m
import apex_core2_metadata as core
import apex_foundation_registry as r
import apex_sdk


class NativeConfigTests(unittest.TestCase):
    def setUp(self):
        _,schemas=r.load_registry()
        self.schema=schemas["native-config-reference.v1"]
        self.ref=core.parse(core.load_bytes(m.REFERENCE,m.LIMIT))

    def test_coverage_and_consumer_specific_flag(self):
        rows=m.validate_reference(self.ref,self.schema)
        self.assertEqual(len(rows["core2"]["settings"]),12)
        self.assertEqual(len(rows["hyper"]["settings"]),13)
        self.assertNotIn("apex2/primary_controller",{x["key"] for x in rows["core2"]["settings"]})

    def test_reject_stale_cross_consumer_or_write_scope(self):
        for change in ({"revision":"a"*40},{"path":"game/project.godot"},
                       {"runtime_adoption":"APPROVED"},{"usage":"WRITE"}):
            ref=copy.deepcopy(self.ref)
            ref["entries"][0].update(change)
            with self.assertRaises(ValueError):
                m.validate_reference(ref,self.schema)

    def test_setting_coverage(self):
        ref=copy.deepcopy(self.ref)
        ref["entries"][0]["settings"].pop()
        with self.assertRaises(ValueError):
            m.validate_reference(ref,self.schema)

    def test_literal_parser_preserves_types_and_strings(self):
        raw=b'config_version=5\n[application]\nconfig/name="A=B"\nconfig/use_custom_user_dir=true\n'
        self.assertEqual(m.declarations(raw),{"config_version":"5","application/config/name":'"A=B"',
                         "application/config/use_custom_user_dir":"true"})

    def test_reject_duplicate_and_multiline_declarations(self):
        for raw in (b'a=1\na=2',b'[a]\nx=1\n[a]\ny=2',b'[a]\nx=[\n1,\n]',b'[a]\nx=\x00'):
            with self.assertRaises(ValueError):
                m.declarations(raw)

    def test_exact_blob_and_literal_match(self):
        raw=b'config_version=5\n[application]\nconfig/use_custom_user_dir=true\n'
        row={"git_blob":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
             "settings":[{"key":"config_version","literal":"5"},
                         {"key":"application/config/use_custom_user_dir","literal":"true"}]}
        self.assertEqual(m.verify_bytes(raw,row)["config_version"],"5")
        with self.assertRaisesRegex(ValueError,"blob mismatch"):
            m.verify_bytes(raw+b"\n",row)
        row["settings"][0]["literal"]="6"
        with self.assertRaisesRegex(ValueError,"declaration mismatch"):
            m.verify_bytes(raw,row)

    def test_sdk_boundary(self):
        sdk=apex_sdk.FoundationSDK()
        for profile in ("reader","planner"):
            self.assertEqual(sdk.call("config.native-inspect",profile=profile)["response"]["status"],"BLOCKED")


if __name__=="__main__":
    unittest.main()
