import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import apex_native_isolation as m


class NativeIsolationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()
        self.rows={(c,p):{"consumer":c,"phase":p,"version":[4,7,2],"status":"stable",
                   "settings":dict(m.EXPECTED),"controller":True if c=="hyper" else None,
                   "user_dir":str(self.root/c/"data"/"APEX_0650_SOUL_STAFF"),
                   "marker_existed":p=="read","marker_value":"foundation-probe-v080-"+c}
                   for c in m.CONSUMERS for p in m.PHASES}

    def test_isolation_pass_without_adoption(self):
        result=m.verify(self.rows,self.root)
        self.assertEqual(result["native_probes"],4)
        self.assertTrue(result["distinct_user_directories"])
        self.assertEqual(result["runtime_adoption"],"BLOCKED")
        self.assertFalse(result["save_compatibility_between_engines_verified"])

    def test_missing_or_cross_scope_probe(self):
        rows=copy.deepcopy(self.rows)
        rows.pop(("hyper","read"))
        with self.assertRaises(ValueError):
            m.verify(rows,self.root)
        self.rows["core2","read"]["consumer"]="hyper"
        with self.assertRaises(ValueError):
            m.verify(self.rows,self.root)

    def test_colliding_paths_and_foreign_marker(self):
        for key,value in (("user_dir",self.rows["core2","read"]["user_dir"]),
                          ("marker_value","foundation-probe-v080-core2"),("marker_existed",False)):
            rows=copy.deepcopy(self.rows)
            rows["hyper","read"][key]=value
            with self.assertRaises(ValueError):
                m.verify(rows,self.root)

    def test_wrong_version_controller_or_setting(self):
        for key,value in (("version",[4,7,1]),("controller",False),
                          ("settings",dict(m.EXPECTED,**{"display/window/size/viewport_width":True}))):
            rows=copy.deepcopy(self.rows)
            rows["hyper","read"][key]=value
            with self.assertRaises(ValueError):
                m.verify(rows,self.root)

    def test_marker_parser(self):
        line=m.PREFIX+json.dumps(self.rows["core2","write"])
        self.assertEqual(m.read_probe(line),self.rows["core2","write"])
        for log in ("",line+"\n"+line,line+"\nSCRIPT ERROR: fail"):
            with self.assertRaises(ValueError):
                m.read_probe(log)


if __name__=="__main__":
    unittest.main()
