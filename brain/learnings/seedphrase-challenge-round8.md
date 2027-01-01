# Round 8 — New-Modality ASR Audio Lead (order round8-asr-audio)

Session `round8-asr-audio-0-execute-20270101-084338-66afbc` · branch
`round8-asr-audio-0-execute` · target
`6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`.

Status: **UNSOLVED — 0 exact matches.** `todos.md` item `#1` remains `[ ]`.
No seed phrase, private key, or keypair was committed; `sweep.sh` was not run;
no fund transfers. ASR engine, models, venv, videos, and WAVs live only in
scratch (`$TMPDIR/r8asr`) and gitignored `analyze/out/r8/`.

---

## 1. Scope and premise

The §6.4-carved-out new-modality audio lead: install an ASR engine in a
scratch venv, re-fetch both official videos, transcribe their speech, extract
exact BIP39 English words, and verify bounded candidate phrases against the
target with exact SLIP-0010 `m/44'/501'/0'/0'` equality only. Caps:
`<= 900 s`, `<= 2,000,000` derivations, no 9-core brute force (the orphan
11! sweep still occupies ~9 cores), zero-repeat 917,196-entropy manifest.

`analyze/out/r7/found.txt` (and main-checkout equivalent) checked first: absent.
No DTMF/Morse/spectrogram, pinned-set 11!, A3b French, R6-A..G, or
R7-B/C negatives were repeated.

## 2. Media re-fetch and audio streams

`api.fxtwitter.com/inno_sol/status/<id>` returned HTTP 200 for both tweets;
the 1080p MP4 URLs from `media.all` returned HTTP 200:

| Video | Tweet | Exact URL | Bytes | ffprobe audio |
|---|---|---|---:|---|
| `H0VkB2cHjIxNcHpl.mp4` (59.0 s) | `2138698716211257439` | `https://video.twimg.com/amplify_video/2138698485121642496/vid/avc1/1920x1080/H0VkB2cHjIxNcHpl.mp4?tag=29` | 23,973,286 | AAC 48 kHz stereo, 59.0 s |
| `fZdJXoKtF5CDgfdL.mp4` (9.056 s) | `2138682599203639712` | `https://video.twimg.com/amplify_video/2138682499060432897/vid/avc1/1920x1080/fZdJXoKtF5CDgfdL.mp4?tag=29` | 2,817,001 | AAC 32 kHz stereo, 9.056 s |

Both were extracted to 16 kHz mono WAV via `ffmpeg` (1,888,078 and 289,870 bytes).

## 3. ASR install and transcription

`faster-whisper 1.2.1` + `ctranslate2 4.9.5` installed into a scratch venv
(`$TMPDIR/r8asr/venv`, never committed); `base` and `small` models cached under
`$TMPDIR/r8asr/models`. Transcribed both WAVs in two modes: auto language
detection and forced English with permissive thresholds (to surface any
low-confidence BIP39 tokens). Full transcripts: gitignored
`analyze/out/r8/transcripts.json`.

**Result: no intelligible speech.** Both videos carry continuous background
music / sound effects. Auto-language `base`/`small` produced only interjections
(`"Oh"`, `"Huh?"`, `"Mm."`, `"嗯"`) with `no_speech_prob ≈ 0.53–0.61` and
language probability `0.34–0.53`. Forced-English runs hallucinated the same
sentence every 2 s with identical `avg_logprob` and `no_speech_prob`
(`"I'm going to have to go."` ×14, `"I'm going to get some water."` ×13,
`"I'm going to go get the dog."` ×13) — a textbook Whisper music
hallucination, not spoken content.

Exact BIP39 English tokens from transcript text:

- Auto-language: `boring, game, this, what` (all from one low-confidence
  `"This game is so boring."` hallucination at 0–2 s, `avg_logprob=-2.374`).
- Forced-English: `have, water, you`.
- Union minus the 11 corkboard anchors = 7 new BIP39 words:
  `boring, game, have, this, water, what, you`.

## 4. Bounded verification

Capture-only zero-repeat manifest rebuilt: **917,196** unique 16-byte
entropies (`458,412` prior + `458,784` R6-A..G, 71.2 s). Candidate
expansion: direct insertion of each of the 7 new words into 12 positions of
4 canonical 11-anchor orders, then `C(18,11)` × 2048-slot completions
requiring >=1 new word, checksum pre-filter, manifest dedup, exact
SLIP-0010 `m/44'/501'/0'/0'` equality only, 2 workers (no 9-core brute
force).

| Raw screened | Checksum-valid | Derivations | Seconds | Result |
|---:|---:|---:|---:|---|
| 3,212,132 | 803,000 | 803,000 | 416.7 | **0 exact matches** |

`--selftest` passed: planted a checksum-valid 11-anchor + new-word phrase and
proved the generator + exact single-path worker finds it (`raw=48, valid=1`).

## 5. Conclusion and do-not-repeat bound

- **Capability gap for speech content:** the official audio has no intelligible
  speech; ASR yields 0 genuine new BIP39 words. The 7 words verified above
  are ASR hallucination artifacts, conservatively checked so no possible
  transcript-derived candidate is left untested.
- **Do NOT repeat** this ASR pass (faster-whisper `base`/`small` on the two
  official 16 kHz mono WAVs) or the 803,000-derivation bounded expansion on
  `{boring, game, have, this, water, what, you}`. A re-run needs new audio,
  a different ASR engine/model family, or a new modality.

## 6. Files

- `analyze/round8_asr_verify.py` — media re-fetch + ffprobe + WAV extraction +
  scratch-venv ASR worker + BIP39 token filter + bounded exact SLIP-0010
  verifier; `--selftest`, `--asr-worker`, `--transcripts`, `--max-seconds`,
  `--max-derivations`, `--workers`. Handles missing ASR/audio/video gracefully
  with explicit capability-gap exit 3 and 0 derivations.
- `analyze/out/r8/{asr_result.json,transcripts.json}` — gitignored logs;
  `found.txt` written only on an exact match (absent).
