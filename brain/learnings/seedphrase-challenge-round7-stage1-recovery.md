# Round 7 Stage 1 recovery — what worked and what bit

Session `round7-stage1-sweep-recovery-0-execute-20270101-085222-6ccecc`.
Worktree `.worktrees/round7-stage1-recovery`, branch `round7-stage1-recovery` from `main` @ c7cdccd.

## Outcome

- Preflight clean: no orphan sweep running; D3 (`analyze/out/r7_permute.log`) had all three
  pinned sets complete with a SUMMARY (`raw=119,750,400 valid=7,488,014 unique=7,487,000`),
  so D3 was **not** re-run. Capture-only manifest re-confirmed at **917,196** unique
  entropies; `round6_verify.py --self-test` **42/42**.
- R7-A2: 20,000 stratified R6 phrases x 38 new passphrases x 3 primary paths (2,280,000)
  + Tier 2 5,000 x 42 (210,000) = **2,490,000 derivs, NEGATIVE**, 424.2 s, exit 0.
- R7-B: B1 960 routes (5! x 8) + position rules → 34,008 windows; B2 (120 renamings,
  3 numeric sources, mod 2048/26/13, Quagmire) → 477; after the checksum pre-filter
  **34,485 → 539** candidates; B3 539 x 3 + 539 x 42 = **24,255 derivs, NEGATIVE**.

## Reusable lessons

1. **`round4_tweet_hint.classify` returns `{decoder_full_name: word}`, not `{letter: word}`.**
   Keys are `binary/morse/braille/a1z26/t9`; the plan's `B/M/R/A/T` letters need an explicit
   mapping (`DECODER_TO_FAMILY`). Unpacking `family, word = next(iter(hits.items()))` silently
   swaps them and produces a zero-count family grid.
2. **Filter candidate mnemonics by BIP39 checksum before spending derivations.** R7-B produced
   34,485 12-word windows from English sentence windows; only 539 (1.56%) are valid mnemonics.
   An invalid checksum has no entropy, so those derivations are provably wasted. The plan's
   ~0.3M estimate assumed unvalidated windows.
3. **Pooled-stream workers are typed.** `tier_b_pp` wants plain phrase strings (it applies the
   passphrase salt across the 3 Tier-A paths); `tier_b_rem39` wants `(phrase, ent16)` tuples
   (it needs the entropy for `sha256:entropy`). Passing the wrong item type fails inside the
   worker with `'tuple' object has no attribute 'encode'` — a remote traceback that hides the
   real cause.
4. **Budget math must include both tiers.** 20,000 x 40 pp x 3 = 2.4M already exceeds the
   2.5M cap once Tier 2 (210k) is added, so 38 passphrases is the real maximum. Compute
   `max_pp = (cap - tier2) // (n_phrases * paths)` before starting, and log how many were
   trimmed so "why 38 and not 40" is answerable from the log.
5. **`nohup` + bare `python3` picked an interpreter without `base58`** and exited 2 with a
   misleading "missing required crypto dependency". Use the absolute interpreter path that
   imports (`/Library/Developer/CommandLineTools/usr/bin/python3`) for background jobs.
6. **`analyze/out/r7/d_new.log` did not exist**; the authoritative D3 log was
   `analyze/out/r7_permute.log`. When a preflight names a specific artifact, check for it and
   fall back to the log that actually has the SUMMARY rather than assuming the run is missing.

## Not done, deliberately

R7-C (media/ASR, owned by `round8-asr-audio`), R7-D1/D2, R7-E, and any D3 re-run were out of
this order's scope. `openai-whisper`, `vosk`, and `transformers` are not installed — the ASR
path has no transcription backend, which is a capability gap for the R7-C owner, not a blocker
for R7-A/B.