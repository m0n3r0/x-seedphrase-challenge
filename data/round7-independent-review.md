# Round 7 Execute — Independent Review

Session `1-2-task-20270101-080311-580fd8` · reviewed execute session `1-1-execute-20270101-072349-973d42`
(provider `claude`/hermes-default) · second backend: OpenCode `strata/inkling-2-mini-sq-20`
and `opencode/deepseek-v4.1-flash-free` (read-only audit, no sweeps) + Hermes-native audit.
Target: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`.

**VERDICT: BLOCKED** — the record cannot be accepted as a clean negative because §6.4's
do-not-repeat bounds overstate coverage (an unexecuted 11! set is fenced off as complete),
one claimed negative (Morse) is invalidated by a timing bug, and the red-string counts have
no reproducible artifact. Two pinned 11! sets and the French A3b slice are honest, complete
negatives; no exact match exists anywhere in the executed work.

Parked claims must be resolved by the record stage before any further descheduling.

---

## (a) Derivations actually run / honesty of counts

| Claim | Log evidence | Verdict |
|---|---|---|
| Manifest 917,196 entropies; R6 capture 7,642,424 raw / 477,151 valid | `analyze/out/r7_permute.log:3-5` (`458412` prior + capture to `917,196`) | HONEST |
| `pineapple_fruit` 11! Tier A + Tier B | log `:6-8`: raw `39,916,800` (=11!), valid `2,494,861`, unique `2,494,539`, Tier A `2,494,861×3=7,484,583`, Tier B `20,000×39=780,000`, `623.9s`, no match | HONEST |
| `shaker_mix` 11! Tier A + Tier B | log `:9-11`: raw `39,916,800`, valid `2,496,127`, unique `2,495,802`, Tier A `7,488,381`, Tier B `780,000`, `904.3s`, no match | HONEST |
| `sombrero_hat` 11! Tier A + Tier B | log `:12` is only the header; no result line. `brain/learnings/seedphrase-challenge-round7.md` §2 and §6 both mark it `pending`. `ps` shows PID `54640` (since 16:35:44) still executing `round7_permute_verify.py`, plus a duplicate PID `90368` (since 17:01:38) appending to the same log. | **PARKED — IN FLIGHT, NOT COMPLETE** |
| French A3b 20,000 × 25 × 3 = 1,500,000 | `analyze/out/r7_french.log:5-7` (`40/40 batches`, `447.0s`, no match) | HONEST (note duplicate `"ton cerveau"` in `round7_french_verify.py:38,42` → 24 distinct passphrases) |
| Audio: 0 DTMF, 0 Morse, broadband | `analyze/out/r7/audio/summary.json` confirms 0 DTMF, 0 Morse on-runs, 0 tonal windows (116/116 `mixed` on `final_hint_1080p`; 3 silence windows on `hint1_1080p`). But `round7_media_audio.py:125-127` computes run times from **frame indices** `start/sr`, `i/sr` at a 10 ms hop (`h=int(0.010*sr)`), compressing durations ~160× at 16 kHz; real 40–450 ms Morse runs become 0.4–4.5 ms and are discarded at `:133`. | **PARKED — "0 Morse" is a false negative** |
| Red-string graph: 24 segments/25 nodes/20 odd; 654 segments/55 nodes/102 edges/2 components/32 odd | No script, stdout log, or structured artifact persisted in `analyze/out/r7/` or scratch containing these counts. | **PARKED — UNVERIFIABLE** |

## (b) Exact-match path

No exact match is claimed and no `found.txt`/`found_french.txt` exists anywhere. Independent
control: `r6.TARGET` decodes to 32 bytes; `_check_tier_a_seed` returns `None` for
`"abandon "*11+"about"` against the target, and returns `m/44'/501'/0'/0'` when the target is
replaced by that phrase's derived pubkey. The comparison is live, not stubbed. Nothing to
re-derive; no phrase recovered.

## (c) Secrets

Scanned all 90 tracked + untracked non-ignored files: no 12-word BIP39 phrase runs, no
64/87/88-char base58 key-like strings, no `id.json`/keypair/`.pem`/`.key` files. The only
long base58 string is a public Solana transaction signature in `data/round6-paradigm-shift.md:16`.
`todos.md` `#1` remains `[ ]`. Clean.

## (d) Do-not-repeat bounds (data/round6-paradigm-shift.md §6.3 / §6.4)

- §6.3 bounds accurate; no exhausted R6 derivation family was re-run. Capture-only reuse of
  `gen_R6_A..G` in `round7_permute_verify.py:97-106` performs 0 PBKDF2/Ed25519 calls and is
  not a sweep repeat.
- §6.4 **INACCURATE on three points**:
  1. "Do NOT repeat a full 11! ... on the same three synonym-resolved sets ... Tier A ... plus
     42 modes on the top 20k/set" — `sombrero_hat` never completed, so it is **not** exhausted;
     the bound would wrongly deschedule a valid unsearched set. Also Tier B is **39** remaining
     modes (42 total including the 3 Tier A paths), not "plus 42 modes".
  2. Audio bound states "0 Morse on-runs" as settled; invalidated by the `detect_morse` time-unit
     bug. Re-run with a corrected detector or ASR is required, not a repeat of this pass.
  3. Red-string bound states single-frame and multi-frame counts as established; no artifact
     backs them. Keep the bound as "this ad-hoc Hough pass was not reproducible", not as a
     measured negative.

## Exact remaining frontier (for the record stage)

1. `sombrero_hat` 11! with `w1=duck` pinned — complete the in-flight run (or await PID 54640)
   and record its exact counts; resolve the duplicate PID 90368 writer race first.
2. Audio: re-test Morse with corrected frame timing (`i*h/sr`), and transcribe speech with an
   installed ASR engine (none installed).
3. Red-string graph: card-level segmentation + full-frame linking, with the script and counts
   persisted under `analyze/out/r7/`.
4. Unsearched after the two completed sets: `--pin none` (12!) on any pinned set, French
   mnemonic A3a (premise failed on list membership), X reply threads (needs auth), and any
   pinned 12-word set other than `pineapple_fruit`/`shaker_mix`.
