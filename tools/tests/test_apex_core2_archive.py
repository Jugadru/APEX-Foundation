import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import apex_core2_archive as m
import apex_native_evidence as bridge
import apex_foundation_registry as reg


class Core2ArchiveTests(unittest.TestCase):
    def setUp(self):
        _, self.schemas = reg.load_registry()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "fast.zip"
        self.receipt = {"contract": "core2-fast-artifact-receipt.v1",
                        "repository": "Jugadru/APEX-Simulation", "scope": "CORE2_FAST_PR",
                        "revision": "a"*40, "base": "b"*40, "merge": "c"*40, "tree": "d"*40,
                        "pr": 200, "run_id": 1, "attempt": 1, "artifact_id": 2,
                        "size_bytes": 1, "sha256": "e"*64, "test_count": len(m.ALWAYS)}
        self.ident = {"schema": 1, "repo": self.receipt["repository"], "pr": 200,
                      "base": "b"*40, "head": "a"*40, "head_repo": self.receipt["repository"],
                      "merge": "c"*40, "tree": "d"*40, "run_id": 1, "attempt": 1}
        self.logs = {k[:-3]+".log": (v+"\n").encode() for k,v in m.ALWAYS.items()}
        self.native = dict(self.ident, status="PASS", scope="FAST_ONLY", draft_at_check=False,
                           limitations=["Only fixture scope"], tests=[
            {"fixture": k, "marker": v, "log_sha256": hashlib.sha256(self.logs[k[:-3]+".log"]).hexdigest()}
            for k,v in m.ALWAYS.items()])
        plan = "\n".join(k+"|"+v for k,v in m.ALWAYS.items())+"\n"
        self.files = dict(self.logs, **{"premerge-identity.json": json.dumps(self.ident),
                    "premerge-receipt.json": json.dumps(self.native), "fast-plan.tsv": plan,
                    "test-plan.txt": plan, "lab-perf/report.json": json.dumps(
                        {"status":"PASS","cases":4,"total_ticks":2000})})
        self.write()

    def write(self, extra=(), prefix=m.PREFIX, directories=(), sidecars=()):
        with zipfile.ZipFile(self.path, "w", compression=zipfile.ZIP_DEFLATED) as z:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                for name in directories:
                    z.writestr(name, b"")
                for name,data in list(self.files.items())+list(extra):
                    z.writestr(prefix+name,data)
                for name,data in sidecars:
                    z.writestr(name,data)
        raw=self.path.read_bytes()
        self.receipt.update(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

    def check(self, **change):
        return bridge.verify(dict(self.receipt, **change), self.path, self.receipt["revision"], self.schemas)

    def test_valid_scoped_archive(self):
        x=self.check()
        self.assertEqual(x["verified_test_logs"],5)
        self.assertTrue(x["crc_verified"])
        for k in ("live_attestation","receipt_authenticity_verified","merge_authorized",
                  "release_authorized","source_checkout_verified","native_runtime_executed"):
            self.assertFalse(x[k])

    def test_root_relative_archive(self):
        self.write(prefix="")
        self.assertEqual(self.check()["verified_test_logs"], 5)

    def test_directory_records_in_both_layouts(self):
        for prefix in ("", m.PREFIX):
            dirs = (prefix, prefix+"lab-perf/") if prefix else ("lab-perf/",)
            self.write(prefix=prefix, directories=dirs)
            self.assertEqual(self.check()["status"], "PASS")

    def test_mixed_roots_rejected(self):
        self.write(prefix="", extra=[("ci-results/fast-plan.tsv", b"duplicate")])
        with self.assertRaises(ValueError):
            self.check()

    def test_root_traversal_and_file_parent_rejected(self):
        for name in ("../secret", "/absolute", "lab-perf/../secret",
                     "lab-perf", "lab-perf/report.json/extra", "back\\slash"):
            self.write(prefix="", extra=[(name, b"x")])
            with self.assertRaises(ValueError):
                self.check()

    def test_producer_root_sidecars(self):
        self.write(directories=("qa/", "qa/stabilization_0667/"),
                   sidecars=[("godot-import.log", b"APEX_CI_IMPORT_PASS\n"),
                             ("qa/stabilization_0667/pitwall_1600.png", b"fixture bytes"),
                             ("qa/quality_0923/center_demo.png", b"fixture bytes"),
                             ("qa/smart_graphics_0923/demo.png", b"fixture bytes")])
        self.assertEqual(self.check()["verified_test_logs"], 5)

    def test_unknown_sidecars_and_evidence_aliases_rejected(self):
        for name in ("fast-plan.tsv", "premerge-receipt.json", "qa/unknown.png",
                     "qa/quality_0923/center_demo.exe", "qa/smart_graphics_0923/../x.png",
                     "godot-import.log/child"):
            self.write(sidecars=[(name, b"unexpected")])
            with self.assertRaises(ValueError):
                self.check()

    def test_sidecar_crc_even_after_outer_rehash(self):
        # ZIP_STORED gives a deterministic byte mutation without changing lengths.
        with zipfile.ZipFile(self.path, "w", compression=zipfile.ZIP_STORED) as z:
            for name,data in self.files.items():
                z.writestr(m.PREFIX+name,data)
            z.writestr("godot-import.log", b"SIDECAR_UNIQUE_MARKER")
        raw=self.path.read_bytes().replace(b"SIDECAR_UNIQUE_MARKER", b"SIDECAR_UNIQUE_MARKEX", 1)
        self.path.write_bytes(raw)
        self.receipt.update(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        with self.assertRaises((ValueError,zipfile.BadZipFile)):
            self.check()

    def test_external_identity(self):
        for change in ({"base":"e"*40},{"run_id":4},{"sha256":"f"*64},{"test_count":6},
                       {"scope":"HYPER_ISOLATED_LAB"},{"pr":True}):
            with self.assertRaises(ValueError):
                self.check(**change)

    def test_native_receipt_mismatch(self):
        self.files["premerge-receipt.json"]=json.dumps(dict(self.native,tree="e"*40))
        self.write()
        with self.assertRaises(ValueError):
            self.check()

    def test_plan_mismatch(self):
        self.files["test-plan.txt"] += "extra.gd|EXTRA_PASS\n"
        self.write()
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_invariant(self):
        self.files["fast-plan.tsv"]="other.gd|OTHER_PASS\n"
        self.write()
        with self.assertRaises(ValueError):
            self.check()

    def test_log_tampering(self):
        name=next(iter(self.logs))
        self.files[name]+=b"tampered\n"
        self.write()
        with self.assertRaises(ValueError):
            self.check()

    def test_rehashed_error_log(self):
        row=self.native["tests"][0]
        name=row["fixture"][:-3]+".log"
        self.files[name]+=b"SCRIPT ERROR: failed\n"
        row["log_sha256"]=hashlib.sha256(self.files[name]).hexdigest()
        self.files["premerge-receipt.json"]=json.dumps(self.native)
        self.write()
        with self.assertRaises(ValueError):
            self.check()

    def test_performance_contract(self):
        self.files["lab-perf/report.json"]=json.dumps({"status":"PASS","cases":4,"total_ticks":1999})
        self.write()
        with self.assertRaises(ValueError):
            self.check()

    def test_paths_and_duplicates(self):
        for name in ("../secret","fast-plan.tsv"):
            self.write(extra=[(name,b"x")])
            with self.assertRaises(ValueError):
                self.check()


if __name__ == "__main__":
    unittest.main()
