#!/usr/bin/env python3
"""Fail-closed guard for the in-memory R1-R6 entropy preload manifest.

The zero-repeat preload for every R8 sweep is rebuilt from the existing R1-R6 /
Stage-0 generators on every run: 458,412 prior (R1-R5 + Stage 0) plus 458,784
new R6-A..G entropies, for 917,196 unique 16-byte BIP39 entropies.  It lives
in memory only -- this module never reads or writes a persistent manifest.

The guard is fail-closed:

* missing/unavailable entropy source or any build/capture exception -> exit 2
  with a "manifest missing/unavailable" message;
* fewer than 917,196 unique entropies -> exit 2 with
  "manifest short: <actual> < 917196";
* a superset (> 917,196) is not short: warn on stderr and continue, because
  zero-repeat dedup only ever removes entries and a larger set is safe.

Exit codes: 0 healthy, 2 guard failure, 4 exact match (unchanged by callers).

Usage from a sweep entrypoint:

    from manifest_guard import ManifestGuardError, load_r1_r6_manifest
    try:
        seen, tier_b2_prior, s0_added, dt, cap_stats, cap_dt = \
            load_r1_r6_manifest(label="R1-R6 manifest")
    except ManifestGuardError as exc:
        print(f"MANIFEST GUARD FAILURE (exit 2): {exc}", file=sys.stderr)
        raise SystemExit(2)
    # Only now may run_set / any derivation start.
"""

import sys

EXPECTED_MANIFEST_ENTROPIES = 917_196
EXIT_OK = 0
EXIT_GUARD_FAILURE = 2
EXIT_MATCH = 4


class ManifestGuardError(RuntimeError):
    """Base class for fail-closed manifest guard failures (process exit 2)."""


class ManifestUnavailable(ManifestGuardError):
    """The entropy sources/imports could not produce a manifest."""


class ManifestShort(ManifestGuardError):
    """The rebuilt manifest has fewer unique entropies than expected."""

    def __init__(self, actual, expected=EXPECTED_MANIFEST_ENTROPIES):
        self.actual = actual
        self.expected = expected
        super().__init__(f"manifest short: {actual} < {expected}")


def enforce_manifest(seen, expected=EXPECTED_MANIFEST_ENTROPIES, label="manifest"):
    """Return the manifest size or raise ManifestGuardError (exit 2).

    ``seen`` must be a sized container of 16-byte entropies.  ``None`` or an
    object whose len() fails is treated as missing/unavailable (exit 2).
    """
    if seen is None:
        raise ManifestUnavailable(
            f"manifest missing/unavailable ({label}): no manifest built")
    try:
        n = len(seen)
    except Exception as exc:
        raise ManifestUnavailable(
            f"manifest missing/unavailable ({label}): len() failed: {exc}"
        ) from exc
    if n < expected:
        raise ManifestShort(n, expected)
    if n > expected:
        print(f"WARN: {label} is a superset ({n:,} > {expected:,}); "
              f"zero-repeat dedup stays safe, continuing",
              file=sys.stderr, flush=True)
    return n


def load_r1_r6_manifest(expected=EXPECTED_MANIFEST_ENTROPIES,
                        label="R1-R6 manifest", on_prior=None):
    """Rebuild the in-memory R1-R6 + Stage-0 manifest and fail closed.

    Calls ``round6_verify.preload_prior_entropies()`` (R1-R5 + Stage 0) and
    ``round7_permute_verify.capture_r6_entropies()`` (R6-A..G), then enforces
    the expected unique count before returning.  Nothing is written to disk.

    ``on_prior(seen, s0_added, dt)`` is optional and runs after the preload,
    before the R6 capture, so callers can log the pre-capture size.

    Returns ``(seen, tier_b2_prior, s0_added, dt, cap_stats, cap_dt)``.
    Raises ManifestUnavailable (missing source/exception) or ManifestShort
    (fewer than ``expected``) -- both exit 2 at the call site.
    """
    try:
        import round6_verify as r6
    except Exception as exc:
        raise ManifestUnavailable(
            f"manifest missing/unavailable ({label}): "
            f"cannot import round6_verify: {exc}"
        ) from exc
    try:
        seen, tier_b2_prior, s0_added, dt = r6.preload_prior_entropies()
    except Exception as exc:
        raise ManifestUnavailable(
            f"manifest missing/unavailable ({label}): "
            f"preload_prior_entropies failed: {exc}"
        ) from exc
    if on_prior is not None:
        on_prior(seen, s0_added, dt)
    try:
        import round7_permute_verify as r7p
        cap_stats, cap_dt = r7p.capture_r6_entropies(seen)
    except Exception as exc:
        raise ManifestUnavailable(
            f"manifest missing/unavailable ({label}): "
            f"capture_r6_entropies failed: {exc}"
        ) from exc
    enforce_manifest(seen, expected=expected, label=label)
    return seen, tier_b2_prior, s0_added, dt, cap_stats, cap_dt