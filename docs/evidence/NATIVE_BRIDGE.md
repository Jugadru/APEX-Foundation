# Native Evidence Bridge — v0.7.0 candidate

First native format: existing Hyper FAST isolated longitudinal artifact. The verifier is offline, never fetches, extracts or executes an archive; it checks exact caller-supplied revision, ZIP byte size/SHA-256, two allowlisted members, bounded decompression and CRC, embedded body digest and native fixture marker/parameters. It reuses the Hyper metadata schema and source declaration validation without running consumer code. Receipt metadata supplied by the caller is not authenticated. PASS is not proof of GitHub origin, live CI, actual source checkout, sporting parity, native execution or release approval. SDK deliberately blocks the explicit local tool in both profiles.

Example observed receipt: `hyper-native-receipt.example.json`, native run 46138705918, integrated producer revision 67c0f449e31e181a8bcbc8d47040d799463b3cd5. Archive SHA and size observed in GitHub API, body digest from exact Foundation run 46138744337, marker from native log. Raw ZIP audit NOT_RUN at this update (local runtime unavailable). No archive bundled or automatically downloaded.

    python3 tools/apex_native_evidence.py docs/evidence/hyper-native-receipt.example.json /path/to/archive.zip --revision 67c0f449e31e181a8bcbc8d47040d799463b3cd5

Nine synthetic regression tests cover byte integrity, bounds, CRC, duplicate and unknown members, scope and revision mismatch, native marker and parameter mismatch, gateway isolation. Existing contracts and evidence catalog remain unchanged. Further candidate work: actual archived artifact verification, Core 2 FAST receipt format, Foundation archive integrity without unsupported identity claims, and scoped cross-producer reporting. Do not promote or merge before exact native artifact evidence and full Foundation CI. Rollback revert independently.

## Core 2 FAST PR archive

Same explicit CLI, separate closed receipt `core2-fast-artifact-receipt.v1`. Verify the existing producer's `ci-results/` archive: exact PR/base/head/merge/tree/run/attempt, preflight and final receipt equality, planned and executed fixture sets, five invariant markers, every recorded fixture log SHA-256 and engine-error scan, LAB report 4 cases/2000 ticks. Bounds: 32 MiB compressed, 16 MiB/member, 64 MiB total, 200 members. No extraction or execution; CRC is checked for all accepted members. No claim of live identity, source checkout, benchmark improvement or authorization to merge. Example metadata from CI run 46079911766 and artifact 15236189875; raw archive verification by this new verifier NOT_RUN. Nine synthetic regressions. Foundation-specific format remains pending.

    python3 tools/apex_native_evidence.py docs/evidence/core2-fast-receipt.example.json /path/to/archive.zip --revision 67acfce84208dae53e09594e0fb2559b2070b8bc

## Foundation legacy CI archives

Two distinct scopes: contracts and minimum interpreter. Check exact external receipt identity, archive length and SHA-256, safe flat members, CRC, Python version, final unittest summary and distinct individual successes. Contracts require the two successful metadata verification reports; minimum interpreter requires exact known five members. Historical archives do not embed their own checkout SHA; `embedded_revision_verified` stays false. Receipt authenticity and live attestation also remain false. Six synthetic tests. Example receipts describe artifacts 15261980240 and 15261639026 of run 46140346452; real archive verification remains NOT_RUN.

## Unified scoped summary

`python3 tools/apex_native_evidence_summary.py --input RECEIPT ZIP EXPECTED_SHA` (repeat for up to four scopes). Every supplied archive is checked through the real dispatcher. Missing scopes are NOT_RUN, failed checks FAIL, only all four consistent local checks PASS. Duplicate scope is invalid. Foundation jobs must agree on externally supplied revision, run, attempt and observed test count and have distinct artifact IDs. All authority flags remain false. Different engine revisions are not treated as sporting equivalence. Five synthetic orchestration tests use stubbed verifier outcomes; the underlying archive verifiers have separate byte-level tests. No automatic archive download or source pin change.

## Candidate-only historical acceptance job

The exact four example artifact IDs are downloaded by a separate Foundation CI job only for the same-repository v0.7.0 integration PR branch. The offline tools do not perform network requests. The workflow uses the read-only repository token for Foundation downloads and unauthenticated HTTPS for public external artifacts; no cross-repository credentials are assumed. Each archive is independently checked and its report retained, and the aggregate runs only if all four individual checks pass. Unavailable/expired downloads are NOT_RUN and block this candidate audit; they do not establish invalid ZIP contents. No historical download requirement is imposed on subsequent main CI. No raw ZIPs or credentials are published. This job replaces the unavailable local execution environment for the historical example audit, subject to download access.
