# Native asset reproduction — blocked handoff

Observed on 2026-11-29. This document is a reproducibility record, not a native receipt or a change to producer registration.

## Independently inspected CI

- Foundation candidate `0320a7636d11cb353e0a7064f763f4649c820f9d`: run [46194364326](https://github.com/Jugadru/APEX-Foundation/actions/runs/46194364326), 259 unit tests passed in both jobs (1.362 s and 0.990 s). Historical summary and 20 exact source blobs per revision passed. Raw historical ZIP not verified.
- Asset Factory PR #17 diagnostic candidate `39199ddf66d5fab221ecab13c9ad1b60361fc5a0`: run [46220914457](https://github.com/Jugadru/apex-asset-factory/actions/runs/46220914457), 113 contract tests passed in 19.161 s.
- Native run [46220914455](https://github.com/Jugadru/apex-asset-factory/actions/runs/46220914455): all three families failed at runtime acquisition, both native comparison steps skipped, no artifacts. The runner reported Blender publisher hash c98678b2de157e2f7f96330fc5e5c212244b0aa1e39380d0470f2d8d5a71758b instead of the pinned 03f596bfe6f0de401afaf41de394837ce82d059210cda87a05e73d059e5e3afc. This is a runtime failure, not evidence that geometry passed or failed.
- Local Python and container execution unavailable during this handoff. No new native results.

## Exact revisions and reproduction order

Keep registered candidate `79a44ec7f99d4a453a1936f89ec3825bbc4720d9` unchanged. Historical tested revision: `09202c7ef11c87c164932bda1d1c7c67841a8fb0`. PR #17 diagnostic candidate is excluded from producer registration and must not be treated as a release.

Original source matrix (from historical summary and independently inspected producer native harness):

| Family | Source LOD | Map size | Expected triangles |
|---|---:|---:|---:|
| 2012 | 0 | 256 | 11804 |
| 2012 | 1 | 256 | 6844 |
| 2012 | 2 | 256 | 4252 |
| gt | 0 | 256 | 15080 |
| gt | 2 | 512 | 4904 |
| endurance | 0 | 256 | 15116 |

1. Recover local execution and both original runtime archives. Check exact archive SHA-256 before extraction. Godot pin: cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4. No replacement archive or relaxed gate.
2. Reproduce the historical candidate at its exact revision using its original build and PBR stage with UV repair and normal maps. Retain all raw logs, GLBs, reports, captures, source revision and runtime hashes. Compare historical triangle, map and tangent counts in their respective engine representations. Never call regenerated output the missing original ZIP.
3. For UV2 diagnostic comparison use the producer's existing pinned launcher at the exact PR #17 revision, not a duplicated implementation in Foundation. Inspect producer source before executing. Run in a clean checkout, new isolated workspace and with Xvfb prerequisites:

```sh
git clone https://github.com/Jugadru/apex-asset-factory.git
cd apex-asset-factory
git checkout --detach 39199ddf66d5fab221ecab13c9ad1b60361fc5a0
bash tools/run_pinned_atlas_qa.sh \
  /path/to/blender-5.3.0-candidate+v53.f78a5e153839-linux.x86_64-release.tar.xz \
  /path/to/Godot_v4.7.2-stable_linux.x86_64.zip \
  /tmp/apex-native-new-gt \
  39199ddf66d5fab221ecab13c9ad1b60361fc5a0 gt
```

After diagnosis, repeat using a different new workspace and `all` rather than `gt`. Retain failures, including A/A instability, A/B differences, LOD counts, UV precision, subpixel triangles and occupancy metrics. Compare both independent and paired atlas architectures. Do not silently substitute the newer harness's baseline for an exact historical-revision reproduction. Review individual captures and physical GPU separately; neither is proven by a software-rendered pixel match.

## Gate

Historical ZIP: BLOCKED. Native reproduction: NOT_RUN. UV2 acceptance: NOT_RUN. Visual review: NOT_RUN. Promotion: BLOCKED. No release authorization, no cross-repository writes, no runtime mirror configured, no relaxation of thresholds.
