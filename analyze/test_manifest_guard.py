#!/usr/bin/env python3
"""Fail-closed guard tests for the in-memory 917,196-entropy R1-R6 manifest.

These tests run with ZERO PBKDF2/Ed25519 derivations:

* the real sweep worker (`round7_permute_verify._w_batch`) and the PBKDF2
  backend (`round6_verify._pbkdf2_sha512`) are tripwires that raise if called;
* `run_set` is replaced by a recorder so a guard regression is caught even if
  the guard were removed (it would be called, and the recorder would fail the
  test by seeing a non-full manifest or being invoked at all).

Run:  python3 analyze/test_manifest_guard.py
"""

import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import manifest_guard
import round6_verify as r6
import round7_permute_verify as r7p

EXPECTED = manifest_guard.EXPECTED_MANIFEST_ENTROPIES
assert EXPECTED == 917_196

_derivation_calls = []
_FULL = None


def _full_set():
    global _FULL
    if _FULL is None:
        _FULL = set(range(EXPECTED))
    return _FULL


def _tripwire_pbkdf2(*args, **kwargs):
    _derivation_calls.append("pbkdf2")
    raise AssertionError("PBKDF2 must never run in the guard tests")


def _tripwire_w_batch(batch):
    _derivation_calls.append("worker")
    raise AssertionError("sweep worker must never run in the guard tests")


def _fake_run_set(name, pin_duck, workers, tier2_cap, max_seconds,
                  t_start_global, fixed=()):
    _derivation_calls.append("run_set")
    seen_len = len(r7p._G_SEEN)
    assert seen_len == EXPECTED, (
        f"run_set saw manifest len {seen_len}, expected {EXPECTED}")
    return None, {"raw": 0, "valid": 0, "unique": 0}, 0.0, "negative"


class ManifestGuardTests(unittest.TestCase):
    def setUp(self):
        _derivation_calls.clear()
        self._orig = {
            "pbkdf2": r6._pbkdf2_sha512,
            "w_batch": r7p._w_batch,
            "run_set": r7p.run_set,
            "preload": r6.preload_prior_entropies,
            "capture": r7p.capture_r6_entropies,
        }
        r6._pbkdf2_sha512 = _tripwire_pbkdf2
        r7p._w_batch = _tripwire_w_batch
        r7p.run_set = _fake_run_set

    def tearDown(self):
        r6._pbkdf2_sha512 = self._orig["pbkdf2"]
        r7p._w_batch = self._orig["w_batch"]
        r7p.run_set = self._orig["run_set"]
        r6.preload_prior_entropies = self._orig["preload"]
        r7p.capture_r6_entropies = self._orig["capture"]

    def _patch_build(self, seen, capture_result=None):
        if capture_result is None:
            capture_result = ({"raw": 0, "valid": 0, "unique": 0}, 0.0)
        r6.preload_prior_entropies = lambda: (seen, [], 0, 0.0)
        r7p.capture_r6_entropies = lambda s: capture_result

    def _run(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = r7p.main(argv)
        return code, out.getvalue(), err.getvalue()

    # -- unit-level enforce_manifest -------------------------------------
    def test_enforce_full_returns_count(self):
        self.assertEqual(
            manifest_guard.enforce_manifest(set(range(EXPECTED))), EXPECTED)

    def test_enforce_superset_warns_and_continues(self):
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            n = manifest_guard.enforce_manifest(set(range(EXPECTED + 1)))
        self.assertEqual(n, EXPECTED + 1)
        self.assertIn("superset", buf.getvalue())

    def test_enforce_short_raises_exact_message(self):
        with self.assertRaises(manifest_guard.ManifestShort) as cm:
            manifest_guard.enforce_manifest(set(range(EXPECTED - 1)))
        self.assertEqual(str(cm.exception),
                         f"manifest short: {EXPECTED - 1} < {EXPECTED}")

    def test_enforce_none_raises_unavailable(self):
        with self.assertRaises(manifest_guard.ManifestUnavailable) as cm:
            manifest_guard.enforce_manifest(None)
        self.assertIn("manifest missing/unavailable", str(cm.exception))

    # -- entrypoint: healthy ---------------------------------------------
    def test_full_manifest_capture_only_exit0(self):
        self._patch_build(_full_set())
        code, out, err = self._run(["--capture-only"])
        self.assertEqual(code, 0, err)
        self.assertIn(f"CAPTURE-ONLY OK: manifest={EXPECTED:,}", out)
        self.assertEqual(_derivation_calls, [])

    def test_sweep_proceeds_with_full_manifest(self):
        """Guard passes -> run_set is reached with the full manifest, 0 real derivations."""
        self._patch_build(_full_set())
        code, out, err = self._run(
            ["--sets", "pineapple_fruit", "--max-seconds", "60", "--workers", "2"])
        self.assertEqual(code, 0, err)
        self.assertEqual(_derivation_calls, ["run_set"])
        self.assertNotIn("pbkdf2", _derivation_calls)
        self.assertNotIn("worker", _derivation_calls)

    # -- entrypoint: fail closed -----------------------------------------
    def test_short_manifest_exits2_before_run_set(self):
        self._patch_build(set(range(EXPECTED - 1)))
        code, out, err = self._run(
            ["--sets", "pineapple_fruit", "--max-seconds", "60", "--workers", "2"])
        self.assertEqual(code, 2)
        self.assertIn(f"manifest short: {EXPECTED - 1} < {EXPECTED}", err)
        self.assertEqual(_derivation_calls, [])

    def test_missing_source_exits2_before_run_set(self):
        def boom():
            raise RuntimeError("entropy sources unavailable")

        r6.preload_prior_entropies = boom
        r7p.capture_r6_entropies = lambda s: (
            {"raw": 0, "valid": 0, "unique": 0}, 0.0)
        code, out, err = self._run(
            ["--sets", "pineapple_fruit", "--max-seconds", "60", "--workers", "2"])
        self.assertEqual(code, 2)
        self.assertIn("manifest missing/unavailable", err)
        self.assertEqual(_derivation_calls, [])

    def test_capture_failure_exits2_before_run_set(self):
        def boom_cap(s):
            raise RuntimeError("capture exploded")

        r6.preload_prior_entropies = lambda: (_full_set(), [], 0, 0.0)
        r7p.capture_r6_entropies = boom_cap
        code, out, err = self._run(
            ["--sets", "pineapple_fruit", "--max-seconds", "60", "--workers", "2"])
        self.assertEqual(code, 2)
        self.assertIn("manifest missing/unavailable", err)
        self.assertEqual(_derivation_calls, [])

    def test_superset_capture_only_exit0_with_warning(self):
        self._patch_build(set(range(EXPECTED + 1)))
        code, out, err = self._run(["--capture-only"])
        self.assertEqual(code, 0, err)
        self.assertIn("superset", err)
        self.assertIn(f"CAPTURE-ONLY OK: manifest={EXPECTED + 1:,}", out)
        self.assertEqual(_derivation_calls, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)