# Manifest guard — fail-closed 917,196-entropy preload (backlog #8)

Session `8-0-execute-20270101-104751-b58115`, branch
`8-manifest-maintenance-0-execute` (from `origin/main` @ d2998c5).
Scope: one shared guard, one test file, three R8 entrypoints wired to it.
No sweeps, no media, no ASR/OCR, no fund transfers, no secrets.

## Baseline (pre-change, recorded before editing)

| Command | Exit | Time | Result |
|---|---:|---:|---|
| `python3 analyze/round7_permute_verify.py --capture-only` | 0 | 24,538 ms | prior 458,412 in 10.3 s; R6 raw 7,642,424 / valid 477,151; total 917,196 |
| `python3 analyze/round6_verify.py --self-test` | 0 | 381 ms | 42/42 modes, vectors, zero-overlap parity |

Both matched the expected values, so work proceeded. (Post-change re-run of the
first command: exit 0, 21,549 ms, same 917,196; guard overhead is nil because
the guard is a length check.)

## The gap

`round7_permute_verify.py` built the manifest in memory — `preload_prior_entropies()`
(458,412 prior) then `capture_r6_entropies()` (458,784 new) — but nothing checked
the total. A short or unavailable manifest would have silently proceeded to
`run_set` with a reduced zero-repeat set, re-introducing duplicate
(phrase, passphrase, path) triples. There was also no single fail-closed helper
for the R8 entrypoints, each of which had its own inline preload/capture.

## Guard design

New `analyze/manifest_guard.py` (stdlib only, no persistent file):

- `EXPECTED_MANIFEST_ENTROPIES = 917_196`.
- `ManifestUnavailable` / `ManifestShort` both subclass `ManifestGuardError`;
  callers map any of them to **exit 2**.
- `enforce_manifest(seen, ...)`: `None` or a `len()` failure ->
  `manifest missing/unavailable (<label>): ...` (exit 2);
  `len(seen) < 917_196` -> `manifest short: <actual> < 917196` (exit 2);
  `len(seen) > 917_196` -> warning on stderr, **continue** (a superset is safe
  for zero-repeat dedup; the backlog only requires aborting on missing/short).
- `load_r1_r6_manifest(...)` rebuilds via the existing
  `round6_verify.preload_prior_entropies()` + `round7_permute_verify.capture_r6_entropies()`
  and enforces before returning. Optional `on_prior` callback logs the pre-capture
  size. The manifest is **rebuilt in memory on every run; no persistent file is
  read or written**.
- `round7_permute_verify.py`: `_load_manifest()` is the only path to `_G_SEEN`
  and is called before any `run_set`/derivation and inside `--capture-only`
  after the rebuild. `main()` returns 2 with
  `MANIFEST GUARD FAILURE (exit 2): ...` on guard failure. `--selftest` is an
  explicit planted-phrase pipeline test (not a sweep, no manifest) and is
  deliberately outside the guard.
- R8 entrypoints now use the same helper and exit 2:
  - `analyze/round8_redstring_graph.py::build_seen_manifest`
  - `analyze/round8_everyframe_ocr.py::build_manifest`
  - `analyze/round8_asr_verify.py` inline preload block (returns 2)

R7-only preflight tools (`round7_b_tweet_verify`, `round7_french_verify`,
`round7_a2_passphrase_verify`, `round7_replies_verify`, `round7_path_lattice`)
were left unchanged: they are not R8 sweeps. If one is promoted to an R8 sweep,
it should call `load_r1_r6_manifest` instead of its inline preload.

## Test matrix — `analyze/test_manifest_guard.py`

10 tests, 0.125 s, **0 PBKDF2/Ed25519 derivations** (the real worker
`_w_batch` and PBKDF2 backend are tripwires; `run_set` is a recorder that also
asserts the manifest length). No real sweeps.

| Test | Input | Exit / result | Derivation calls |
|---|---|---|---:|
| `test_enforce_full_returns_count` | full set | returns 917,196 | 0 |
| `test_enforce_superset_warns_and_continues` | 917,197 | returns 917,197 + warning | 0 |
| `test_enforce_short_raises_exact_message` | 917,195 | `ManifestShort`: `manifest short: 917195 < 917196` | 0 |
| `test_enforce_none_raises_unavailable` | `None` | `ManifestUnavailable`: `manifest missing/unavailable` | 0 |
| `test_full_manifest_capture_only_exit0` | full, `--capture-only` | exit 0, `CAPTURE-ONLY OK: manifest=917,196` | 0 |
| `test_sweep_proceeds_with_full_manifest` | full, sweep path | exit 0, `run_set` reached once | 1 recorder, 0 real |
| `test_short_manifest_exits2_before_run_set` | 917,195, sweep path | exit 2, `manifest short: 917195 < 917196` | 0 |
| `test_missing_source_exits2_before_run_set` | preload raises | exit 2, `manifest missing/unavailable` | 0 |
| `test_capture_failure_exits2_before_run_set` | capture raises | exit 2, `manifest missing/unavailable` | 0 |
| `test_superset_capture_only_exit0_with_warning` | 917,197, `--capture-only` | exit 0 + warning | 0 |

Negative control (scratch, not committed): with `manifest_guard.enforce_manifest`
replaced by a no-op, the same 917,195 manifest proceeds into `run_set`
(exit 0, one call). With the real guard the committed test expects exit 2 and
zero calls — so the suite fails if the guard is removed or moved after `run_set`.

R8 helper smoke (scratch, not committed): `round8_redstring_graph.build_seen_manifest`
and `round8_everyframe_ocr.build_manifest` accept a full 917,196 set and raise
`ManifestShort`/`ManifestUnavailable` on short/missing builds; 0 derivations.

## Handoff for every R8 sweep (before deriving)

```
# preflight: rebuild the in-memory manifest and fail closed. Exit 0 = healthy;
# exit 2 = missing/short/unavailable — abort, do not derive.
python3 analyze/round7_permute_verify.py --capture-only
```

Expected healthy tail:

```
prior entropies=458412 (stage0 added=1042) in ~9s
R6 capture: raw=7,642,424 valid=477,151 unique_total_after_capture=917,196 in ~12s
CAPTURE-ONLY OK: manifest=917,196 unique 16-byte entropies
```

The R8 sweep entrypoints re-assert the guard immediately before deriving
(redundant with the preflight but fail-closed if the preflight was skipped), so
a short manifest yields exit 2 and zero derivations even without the preflight.

## Explicit note

The 917,196-entropy manifest is **not persisted**. It is rebuilt from the
existing R1-R6 / Stage-0 generators in memory on every run (458,412 prior +
458,784 R6-A..G new = 917,196). No manifest file, log dump, seed phrase,
private key, or keypair is committed; `analyze/out/` stays gitignored.

## Review — stage 8-1 (2027-01-01)

Independent review of execute commits `37d9d1c` + `5dc8fcf` (branch
`8-manifest-maintenance-0-execute`), merged into `8-1-execute` as `b1172b8`.
All checks pass; 0 derivations.

- Normal: `--capture-only` exit 0, 917,196 unique (458,412 prior + 458,784
  R6), 21.4 s; tripwires on PBKDF2/worker/run_set recorded 0 calls.
- Forced short (sweep and `--capture-only`): exit 2,
  `manifest short: 917195 < 917196`, 0 derivation/run_set calls before the guard.
- Forced missing/unavailable (sweep and `--capture-only`): exit 2,
  `manifest missing/unavailable ...`, 0 calls.
- Full-manifest sweep reaches `run_set` once; negative control (no-op guard)
  fails the short test with `run_set saw manifest len 917195`, so the suite
  catches guard removal/misplacement.
- `python3 analyze/test_manifest_guard.py` -> 10/10 OK (0.12 s, 0
  derivations); `python3 analyze/round6_verify.py --self-test` -> 42/42.
- R8 helpers `round8_redstring_graph.build_seen_manifest` /
  `round8_everyframe_ocr.build_manifest`: full -> 917,196, short/missing ->
  `ManifestShort`/`ManifestUnavailable`, 0 derivations; ASR inline guard
  returns 2 (code-verified).
- Guard is in-memory only (no file I/O); no R6 generator/sweep logic changed;
  #8 diff limited to six analyze files + three brain files. No
  sweeps/media/ASR/OCR/fund transfers/secrets/analyze/out/logs in the #8
  diff. `git status --short` and `git diff --check` clean.

Closeout: #8 fail-closed guard verified; ready for merge (review branch
`8-1-execute` contains #8 merge `b1172b8` and `origin/main` sync `0cf7f57`,
plus this note).
