# Todos

<!-- next-id: 12 -->

## Inbox
1. [ ] find the secret key — open but stopped per the shortlist STOP rule: no card-anchored 12th word, no new evidence, bounded pinning sweep negative (feea414); #5 stays gated; no exact pubkey match, so do not mark this done; execution for the current pivot is handled by #11 (Round 9), while #1 remains the goal
2. [x] do independet review by other agents
3. [x] independent review has to use hermes
4. [x] apply additional hint from @inno_sol tweet https://x.com/inno_sol/status/2138729170863837554 (full text, decoded plaintext, encodings, attached image URL in data/tweet-hint.md): 5 interleaved ciphers binary/Morse/Braille/A1Z26/T9 with / separators — re-evaluate the 12 numbered objects and candidate BIP39 words
5. [ ] run the gated 12! on exactly one pinned 12-word set without the duck pin (<=7200s, <=90M derivations, exact SLIP-0010 m/44'/501'/0'/0' check); never on an unpinned set; refs R8 phase 5 and the do-not-repeat bounds
6. [x] turn every-frame OCR (both official videos), the ASR transcript, and any reply-thread text into a pinned 12-word set or ranked shortlist, then feed it to item 5; reuse recorded transcripts, no media re-fetch (shortlist 9287aff; handoff + postmortem 532694d)
7. [x] trace the Round-1 wallet -> target funding chain (funder JfbazYjSvt6ZP1pGzPQjicemzpq4r6khwmFAGnq41Eb, the 0.1 SOL transfers, sweep destination) and expand the candidate pool/child paths only if the target is shown to be a derivative; R7-E already covered 767 paths on the R6 pool (R7-E trace/expansion complete — E1 link recorded (target not sweep destination; sweep dest FUHR6Guebv4ErmErPRBENpWSgLuVj1XBCswZBy28CyRs), E2 new slices 29,080,038 derivs/0 hits, E3 not run (R1 seed not recoverable); negative result, link unfunded. #1 remains [ ] (no exact pubkey match). 7a88ea9)
8. [x] maintain a refreshable 917,196-entropy combined manifest as the zero-repeat preload for every R8 sweep and fail closed if it is missing or short
9. [x] repair noodle recovery: requeue pending stages of failed orders, retry merges once the root checkout is clean, and block duplicate dispatch of R7-E/Stage-1 by checking the merged ledger; record the fix and merge-failure postmortem in brain/learnings (ledger closeout 399009d)
10. [x] independent review of the gated-12! plan and the ASR/OCR output before dispatch; require a pinned set, an explicit budget, and a stop rule; no sweep on an unpinned set (review da434a5/b701e85; NO-GO; #5 gated)
11. [ ] Round 9: generic evidence-audit/re-pin pivot — audit all available clue evidence for a defensible 12-word pin or genuinely new words; if pinned, bounded verification on ONE set (<=7200s, <=90,592,800 derivations, zero-repeat 917,196 manifest, exact SLIP-0010 m/44'/501'/0'/0'); if not pinned, expand evidence/pool within budget and record negatives; do not run unpinned 11!/12! or C(14,12) Cartesian; no secrets/funds; refs [[plans/round9-frontier/overview]]