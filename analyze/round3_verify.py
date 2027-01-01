#!/usr/bin/env python3
"""Round-3 deterministic verification of unswept mechanisms.

Covers only families not swept in phase 5:
  - canonical_R7 / canonical_R8: wordlist-constrained canonical object naming (round 2)
  - m5_letter: 'start with the duck' = word 1 starts with 'd'; 'not the cat' = word 2 not 'c'
  - idx_arithmetic: '1+7=8' as idx(w8) = idx(w1) + idx(w7) (0-based, 1-based, mod 2048)
  - literal_indices: '1+7=8' as literal BIP39 words at indices 1, 7, 8
  - eight_word_duck: an 8-word sequence starting with duck

Uses analyze/verify.py primitives; exact pubkey match against verify.TARGET is the only success.
Usage:
    python3 analyze/round3_verify.py [--family NAME] [--passphrases] [--workers N]
"""
import argparse
import base58
import itertools
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import TARGET, Mnemonic, master_key, derive_child, pubkey_from_words
from nacl.signing import SigningKey

WORDLIST = Mnemonic("english").wordlist
WIDX = {w: i for i, w in enumerate(WORDLIST)}

# Same 9 derivation paths and 9 image-hinted passphrases as phase 5.
PATHS = [
    "m/44'/501'/0'/0'",
    "m/44'/501'/0'",
    "m/44'/501'/0'/0",
    "m/44'/501'",
    "m/44'/501'/0'/1'",
    "m/44'/501'/0'/1",
    "m/44'/501'/1'/0'",
    "m/44'/501'/0'/0'/0'",
    "m/44'/501'/0'/0'/0",
]
PASSPHRASES = [
    "",
    "1+7=8",
    "duck",
    "start with the duck",
    "not the cat",
    "inno_sol",
    "your solana quant",
    "solana quant",
    "It's going to be hard, but I'll be okay",
]

# Reading orders of the 12 numbered slots. STEP7_NEG1 is new (phase 5 only used +7 from 1/9).
ORDER_ASC = list(range(1, 13))
ORDER_DESC = list(range(12, 0, -1))
ORDER_STEP7_1 = [1, 8, 3, 10, 5, 12, 7, 2, 9, 4, 11, 6]
ORDER_STEP7_9 = [9, 4, 11, 6, 1, 8, 3, 10, 5, 12, 7, 2]
ORDER_STEP7_NEG1 = [1, 6, 11, 4, 9, 2, 7, 12, 5, 10, 3, 8]
ORDERS = [ORDER_ASC, ORDER_DESC, ORDER_STEP7_1, ORDER_STEP7_9, ORDER_STEP7_NEG1]

# Round-2 wordlist-constrained canonical object naming rule R:
# literal BIP39 name iff in the 2048-word list, else category hypernym.
R7 = {1: "parrot", 3: "guitar", 4: "panda", 5: "book", 6: "tower", 9: "sock", 12: "trophy"}
# R8 adds the distinct gold coin bearing a white '2' (Hermes independent review).
R8 = {**R7, 2: "coin"}

# Small canonical pools of prominent unmarked scene objects (BIP39 words only, no 20-word Cartesian pools).
V8 = ["duck", "coin", "cactus", "key", "dice", "cup", "banana", "lemon"]
V10 = V8 + ["trumpet", "scissors"]
V_CORE = V10 + ["shoe", "machine", "paper", "cash", "hat", "glove", "lamp", "box", "desk", "cat"]
# All BIP39 words naming visible scene objects (used only to supply w7 in the index-relation family).
SCENE_CANON = sorted(set(V_CORE + list(R7.values()) + [
    "bird", "drum", "apple", "orange", "grape", "cherry", "fruit", "cable", "mouse",
    "screen", "prize", "vault", "flower", "tree", "leaf", "rose", "garden", "maple",
    "lock", "door", "window", "room", "table", "chair", "carpet", "light", "bulb",
    "dog", "wolf", "fox", "rabbit", "squirrel", "horse", "donkey", "goat", "pig",
    "monkey", "tiger", "lion", "eagle", "hawk", "chicken", "fish", "whale", "dolphin",
    "insect", "spider", "sun", "moon", "cloud", "rain", "snow", "fire", "water",
    "ocean", "river", "lake", "glass", "plate", "fork", "spoon", "knife", "oven",
    "stove", "rocket", "train", "car", "bus", "truck", "boat", "ship", "bicycle",
    "card", "game", "toy", "kite", "doll", "hat", "dress", "glove", "belt", "violin",
    "piano", "horn", "gold", "silver", "copper", "diamond", "monitor", "clock", "rug",
]))
assert all(w in WIDX for w in SCENE_CANON)

# M5 letter constraints: w1 starts with 'd', w2 does not start with 'c'.
# D_WORDS = every BIP39 word in the canonical scene-object vocabulary starting with 'd'.
D_WORDS = [w for w in SCENE_CANON if w.startswith("d")]
NON_C_WORDS = [w for w in V8 if not w.startswith("c")]

_STATE = {}


def _init(paths, passphrases):
    _STATE["paths"] = paths
    _STATE["passphrases"] = passphrases


def _test_phrase(phrase):
    """Test one phrase across all passphrases and paths (seed cached per passphrase)."""
    phrase = " ".join(phrase) if isinstance(phrase, (list, tuple)) else phrase
    for pp in _STATE["passphrases"]:
        seed = Mnemonic("english").to_seed(phrase, passphrase=pp)
        for path in _STATE["paths"]:
            key, chain = master_key(seed)
            for part in path.split("/")[1:]:
                hardened = part.endswith("'")
                idx = int(part.rstrip("'")) | (0x80000000 if hardened else 0)
                key, chain = derive_child(key, chain, idx)
            pk = str(base58.b58encode(SigningKey(key).verify_key.encode()).decode())
            if pk == TARGET:
                return (phrase, pp, path)
    return None


def _ordered_words(mapping, unknown_slots, pool, order, slot_pools=None):
    """Yield 12-word phrases for one reading order, filling unknown slots from `pool`.

    `slot_pools` optionally overrides the candidate list for specific slots (M5 constraints).
    """
    slot_pools = slot_pools or {}
    pos_words = []
    for slot in order:
        if slot in mapping:
            pos_words.append([mapping[slot]])
        elif slot in slot_pools:
            pos_words.append(slot_pools[slot])
        elif slot in unknown_slots:
            pos_words.append(pool)
        else:
            raise ValueError(f"unmapped slot {slot}")
    for combo in itertools.product(*pos_words):
        yield combo


def family_canonical_R7():
    """Round-2 canonical 7-marker mapping, 5 unknown slots from V8, 5 orders."""
    for order in ORDERS:
        yield from _ordered_words(R7, {2, 7, 8, 10, 11}, V8, order)


def family_canonical_R8():
    """Round-2 canonical mapping + coin@2, 4 unknown slots from V10, 5 orders."""
    for order in ORDERS:
        yield from _ordered_words(R8, {7, 8, 10, 11}, V10, order)


def family_m5_letter():
    """M5 letter reading: w1 starts with 'd', w2 does not start with 'c', R7 elsewhere."""
    fixed = {k: v for k, v in R7.items() if k != 1}
    for order in [ORDER_ASC, ORDER_STEP7_1]:
        for w1 in D_WORDS:
            mapping = {**fixed, 1: w1}
            yield from _ordered_words(mapping, {7, 8, 10, 11}, V8, order,
                                     slot_pools={2: NON_C_WORDS})


def family_idx_arithmetic():
    """'1+7=8' as idx(w8) = idx(w1) + idx(w7) (0-based, 1-based, mod 2048)."""
    fixed = {k: v for k, v in R7.items() if k != 1}
    for mode in ["0based", "1based", "mod2048"]:
        for w1 in D_WORDS:
            for w7 in V_CORE:
                s = WIDX[w1] + WIDX[w7] + (1 if mode == "1based" else 0)
                if mode == "mod2048":
                    s %= len(WORDLIST)
                if not 0 <= s < len(WORDLIST):
                    continue
                w8 = WORDLIST[s]
                for order in [ORDER_ASC, ORDER_STEP7_1]:
                    mapping = {**fixed, 1: w1, 7: w7, 8: w8}
                    yield from _ordered_words(mapping, {10, 11}, V8, order,
                                             slot_pools={2: NON_C_WORDS})


def family_idx_plus7():
    """'1+7=8' as idx(w8) = idx(w1) + 7 (0-based, 1-based, mod 2048)."""
    fixed = {k: v for k, v in R7.items() if k != 1}
    for mode in ["0based", "1based", "mod2048"]:
        for w1 in D_WORDS:
            s = WIDX[w1] + 7 + (1 if mode == "1based" else 0)
            if mode == "mod2048":
                s %= len(WORDLIST)
            if not 0 <= s < len(WORDLIST):
                continue
            w8 = WORDLIST[s]
            for order in [ORDER_ASC, ORDER_STEP7_1]:
                mapping = {**fixed, 1: w1, 8: w8}
                yield from _ordered_words(mapping, {7, 10, 11}, V8, order,
                                         slot_pools={2: NON_C_WORDS})


def family_literal_indices():
    """'1+7=8' as literal BIP39 words at indices 1, 7, 8 (0-based or 1-based)."""
    fixed = {k: v for k, v in R7.items() if k != 1}
    for base in [0, 1]:
        mapping = {**fixed, 1: WORDLIST[1 + base], 7: WORDLIST[7 + base], 8: WORDLIST[8 + base]}
        for order in [ORDER_ASC, ORDER_STEP7_1]:
            yield from _ordered_words(mapping, {10, 11}, V8, order,
                                     slot_pools={2: NON_C_WORDS})


def family_eight_word_duck():
    """8-word sequence starting with duck; tested as 8 words and as first 8 of a 12-word phrase."""
    fixed = {3: R7[3], 4: R7[4], 5: R7[5], 6: R7[6]}
    tail = ["sock", "trophy", "coin", "key"]  # canonical objects at slots 9, 12, 2, 10
    for w2 in NON_C_WORDS:
        for w7 in V_CORE:
            s = WIDX["duck"] + WIDX[w7]
            if s < len(WORDLIST):
                w8_options = [WORDLIST[s]]
            else:
                w8_options = [w for w in V8 if w != w7]
            for w8 in w8_options:
                mid = ["duck", w2, fixed[3], fixed[4], fixed[5], fixed[6], w7, w8]
                yield mid
                yield mid + tail


FAMILIES = {
    "canonical_R7": family_canonical_R7,
    "canonical_R8": family_canonical_R8,
    "m5_letter": family_m5_letter,
    "idx_arithmetic": family_idx_arithmetic,
    "idx_plus7": family_idx_plus7,
    "literal_indices": family_literal_indices,
    "eight_word_duck": family_eight_word_duck,
}


def run_family(name, phrases, paths, passphrases, workers, limit=0):
    t0 = time.time()
    count = 0
    found = None
    with Pool(workers, initializer=_init, initargs=(paths, passphrases)) as pool:
        for res in pool.imap_unordered(_test_phrase, phrases, chunksize=64):
            count += 1
            if res:
                found = res
                break
            if limit and count >= limit:
                break
            if count % 50000 == 0:
                print(f"  [{name}] {count:,} phrases ({time.time()-t0:.0f}s)", flush=True)
    dt = time.time() - t0
    derivs = count * len(passphrases) * len(paths)
    print(f"[{name}] checked {count:,} phrases x {len(passphrases)} passphrases x {len(paths)} paths "
          f"= {derivs:,} derivations in {dt:.1f}s", flush=True)
    if found:
        print("MATCH FOUND", flush=True)
        print("path:", found[2], "passphrase:", repr(found[1]), flush=True)
        print("phrase:", found[0], flush=True)
        # Confirm with analyze/verify.py's public API (empty passphrase first).
        ok, pk = __import__("verify").check(found[0].split(), found[1], found[2])
        print("verify.check:", "MATCH" if ok else "MISMATCH", pk, flush=True)
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="all", choices=["all"] + list(FAMILIES))
    ap.add_argument("--passphrases", action="store_true",
                    help="also test image-hinted passphrases (for small bounded families)")
    ap.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1))
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    pps = PASSPHRASES if args.passphrases else [""]
    print(f"target={TARGET} paths={len(PATHS)} passphrases={len(pps)} workers={args.workers}", flush=True)
    # Sanity check fast derivation against analyze/verify.py's public API.
    sample = ["abandon"] * 12
    _init(PATHS, [""])
    assert _test_phrase(sample) is None
    from verify import derive_path
    seed = Mnemonic("english").to_seed(" ".join(sample))
    expected = str(base58.b58encode(SigningKey(derive_path(seed, PATHS[0])).verify_key.encode()).decode())
    assert pubkey_from_words(sample, "", PATHS[0]) == expected
    print("verifier cross-check: OK", flush=True)

    names = list(FAMILIES) if args.family == "all" else [args.family]
    for name in names:
        if run_family(name, FAMILIES[name](), PATHS, pps, args.workers, args.limit):
            return
    print("NO MATCH in selected families", flush=True)


if __name__ == "__main__":
    main()
