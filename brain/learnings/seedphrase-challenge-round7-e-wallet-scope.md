---
title: "Round 7 E wallet scope — on-chain link, new slices, unfunded seed"
repo: x-seedphrase-challenge
tags: [round7, seedphrase, r7-e, solana, e1, e2, ledger]
---

# Round 7 E wallet scope — on-chain link, new slices, unfunded seed

Session `round7-stage1-sweep-recovery-repair-1-execute-20270101-103353-ee2988`.
Base `3c3f135` (main, after D1/D2 merge `02263f4`). No exact match;
`todos.md` #1 remains `[ ]`. No seed/private key/keypair committed.

## E1 — on-chain evidence (read-only)

- Round-1 wallet `2bdMuaNzZ17weJ3n5y8i88mo5CGsvXaBBEfn3pmc43PY` has 6 txs:
  - 11:06:57Z / slot 488171139 / `2qPF...`: funder `Jfbaz...` creates USDC ATA
    `6i3fKqjA2uihKjaVz6D2je6prKPF76kzdvSFyiPKhGHo` and transfers **100 USDC**
    (100,000,000 base units) — **not 0.1 SOL**.
  - 11:13:03Z / slot 488172838 / `29u9...`: `Jfbaz...` -> R1, **100,000,000
    lamports (0.1 SOL)**.
  - 11:17:33Z / slot 488174078 / `3Exd...`: R1 -> `nUVY...`, 100 USDC, fee
    12,499 lamports.
  - 11:19:19Z / slot 488174569 / `3fBY...`: R1 -> `FUHR6Guebv4ErmErPRBENpWSgLuVj1XBCswZBy28CyRs`,
    **99,976,141 lamports (0.099976141 SOL)** — the actual SOL sweep.
  - 11:19:25Z / slot 488174592 / `2FtC...`: `Jfbasko...` -> R1 ATA, 1,111 base
    units (0.001111 USDC).
  - 11:21:26Z / slot 488175158 / `wFCR...`: Jupiter swap
    (`BGUMAp9Gq7iTEuizy4pqaxsTyUCBK68MDfK752saRPUY`, `MintV1`), **not a sweep**.
- Sweep destination `FUHR6...` latest signature is exactly `3fBY...`; native
  balance 324,173,798 -> 424,149,939 (+99,976,141). It is **not** the target.
- Target `6tCQWcf...` has 13 incoming txs; first inbound is 13:15:36Z / slot
  488206836 / `jXBR...` (100 USDC prize to ATA `HZaEAASU...`), after the R1
  SOL sweep and swap. No `FUHR6...` transfer among the 13; public data does not
  show the target as a child/change of R1. The target is a separate prize wallet.
- Corrections: 11:06:57Z is 100 USDC, not 0.1 SOL; the SOL sweep is
  11:19:19Z, not 11:21:26Z; the 8-min figure is not exact for either leg
  (6m16s SOL, 10m36s USDC).

## E2 — new wallet-scope slices only

Old E2 (`d6c6f1a` / `e_lattice.log`): 48,128 x 767 = 36,914,176 (Tier 1) plus
4,864 x 5 x 767 = 18,653,440 (Tier 2) = 55,567,616 derivs, 0 hits, 1231.0s,
budget stop. The log prints `pool=48,000` but `checked`/`derivs` say 48,128; a
128-phrase buffer was used to avoid re-deriving the recorded slice.

New run (`analyze/round7_e_wallet_scope.py`, 8 workers, 1800s / 60M caps):
11,042 R5/Stage-0 anchors + 1,872 new R6 beyond 48,128 = 12,914 Tier-1
phrases (9,905,038 derivs, 75.1s) plus 5,000 top-5k anchors x 5 passphrases
(19,175,000 derivs, 161.7s) = **29,080,038 derivs, 0 hits, 248.3s wall**.
Old slices skipped; no exact match, no budget stop, no `found.txt`.

## E3 — unfunded

No R1 log contains the R1 wallet mnemonic/private key; the txs only record
addresses/amounts/slots/programs. E3 not run; the Round-1 -> target link is
unfunded (target is not the sweep destination and not shown as a child/change).

## Lessons

1. **Old E2 log is internally inconsistent** (`pool=48,000` vs `checked=48,128`).
   Record the discrepancy and use a buffer; don't silently re-run either number.
2. **The plan/Round 6 timeline is wrong on two points**: 11:06:57Z is 100 USDC,
   and 11:21:26Z is a Jupiter swap. Verify before repeating a narrative.
3. **The ledger guard needs a new/old slice distinction.** The old E2 covers only
   the 48,128 R6 x 767 and 4,864 x 5 x 767 slices; the 11,042 anchors and 1,872
   new R6 are genuinely new. "Old slices skipped" is the right guard, not a
   full skip.
4. **Multiprocessing worker functions must be module-level.** The first E2 run
   crashed with `AttributeError: Can't pickle local object _run_tier_exact.<locals>._batch`;
   moving `_w_init/_w_batch` to module scope fixed it.
5. **Read-only E1 is cheap and fills the real gap**: signatures/slots, the
   sweep destination, and the target-vs-destination relation are not derivable
   from the E2 path lattice. Record them before concluding the wallet scope is done.