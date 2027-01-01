# Round 9 Evidence Audit / Re-pin Plan

**Status:** seeded for scheduler refinement. 0 derivations, 0 brute force, 0 media re-fetch unless a new source is explicitly authorized.
**Target:** `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
**Success definition:** exact BIP39 → SLIP-0010 Ed25519 `m/44'/501'/0'/0'` pubkey equality with the target. No partial, visual, phonetic, OCR, or probabilistic match counts. `todos.md` `#1` is set to `[x]` **only** on an exact verified pubkey equality.

This plan supersedes the old STOP-only posture for a **new evidence-audit/re-pin pivot**. It does not authorize unpinned permutation or auto-expansion; those remain gated.

---

## 1. Baseline ledger (negatives — do not re-run)

| Area | Coverage | Result |
|---|---|---|
| Rounds 1–6 | R1–R6 families, 42 Solana modes, 19 R6 passphrases, Stage-0 probes | ≈`43,500,000` derivs, 0 matches |
| R7 3×11! (`w1=duck`, three synonym-resolved sets) | `119,750,400` raw / `7,488,014` valid / `7,487,000` unique | `24,804,042` derivs, 0 matches |
| R7 French A3b | 20,000 phrases × 25 passphrases × 3 paths | `1,500,000` derivs, 0 matches |
| R7-E path lattice | 48,128 × 767 Tier 1 + 4,864 × 5 × 767 Tier 2 | `55,567,616` derivs, 0 matches |
| R7 media/ASR/reply probes | DTMF/Morse/spectrogram, OCR/ASR integration, no-auth reply probe | negatives / capability gaps |
| R8 gated 12! | not run — no exact pin | gated |

Authoritative records: `brain/learnings/seedphrase-challenge-round7.md`, `data/round7-paradigm-shift.md`, `data/round6-paradigm-shift.md`, `brain/plans/round7-frontier/*`, `brain/plans/round8-disjoint-frontier/*`, and the merged commits listed there. This plan assumes those records are complete; if a phase finds an inconsistency, re-baseline before spending budget.

**Current state:** #1 is open but stopped for the old pin strategy; #5 is gated (no exact pin). This plan is a new pivot, not a re-run.

---

## 2. Objective and scope

Determine whether any available or newly obtainable evidence supports a **defensible 12-word pin** or a genuinely narrower candidate pool. If a defensible pin exists, run bounded verification on **one** set. If not, expand the evidence/pool only within an explicit budget, record negatives, and deschedule rather than auto-expanding.

In scope: read-only evidence audit, re-pin scoring, bounded verification on a pinned set, and evidence/pool expansion where a new source or new words are identified.
Out of scope: unpinned 11!/12!, `C(14,12)` Cartesian products, re-running exhausted sweeps, media re-fetch without an authorized new source, fund transfers, secrets/keypairs, and any "close enough" match.

---

## 3. Evidence inventory (read-only first)

Inventory every available source and separate **new evidence** from re-reads:

- `puzzle.jpg` / `puzzle_1200.jpg`: cards, badges, occlusions, sticky notes, graph/red-string artifacts, any unreadable regions.
- Official videos/frames: OCR/ASR artifacts already cached under `analyze/out/`; do not re-fetch unless a new URL/source is authorized.
- Tweet/reply thread: read-only text; authenticated reply access only if the user explicitly provides it. Do not probe without auth.
- On-chain: target/Round-1 wallet txs, funder, transfers, sweep destination; use for pool/child-path expansion only if the target is shown to be a derivative.
- Prior-round artifacts: `analyze/out/`, learnings, merged plans; use to avoid repeats and to find any unrecorded word/lead.

For each source record: path/URL, what was read, new BIP39 words or ambiguities, confidence, and whether it is genuinely new versus already accounted for. A re-read that yields no new word is not evidence.

---

## 4. Re-pin standard

A pin is defensible only if all 12 words are individually confirmed by evidence — exact BIP39 words with independent source/confidence, no synonym guess, no 2048 completion, no 14-choose-12 assumption. Record the pin (redacted) with sources and the ambiguous cards/slots if any. If <12 words are pinned, produce a ranked shortlist with reasons; do not run permutation sweeps on a shortlist.

Do-not-repeat bounds (authoritative details in the Round 7/8 plans): no re-run of R1–R6 families, the three exhausted 11! sets, the French A3b slice, R7-E path lattice, the DTMF/Morse/spectrogram pass, or the no-auth reply probe; new mechanisms/vocabulary only. The unit of disjointness is `(phrase, passphrase, path)`; the zero-repeat manifest is `917,196` entropies.

---

## 5. Bounded verification (only if a defensible pin exists)

- One pinned 12-word set only. Use 11! with `w1=duck` if confirmed, or 12! with `--pin none` if the duck pin is ambiguous; for an exhausted set, disclose the 1/12 overlap or skip.
- Budget: ≤7,200 s and ≤90,592,800 derivations for 12! (or the corresponding 11! budget), one set, no passphrase expansion, no second set without new review.
- Zero-repeat preflight: rebuild/load the 917,196 manifest; drop known entropies; log skipped counts.
- Exact verification: `analyze/verify.py` / the bulk engine on `m/44'/501'/0'/0'` (and the documented Tier A paths only); 32-byte pubkey equality is the only success.
- Stop all on an exact match; re-verify before changing `todos.md` `#1`. Never commit keys/phrases.

---

## 6. If no pin

Expand evidence/pool only within an explicit budget: on-chain trace/child paths, OCR/ASR/reply-thread reads (authenticated only if provided), or a new authorized clue source. Record every negative and the exact gap. If still no defensible pin, deschedule with a written handoff; do not auto-expand to a wider Cartesian product or a second brute-force set.

---

## 7. Handoff / record

Append findings, gate results, pin status (redacted), coverage/derivations/seconds/result, and the deschedule decision to `review.md`. Update `brain/plans/index.md` only if the plan structure changes. Update `todos.md` `#1` only on an exact verified match; otherwise leave it open/stopped as appropriate. No seeds/keys/keypairs in commits.