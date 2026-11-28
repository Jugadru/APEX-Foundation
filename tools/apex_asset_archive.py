"""Byte-level verification of a pinned historical native evidence ZIP.

No extraction, rendering, producer execution, or promotion.
Call only with a summary already authenticated by the Foundation audit.
"""
import hashlib
import io
from pathlib import Path
import stat
import zipfile

MAX_ARCHIVE = 32 * 1024 * 1024
MAX_EXPANDED = 128 * 1024 * 1024
MAX_ENTRIES = 512


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_archive(path, summary):
    meta = summary["private_zip"]
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_ARCHIVE + 1)
    require(len(raw) <= MAX_ARCHIVE and len(raw) == meta["bytes"],
            "archive size mismatch")
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == meta["sha256"], "archive SHA-256 mismatch")
    expected = {
        "summary": (meta["summary_sha256"], None),
        "lod_log": (summary["lod_switch"]["log_sha256"], None),
    }
    for row in summary["variants"]:
        name = row["name"]
        expected[name + "/asset"] = (row["asset_sha256"], row["bytes"])
        expected[name + "/report"] = (row["report_sha256"], None)
        if row["capture_sha256"] is not None:
            expected[name + "/capture"] = (row["capture_sha256"], None)
    require(len({d for d, _ in expected.values()}) == len(expected),
            "ambiguous expected evidence hashes")
    hashes = {}
    seen = set()
    expanded = 0
    count = 0
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            require(len(entries) <= MAX_ENTRIES, "too many ZIP entries")
            for entry in entries:
                name = entry.filename
                parts = name.rstrip("/").split("/")
                require(name == entry.orig_filename and not name.startswith("/")
                        and "\\" not in name and ":" not in name
                        and all(p not in ("", ".", "..") for p in parts),
                        "unsafe ZIP path")
                normalized = name.rstrip("/")
                require(normalized not in seen, "duplicate ZIP path")
                seen.add(normalized)
                kind = stat.S_IFMT(entry.external_attr >> 16)
                require(kind in (0, stat.S_IFDIR if entry.is_dir() else stat.S_IFREG)
                        and not entry.flag_bits & 1, "unsupported ZIP entry")
                if entry.is_dir():
                    require(entry.file_size == 0, "nonempty directory entry")
                    continue
                count += 1
                expanded += entry.file_size
                require(expanded <= MAX_EXPANDED, "ZIP expanded size limit")
                h = hashlib.sha256()
                actual = 0
                with archive.open(entry) as member:
                    while True:
                        chunk = member.read(65536)
                        if not chunk:
                            break
                        actual += len(chunk)
                        require(actual <= entry.file_size, "ZIP member size mismatch")
                        h.update(chunk)
                require(actual == entry.file_size, "ZIP member size mismatch")
                hashes.setdefault(h.hexdigest(), []).append((name, actual))
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError) as exc:
        raise ValueError("invalid ZIP evidence") from exc
    require(count == meta["files"], "archive file count mismatch")
    matched = {}
    for role, (expected_hash, size) in expected.items():
        hits = hashes.get(expected_hash, [])
        require(len(hits) == 1, "missing or ambiguous evidence: " + role)
        name, actual = hits[0]
        require(size is None or actual == size, "evidence size mismatch: " + role)
        matched[role] = name
    return {"archive_sha256": digest, "files_verified": count,
            "expanded_bytes": expanded, "matched_evidence": matched,
            "raw_artifacts_verified": True, "native_execution_repeated": False,
            "visual_qa_verified": False, "promotion": "BLOCKED",
            "execution_authorized": False, "release_authorized": False}
