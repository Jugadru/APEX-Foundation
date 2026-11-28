"""Core 2 FAST PR artifact consistency; never authorize merging or execution."""
import hashlib
import io
from pathlib import Path
import re
import stat
import zipfile
import zlib

import apex_foundation_registry as registry
from apex_core2_metadata import load_bytes, parse, canonical

MAX_ARCHIVE = 32 * 1024 * 1024
MAX_MEMBER = 16 * 1024 * 1024
MAX_TOTAL = 64 * 1024 * 1024
MAX_MEMBERS = 200
PREFIX = "ci-results/"
SHA = re.compile(r"[0-9a-f]{40}\Z")
ROW = re.compile(r"[A-Za-z0-9_-]+\.gd\|[A-Za-z0-9_ .:-]{3,120}\Z")
SAFE = re.compile(r"(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\Z")
# Sidecars are explicitly listed in the pinned producer's upload-artifact step.
SIDECAR = re.compile(r"(?:godot-import\.log|qa/stabilization_0667/pitwall_(?:1600|1920)\.png|qa/quality_0923/center_[A-Za-z0-9_.-]*\.png|qa/smart_graphics_0923/[A-Za-z0-9_.-]+\.png)\Z")
SIDECAR_DIRS = {"qa", "qa/stabilization_0667", "qa/quality_0923", "qa/smart_graphics_0923"}
BAD = re.compile(r"(^ERROR:|SCRIPT ERROR:|Parse Error:)", re.I | re.M)
ALWAYS = {
    "apex_lab_track_smoke.gd": "APEX_LAB_TRACK_PASS",
    "apex_lab_performance_probe.gd": "APEX_LAB_PERF_PASS",
    "race_launch_14_test.gd": "RACE_LAUNCH_14_PASS",
    "replay_0660_test.gd": "REPLAY_UNIT_PASS",
    "pit_incidents_double_stack_test.gd": "APEX INCIDENT DOUBLE STACK OK",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_archive(raw):
    """Support producer sidecars without mixing evidence roots or extracting."""
    result = {}
    directories = set()
    seen = set()
    original_files = set()
    original_dirs = set()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        require(1 <= len(entries) <= MAX_MEMBERS, "archive member count")
        require(sum(x.file_size for x in entries) <= MAX_TOTAL, "archive total size")
        wrapped = any(x.filename.startswith(PREFIX) for x in entries)
        for info in entries:
            name = info.filename
            directory = info.is_dir()
            path = name[:-1] if directory else name
            require(info.orig_filename == name and SAFE.fullmatch(path)
                    and all(p not in (".", "..") for p in path.split("/"))
                    and name not in seen, "unsafe or duplicate archive member: " + repr(name)[:160])
            seen.add(name)
            sidecar = wrapped and not name.startswith(PREFIX)
            if sidecar:
                require((directory and path in SIDECAR_DIRS)
                        or (not directory and SIDECAR.fullmatch(name)),
                        "mixed archive roots: " + repr(name)[:160])
            relative = name[len(PREFIX):] if wrapped and not sidecar else name
            # Track raw paths as well as normalized evidence paths.
            (original_dirs if directory else original_files).add(path)
            mode = stat.S_IFMT(info.external_attr >> 16)
            require(not info.flag_bits & 1
                    and info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                    and 0 <= info.file_size <= MAX_MEMBER
                    and 0 <= info.compress_size <= MAX_ARCHIVE, "unsupported archive member: " + repr(name)[:160])
            if directory:
                require(mode in (0, stat.S_IFDIR) and info.file_size == 0 and info.CRC == 0,
                        "invalid directory record: " + repr(name)[:160])
            else:
                require(mode in (0, stat.S_IFREG), "non-regular archive member: " + repr(name)[:160])
            with archive.open(info) as member:
                data = member.read(MAX_MEMBER + 1)
            require(len(data) == info.file_size and len(data) <= MAX_MEMBER
                    and (zlib.crc32(data) & 0xffffffff) == info.CRC, "member integrity")
            # Sidecars are byte/CRC checked but cannot supply FAST evidence.
            if sidecar:
                continue
            if directory:
                directories.add(relative.rstrip("/"))
            else:
                require(relative and relative not in result, "duplicate normalized member")
                result[relative] = data
        require(not (original_files & original_dirs), "raw file/directory collision")
        for name in original_files | original_dirs:
            parts = name.split("/")
            require(not any("/".join(parts[:i]) in original_files for i in range(1, len(parts))),
                    "raw file used as parent directory")
        require(not (set(result) & directories), "file/directory collision")
        for name in set(result) | directories:
            parts = name.split("/")
            require(not any("/".join(parts[:i]) in result for i in range(1, len(parts))),
                    "file used as parent directory")
    return result


def plan(data):
    rows = data.decode("utf-8").splitlines()
    require(0 < len(rows) <= 100 and len(rows) == len(set(rows))
            and all(ROW.fullmatch(x) for x in rows), "invalid FAST plan")
    result = dict(x.split("|") for x in rows)
    require(len(result) == len(rows) and all(result.get(k) == v for k, v in ALWAYS.items()),
            "FAST invariant missing or ambiguous")
    return result


def verify(receipt, archive_path, revision, schemas):
    registry.check(receipt, schemas["core2-fast-artifact-receipt.v1"])
    require(isinstance(revision, str) and SHA.fullmatch(revision)
            and revision == receipt["revision"], "expected exact candidate SHA")
    for field, limit in (("pr", 10**9), ("run_id", 10**16), ("attempt", 1000),
                         ("artifact_id", 10**16), ("size_bytes", MAX_ARCHIVE), ("test_count", 100)):
        require(0 < receipt[field] <= limit, "receipt bound: " + field)
    raw = load_bytes(Path(archive_path), MAX_ARCHIVE)
    require(len(raw) == receipt["size_bytes"]
            and hashlib.sha256(raw).hexdigest() == receipt["sha256"], "archive size or SHA-256 mismatch")
    files = read_archive(raw)
    def get(name):
        require(name in files, "missing evidence: " + name)
        return files[name]
    identity = parse(get("premerge-identity.json"))
    expected = {"schema": 1, "repo": receipt["repository"], "pr": receipt["pr"],
                "base": receipt["base"], "head": revision, "head_repo": receipt["repository"],
                "merge": receipt["merge"], "tree": receipt["tree"],
                "run_id": receipt["run_id"], "attempt": receipt["attempt"]}
    require(canonical(identity) == canonical(expected), "premerge identity mismatch")
    native = parse(get("premerge-receipt.json"))
    require(type(native) is dict and set(native) == set(expected) |
            {"status", "scope", "draft_at_check", "tests", "limitations"}, "native receipt fields")
    require(canonical({k: native[k] for k in expected}) == canonical(expected)
            and native["status"] == "PASS" and native["scope"] == "FAST_ONLY"
            and type(native["draft_at_check"]) is bool, "native receipt identity or scope")
    require(type(native["limitations"]) is list and 0 < len(native["limitations"]) <= 10
            and all(type(x) is str and 0 < len(x) <= 500 for x in native["limitations"]),
            "native receipt limitations")
    scheduled = plan(get("fast-plan.tsv"))
    executed = plan(get("test-plan.txt"))
    require(scheduled == executed and len(executed) == receipt["test_count"], "FAST plan mismatch")
    checks = native["tests"]
    require(type(checks) is list and len(checks) == len(executed), "receipt test coverage")
    seen = set()
    for row in checks:
        require(type(row) is dict and set(row) == {"fixture", "marker", "log_sha256"},
                "invalid test row")
        fixture, marker = row["fixture"], row["marker"]
        require(type(fixture) is str and fixture in executed and fixture not in seen
                and marker == executed[fixture], "test receipt mismatch")
        seen.add(fixture)
        data = get(fixture[:-3] + ".log")
        require(bool(data) and hashlib.sha256(data).hexdigest() == row["log_sha256"],
                "test log SHA-256 mismatch")
        log = data.decode("utf-8")
        require(marker in log and not BAD.search(log), "missing success marker or engine error")
    perf = parse(get("lab-perf/report.json"))
    require(type(perf) is dict and perf.get("status") == "PASS"
            and type(perf.get("cases")) is int and perf["cases"] == 4
            and type(perf.get("total_ticks")) is int and perf["total_ticks"] == 2000,
            "LAB performance coverage mismatch")
    return {"status": "PASS", "scope": "local Core 2 FAST PR archive consistency only",
            "repository": receipt["repository"], "revision": revision, "base": receipt["base"],
            "merge": receipt["merge"], "tree": receipt["tree"], "run_id": receipt["run_id"],
            "attempt": receipt["attempt"], "artifact_id": receipt["artifact_id"],
            "archive_sha256": receipt["sha256"], "archive_bytes_verified": True, "crc_verified": True,
            "verified_test_logs": len(seen), "lab_cases": 4, "lab_ticks": 2000,
            "draft_at_check": native["draft_at_check"], "receipt_authenticity_verified": False,
            "live_attestation": False, "source_checkout_verified": False,
            "native_runtime_executed": False, "sporting_parity_verified": False,
            "merge_authorized": False, "execution_authorized": False, "release_authorized": False}
