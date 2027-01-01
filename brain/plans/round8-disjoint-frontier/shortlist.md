# Round 8 — Backlog #6: OCR / ASR / reply-thread evidence fold → ranked 12-word shortlist

**Status:** COMPLETE / **NO PIN**. 0 derivations, 0 media re-fetch, 0 ASR/OCR re-run, no `11!`, no `12!`, no `C(14,12)`, no `sweep.sh`, no fund transfers.
**Order/session:** `6-0-execute-20270101-095248-b196a0` · branch `6-0-execute` · base `d0ea0f8` (= `origin/main`)
**Target:** `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
**Scope:** fold the recorded every-frame OCR, ASR transcript, reply-thread status, and Phase 2 graph evidence into a ranked 12-word shortlist for gated #5; carry the #9 recovery ledger check and merge-failure postmortem. This order does not dispatch, re-run, or re-derive any search.
**`todos.md` #1:** `[ ]` — no exact verified SLIP-0010 `m/44'/501'/0'/0'` pubkey match to the target.

## 0. Shortlist card (unpinned — handoff to gated #5)

```
Set label:        R8-COREBOARD-UNPINNED-11CORE+OPEN12
Fixed 11-word set: senior, trophy, duck, alien, horn, key, army, menu, cactus, skate, globe
Positional note:   w1=duck has the only positional evidence ("start with the duck",
                   sticky note); the order of the other ten is NOT asserted.
w12 slot:          OPEN — no candidate has independent card/object/author/reply evidence.
Ranked 12th-slot evidence:
  1 (live, ambiguous)  OCR ambiguous set {age, all, any, follow, hard, ill, lend, near, okay, wet}
               — 10-way ambiguity, no pin.
  2 (exhausted)        Structural fruit / mix / hat — 24,804,042 derivations (11! sets) plus
               82 graph orderings, all 0 matches; not live candidates.
  3            Non-BIP39 card alternatives (pine/apple/fruit, sun/festival/hat, mix/shake/cocktail,
               cup/prize, world/earth/planet/orbit) — unverified guesses, not evidence.
  4            ASR 9 tokens — excluded hallucinations, do-not-repeat.
  —            Reply thread — capability gap, no text, no candidate.
Status:         NO PIN / NO-GO unchanged. Do not dispatch 12! or 11!. Do not set #1 [x].
```

The shortlist is an evidence ranking, not a phrase set and not a pin. The only admissible pin shape remains the 11 exact core words plus a 12th word resolved by independent evidence; no synonym, duplicate-tag, or 2048-completion guess stands in for the 12th.

## 1. Tier 0 — NO PIN (explicit)

- **The 12-word set is unpinned.** We have 11 exact core words and one unresolved 12th slot. There is no independently evidenced 12th word.
- **`todos.md` #1 remains `[ ]`.** No exact-match claim is made or recorded. No `analyze/verify.py` invocation was run in this stage because no candidate phrase existed to verify (0 candidates / 0 exact checks / 0 derivations).
- **12! and 11! were NOT dispatched.** No permutation track was started. Do not dispatch either; the permutation track is stopped.
- **NO-GO is unchanged** (review.md §9/§10). The single GO condition is an exact 12-word pin record with per-word evidence, a non-guess 12th resolution, duck-pin evidence, manifest/zero-repeat confirmation, and producing order/session/timestamp — plus G2–G4.
- **C(14,12) pinning sweep: not run.** A raw 91-subset × resolutions × 2048-completion product is not evidence and duplicates R6-A / the exhausted sets. It is not authorized by this shortlist.
- **The 82 Phase-2 candidates and the three 11! sets were not re-run or re-derived.** They are recorded exhausted negatives.
- **No seed phrase, private key, keypair, `.env`, token, or credential is in this file or its commit.** No `analyze/out/`, `data/`, or `sweep.sh` changes.

What this order did: folded recorded evidence only — OCR (73 readable frames / 900.2 s / 10 ambiguous new words / 0 core words / 0 candidates / 0 derivations), ASR (9 hallucinated tokens / 0 usable), reply thread (capability gap / no text / 0 tokens), and the Phase 2 graph (14 cards / 25 repeatable edges / 12-node graph / 2,978 raw / 161 valid / 82 unique / 82 exact-checked / 0 matches). It produced this shortlist and the #9 ledger.

## 2. Evidence sources read (in the required order)

| # | Source | Artifact / commit | What it yields | Status |
|---|---|---|---|---:|
| 1 | Every-frame OCR | Commit `9bcafcd` (branch `round8-disjoint-frontier-execution-1-execute`), `brain/plans/round8-disjoint-frontier/review.md` §9. Machine record `analyze/out/r8/everyframe_ocr.json` is gitignored and was not present in the worktrees, so the committed record is used. | 74 timestamps / 73 readable frames / 1,007 slots / 247 token observations (221 strong) / 10 distinct new BIP39 words / 0 core-word observations / 0 fruit/mix/hat / 0 candidates / 0 exact checks / 0 derivations / 900.2 s / `completed_negative` exit 0. All tokens from `H0VkB2cHjIxNcHpl.mp4`; `hint1_1080p.mp4` produced 0 tokens. | COMPLETED / NEGATIVE |
| 2 | ASR negative | `brain/learnings/seedphrase-challenge-round8.md` §5/§7 (commit `c6a1b05`); review.md §9/§10 | Two executions: 7 tokens + 4 tokens; union 9; all hallucinated; 0 usable words; 803,000 + 42,255 derivations; 0 matches. Do-not-repeat union of 9. | CONFIRMED NEGATIVE / CAPABILITY GAP |
| 3 | Reply thread | Commit `cbc5255` + `brain/plans/round7-frontier/review.md` §3.2 | `tweet.replies=136` is an `int`, parent-only payload; 6 endpoints; 0 tokens; 0 new BIP39 words; exit 3; no read-only X bearer; no reply text. L4 descheduled. | CAPABILITY GAP — no probe, no invented text |
| 4 | Phase 2 graph | `analyze/out/r8/redstring_graph.json` (gitignored; root checkout) + commit `ddcfbc5` / review.md §8 | 14 cards expected/atlas / 13 stable / 12 nodes / 31 unique edges / 25 repeatable edges / 1 component / 11 full + 3,991 partial walks (4,002 unique) / 2,978 raw / 161 checksum-valid / 79 exhausted duck-first duplicates / 82 unique / 82 verified / 0 zero-repeat duplicates / 0 matches / 23.67 s. | CONSUMED — NOT RE-RUN |
| 5 | 11 core words / 14-card pool | `brain/plans/round8-disjoint-frontier/overview.md` §3; review.md §8 | 11 exact core words; 3 non-BIP39 cards (`pineapple` 8, `sombrero` 10, `cocktail shaker` 7); duplicate tags 7/12; 7-badge set `1,3,4,5,6,9,12`. | POOL RECORD |
| 6 | Gating review | `brain/plans/round8-disjoint-frontier/review.md` §9/§10 | Provisional NO-GO for 12!; single GO condition; six-element pin record; blocked conditions; no dispatch. | NO-GO |

No media re-fetch, no ASR re-run, no OCR re-run, no `sweep.sh`, no 11!/12!/C(14,12), and no re-check of the 82 or the exhausted sets was performed.

## 3. Tier 1 — the 11 exact core words (fixed, not candidates)

These are the 11 BIP39 cards from the 14-card pool. They are fixed as a set, not candidates for the 12th slot. Their order is not asserted; the only positional evidence is the duck sticky note (`w1=duck`), and the 11! sweeps exhausted duck-first orderings only for the three synonym-resolved 12th-word sets (see §4.1).

| Word | Tag / card | Board or author evidence | Status |
|---|---:|---|---|
| `senior` | 1 | Author-confirmed (Tweet #2) | Fixed core |
| `trophy` | 2 | Board object; non-BIP39 alternatives `cup`, `prize` | Fixed core |
| `duck` | 3 | Sticky note: "start with the duck" | Fixed core; only `w1` positional evidence |
| `alien` | 4 | CCTV: alien stole the globe | Fixed core |
| `horn` | 5 | Author-confirmed | Fixed core |
| `key` | 6 | Occluded by Panda; tag 6 is the missing/occluded slot | Fixed core |
| `army` | 7 | Author-confirmed; duplicate tag 7 with `cocktail shaker` | Fixed core |
| `menu` | 9 | Author-confirmed | Fixed core |
| `cactus` | 11 | Board object | Fixed core |
| `skate` | 12 | Duplicate tag 12 with `globe` | Fixed core |
| `globe` | 12 | CCTV: globe stolen; alternatives `world`, `earth`, `planet`, `orbit` | Fixed core |

Important negative for the pin record: the OCR order recorded **0 observations of any of the 11 core words** at any confidence. The core words rest on board/author evidence, not OCR. Any future pin record must state this and confirm each core word against the exact board text before treating the 11 as individually confirmed.

## 4. Tier 2 — 12th-slot candidates ranked by evidence

### 4.1 Structural — `fruit` / `mix` / `hat`: exhausted negatives, not candidates

Synonym resolutions of the non-BIP39 cards: `pineapple → fruit`, `cocktail shaker → mix`, `sombrero → hat` (also `sun`/`festival`). These were the only three 11! sets ever run:

| Set | Raw | Valid | Unique | Tier B | Seconds | Result |
|---|---:|---:|---:|---:|---:|---|
| `pineapple_fruit` | 39,916,800 | 2,494,861 | 2,494,539 | 780,000 | 424.4 | 0 matches |
| `shaker_mix` | 39,916,800 | 2,496,127 | 2,495,802 | 780,000 | 423.5 | 0 matches |
| `sombrero_hat` | 39,916,800 | 2,497,026 | 2,496,659 | 780,000 | 489.2 | 0 matches |
| **Total** | **119,750,400** | **7,488,014** | **7,487,000** | **2,340,000** | **1,358.7** | **0 matches** |

Total derivations: **24,804,042** (0 matches). Source: `6cd326b`, `data/round6-paradigm-shift.md` §6.4, `brain/learnings/seedphrase-challenge-round7-stage1.md`.

Phase 2 added 82 non-duck-first orderings from the card graph: 2,978 raw / 161 checksum-valid / 79 exhausted duck-first duplicates dropped / 82 unique / 82 exact-checked / 0 matches / 23.67 s / 0 zero-repeat duplicates. The 82 are the specific orderings implied by highest-degree `C12` walks (10 core + one of `C09`/`C11` + inserted `C01`); they are not a full non-duck-first permutation sweep. Source: `analyze/out/r8/redstring_graph.json`, review.md §8, commit `ddcfbc5`.

**Disposition:** `fruit`/`mix`/`hat` are exhausted negatives, not live candidates. Do not re-run the 11! sets or the 82. Do not treat the 82 as covering every non-duck-first ordering; they cover the graph's specific orderings only.

### 4.2 OCR temporal tokens — 10 words, ambiguous, not pins

Record: commit `9bcafcd`, review.md §9. 74 timestamps, 73/73 readable frames, 1,007 slots run (177 not run: 148 EasyOCR secondary, 16 `gray_adapt`, 13 unreadable timestamp), 247 observations (221 strong), 900.2 s OCR / 914.2 s total, 0 candidates / 0 checksum-valid / 0 exact checks / 0 derivations, exit 0 `completed_negative`. All observations from `H0VkB2cHjIxNcHpl.mp4`; `hint1_1080p.mp4` produced 0 tokens. The concentrated 49–58 s text is consistent with the R6-E monitor-banner vocabulary; `start`/`will` are not BIP39 and were not tokenized.

| Word | Obs / strong | Timestamps (s) | Engines | Variants | Conf range |
|---|---:|---|---|---:|---:|
| `hard` | 44 / 44 | 57, 58 | tesseract | 11 | 54–96 |
| `okay` | 40 / 38 | 50–58 | easyocr, tesseract | 11 | 0.4–78 |
| `near` | 36 / 36 | 20, 21, 23 | tesseract | 12 | 32–56 |
| `follow` | 32 / 32 | 49–58 | easyocr, tesseract | 12 | 0.9–96 |
| `any` | 24 / 12 | 16, 25 | tesseract | 12 | 11–60 |
| `ill` | 23 / 11 | 49, 57 | tesseract | 12 | 0–34 |
| `all` | 12 / 12 | 13 | tesseract | 12 | 44 |
| `lend` | 12 / 12 | 34 | tesseract | 12 | 37 |
| `age` | 12 / 12 | 34 | tesseract | 12 | 39 |
| `wet` | 12 / 12 | 47 | tesseract | 12 | 64 |

The order summary's highlights (`follow` 96@50 s, `hard` 95–96@57–58 s, `okay` 73–78@57–58 s, `wet` 64@47 s, `any` 60@16 s, `all` 44@13 s, `near` 32–56@20–23 s, `lend` 37@34 s, `age` 39@34 s, `ill` 0–34@49–57 s) are the maxima within these recorded windows; the table is the full recorded range.

**Why these are not pins:** these are temporal/common OCR tokens, not card/object-anchored board labels. No badge/card/object timestamp maps any of the 10 to a specific board slot. They are a 10-way ambiguity, not one 12th word; there are <12 distinct words, 0 core-word corroboration, and 0 `fruit`/`mix`/`hat` observations. A pin also requires all 12 words individually evidenced; 10 ambiguous new words plus 11 core words is not a 12-word set, and a single token cannot be promoted without a citable card/object anchor.

**Promotion check:** none of the 10 has a citable card/object anchor, so zero candidates were promoted and `analyze/verify.py` was not run. A verify call would require a 12-word phrase; at most one candidate could be promoted under the task rule, and that condition was not met. No bulk derivations, no 11!/12!, no C(14,12).

**Action:** hold for new evidence; do not re-run OCR (the 900.2 s pass is closed and `completed_negative`). If another modality re-pins the set, this artifact supplies the observed-word/negative evidence and coverage matrix.

### 4.3 ASR 9 tokens — excluded hallucinations, do-not-repeat

| Execution | New hallucinated tokens | Derivations | Seconds | Result |
|---|---|---:|---:|---|
| `round8-asr-audio-0-execute` | `boring, game, have, this, water, what, you` (7) | 803,000 | 416.7 | 0 matches |
| `round8-asr-audio-1-execute` | `next, video, water, you` (4) | 42,255 | 20.3 | 0 matches |

Union: `boring, game, have, this, water, what, you, next, video` (9). All are Whisper music-hallucination artifacts; the two runs share `water`/`you`, so the union is not a disjoint expansion. No genuine transcript-derived BIP39 word exists. ASR contributes zero usable words and is not a candidate source. **Do-not-repeat:** do not re-run faster-whisper `base`/`small` on the two 16 kHz WAVs or either expansion; a re-run needs new audio, a different engine/model family, or a new modality.

### 4.4 Non-BIP39 card alternatives — unverified guesses, not evidence; do not expand

The 3 non-BIP39 cards are objects, not BIP39 words. Their obvious alternatives are guesses only:

| Card | Alternatives mentioned | Status |
|---|---|---|
| `pineapple` (8) | `pine`, `apple`, `fruit` | Guess — not evidence |
| `sombrero` (10) | `sun`, `festival`, `hat` | Guess — not evidence |
| `cocktail shaker` (7) | `mix`, `shake`, `cocktail` | Guess — not evidence |
| `trophy` (2) | `cup`, `prize` | Guess — not evidence |
| `globe` (12) | `world`, `earth`, `planet`, `orbit` | Guess — not evidence |

`fruit`/`mix`/`hat` additionally have the exhausted 11! / 82 evidence recorded in §4.1. The other alternatives have no independent evidence and were not expanded. Do not turn this table into a candidate list or a 2048-completion sweep.

### 4.5 Pin-candidate promotion result

- OCR tokens with a citable card/object anchor: **0**. Therefore **0 candidates promoted**, and `analyze/verify.py` was not run (0 candidate phrases; a verify call needs 12 words and would have been a guess).
- Structural `fruit`/`mix`/`hat`: exhausted negatives, not candidates.
- ASR 9: excluded hallucinations, not candidates.
- Non-BIP39 alternatives: guesses, not evidence.
- Reply thread: capability gap, no text, no candidate.

## 5. Tier 3 — non-BIP39 cards, duplicate tags, and why 14-choose-12 / 2048 are not pins

### 5.1 The 14-card pool

14 cards, 12 needed; two tags have two cards; tag 6 is occluded. 11 cards are exact BIP39 words; 3 are non-BIP39.

| Tag | Card object | BIP39? | Notes |
|---:|---|---|---|
| 1 | `senior` | yes | author-confirmed (Tweet #2) |
| 2 | `trophy` | yes | alternatives `cup`, `prize` |
| 3 | `duck` | yes | sticky note: "start with the duck" |
| 4 | `alien` | yes | CCTV: alien stole the globe |
| 5 | `horn` | yes | author-confirmed |
| 6 | `key` | yes | occluded by Panda; tag 6 is the missing/occluded slot |
| 7 | `army` | yes | author-confirmed; duplicate tag 7 |
| 7 | `cocktail shaker` | no | non-BIP39; Scene 4 bubbles/foam/mix |
| 8 | `pineapple` | no | non-BIP39; `1+7=8` motif |
| 9 | `menu` | yes | author-confirmed |
| 10 | `sombrero` | no | non-BIP39; `hat`/`sun`/`festival` alternatives |
| 11 | `cactus` | yes | |
| 12 | `skate` | yes | duplicate tag 12 |
| 12 | `globe` | yes | CCTV: globe stolen; alternatives `world`, `earth`, `planet`, `orbit` |

The 11-word core is exactly the 11 BIP39 cards. The 3 non-BIP39 cards are the only source of a 12th word via a synonym/substitute — and that substitute is not evidence. Duplicate tags: `7` = `army` + `cocktail shaker`; `12` = `skate` + `globe`. A duplicate-tag guess (choosing the non-BIP39 member, or both members of a pair) is prohibited.

The 7-badge set is `1,3,4,5,6,9,12` (7 white circular badges); digits `2,7,8,10,11` are absent in that style. The badge set is an anchor set, not a complete 12-word set; the 5 missing badge numbers and their objects are unresolved. `puzzle_1200.jpg` has the same 7 badges at 0.9375-scaled coordinates and no extra content.

### 5.2 Why `C(14,12)` is not a pin

`C(14,12) = 91` drop-2 subsets. Enumerating 91 subsets × up to 3 synonym/duplicate resolutions × 2048 completions is a Cartesian product, not evidence. It would re-cover the R6-A `CORK_ORDERS`/rotation/swap/completion slices and the three exhausted 11! sets' synonym space. The unit of disjointness is `(phrase, passphrase, path)`: vocabulary sharing is allowed, but a known triple is not new coverage. A raw 14-choose-12 sweep duplicates R6-A and the exhausted sets, and the plan's own rule forbids a wider 14-choose-12 Cartesian product in favor of the bounded `overview.md §5` pinning sweep. This order does not run it.

### 5.3 Why 2048 completions are not pins

A 2048 completion fills an unknown slot with any of 2048 words. Without independent evidence for that word, it is a guess. The plan's rule is explicit: a set pinned only by a completion does not qualify for 12!. A bounded pinning sweep may surface a 12th word, but it promotes to GO only when that word carries independent evidence (OCR timestamp/confidence, ASR transcript segment, reply text, or author confirmation). This order performed no completions.

### 5.4 Duplicate / exhausted sets

The three 11! sets (`pineapple_fruit`, `shaker_mix`, `sombrero_hat`) are synonym-resolved duplicates of the same 11 core with one of `fruit`/`mix`/`hat`; they are not three independent 12-word hypotheses. The 82 graph candidates are a subset of non-duck-first orderings of core + `fruit`/`hat`; re-running them is duplicate coverage. The 917,196-entropy zero-repeat manifest is the guard for any future run, but the correct action here is not to re-run. `todos.md` #1 stays `[ ]`.

## 6. Disposition table

Rank uses the task vocabulary: `pin candidate` / `exhausted negative` / `ambiguous` / `excluded` / `guess`. `n/a — fixed core` marks non-candidates.

| Word / order | Source | Evidence (timestamp / confidence / quote) | Rank | Action |
|---|---|---|---|---|
| `senior` | Board/author (Tweet #2) | Tag 1, author-confirmed; OCR: 0 core-word observations | n/a — fixed core | Do not re-run |
| `trophy` | Board | Tag 2, object; alternatives `cup`/`prize` | n/a — fixed core | Do not re-run |
| `duck` | Board / sticky note | Tag 3; quote "start with the duck"; only `w1` positional evidence | n/a — fixed core | Do not re-run |
| `alien` | CCTV | Tag 4; alien stole the globe | n/a — fixed core | Do not re-run |
| `horn` | Author-confirmed | Tag 5 | n/a — fixed core | Do not re-run |
| `key` | Board, occluded by Panda | Tag 6 missing/occluded slot | n/a — fixed core | Do not re-run |
| `army` | Author-confirmed | Tag 7 duplicate with `cocktail shaker` | n/a — fixed core | Do not re-run |
| `menu` | Author-confirmed | Tag 9 | n/a — fixed core | Do not re-run |
| `cactus` | Board | Tag 11 | n/a — fixed core | Do not re-run |
| `skate` | Board | Tag 12 duplicate with `globe` | n/a — fixed core | Do not re-run |
| `globe` | CCTV | Tag 12 duplicate with `skate`; alternatives `world`/`earth`/`planet`/`orbit` | n/a — fixed core | Do not re-run |
| `pineapple_fruit` / `shaker_mix` / `sombrero_hat` (11! sets) | Prior execution `6cd326b` | 39,916,800 raw / 2,494,861–2,497,026 valid per set; 119,750,400 raw / 7,488,014 valid / 7,487,000 unique / 24,804,042 derivations; 0 matches | exhausted negative | Do not re-run |
| 82 non-duck-first graph orderings | Phase 2 `ddcfbc5` / `redstring_graph.json` | 2,978 raw / 161 valid / 79 duck-first duplicates / 82 unique / 82 verified / 0 matches / 23.67 s | exhausted negative (specific orderings) | Do not re-run |
| OCR `hard`, `okay`, `near`, `follow`, `any`, `ill`, `all`, `lend`, `age`, `wet` | OCR `9bcafcd` §9 | 73 frames / 900.2 s / 247 obs (221 strong) / per-word table in §4.2; 0 core, 0 fruit/mix/hat, 0 candidates, 0 derivations | ambiguous (weak) | Hold for new evidence; do not re-run OCR |
| ASR 9 tokens | ASR `c6a1b05` §7 | 7 + 4 tokens; union 9; 0 usable; 803,000 + 42,255 derivations; 0 matches | excluded (hallucinated) | Do-not-repeat; no candidates |
| Non-BIP39 alternatives (`pine`/`apple`/`fruit`, `sun`/`festival`/`hat`, `mix`/`shake`/`cocktail`, `cup`/`prize`, `world`/`earth`/`planet`/`orbit`) | Board object labels | Object synonyms only; no transcript/OCR/author/reply evidence | guess | Not evidence; do not expand |
| Reply thread / L4 | `cbc5255` / review §3.2 | `tweet.replies=136` is an `int`; parent-only; 6 endpoints; 0 tokens; exit 3; 0 derivations; no auth | n/a — capability gap (no candidate) | Do not probe X; record gap |
| `C(14,12)` / 2048 completions | Plan mechanics | 91 subsets × resolutions × 2048; no per-word evidence; duplicates R6-A / exhausted sets | n/a — not a pin / not authorized | Do not run; bounded sweep only with independent evidence |
| `C01` senior unknown position / `C08` cocktail shaker unstable | Graph metadata | `C01` present 20 frames, no repeatable edge; `C08` present 2 frames | n/a — structural gap, not a word candidate | No action; do not re-segment |
| 7-badge set `1,3,4,5,6,9,12` | Board | Anchor set, not complete; 5 missing badge numbers | n/a — not a pin | No action |

## 7. STOP rule and handoff to gated #5

**STOP rule:** with no card-anchored 12th word and no new evidence, stop. Do not run the C(14,12) pinning sweep, do not auto-expand, do not run 11!/12!, do not set `todos.md` #1 `[x]`, and do not dispatch a second order. The shortlist is the input for a future bounded pinning sweep only if one candidate gains independent evidence (author confirmation, authenticated reply, or a new modality): then ≤2M phrases / ≤300 s / Tier A only / zero-repeat manifest, one set, and no 12! unless G1–G4 pass.

A future 12! dispatch, only if a pin record and G1–G4 all hold, is limited to: one pinned set; ≤7,200 s and ≤90,592,800 derivations (89,812,800 Tier-A + 780,000 Tier-B); exact 32-byte SLIP-0010 `m/44'/501'/0'/0'` equality to the target; stop all on a match; `analyze/verify.py` re-verification before `todos.md` #1 `[x]`; and explicit acceptance of the disclosed 1/12 overlap if the set is one of the three exhausted 11! sets.

**G1–G4:** G1 exact 12-word pin (11 core + independently evidenced 12th; no synonym/duplicate/2048 guess); G2 duck pin ambiguous/contradicted; G3 not one of the three exhausted sets without recorded explicit acceptance of the disclosed 1/12 re-derivation; G4 capture-only 917,196-entropy manifest available and no competing ASR/analysis job consuming cores.

**Handoff:** #6 is complete as an evidence fold; #5 remains gated/blocked (no pin); #7 remains owned by `round7-stage1-sweep-recovery` stage 2 (R7-E); #8 remains deferred behind the recovery manifest preflight; #9 is reconciled below. No new order is opened by this shortlist.

## 8. #9 recovery ledger check and merge-failure postmortem

### 8.1 Ledger check — four archived failed orders

| Archived order | Resolution / evidence | Ledger status | Re-queued? |
|---|---|---|---|
| Order 2 (independent multi-backend review) | Commit `aaf6b30` — `review: independent multi-backend analysis of puzzle clues`; `brain/learnings/independent-review-backends.md`, `data/independent-review.md`, `todos.md` | Complete; review artifact recorded | No |
| `round7-paradigm-shift` → `round7-stage1-sweep-recovery` stages 0–3 | Branches `round7-stage1-sweep-recovery-0-execute` (`c7cdccd`) and `-1-execute` (`8cd6ad4`); commits `6e2d6f4` (D1 physical/graph order sweep, negative), `8cd6ad4` (D2/D1 stage-0 results and D3 skip), `d6c6f1a` (R7-E completion), `dbcf3e4` (merge into `origin/main`). Stage map: 0 preflight / 1 D1–D2 / 2 R7-E / 3 D3 skip. R7-E: 48,128 × 767 = 36,914,176 + Tier 2 4,864 × 5 × 767 = 18,653,440 = 55,567,616 derivations, 0 hits, 1,231.0 s, budget-stopped at the 1,200 s cap. | Complete; merged via `dbcf3e4` | No |
| `round7-unclaimed-frontier` → L3 already exhausted by `6cd326b` (no-op) | `6cd326b` (A3b 1,500,000 derivations, 0 matches); `8fb3620` closes L3 as a 0-derivation no-op; no disjoint L3 slice survives (language-list check: 1/11 anchors in French, 0/11 in every other non-English list) | Closed / no-op | No |
| `round8-asr-audio` → `c6a1b05` / learnings §7 + review.md §9/§10 | 9-token do-not-repeat union; 0 usable words; 803,000 + 42,255 derivations; 0 matches; capability gap | Complete / negative | No |

None is re-queued. R7-E/Stage-1 remains owned only by the recovery order's stage 2; this order does not touch, re-run, or re-derive it. The recovery order's stage-2 output (`d6c6f1a`) and merge (`dbcf3e4`) are already in `origin/main`.

### 8.2 Merge-failure postmortem

**Failure mode.** The archived orders had work in isolated worktrees/branches that was not merged into the root when the loop archived them; the recovery order was dispatched to requeue pending stages and retry merges once the root checkout was clean. The observable symptoms were merge/requeue conflicts or duplicate dispatch against a dirty root. The recovery fix is a ledger check before any merge: root clean, branch not already merged, no overlapping files, no active owner claim, and no secrets/generated artifacts staged.

**Postmortem / preventive checks.**
- Root checkout: clean at `d0ea0f8` at start and end; no agent edits to the root; all work in `.worktrees/6-0-execute`.
- Worktree: `6-0-execute` clean; this order commits only `brain/plans/round8-disjoint-frontier/shortlist.md` (+ `brain/plans/index.md` if a link is added); no `noodle worktree merge` (the loop does it); root left clean.
- Ledger: the four archived orders above are resolved/closed and none is re-queued; R7-E/Stage-2 is owned solely by the recovery order and is already merged (`dbcf3e4`); active claims remain `round8-asr-audio` (ASR) and the recovery order (R7-E/Stage-1).
- Before any future merge, re-check: root `git status --short` clean; branch not already merged; no active claim on the same files; no `analyze/out/`, `data/`, `.env`, keys, or generated artifacts staged; `git diff --check` clean.
- No new merge failure occurred in this order (no merge was attempted); this postmortem is preventive and ledger-based, not a claim of a new failure.

## 9. Verification performed in this stage

- Re-read this shortlist after writing; confirmed: no exact-match claim; no `11!`/`12!`/`C(14,12)`; no re-run of the 82 or the exhausted 11! sets; no seed phrase/private key/keypair/`.env`/credential; `#1` remains `[ ]`.
- `git status --short` and `git diff --check` clean; only the shortlist (and optionally `index.md`) staged.
- No `analyze/verify.py` run: there was no candidate phrase (0 candidates / 0 exact checks / 0 derivations). The only exact checks in the folded record are the prior 82 (0 matches) and the 11! runs (0 matches), both already recorded and not re-run.
- No media re-fetch, no ASR/OCR re-run, no `sweep.sh`, no fund transfers.

## Handoff — #6 complete as a ranked shortlist (6-1-execute)

- #6 is complete as a **ranked shortlist, not a pin**. The 12-word set remains unpinned; #5 stays GATED/NO-GO; do not dispatch 12!/11!; `todos.md` #1 remains `[ ]`.
- Ownership: #7 R7-E is owned by `round7-stage1-sweep-recovery` stage 2 (pending) — not duplicated here. #8 manifest is in use by that order's sweep — not rebuilt/re-edited. #10 independent gating review is complete (`da434a5`/`b701e85`/`review.md` §9–10). #1 is in flight across the recovery and R8 orders.
- This handoff supersedes the §8 ledger wording from 6-0-execute on R7-E ownership: the recovery order's stage 2 (R7-E, new Round-1 wallet-link scope) is pending; `dbcf3e4` is the old R7-E path-lattice record, not that stage. The stale `round7-paradigm-shift-1-execute` worktree has no missing content (code blobs identical to main; logs superseded by `62c5f2d`/`d6c6f1a`) but is not an ancestor and was not deleted.
- Failed-order disposition (the four archived failures): do not re-queue any; record why — order "2" Independent review -> committed `aaf6b30` (`data/independent-review.md` + `brain/learnings/independent-review-backends.md`); `round7-paradigm-shift` -> recovered by `round7-stage1-sweep-recovery` stages 0–3 (R7-A2/B completed, R7-D1/D2 in flight, R7-E/handoff pending); `round7-unclaimed-frontier` -> L3 already exhausted by `6cd326b`, 0-derivation no-op; `round8-asr-audio` -> ASR negative recorded in `c6a1b05`/learnings §7 and review §9, with the 9-token do-not-repeat union. Re-queueing would duplicate or repeat a do-not-repeat pass.
- #9 ledger check and postmortem: see `brain/learnings/noodle-recovery-postmortem.md` (committed with this handoff). Root clean; no failed-order worktree merge pending; none re-queued.
- No exact-match claim, no 11!/12!/C(14,12) run, no secrets, no #1 [x].

**Commit:** `docs(round8): record OCR/ASR/reply shortlist for backlog 6` (6-0-execute); follow-up: `docs(noodle): recovery postmortem and no-requeue disposition for failed orders`.