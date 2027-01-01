#!/usr/bin/env python3
"""Phase 5 deterministic verification of bounded phase-4 candidate families.

Consumes the hypotheses recorded in data/track-a-visual.md and checks BIP39 -> SLIP-0010
Ed25519 -> Solana pubkey against verify.TARGET. Only an exact pubkey match is success.

Usage:
    python3 analyze/phase5_verify.py [--family NAME] [--passphrases] [--workers N]
"""
import argparse
import itertools
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import TARGET, Mnemonic, derive_child, master_key
from nacl.signing import SigningKey
import base58

WORDLIST = Mnemonic("english").wordlist
WIDX = {w: i for i, w in enumerate(WORDLIST)}

# Standard Solana / Phantom / Ledger-style derivation paths (SLIP-0010 ed25519).
PATHS = [
    "m/44'/501'/0'/0'",   # Phantom default, Solana wallet-standard
    "m/44'/501'/0'",      # solana-keygen / CLI default
    "m/44'/501'/0'/0",    # non-hardened account index variant
    "m/44'/501'",         # root account
    "m/44'/501'/0'/1'",   # Phantom second account
    "m/44'/501'/0'/1",    # non-hardened second account
    "m/44'/501'/1'/0'",   # Phantom second wallet
    "m/44'/501'/0'/0'/0'",  # extra hardened level
    "m/44'/501'/0'/0'/0",   # extra non-hardened level
]

# Passphrases hinted by visible text (README says "No passphrase", so "" is primary).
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

# Object-word vocabulary used by phase 4's bounded search (BIP39 words only).
OBJECT_WORDS = [
    "duck", "cat", "parrot", "bird", "panda", "guitar", "drum", "trumpet", "book",
    "lemon", "banana", "apple", "orange", "grape", "cherry", "fruit", "scissors",
    "cable", "mouse", "screen", "shoe", "sock", "trophy", "cup", "prize", "coin",
    "cash", "vault", "cactus", "flower", "tree", "leaf", "rose", "garden", "maple",
    "key", "lock", "door", "window", "room", "table", "chair", "carpet", "lamp",
    "light", "bulb", "dog", "wolf", "fox", "rabbit", "squirrel", "horse", "donkey",
    "goat", "pig", "monkey", "tiger", "lion", "eagle", "hawk", "chicken", "fish",
    "whale", "dolphin", "insect", "spider", "sun", "moon", "cloud", "rain", "snow",
    "fire", "water", "ocean", "river", "lake", "glass", "plate", "fork", "spoon",
    "knife", "oven", "stove", "paper", "rocket", "train", "car", "bus", "truck",
    "boat", "ship", "bicycle", "dice", "card", "game", "toy", "kite", "doll",
    "hat", "dress", "glove", "belt", "violin", "piano", "horn", "gold", "silver",
    "copper", "diamond", "smile", "laugh", "cry", "happy", "sad", "hard", "okay",
    "easy", "smart", "start",
]

# Reading orders of 12 object slots derived from the "1+7=8" step-7 clue.
ORDER_ASC = list(range(1, 13))
ORDER_DESC = list(range(12, 0, -1))
ORDER_STEP7_1 = [1, 8, 3, 10, 5, 12, 7, 2, 9, 4, 11, 6]
ORDER_STEP7_DUCK9 = [9, 4, 11, 6, 1, 8, 3, 10, 5, 12, 7, 2]
ORDERS = [ORDER_ASC, ORDER_DESC, ORDER_STEP7_1, ORDER_STEP7_DUCK9]

# Phase 4 partial mapping (best VLM consensus before the exact badge census).
MAP_PHASE4 = {
    1: ["duck"], 2: ["coin"], 3: ["guitar"], 4: ["panda"], 5: ["book"],
    6: ["scissors"], 9: ["shoe"], 12: ["trophy"],
}
UNKNOWN_SLOTS_PHASE4 = [7, 8, 10, 11]  # 20^4 = 160,000 phrases

# Corrected mapping variants from the phase-4 exact badge census (badges 1,3,4,5,6,9,12).
# Only BIP39 words are used; pineapple/computer have no BIP39 entry, so nearby
# BIP39 object words (book/lemon/banana, screen/cable/scissors) stand in for them.
CENSUS_VARIANTS = [
    {1: "parrot", 3: "guitar", 4: "panda", 5: "book", 6: "screen", 9: "shoe", 12: "trophy", 11: "key"},
    {1: "duck", 3: "guitar", 4: "panda", 5: "banana", 6: "scissors", 9: "shoe", 12: "cup", 11: "key"},
    {1: "parrot", 3: "guitar", 4: "panda", 5: "lemon", 6: "cable", 9: "duck", 12: "trophy", 11: "key"},
]
UNKNOWN_SLOTS_CENSUS = [2, 7, 8, 10]  # 20^4 = 160,000 per variant/order

_STATE = {}


def _init(paths, passphrases):
    _STATE["paths"] = paths
    _STATE["passphrases"] = passphrases


def _test_phrase(phrase):
    """Test one 12-word phrase across all passphrases and paths (seed cached per passphrase)."""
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


def family_index_arithmetic():
    """BIP39 index/arithmetic orderings from phase 4 (step 7, consecutive, duck start)."""
    n = len(WORDLIST)
    d = WIDX["duck"]
    seen = set()
    def emit(words):
        t = tuple(words)
        if len(t) == 12 and t not in seen:
            seen.add(t)
            yield t
    # All 12-word consecutive BIP39 windows, ascending and descending.
    for start in range(n - 11):
        yield from emit(WORDLIST[start:start + 12])
        yield from emit(WORDLIST[start:start + 12][::-1])
    # Arithmetic progressions starting at 'duck' with any step (covers 1+7=8 broadly).
    for step in list(range(1, n)) + list(range(-1, -n, -1)):
        yield from emit(WORDLIST[(d + step * i) % n] for i in range(12))
    # Small-start arithmetic progressions (BIP39 indices 1..12 / 12..1 and step sizes 1..29).
    for start in list(range(0, 13)) + [d, n - 1]:
        for step in list(range(1, 30)) + list(range(-1, -30, -1)):
            yield from emit(WORDLIST[(start + step * i) % n] for i in range(12))


def family_object_map(mapping, unknown_slots, orders, word_pool):
    """Per-position object-word candidate lists under each reading order."""
    for order in orders:
        pos_words = []
        for slot in order:
            pos_words.append(mapping.get(slot, word_pool))
        for combo in itertools.product(*pos_words):
            yield combo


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
            if count % 100000 == 0:
                print(f"  [{name}] {count:,} phrases ({time.time()-t0:.0f}s)", flush=True)
    dt = time.time() - t0
    print(f"[{name}] checked {count:,} phrases x {len(passphrases)} passphrases x {len(paths)} paths "
          f"= {count*len(passphrases)*len(paths):,} derivations in {dt:.1f}s", flush=True)
    if found:
        print("MATCH FOUND", flush=True)
        print("path:", found[2], "passphrase:", repr(found[1]), flush=True)
        print("phrase:", found[0], flush=True)
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="all",
                    choices=["all", "index", "phase4", "census"])
    ap.add_argument("--passphrases", action="store_true",
                    help="also test image-hinted passphrases")
    ap.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1))
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    pps = PASSPHRASES if args.passphrases else [""]
    print(f"target={TARGET} paths={len(PATHS)} passphrases={len(pps)} workers={args.workers}", flush=True)

    if args.family in ("all", "index"):
        if run_family("index_arithmetic", family_index_arithmetic(), PATHS, pps, args.workers, args.limit):
            return
    if args.family in ("all", "phase4"):
        # 8 fixed positions x 4 orders x 20^4 = 640,000 phrases
        pool20 = OBJECT_WORDS[:20]
        def gen_phase4():
            for order in ORDERS:
                yield from family_object_map(MAP_PHASE4, UNKNOWN_SLOTS_PHASE4, [order], pool20)
        if run_family("phase4_object_160k_x4orders", gen_phase4(), PATHS, pps, args.workers, args.limit):
            return
    if args.family in ("all", "census"):
        # 3 census variants x 2 step-7 orders x 20^4 = 960,000 phrases.
        pool20 = OBJECT_WORDS[:20]
        def gen_census():
            for variant in CENSUS_VARIANTS:
                fixed = {k: [v] for k, v in variant.items()}
                for order in [ORDER_STEP7_DUCK9, ORDER_STEP7_1]:
                    yield from family_object_map(fixed, UNKNOWN_SLOTS_CENSUS, [order], pool20)
        if run_family("census_object", gen_census(), PATHS, pps, args.workers, args.limit):
            return
    print("NO MATCH in selected families", flush=True)


if __name__ == "__main__":
    main()
