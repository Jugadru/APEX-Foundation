import copy
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apex_asset_archive import verify_archive


def sha(data):
    return hashlib.sha256(data).hexdigest()


class AssetArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "fixture.zip"
        self.entries = [("summary.json", b"summary"), ("lod.log", b"lod"),
                        ("a.glb", b"asset"), ("a.json", b"report"),
                        ("a.png", b"capture")]
        self.summary = {"private_zip": {"summary_sha256": sha(b"summary")},
                        "lod_switch": {"log_sha256": sha(b"lod")},
                        "variants": [{"name": "fixture", "bytes": 5,
                                      "asset_sha256": sha(b"asset"),
                                      "report_sha256": sha(b"report"),
                                      "capture_sha256": sha(b"capture")}]}
        self.write()

    def write(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(self.path, "w") as archive:
                for name, data in self.entries:
                    archive.writestr(name, data)
        raw = self.path.read_bytes()
        self.summary["private_zip"].update(
            bytes=len(raw), sha256=sha(raw), files=len(self.entries))

    def test_exact_bytes_only(self):
        result = verify_archive(self.path, self.summary)
        self.assertEqual(len(result["matched_evidence"]), 5)
        self.assertTrue(result["raw_artifacts_verified"])
        self.assertFalse(result["native_execution_repeated"])
        self.assertFalse(result["release_authorized"])
        self.assertEqual(result["promotion"], "BLOCKED")

    def test_wrong_hash(self):
        self.summary["private_zip"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verify_archive(self.path, self.summary)

    def test_missing_evidence(self):
        self.entries.pop()
        self.write()
        with self.assertRaisesRegex(ValueError, "missing or ambiguous"):
            verify_archive(self.path, self.summary)

    def test_duplicate_digest(self):
        self.entries.append(("copy.glb", b"asset"))
        self.write()
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            verify_archive(self.path, self.summary)

    def test_duplicate_path(self):
        self.entries.append(("a.glb", b"other"))
        self.write()
        with self.assertRaisesRegex(ValueError, "duplicate ZIP"):
            verify_archive(self.path, self.summary)

    def test_unsafe_path(self):
        self.entries.append(("../outside", b"x"))
        self.write()
        with self.assertRaisesRegex(ValueError, "unsafe ZIP"):
            verify_archive(self.path, self.summary)

    def test_asset_size_and_count(self):
        wrong = copy.deepcopy(self.summary)
        wrong["variants"][0]["bytes"] += 1
        with self.assertRaisesRegex(ValueError, "evidence size"):
            verify_archive(self.path, wrong)
        wrong = copy.deepcopy(self.summary)
        wrong["private_zip"]["files"] += 1
        with self.assertRaisesRegex(ValueError, "file count"):
            verify_archive(self.path, wrong)


if __name__ == "__main__":
    unittest.main()
