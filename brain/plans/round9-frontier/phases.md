# Round 9 Evidence Audit / Re-pin — Phase Details

Companion to `brain/plans/round9-frontier/overview.md`. Six phases; phases 1–2 and 4–5 are evidence/pinning/record phases with 0 or tightly capped derivations; phase 3 is the single conditional brute-force phase and is premise-gated on an exact pin. The scheduler should refine phase boundaries/commands as it executes.

**Unit of disjointness:** `(phrase, passphrase, path)`. Mechanisms must be disjoint from every do-not-repeat bound in `overview.md §4`; vocabulary sharing is allowed.
**Verification contract (every phase):** any candidate phrase is checked by `analyze/verify.py` (or the bulk engine's exact SLIP-0010 Ed25519 derivation) against the target on `m/44'/501'/0'/0'`; 32-byte pubkey equality is the only success. A phase that emits no phrase performs 0 PBKDF2/Ed25519 derivations. No phase commits a phrase, key, or credential.

---

## Phase 1 — Evidence inventory and audit (0 derivations, ≤120 s)

**Hypothesis.** The cumulative ledger is complete and correctly recorded, and a fresh read-only inventory will show whether any genuinely new evidence or ambiguity exists before any re-pin or spend.

**Entry point / command (one).**
```
git -C /Users/user/m0n3r0/x-seedphrase-challenge status --short && git log --oneline -8
```
Static reads (no fetches, no derivations): `todos.md`, `brain/plans/round8-disjoint-frontier/{overview,shortlist}.md`, `brain/learnings/seedphrase-challenge-round7.md`, `data/round7-paradigm-shift.md`, and the cached `analyze/out/` inventory.

**Premise gate.** The cited records exist and agree on the baseline figures; if a record is missing/inconsistent or a prior phase is actionable, stop and re-baseline. If the inventory finds no new source and no new word, record that and proceed to Phase 4/5 only if an authorized expansion exists; otherwise deschedule with a written handoff.

**Candidate-set construction.** None — audit only. Map any new words/ambiguities to Phase 2; map on-chain/pool leads to Phase 4; do not emit phrases here.

**Hard budget.** 0 derivations, ≤120 s, no network fetches unless a new source URL is explicitly authorized.

**Exact SLIP-0010 verification.** No candidate phrase produced. Any external match must still be re-verified exactly before `#1` changes.

**Deschedule / stop.** Stop all on an exact match. If the inventory finds no new evidence and no authorized expansion, deschedule with the exact inventory/gap; do not spend budget re-reading.

**Record.** Append the inventory table (source, path/URL, new words/ambiguities, confidence, new vs re-read) and the baseline check to `review.md`.

---

## Phase 2 — Re-pin / candidate scoring (0 derivations, ≤300 s)

**Hypothesis.** A defensible pin or a ranked shortlist can be produced from the inventory without spending derivation budget; if so, Phase 3 can run on one set, and if not, Phase 4 is the only useful continuation.

**Entry point / command (one).**
```
python3 - <<'PY'
# read-only scoring: load cached evidence artifacts and the 917,196 manifest; emit pin/shortlist
PY
```
Static/analytic only: apply the re-pin standard from `overview.md §4`; score candidates by independent evidence count/source quality; build a pin record (redacted) or a ranked shortlist with reasons. Do not guess synonyms, do not use 2048 completions, do not assume the 14-card pool.

**Premise gate.** The inventory (Phase 1) is complete and the manifest is available/refreshable. If the manifest is missing/short, stop and rebuild it capture-only (0 derivations) before any Phase 3/4 spend.

**Candidate-set construction.** Pin record if ≥12 individually evidenced words; otherwise a ranked shortlist with ≤N candidates and reasons. No phrase emission that would require brute force at this phase.

**Hard budget.** 0 derivations, ≤300 s.

**Exact SLIP-0010 verification.** No candidate phrase produced. Any externally reported match is re-verified exactly before `#1` changes.

**Deschedule / stop.** Deschedule if no pin and no authorized expansion path; record the pin/shortlist status and the exact gap. Stop all on an exact match.

**Record.** Log the pin/shortlist, evidence counts, manifest status, and the gate decision in `review.md`.

---

## Phase 3 — Conditional bounded verification on ONE pinned set (≤7,200 s, ≤90,592,800 derivations)

**Hypothesis.** If Phase 2 produced an exact 12-word pin and the duck pin is ambiguous/contradicted (or the set is not one of the three exhausted 11! sets), the one remaining exhaustive ordering search is 12! with `--pin none` on that single set; otherwise use 11! with the confirmed duck pin. This is a superset/overlap case for exhausted sets and must be disclosed.

**Premise gates (0 derivations to check).**
- G1: exact 12-word pin from Phase 2, all words independently evidenced (no synonym/2048/14-choose-12).
- G2: duck pin ambiguous/contradicted, or the set is not one of the three exhausted 11! sets; if exhausted, explicit acceptance of the disclosed 1/12 re-derivation is required.
- G3: the set is not exhausted without that acceptance; otherwise skip and record the structural gap.
- G4: zero-repeat manifest available and no competing analysis job consuming cores.

**Entry point / command (one).**
```
python3 analyze/round7_permute_verify.py --set <pinned_set> --pin none --max-seconds 7200 --workers 10
```
(or the 11! engine with the confirmed duck pin). Contract: one pinned set; dedup against the 917,196 manifest; Tier A/B as per the R7 engine; log coverage/overlap/elapsed; stop on first exact match. Exit 0 = completed/negative, 2 = unpinned/premise failure, 4 = exact match.

**Candidate-set construction.** One pinned set only; 12! = 479,001,600 raw / 29,937,600 valid / 89,812,800 Tier-A derivations plus 780,000 Tier-B; `passphrase=""` only. If the set is exhausted, log the already-covered slice and report the result as 11/12 new orderings plus a disclosed 1/12 re-derivation — not a clean 12!.

**Hard budget.** ≤7,200 s, ≤90,592,800 derivations, one set, no auto-expand. 11! budgets per the R7 record (≈24.8M derivations for three sets; one set is a subset).

**Exact SLIP-0010 verification.** Engine derives the documented paths and compares the 32-byte pubkey; `analyze/verify.py` re-verifies any reported match before `#1` changes.

**Deschedule / stop.** Skip if G1–G4 fail (especially unpinned — never run 12! unpinned); record the failed gate. Stop all on an exact match. Budget exhaustion → deschedule with coverage/overlap recorded; do not auto-expand.

**Record.** Log the redacted pin label, gate results, pin mode, raw/valid/unique/derivations/seconds/coverage/overlap/result in `review.md`.

---

## Phase 4 — Evidence/pool expansion (budget-capped, no duplicate mechanisms)

**Hypothesis.** If Phase 2 produced no pin, a new evidence source or a on-chain/pool lead may yield a genuinely new word or a narrower pool; expansion is worthwhile only within a defined budget and only with new evidence.

**Entry point / command (one).** Use the authorized source explicitly (on-chain read-only, OCR/ASR artifacts, authenticated reply thread if provided, or a new source URL). No unauthenticated X probing, no media re-fetch without authorization, no re-run of exhausted mechanisms.

**Premise gate.** The expansion is authorized by this plan/item and has a budget; the source is new (not a re-read); it can yield ≥1 new BIP39 word or a new pool/child-path lead. Otherwise deschedule.

**Candidate-set construction.** Strictly from the new evidence: exact BIP39 words/passphrases, bounded completions only if ≥1 new word and ≤1 unknown slot, or child/pool paths only if the on-chain link shows a derivative. No vocabulary invention.

**Hard budget.** Set by the item/scheduler (e.g., ≤900 s OCR/ASR, ≤300 s on-chain, ≤2M phrases for a bounded completion slice); 0 derivations if the source yields nothing new.

**Exact SLIP-0010 verification.** Any emitted candidate is verified exactly; no match from partial/phonetic/visual evidence.

**Deschedule / stop.** Deschedule if the source yields no new word/passphrase/lead or the budget is exhausted; record the negative and the gap. Stop all on an exact match. Do not auto-expand to a second source or a wider product.

**Record.** Log source, new words/leads, budget/result, and the deschedule decision in `review.md`.

---

## Phase 5 — Zero-repeat preflight / integration (0 derivations, ≤300 s)

**Hypothesis.** Any candidate set or expansion from Phases 2–4 must be checked against the 917,196-entropy manifest and prior mechanisms before verification, so a "new" candidate is not a re-derivation.

**Entry point / command (one).**
```
python3 analyze/round7_permute_verify.py --capture-only --self-test --out analyze/out/r9/manifest.txt --max-seconds 120
```
(Or the existing capture-only manifest rebuild; cross-check the expected 917,196 baseline and the 42/42 self-test.) Load any Phase 3/4 candidates, drop known entropies, and log skipped counts.

**Premise gate.** The manifest rebuild matches the expected baseline and the self-test passes; if not, stop and fix before any Phase 3/4 spend.

**Candidate-set construction.** None beyond dedup of prior candidates.

**Hard budget.** 0 derivations, ≤300 s.

**Exact SLIP-0010 verification.** No candidate phrase produced.

**Deschedule / stop.** Deschedule if the manifest/self-test fails; do not proceed with unverified candidates. Stop all on an exact match.

**Record.** Log manifest count, baseline match, skipped candidates, and any integration gaps in `review.md`.

---

## Phase 6 — Record, commit, deschedule logic (≤300 s, 0 derivations)

**Hypothesis.** A clear record and handoff let the next scheduler cycle decide whether to continue, expand, or stop, without re-litigating the baseline.

**Entry point / command (one).**
```
git add brain/plans/round9-frontier brain/plans/index.md todos.md && git commit -m "docs(round9): record evidence audit/re-pin results and handoff"
```
Append results to `review.md`, update `brain/plans/index.md` only if needed, and update `todos.md` `#1` only on an exact verified match. If still blocked, deschedule with a written handoff; if a pin/expansion succeeded, hand off to Phase 3/4 as appropriate.

**Hard budget.** 0 derivations, ≤300 s.

**Exact SLIP-0010 verification.** Any reported match must be re-verified before `#1` changes; no partial/visual/probabilistic match.

**Deschedule / stop.** Stop all on an exact match. Deschedule if still blocked after the authorized budget, with the exact gap; do not auto-expand. Never commit seeds/keys/keypairs.

**Record.** Append the final results, handoff, and the next-cycle decision in `review.md`.