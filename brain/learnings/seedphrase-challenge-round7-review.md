# Learning: Round 7 independent review — verify bounds against logs, not summaries

- Round 7 execute's `brain/learnings/seedphrase-challenge-round7.md` and `data/round6-paradigm-shift.md` §6.4 claimed three pinned 11! sets were exhausted, but `analyze/out/r7_permute.log` ends at the `sombrero_hat` header with no result line (executor session exited at 100% context while the job was still running). Do-not-repeat bounds must be derived from completion lines in logs, never from the intent/plan table.
- `analyze/round7_media_audio.py:125-127` computed Morse run durations from frame indices divided by `sr` (10 ms hop at 16 kHz → ~160× compression), so all 40–450 ms dots/dashes fell below threshold. A "0 Morse" negative from any detector must be validated with a planted-tone control before being recorded as a bound.
- Independent review should pair a non-Hermes backend (OpenCode `strata/inkling-2-mini-sq-20`, `opencode/deepseek-v4.1-flash-free`) with Hermes-native log/process/secret checks; neither backend should re-run the executor's sweeps.
- See `data/round7-independent-review.md` in the review worktree for the full verdict and exact remaining frontier.
