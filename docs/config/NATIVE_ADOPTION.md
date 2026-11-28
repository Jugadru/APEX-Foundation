# Native configuration adoption — v0.8.0 candidate

First increment only: verify the exact already pinned Core 2 and Hyper game `project.godot` files in the existing CI checkouts, without executing Godot or applying settings. 12 common explicit declarations and one Hyper-only controller declaration; raw bytes, Git blob identity and exact revision checked. Limited single-line literal parser, not a general Godot Variant reader. No inferred defaults, conversion, settings writes or use of existing fictional profile values as engine bindings. Core 2 and Hyper share the literal custom user directory `APEX_0650_SOUL_STAFF` at these revisions; this requires explicit isolation review before running both with the same user environment. It does not establish actual save sharing or a compatibility defect. The Hyper-only controller declaration does not establish sporting parity. No tick-rate assumption. Seven unit tests plus actual pinned checkout audit in CI. Existing profiles and synthetic migration fixtures unchanged.

    python3 tools/apex_native_config.py core2 --source-root CHECKOUT
    python3 tools/apex_native_config.py hyper --source-root CHECKOUT

Next: reviewed binding semantics and existing native SaveGuard cross-revision evidence (career, garage, replay), using isolated HOME/XDG and no player files. Do not replace SaveGuard or claim automatic recovery. No consumer writes, no new external source pin, no release authority. Native profile adoption remains BLOCKED. Rollback independently revert PR.

See [native SaveGuard pilot](../persistence/README.md#exact-native-saveguard-pilot-v080).

## Native isolation follow-up

The exact project blobs are checked before a disposable Foundation GDScript is copied into sparse CI-only checkouts. Godot 4.7.2 headless reads six explicit project settings and the Hyper controller setting, then creates and rereads a unique non-save marker in each isolated HOME/XDG profile (four native probes, interleaved writes then reads). Separate directory paths and marker values must match. The verifier checks logs, version, typed settings and paths. This does not prove game startup, active rendering backend, shared-environment safety, profile adoption or cross-engine save compatibility. No consumer changes; only logs and reports uploaded. Five synthetic verifier tests; native execution pending CI.
