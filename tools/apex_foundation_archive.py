"""Audit legacy Foundation CI archives without inferring embedded Git identity."""
import hashlib
import io
from pathlib import Path
import re
import stat
import zipfile
import zlib

import apex_foundation_registry as registry
from apex_core2_metadata import load_bytes, parse

MAX_ZIP = 8 * 1024 * 1024
MAX_MEMBER = 8 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,120}\.(?:log|json)\Z")
SHA = re.compile(r"[0-9a-f]{40}\Z")
MINIMUM = {"python.log", "doctor.log", "scenario.log", "reconciliation.log", "tests.log"}
CONTRACTS = {"python.log", "registry.log", "tests.log", "core2-adapter-verification.json",
             "hyper-adapter-verification.json", "integration-doctor.log", "integration-scenario.log"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_archive(raw):
    values = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = z.infolist()
        require(0 < len(entries) <= 100 and sum(x.file_size for x in entries) <= MAX_TOTAL,
                "archive bounds")
        for info in entries:
            name = info.filename
            require(info.orig_filename == name and NAME.fullmatch(name) and name not in values
                    and not info.is_dir(), "unsafe or duplicate member")
            require(stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG)
                    and not info.flag_bits & 1 and info.compress_type in (0, 8)
                    and 0 <= info.file_size <= MAX_MEMBER and 0 <= info.compress_size <= MAX_ZIP,
                    "unsupported member")
            with z.open(info) as handle:
                data = handle.read(MAX_MEMBER + 1)
            require(len(data) == info.file_size and len(data) <= MAX_MEMBER
                    and zlib.crc32(data) & 0xffffffff == info.CRC, "member integrity")
            values[name] = data
    return values


def verify(receipt, archive_path, revision, schemas):
    registry.check(receipt, schemas["foundation-ci-artifact-receipt.v1"])
    require(isinstance(revision, str) and SHA.fullmatch(revision)
            and revision == receipt["revision"], "expected exact external revision")
    for name, limit in (("run_id",10**16),("attempt",1000),("artifact_id",10**16),
                        ("size_bytes",MAX_ZIP),("test_count",100000)):
        require(0 < receipt[name] <= limit, "receipt bound: " + name)
    raw = load_bytes(Path(archive_path), MAX_ZIP)
    require(len(raw) == receipt["size_bytes"] and hashlib.sha256(raw).hexdigest() == receipt["sha256"],
            "archive size or SHA-256 mismatch")
    files = read_archive(raw)
    minimum = receipt["scope"] == "FOUNDATION_PYTHON310"
    require((set(files) == MINIMUM if minimum else CONTRACTS <= set(files)), "scope member coverage")
    require(files["python.log"].decode("utf-8").strip() == "Python " + receipt["python"],
            "interpreter mismatch")
    require(not minimum or receipt["python"] == "3.10.22", "minimum interpreter mismatch")
    lines = files["tests.log"].decode("utf-8").splitlines()
    totals = [x for x in lines if re.fullmatch(r"Ran [0-9]+ tests? in [0-9]+(?:\.[0-9]+)?s", x)]
    tail = [x.strip() for x in lines if x.strip()]
    require(len(totals) == 1 and re.fullmatch(r"Ran " + str(receipt["test_count"]) +
            r" tests? in [0-9]+(?:\.[0-9]+)?s", totals[0]) and tail[-2:] == [totals[0], "OK"]
            and not any(re.match(r"^(?:FAIL:|ERROR:|FAILED\b|Traceback \(most recent call last\):)", x)
                        or re.search(r"\.\.\. (?:skipped\b|expected failure|unexpected success|FAIL|ERROR)", x)
                        for x in lines), "test summary mismatch or incomplete coverage")
    # The existing suite runs unittest -v. Count distinct individual successes
    # rather than trusting the final summary alone.
    successes = [x.rsplit(" ... ", 1)[0] for x in lines if x.startswith("test_") and x.endswith(" ... ok")]
    require(len(successes) == len(set(successes)) == receipt["test_count"], "individual test coverage")
    if not minimum:
        for key in ("core2-adapter-verification.json", "hyper-adapter-verification.json"):
            row = parse(files[key])
            require(type(row) is dict and row.get("status") == "PASS"
                    and row.get("source_bytes_verified") is True
                    and row.get("execution_authorized") is False, "adapter report mismatch")
    return {"status":"PASS","scope":"legacy Foundation local ZIP and test-log consistency only",
            "repository":receipt["repository"],"revision":revision,"run_id":receipt["run_id"],
            "attempt":receipt["attempt"],"artifact_id":receipt["artifact_id"],
            "archive_sha256":receipt["sha256"],"archive_bytes_verified":True,"crc_verified":True,
            "test_count":len(successes),"python":receipt["python"],
            "embedded_revision_verified":False,"receipt_authenticity_verified":False,
            "live_attestation":False,"source_checkout_verified":False,"native_runtime_executed":False,
            "sporting_parity_verified":False,"execution_authorized":False,"release_authorized":False}
