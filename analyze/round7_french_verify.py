#!/usr/bin/env python3
"""Round 7 L3: non-English (French-first) BIP39 passphrases / mnemonics.

Premise from the challenge: @inno_sol wrote "use your humain brain!" — "humain"
is the French spelling of "human".

A3a (French mnemonic) is DESCHEDULED on a premise failure: only 1 of the 11
exact corkboard BIP39 words exists in the French BIP39 wordlist, and the
non-BIP39-card synonyms (mix/hat/canard/...) are absent, so a 12-word French
mnemonic cannot be constructed from the puzzle pool without inventing words
that are not in the list. Recorded, not silently skipped.

A3b (English seed + French/non-English passphrase) is the viable branch: take
the top N unique valid English phrases from R6-A..G and test new French
passphrases x 3 primary Solana paths. Every (phrase, passphrase, path) triple
is new relative to R6's 19-passphrase Tier-B3 slice.

Exit 0 = completed/negative, 2 = premise failure, 4 = exact match.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import multiprocessing as mp

import round6_verify as r6
from mnemonic import Mnemonic

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "analyze", "out", "r7")

FRENCH_PASSPHRASES = [
    "humain", "le mot secret", "voici le mot de passe", "utilise ton cerveau humain",
    "ton cerveau humain", "cerveau humain", "pense humain", "bonjour humain",
    "humain brain", "brain humain", "ton cerveau", "le cerveau humain",
    "je suis humain", "humain!", "humain 2027", "mot de passe humain",
    "utilise ton humain", "cerveau", "humain humain", "sauce humain",
    "bonjour le mot de passe", "le mot de passe humain", "pense à ton cerveau",
    "ton cerveau", "humain brain 2027",
]

A3A_ANCHORS = ["senior", "trophy", "duck", "alien", "horn", "key",
               "army", "menu", "cactus", "skate", "globe"]
A3A_SYNONYMS = ["fruit", "mix", "hat", "canard", "bubble", "foam", "drink",
                "color", "magic", "party", "bar", "soap", "fox", "sun",
                "festival", "pineapple", "sombrero", "cocktail"]


def french_premise():
    fr = set(Mnemonic(language="french").wordlist)
    anchors = [w for w in A3A_ANCHORS if w in fr]
    syns = [w for w in A3A_SYNONYMS if w in fr]
    return len(fr), anchors, syns


def collect_phrases(n, seen):
    """Capture up to n unique valid English phrases from R6-A..G (no derivation)."""
    out = []
    local = set()
    stats = {"raw": 0, "valid": 0, "unique": 0}
    names = ["gen_R6_A_corkboard", "gen_R6_B_counts_dups", "gen_R6_C_wider_badges",
             "gen_R6_D_rebus_length_letter", "gen_R6_E_banner_arith",
             "gen_R6_G_unordered"]
    for name in names:
        fn = getattr(r6, name)
        sink = []
        for _ in fn(seen, stats, tier_b_sink=sink,
                    tier_b_cap=max(0, n - len(out))):
            pass
        for phrase, _ent in sink:
            if phrase in local or len(out) >= n:
                continue
            local.add(phrase)
            out.append(phrase)
        if len(out) >= n:
            break
    return out[:n]


_W = {}


def _w_init(passphrases, target):
    _W["pps"] = [(pp, b"mnemonic" + pp.encode("utf-8")) for pp in passphrases]
    _W["target"] = target


def _w_batch(batch):
    target = _W["target"]
    pps = _W["pps"]
    pbkdf2 = r6._pbkdf2_sha512
    for phrase in batch:
        pbytes = phrase.encode("utf-8")
        for pp, salt in pps:
            seed = pbkdf2(pbytes, salt)
            hit = r6._check_tier_a_seed(seed, target)
            if hit is not None:
                return (phrase, pp, hit)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-seconds", type=float, default=900)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--phrases", type=int, default=20000)
    ap.add_argument("--passphrases", type=int, default=0,
                    help="cap on the French passphrase list (0 = all)")
    args = ap.parse_args()

    print(f"target={r6.TARGET}", flush=True)
    n_fr, anchors, syns = french_premise()
    print(f"French wordlist={n_fr}; anchors present={len(anchors)}/11 "
          f"{anchors}; synonyms present={len(syns)} {syns}", flush=True)
    if len(anchors) < 11:
        print("A3a DESCHEDULED (premise failure): cannot build a French mnemonic "
              "from the puzzle pool without inventing non-list words.", flush=True)
    if args.passphrases:
        pps = FRENCH_PASSPHRASES[:args.passphrases]
    else:
        pps = FRENCH_PASSPHRASES

    seen, _prior, _s0, _dt = r6.preload_prior_entropies()
    t0 = time.time()
    print(f"collecting up to {args.phrases} English phrases capture-only ...", flush=True)
    phrases = collect_phrases(args.phrases, seen)
    print(f"collected={len(phrases)} unique in {time.time() - t0:.1f}s", flush=True)
    if not phrases:
        print("ERROR: no phrases collected")
        return 2

    budget = args.max_seconds
    batches = [phrases[i:i + 500] for i in range(0, len(phrases), 500)]
    ctx = mp.get_context("fork")
    pool = ctx.Pool(args.workers, initializer=_w_init, initargs=(pps, r6.TARGET_BYTES))
    hits = []
    done = 0
    try:
        for res in pool.imap_unordered(_w_batch, batches, chunksize=1):
            done += 1
            if res:
                hits.append(res)
                break
            if time.time() - t0 > budget:
                print(f"GLOBAL BUDGET reached after {done}/{len(batches)} batches")
                break
    finally:
        pool.terminate()
        pool.join()

    derivs = len(phrases) * len(pps) * 3
    print(f"A3b: phrases={len(phrases)} passphrases={len(pps)} paths=3 "
          f"derivs={derivs:,} batches_done={done}/{len(batches)} "
          f"seconds={time.time() - t0:.1f}s", flush=True)
    if hits:
        phrase, pp, mode = hits[0]
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(os.path.join(OUT_DIR, "found_french.txt"), "w") as fh:
            fh.write(f"phrase={phrase}\npassphrase={pp}\nmode={mode}\n"
                     f"target={r6.TARGET}\n")
        print(f"*** EXACT MATCH phrase={phrase} passphrase={pp!r} mode={mode}")
        return 4
    print("A3b negative: no exact match", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())