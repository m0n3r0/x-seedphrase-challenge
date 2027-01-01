#!/usr/bin/env python3
"""Round-5 Stage-1 BIP39 checksum-accelerated Solana seed verification sweep.

Consumes data/round5-visual-audit.md (Stage 0) plus prior Phase-5 and Round-3
families without repeating any already-checked (phrase, path) pair.

Two new capabilities vs analyze/phase5_verify.py and analyze/round3_verify.py:
  1. Fast BIP39 4-bit checksum pre-filter (SHA-256 over packed 128-bit entropy
     before PBKDF2, rejecting 15/16 invalid phrases in ~1.4 us, ~16x speedup)
     plus exact 11-word -> all 128 valid 12th-word completion across the full
     2048-word BIP39 English wordlist.
  2. Untested Solana derivation modes:
     - raw:seed[:32] (default solana-keygen ASK / legacy recover raw Ed25519 seed)
     - legacy Sollet SLIP-0010 m/501'/0'/0'/0' and m/501'/0'/0/0
     - legacy Sollet BIP32-secp256k1 bip32:m/501'/0'/0/0 ("Bitcoin seed" -> Ed25519)
     - additional Phantom/SLIP-0010 accounts m/44'/501'/2'/0' .. m/44'/501'/9'/0'
     - plus the 9 standard SLIP-0010 paths (used only on new Stage-0 phrases;
       prior Phase-5 / Round-3 phrases run ONLY on the 12 new modes).

Only an exact pubkey match to verify.TARGET counts as solved. Never writes secrets.

Usage:
    python3 analyze/round5_verify.py [--self-test] [--dry-run] [--family NAME]
                                     [--passphrases] [--workers N] [--max-seconds 280]
"""
import argparse
import hashlib
import hmac
import itertools
import math
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import base58
    from nacl.signing import SigningKey
    from verify import (
        HARDENED,
        TARGET,
        Mnemonic,
        derive_child,
        derive_path,
        master_key,
        pubkey_from_words,
    )
except ImportError as exc:
    sys.stderr.write(f"ERROR: missing required crypto dependency: {exc}\n")
    sys.exit(2)

try:
    from coincurve import PrivateKey as _SecpPrivateKey
    HAS_COINCURVE = True
except ImportError:
    _SecpPrivateKey = None
    HAS_COINCURVE = False

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey as _CryptoEd25519
    from cryptography.hazmat.primitives.serialization import Encoding as _Enc, PublicFormat as _PubFmt

    def _ed25519_pub_bytes(sk32: bytes) -> bytes:
        return _CryptoEd25519.from_private_bytes(sk32).public_key().public_bytes(_Enc.Raw, _PubFmt.Raw)

    ED25519_BACKEND = "cryptography"
except ImportError:
    def _ed25519_pub_bytes(sk32: bytes) -> bytes:
        return SigningKey(sk32).verify_key.encode()

    ED25519_BACKEND = "pynacl"

import phase5_verify
import round3_verify

MNEM = Mnemonic("english")
WORDLIST = MNEM.wordlist
WIDX = {w: i for i, w in enumerate(WORDLIST)}
TARGET_BYTES = base58.b58decode(TARGET)
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# 9 standard SLIP-0010 paths already checked in Phase 5 and Round 3.
STANDARD_MODES = [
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

# 12 untested Solana derivation modes added in Round 5 Stage 1.
NEW_MODES = (
    [
        "raw:seed[:32]",
        "m/501'/0'/0'/0'",
        "m/501'/0'/0/0",
    ]
    + (["bip32:m/501'/0'/0/0"] if HAS_COINCURVE else [])
    + [f"m/44'/501'/{acct}'/0'" for acct in range(2, 10)]
)

ALL_MODES = NEW_MODES + STANDARD_MODES

PASSPHRASES = round3_verify.PASSPHRASES

# ---------------------------------------------------------------------------
# Fast BIP39 4-bit checksum pre-filter & exact 11-word -> 12th-word completion
# ---------------------------------------------------------------------------

_sha256 = hashlib.sha256


def entropy_if_valid_12(idxs):
    """Return 16-byte BIP39 entropy if 12 word indices pass 4-bit checksum, else None."""
    b = (
        ((((((((((idxs[0] << 11) | idxs[1]) << 11) | idxs[2]) << 11) | idxs[3]) << 11) | idxs[4]) << 11) | idxs[5])
    )
    b = (
        (((((((((b << 11) | idxs[6]) << 11) | idxs[7]) << 11) | idxs[8]) << 11) | idxs[9]) << 11) | idxs[10]
    )
    i11 = idxs[11]
    ent = ((b << 7) | (i11 >> 4)).to_bytes(16, "big")
    if (_sha256(ent).digest()[0] >> 4) == (i11 & 0xF):
        return ent
    return None


def complete_12th_indices(prefix11):
    """Return all 128 (ent16, idx12) checksum-valid 12th-word completions for 11 indices."""
    b = 0
    for i in prefix11:
        b = (b << 11) | i
    b <<= 7
    out = []
    for top7 in range(128):
        ent = (b | top7).to_bytes(16, "big")
        cs = _sha256(ent).digest()[0] >> 4
        out.append((ent, (top7 << 4) | cs))
    return out


def complete_12th_words(prefix11_words):
    """Return all 128 checksum-valid 12th BIP39 words for an 11-word prefix."""
    p_idxs = [WIDX[w] for w in prefix11_words]
    return [WORDLIST[i12] for _, i12 in complete_12th_indices(p_idxs)]


def complete_slot_indices(idxs12, missing_pos):
    """Return all checksum-valid (ent16, full_12_tuple) completions for one missing slot."""
    if missing_pos == 11:
        p11 = tuple(idxs12[:11])
        return [(ent, p11 + (i12,)) for ent, i12 in complete_12th_indices(p11)]
    arr = list(idxs12)
    out = []
    for cand in range(2048):
        arr[missing_pos] = cand
        ent = entropy_if_valid_12(arr)
        if ent is not None:
            out.append((ent, tuple(arr)))
    return out


def idxs_to_phrase(idxs):
    return " ".join(WORDLIST[i] for i in idxs)


# ---------------------------------------------------------------------------
# Reference derivation (for self-test & match confirmation) + fast tree worker
# ---------------------------------------------------------------------------


def _bip32_secp256k1_derive(seed: bytes, path: str) -> bytes:
    """BIP32 secp256k1 private key derivation ('Bitcoin seed', used by legacy Sollet)."""
    if not HAS_COINCURVE:
        raise RuntimeError("coincurve is required for bip32 secp256k1 derivation")
    digest = hmac.new(b"Bitcoin seed", seed, hashlib.sha512).digest()
    k, c = digest[:32], digest[32:]
    for part in path.split("/")[1:]:
        hard = part.endswith("'")
        idx = int(part.rstrip("'")) | (HARDENED if hard else 0)
        if hard:
            data = b"\x00" + k + idx.to_bytes(4, "big")
        else:
            pub = _SecpPrivateKey(k).public_key.format(compressed=True)
            data = pub + idx.to_bytes(4, "big")
        digest = hmac.new(c, data, hashlib.sha512).digest()
        k_int = (int.from_bytes(digest[:32], "big") + int.from_bytes(k, "big")) % SECP256K1_N
        k, c = k_int.to_bytes(32, "big"), digest[32:]
    return k


def derive_mode_pubkey(phrase: str, passphrase: str, mode: str) -> str:
    """Reference pubkey derivation for any of the 21 modes (delegates SLIP-0010 to verify.py)."""
    if mode == "raw:seed[:32]":
        seed = MNEM.to_seed(phrase, passphrase=passphrase)
        return base58.b58encode(SigningKey(seed[:32]).verify_key.encode()).decode()
    if mode.startswith("bip32:"):
        seed = MNEM.to_seed(phrase, passphrase=passphrase)
        sk = _bip32_secp256k1_derive(seed, mode[len("bip32:"):])
        return base58.b58encode(SigningKey(sk).verify_key.encode()).decode()
    return pubkey_from_words(phrase, passphrase=passphrase, path=mode)


def _check_seed_modes(seed: bytes, include_standard: bool, target_bytes: bytes):
    """Derive 12 new modes (and optionally 9 standard modes) using shared SLIP-0010 prefixes."""
    pub = _ed25519_pub_bytes

    # 1. Raw seed[:32] (solana-keygen ASK / legacy recover raw Ed25519 seed)
    if pub(seed[:32]) == target_bytes:
        return "raw:seed[:32]"

    # 2. SLIP-0010 shared tree (directly using analyze/verify.py primitives)
    mk, mc = master_key(seed)
    k44, c44 = derive_child(mk, mc, 44 | HARDENED)
    k501, c501 = derive_child(k44, c44, 501 | HARDENED)

    if include_standard:
        if pub(k501) == target_bytes:
            return "m/44'/501'"
        k0, c0 = derive_child(k501, c501, 0 | HARDENED)
        if pub(k0) == target_bytes:
            return "m/44'/501'/0'"
        k00h, c00h = derive_child(k0, c0, 0 | HARDENED)
        if pub(k00h) == target_bytes:
            return "m/44'/501'/0'/0'"
        k00, _ = derive_child(k0, c0, 0)
        if pub(k00) == target_bytes:
            return "m/44'/501'/0'/0"
        k01h, _ = derive_child(k0, c0, 1 | HARDENED)
        if pub(k01h) == target_bytes:
            return "m/44'/501'/0'/1'"
        k01, _ = derive_child(k0, c0, 1)
        if pub(k01) == target_bytes:
            return "m/44'/501'/0'/1"
        k000h, _ = derive_child(k00h, c00h, 0 | HARDENED)
        if pub(k000h) == target_bytes:
            return "m/44'/501'/0'/0'/0'"
        k000, _ = derive_child(k00h, c00h, 0)
        if pub(k000) == target_bytes:
            return "m/44'/501'/0'/0'/0"
        k1, c1 = derive_child(k501, c501, 1 | HARDENED)
        k10, _ = derive_child(k1, c1, 0 | HARDENED)
        if pub(k10) == target_bytes:
            return "m/44'/501'/1'/0'"

    # Additional Phantom/SLIP-0010 accounts m/44'/501'/2'/0' .. m/44'/501'/9'/0'
    for acct in range(2, 10):
        ka, ca = derive_child(k501, c501, acct | HARDENED)
        ka0, _ = derive_child(ka, ca, 0 | HARDENED)
        if pub(ka0) == target_bytes:
            return f"m/44'/501'/{acct}'/0'"

    # Legacy Sollet SLIP-0010: m/501'/0'/0'/0' and m/501'/0'/0/0
    s501, sc501 = derive_child(mk, mc, 501 | HARDENED)
    s0, sc0 = derive_child(s501, sc501, 0 | HARDENED)
    s0h, sc0h = derive_child(s0, sc0, 0 | HARDENED)
    s0h0h, _ = derive_child(s0h, sc0h, 0 | HARDENED)
    if pub(s0h0h) == target_bytes:
        return "m/501'/0'/0'/0'"
    s0u, sc0u = derive_child(s0, sc0, 0)
    s0u0u, _ = derive_child(s0u, sc0u, 0)
    if pub(s0u0u) == target_bytes:
        return "m/501'/0'/0/0"

    # Legacy Sollet BIP32-secp256k1: bip32:m/501'/0'/0/0
    if HAS_COINCURVE:
        sk = _bip32_secp256k1_derive(seed, "m/501'/0'/0/0")
        if pub(sk) == target_bytes:
            return "bip32:m/501'/0'/0/0"

    return None


_WORKER_STATE = {}


def _worker_init(include_standard: bool, passphrases, target_bytes: bytes):
    _WORKER_STATE["include_standard"] = include_standard
    _WORKER_STATE["passphrases"] = [(pp, b"mnemonic" + pp.encode("utf-8")) for pp in passphrases]
    _WORKER_STATE["target_bytes"] = target_bytes


def _worker_check_batch(phrases):
    """Check a batch of checksum-valid 12-word phrase strings."""
    inc_std = _WORKER_STATE["include_standard"]
    pps = _WORKER_STATE["passphrases"]
    tbytes = _WORKER_STATE["target_bytes"]
    pbkdf2 = hashlib.pbkdf2_hmac
    for phrase in phrases:
        pbytes = phrase.encode("utf-8")
        for pp, salt in pps:
            seed = pbkdf2("sha512", pbytes, salt, 2048)
            hit = _check_seed_modes(seed, inc_std, tbytes)
            if hit is not None:
                return (phrase, pp, hit)
    return None


# ---------------------------------------------------------------------------
# Round-5 Stage-0 curated vocabularies (verified in data/round5-visual-audit.md)
# ---------------------------------------------------------------------------

# Ranked 5-word BIP39 sets for the 7 pixel-confirmed composited badges.
R5_BADGE_RANKED = {
    1: ["parrot", "bird", "wing", "wall", "cactus"],
    3: ["leaf", "guitar", "palm", "tree", "flower"],
    4: ["panda", "leg", "foot", "couch", "cushion"],
    5: ["book", "page", "fruit", "wood", "paper"],
    6: ["tower", "case", "machine", "box", "device"],
    9: ["sock", "shoe", "duck", "wing", "foot"],
    12: ["trophy", "cup", "prize", "gold", "soldier"],
}

R5_PRIMARY = {slot: words[0] for slot, words in R5_BADGE_RANKED.items()}

# Verified unmarked scene-object BIP39 inventory (cat excluded by "not the cat").
TIER1 = [
    "duck", "coin", "clock", "alarm", "dice", "key", "cactus", "guitar",
    "magnet", "umbrella", "lamp", "pig", "glove", "scissors", "rug", "hat",
    "wine", "ball", "banana", "lemon",
]
TIER2 = [
    "chicken", "pizza", "horn", "trumpet", "skate", "paper", "coffee", "ice",
    "monitor", "desk", "chair", "trash", "can", "snack", "traffic", "sleep",
    "ribbon", "horse", "plug", "token",
]
TIER1_NO_DUCK = [w for w in TIER1 if w != "duck"]
TIER12 = TIER1 + TIER2
TIER12_IDX_SET = {WIDX[w] for w in TIER12} | {WIDX[w] for ws in R5_BADGE_RANKED.values() for w in ws}

# Reading orders of slots 1..12.
ORDER_ASC = list(range(1, 13))
ORDER_DESC = list(range(12, 0, -1))
ORDER_STEP7_1 = [1, 8, 3, 10, 5, 12, 7, 2, 9, 4, 11, 6]
ORDER_STEP7_9 = [9, 4, 11, 6, 1, 8, 3, 10, 5, 12, 7, 2]
ORDER_STEP7_NEG1 = [1, 6, 11, 4, 9, 2, 7, 12, 5, 10, 3, 8]
ORDER_ROT_DUCK9 = [9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8]

# Sanity check every vocabulary word is in BIP39.
for _w in TIER12 + [w for ws in R5_BADGE_RANKED.values() for w in ws] + ["army", "bulb", "light", "two", "seven", "eight", "ten"]:
    assert _w in WIDX, f"Not in BIP39: {_w}"


def _wi(words):
    return [WIDX[w] for w in words]


def _product_valid_from_slots(slot_idx_lists, order, seen_entropies, stats):
    """Yield unique checksum-valid phrase strings from per-slot index lists in `order`."""
    pos_lists = [slot_idx_lists[s] for s in order]
    check = entropy_if_valid_12
    for idxs in itertools.product(*pos_lists):
        stats["raw"] += 1
        ent = check(idxs)
        if ent is not None:
            stats["valid"] += 1
            if ent not in seen_entropies:
                seen_entropies.add(ent)
                stats["unique"] += 1
                yield idxs_to_phrase(idxs)


def _emit_if_valid_idxs(idxs, seen_entropies, stats):
    stats["raw"] += 1
    ent = entropy_if_valid_12(idxs)
    if ent is not None:
        stats["valid"] += 1
        if ent not in seen_entropies:
            seen_entropies.add(ent)
            stats["unique"] += 1
            return idxs_to_phrase(idxs)
    return None


def _emit_valid_tuple(ent, idxs, seen_entropies, stats):
    stats["valid"] += 1
    if ent not in seen_entropies:
        seen_entropies.add(ent)
        stats["unique"] += 1
        return idxs_to_phrase(idxs)
    return None


def _rotate_to_word(idxs, target_idx):
    """Rotate 12-tuple cyclically so first occurrence of target_idx is at position 0."""
    if target_idx in idxs:
        pos = idxs.index(target_idx)
        if pos != 0:
            return idxs[pos:] + idxs[:pos]
    return None


# ---------------------------------------------------------------------------
# Group A: Prior Phase-5 & Round-3 families (run on NEW_MODES ONLY!)
# ---------------------------------------------------------------------------


def gen_prior_phase5(seen_entropies, stats):
    """Exact checksum-valid 12-word phrases from analyze/phase5_verify.py."""
    # 1. index_arithmetic
    for words in phase5_verify.family_index_arithmetic():
        idxs = tuple(WIDX[w] for w in words)
        p = _emit_if_valid_idxs(idxs, seen_entropies, stats)
        if p:
            yield p
    # 2. phase4_object (4 orders x 20^4)
    pool20_i = _wi(phase5_verify.OBJECT_WORDS[:20])
    map_p4_i = {s: _wi(ws) for s, ws in phase5_verify.MAP_PHASE4.items()}
    for s in phase5_verify.UNKNOWN_SLOTS_PHASE4:
        map_p4_i[s] = pool20_i
    for order in phase5_verify.ORDERS:
        yield from _product_valid_from_slots(map_p4_i, order, seen_entropies, stats)
    # 3. census_object (3 variants x 2 step-7 orders x 20^4)
    for variant in phase5_verify.CENSUS_VARIANTS:
        slot_i = {s: [WIDX[w]] for s, w in variant.items()}
        for s in phase5_verify.UNKNOWN_SLOTS_CENSUS:
            slot_i[s] = pool20_i
        for order in [phase5_verify.ORDER_STEP7_DUCK9, phase5_verify.ORDER_STEP7_1]:
            yield from _product_valid_from_slots(slot_i, order, seen_entropies, stats)


def gen_prior_round3(seen_entropies, stats):
    """Exact checksum-valid 12-word phrases from analyze/round3_verify.py."""
    r7_i = {s: [WIDX[w]] for s, w in round3_verify.R7.items()}
    r8_i = {s: [WIDX[w]] for s, w in round3_verify.R8.items()}
    v8_i = _wi(round3_verify.V8)
    v10_i = _wi(round3_verify.V10)
    non_c_i = _wi(round3_verify.NON_C_WORDS)
    d_words_i = _wi(round3_verify.D_WORDS)
    v_core_i = _wi(round3_verify.V_CORE)
    fixed_no1 = {s: [WIDX[w]] for s, w in round3_verify.R7.items() if s != 1}

    # 1. canonical_R7
    s_r7 = {**r7_i, **{s: v8_i for s in (2, 7, 8, 10, 11)}}
    for order in round3_verify.ORDERS:
        yield from _product_valid_from_slots(s_r7, order, seen_entropies, stats)

    # 2. canonical_R8
    s_r8 = {**r8_i, **{s: v10_i for s in (7, 8, 10, 11)}}
    for order in round3_verify.ORDERS:
        yield from _product_valid_from_slots(s_r8, order, seen_entropies, stats)

    # 3. m5_letter
    s_m5 = {**fixed_no1, 1: d_words_i, 2: non_c_i, **{s: v8_i for s in (7, 8, 10, 11)}}
    for order in [round3_verify.ORDER_ASC, round3_verify.ORDER_STEP7_1]:
        yield from _product_valid_from_slots(s_m5, order, seen_entropies, stats)

    # 4. idx_arithmetic
    n = len(WORDLIST)
    for mode in ("0based", "1based", "mod2048"):
        off = 1 if mode == "1based" else 0
        for w1 in d_words_i:
            for w7 in v_core_i:
                s = w1 + w7 + off
                if mode == "mod2048":
                    s %= n
                if not 0 <= s < n:
                    continue
                slots = {**fixed_no1, 1: [w1], 2: non_c_i, 7: [w7], 8: [s], 10: v8_i, 11: v8_i}
                for order in [round3_verify.ORDER_ASC, round3_verify.ORDER_STEP7_1]:
                    yield from _product_valid_from_slots(slots, order, seen_entropies, stats)

    # 5. idx_plus7
    for mode in ("0based", "1based", "mod2048"):
        off = 1 if mode == "1based" else 0
        for w1 in d_words_i:
            s = w1 + 7 + off
            if mode == "mod2048":
                s %= n
            if not 0 <= s < n:
                continue
            slots = {**fixed_no1, 1: [w1], 2: non_c_i, 7: v8_i, 8: [s], 10: v8_i, 11: v8_i}
            for order in [round3_verify.ORDER_ASC, round3_verify.ORDER_STEP7_1]:
                yield from _product_valid_from_slots(slots, order, seen_entropies, stats)

    # 6. literal_indices
    for base in (0, 1):
        slots = {**fixed_no1, 1: [1 + base], 2: non_c_i, 7: [7 + base], 8: [8 + base], 10: v8_i, 11: v8_i}
        for order in [round3_verify.ORDER_ASC, round3_verify.ORDER_STEP7_1]:
            yield from _product_valid_from_slots(slots, order, seen_entropies, stats)

    # 7. eight_word_duck (12-word tail variants; 8-word phrases have no BIP39 checksum)
    for words in round3_verify.family_eight_word_duck():
        if len(words) != 12:
            stats["skipped_non12"] = stats.get("skipped_non12", 0) + 1
            continue
        idxs = tuple(WIDX[w] for w in words)
        p = _emit_if_valid_idxs(idxs, seen_entropies, stats)
        if p:
            yield p


# ---------------------------------------------------------------------------
# Group B: New Round-5 Stage-0 families (run on ALL 21 MODES!)
# ---------------------------------------------------------------------------


def gen_r5_R1a_relocate(seen_entropies, stats):
    """R1a: w1=duck, Badge 1 relocated to slot 8 via '1 + 7 = 8', unknowns {2,7,10,11}."""
    t1_20 = _wi(TIER1)
    t1_12 = _wi(TIER1_NO_DUCK[:12])
    base = {
        1: [WIDX["duck"]],
        3: [WIDX["leaf"]],
        4: [WIDX["panda"]],
        5: [WIDX["book"]],
        6: [WIDX["tower"]],
        8: [WIDX["parrot"]],
        9: [WIDX["sock"]],
        12: [WIDX["trophy"]],
    }
    # 1a. Primary R1a with full Tier-1 20-word pool on {2,7,10,11} (20^4 = 160k raw -> ~10k valid)
    slots = {**base, 2: t1_20, 7: t1_20, 10: t1_20, 11: t1_20}
    yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)

    # 1b. Primary R1a across 4 alternate reading orders with top-12 unmarked pool (4 * 12^4 raw)
    slots12 = {**base, 2: t1_12, 7: t1_12, 10: t1_12, 11: t1_12}
    for order in (ORDER_DESC, ORDER_STEP7_1, ORDER_STEP7_9, ORDER_STEP7_NEG1):
        yield from _product_valid_from_slots(slots12, order, seen_entropies, stats)

    # 1c. Top-2 badge alternatives for {3, 8, 9, 12} (15 non-primary combos) x top-12 pool
    alt_choices = itertools.product(
        _wi(["leaf", "guitar"]),
        _wi(["parrot", "bird"]),
        _wi(["sock", "shoe"]),
        _wi(["trophy", "cup"]),
    )
    for w3, w8, w9, w12 in alt_choices:
        if (w3, w8, w9, w12) == (WIDX["leaf"], WIDX["parrot"], WIDX["sock"], WIDX["trophy"]):
            continue
        alt_slots = {**slots12, 3: [w3], 8: [w8], 9: [w9], 12: [w12]}
        yield from _product_valid_from_slots(alt_slots, ORDER_ASC, seen_entropies, stats)

    # 1d. Exact 1-missing-slot -> ALL 2048 BIP39 completions on primary R1a:
    # Fill 3 of {2,7,10,11} from top-4 anchors (alarm, coin, clock, key) and complete the 4th!
    anchors4 = _wi(["alarm", "coin", "clock", "key"])
    for missing_slot in (2, 7, 10, 11):
        filled_slots = [s for s in (2, 7, 10, 11) if s != missing_slot]
        mpos = missing_slot - 1
        for a, b, c in itertools.product(anchors4, repeat=3):
            arr = [0] * 12
            for s, v in base.items():
                arr[s - 1] = v[0]
            arr[filled_slots[0] - 1] = a
            arr[filled_slots[1] - 1] = b
            arr[filled_slots[2] - 1] = c
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr, mpos):
                p = _emit_valid_tuple(ent, full, seen_entropies, stats)
                if p:
                    yield p


def gen_r5_R2_cardinality(seen_entropies, stats):
    """R2: '1 + 7 = 8' as cardinality (1 unbadged duck + 7 badges = 8 anchors, slots 9..12 unmarked)."""
    badge_orders = [
        [1, 3, 4, 5, 6, 9, 12],  # ascending badge number
        [1, 3, 4, 6, 5, 12, 9],  # top-to-bottom Y-order
        [4, 12, 3, 6, 9, 1, 5],  # left-to-right X-order
        [1, 5, 9, 6, 12, 4, 3],  # clockwise around center (640, 640)
        [3, 4, 12, 6, 9, 5, 1],  # counter-clockwise
    ]
    t1_12 = _wi(TIER1_NO_DUCK[:12])
    t1_10 = _wi(TIER1_NO_DUCK[:10])
    duck_i = WIDX["duck"]

    # 2a. w1=duck, w2..w8=7 badges (both 3=leaf and 3=guitar), w9..w12 from top-12 unmarked
    for w3 in ("leaf", "guitar"):
        bmap = {**R5_PRIMARY, 3: w3}
        for bo in badge_orders:
            slots = {1: [duck_i]}
            for pos, bnum in enumerate(bo, start=2):
                slots[pos] = [WIDX[bmap[bnum]]]
            for pos in (9, 10, 11, 12):
                slots[pos] = t1_12
            yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)

    # 2b. Exact 11-word -> ALL 128 valid 12th-word completions (unrestricted 2048 BIP39 wordlist!)
    # on w1=duck + 7 badges (3=leaf) + distinct top-5 unmarked objects in slots 9,10,11.
    top5 = _wi(["coin", "clock", "alarm", "dice", "key"])
    for bo in badge_orders[:4]:
        prefix8 = tuple([duck_i] + [WIDX[R5_PRIMARY[b]] for b in bo])
        for w9, w10, w11 in itertools.permutations(top5, 3):
            p11 = prefix8 + (w9, w10, w11)
            stats["raw"] += 2048
            for ent, i12 in complete_12th_indices(p11):
                p = _emit_valid_tuple(ent, p11 + (i12,), seen_entropies, stats)
                if p:
                    yield p

    # 2c. 7 + 1 = 8 variant: 7 badges in slots 1..7, duck in slot 8, slots 9..12 from top-10 unmarked
    for bo in badge_orders[:4]:
        slots = {pos: [WIDX[R5_PRIMARY[b]]] for pos, b in enumerate(bo, start=1)}
        slots[8] = [duck_i]
        for pos in (9, 10, 11, 12):
            slots[pos] = t1_10
        yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)


def gen_r5_R3_mod_shift(seen_entropies, stats):
    """R3: Global modular shift -7 mod 12 (frees slot 1 for duck!) and +7 mod 12 on all 7 badges."""
    # -7 mod 12 (+5 mod 12): {1->6, 3->8, 4->9, 5->10, 6->11, 9->2, 12->5}, unknowns {3,4,7,12}
    neg7_map = {((k - 7 - 1) % 12) + 1: R5_PRIMARY[k] for k in R5_PRIMARY}
    neg7_base = {1: [WIDX["duck"]], **{s: [WIDX[w]] for s, w in neg7_map.items()}}

    # 3a. Primary -7 mod 12: {3,4,7} from full Tier-1 (20^3=8000) + exact 12th-word completion
    # filtered to ALL 40 Tier1+Tier2 + badge BIP39 words (~20k valid, equiv to 320k raw!).
    t1_20 = _wi(TIER1)
    arr_template = [0] * 11
    for s, v in neg7_base.items():
        arr_template[s - 1] = v[0]
    for w3, w4, w7 in itertools.product(t1_20, repeat=3):
        arr_template[2] = w3
        arr_template[3] = w4
        arr_template[6] = w7
        p11 = tuple(arr_template)
        stats["raw"] += len(TIER12_IDX_SET)
        for ent, i12 in complete_12th_indices(p11):
            if i12 in TIER12_IDX_SET:
                p = _emit_valid_tuple(ent, p11 + (i12,), seen_entropies, stats)
                if p:
                    yield p

    # 3b. Unrestricted 11->12th-word completion (ALL 2048 BIP39 words) on -7 mod 12 for top-5 distinct {3,4,7}
    top5 = _wi(["coin", "clock", "alarm", "dice", "key"])
    for w3, w4, w7 in itertools.permutations(top5, 3):
        arr_template[2] = w3
        arr_template[3] = w4
        arr_template[6] = w7
        p11 = tuple(arr_template)
        stats["raw"] += 2048
        for ent, i12 in complete_12th_indices(p11):
            p = _emit_valid_tuple(ent, p11 + (i12,), seen_entropies, stats)
            if p:
                yield p

    # 3c. Top-2 badge alternatives on -7 mod 12 with top-10 unmarked pool on {3,4,7,12}
    t1_10 = _wi(TIER1_NO_DUCK[:10])
    alt_choices = itertools.product(
        _wi(["leaf", "guitar"]),
        _wi(["sock", "shoe"]),
        _wi(["trophy", "cup"]),
        _wi(["parrot", "bird"]),
    )
    for w_b3, w_b9, w_b12, w_b1 in alt_choices:
        if (w_b3, w_b9, w_b12, w_b1) == (WIDX["leaf"], WIDX["sock"], WIDX["trophy"], WIDX["parrot"]):
            continue
        slots = {
            **neg7_base,
            8: [w_b3],
            2: [w_b9],
            5: [w_b12],
            6: [w_b1],
            3: t1_10,
            4: t1_10,
            7: t1_10,
            12: t1_10,
        }
        yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)

    # 3d. +7 mod 12: {1->8, 3->10, 4->11, 5->12, 6->1, 9->4, 12->7}, unknowns {2,3,5,6,9}
    pos7_map = {((k + 7 - 1) % 12) + 1: R5_PRIMARY[k] for k in R5_PRIMARY}
    t1_8 = _wi(TIER1[:8])
    duck_i = WIDX["duck"]
    # Literal +7 (w1=tower) AND +7 with w1=duck override
    for override_duck in (False, True):
        slots = {s: [WIDX[w]] for s, w in pos7_map.items()}
        if override_duck:
            slots[1] = [duck_i]
        for s in (2, 3, 5, 6, 9):
            slots[s] = t1_8
        yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)
    # +7 with duck placed in one of {2,3,5,6,9} and cyclically rotated so sequence starts with duck!
    t1_6 = _wi(TIER1_NO_DUCK[:6])
    for dslot in (2, 3, 5, 6, 9):
        slots = {s: [WIDX[w]] for s, w in pos7_map.items()}
        for s in (2, 3, 5, 6, 9):
            slots[s] = [duck_i] if s == dslot else t1_6
        rot_order = ORDER_ASC[dslot - 1:] + ORDER_ASC[:dslot - 1]
        yield from _product_valid_from_slots(slots, rot_order, seen_entropies, stats)


def gen_r5_R4_numeric_ranked(seen_entropies, stats):
    """R4: Secondary numeric anchors for missing {2,7,8,10,11} + full 2-5 ranked badge word sets."""
    top2 = {s: _wi(ws[:2]) for s, ws in R5_BADGE_RANKED.items()}
    top5 = {s: _wi(ws) for s, ws in R5_BADGE_RANKED.items()}
    duck_i = WIDX["duck"]

    # 4a. R1a (w1=duck, 8=badge1) with top-2 ranked badges (2^7=128) x R4 secondary numeric fills
    slots_r1a_num = {
        1: [duck_i],
        2: _wi(["alarm", "clock", "coin", "token"]),
        3: top2[3],
        4: top2[4],
        5: top2[5],
        6: top2[6],
        7: _wi(["cactus", "key", "dice", "coin", "clock", "guitar", "wine", "ball"]),
        8: top2[1],
        9: top2[9],
        10: _wi(["clock", "soldier", "army", "ten"]),
        11: _wi(["dice", "key", "coin", "clock"]),
        12: top2[12],
    }
    yield from _product_valid_from_slots(slots_r1a_num, ORDER_ASC, seen_entropies, stats)

    # 4b. R1a with ALL 5 ranked badge words (5^7 = 78,125) x 4 primary numeric fills (312.5k raw -> ~19.5k valid)
    primary_r1a_fills = [
        ("alarm", "key", "clock", "dice"),
        ("coin", "key", "clock", "dice"),
        ("alarm", "cactus", "soldier", "dice"),
        ("coin", "dice", "clock", "key"),
    ]
    for f2, f7, f10, f11 in primary_r1a_fills:
        slots = {
            1: [duck_i],
            2: [WIDX[f2]],
            3: top5[3],
            4: top5[4],
            5: top5[5],
            6: top5[6],
            7: [WIDX[f7]],
            8: top5[1],
            9: top5[9],
            10: [WIDX[f10]],
            11: [WIDX[f11]],
            12: top5[12],
        }
        yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)

    # 4c. Ascending 1..12 with top-2 ranked badges x R4 numeric fills (+ cyclic duck-start rotation!)
    slots_asc_num = {
        1: top2[1],
        2: _wi(["alarm", "clock", "coin", "token"]),
        3: top2[3],
        4: top2[4],
        5: top2[5],
        6: top2[6],
        7: _wi(["duck", "key", "cactus", "dice", "coin"]),
        8: _wi(["dice", "token", "eight", "duck"]),
        9: top2[9],
        10: _wi(["clock", "soldier", "army", "ten"]),
        11: _wi(["dice", "key", "coin"]),
        12: top2[12],
    }
    pos_lists = [slots_asc_num[s] for s in ORDER_ASC]
    for idxs in itertools.product(*pos_lists):
        p = _emit_if_valid_idxs(idxs, seen_entropies, stats)
        if p:
            yield p
        rot = _rotate_to_word(idxs, duck_i)
        if rot is not None:
            p2 = _emit_if_valid_idxs(rot, seen_entropies, stats)
            if p2:
                yield p2

    # 4d. Ascending 1..12 with ALL 5 ranked badge words (5^7) x 2 primary numeric fills (normal + rotated to duck)
    primary_asc_fills = [
        ("alarm", "duck", "dice", "clock", "key"),
        ("coin", "key", "duck", "clock", "dice"),
    ]
    for f2, f7, f8, f10, f11 in primary_asc_fills:
        slots = {
            1: top5[1], 2: [WIDX[f2]], 3: top5[3], 4: top5[4], 5: top5[5], 6: top5[6],
            7: [WIDX[f7]], 8: [WIDX[f8]], 9: top5[9], 10: [WIDX[f10]], 11: [WIDX[f11]], 12: top5[12],
        }
        for idxs in itertools.product(*(slots[s] for s in ORDER_ASC)):
            p = _emit_if_valid_idxs(idxs, seen_entropies, stats)
            if p:
                yield p
            rot = _rotate_to_word(idxs, duck_i)
            if rot is not None:
                p2 = _emit_if_valid_idxs(rot, seen_entropies, stats)
                if p2:
                    yield p2


# Verified object coordinates from data/round5-visual-audit.md Sections 3 & 4 (cat excluded).
SPATIAL_OBJECTS_T1 = [
    ("duck", 1119, 853),     # Duck A
    ("duck", 847, 1097),     # Duck B
    ("parrot", 1161, 448),   # Badge 1
    ("leaf", 281, 593),      # Badge 3
    ("panda", 46, 655),      # Badge 4
    ("book", 1223, 769),     # Badge 5
    ("tower", 516, 686),     # Badge 6
    ("sock", 1067, 943),     # Badge 9
    ("trophy", 156, 817),    # Badge 12
    ("shoe", 1067, 900),
    ("coin", 675, 933),
    ("clock", 1205, 245),
    ("alarm", 952, 590),
    ("dice", 180, 975),
    ("key", 530, 920),
    ("cactus", 970, 890),
    ("guitar", 340, 660),
    ("magnet", 895, 685),
    ("umbrella", 1040, 720),
    ("lamp", 1060, 560),
    ("pig", 1220, 625),
    ("glove", 390, 750),
    ("scissors", 555, 760),
    ("rug", 550, 890),
    ("hat", 760, 845),
    ("wine", 595, 1010),
    ("ball", 745, 1110),
    ("banana", 1035, 1035),
    ("lemon", 1251, 1133),
]

SPATIAL_OBJECTS_T2 = [
    ("chicken", 1005, 1095),
    ("pizza", 1140, 1060),
    ("horn", 960, 1170),
    ("trumpet", 960, 1170),
    ("skate", 1160, 1200),
    ("paper", 1060, 1150),
    ("coffee", 480, 1005),
    ("ice", 385, 925),
    ("monitor", 640, 500),
    ("desk", 560, 620),
    ("chair", 760, 700),
    ("trash", 880, 725),
    ("can", 215, 1190),
    ("snack", 490, 1200),
    ("traffic", 355, 1135),
    ("sleep", 710, 600),
    ("ribbon", 640, 100),
    ("horse", 1175, 710),
    ("plug", 405, 710),
    ("token", 694, 1237),
]


def _nn_chain(items, start_idx, dedup_words=True):
    """Greedy nearest-neighbor chain starting at items[start_idx]."""
    rem = list(range(len(items)))
    cur = start_idx
    rem.remove(cur)
    order = [items[cur][0]]
    used = {items[cur][0]}
    cx, cy = items[cur][1], items[cur][2]
    while rem:
        nxt = min(rem, key=lambda i: (items[i][1] - cx) ** 2 + (items[i][2] - cy) ** 2)
        rem.remove(nxt)
        w = items[nxt][0]
        if dedup_words and w in used:
            continue
        order.append(w)
        used.add(w)
        cx, cy = items[nxt][1], items[nxt][2]
    return order


def _angular_order(items, start_idx, clockwise=True, dedup_words=True):
    """Sort objects by angle around room center (640, 640), rotated to start at items[start_idx]."""
    def ang(it):
        # Screen coords: x right, y down -> atan2(y-640, x-640) increases clockwise!
        return math.atan2(it[2] - 640.0, it[1] - 640.0)

    indexed = list(enumerate(items))
    indexed.sort(key=lambda pair: ang(pair[1]), reverse=not clockwise)
    pos = next(i for i, (orig_i, _) in enumerate(indexed) if orig_i == start_idx)
    rotated = indexed[pos:] + indexed[:pos]
    out, used = [], set()
    for _, it in rotated:
        if dedup_words and it[0] in used:
            continue
        out.append(it[0])
        used.add(it[0])
    return out


def _axis_order(items, start_idx, key_fn, reverse=False):
    indexed = list(enumerate(items))
    indexed.sort(key=lambda pair: key_fn(pair[1]), reverse=reverse)
    pos = next(i for i, (orig_i, _) in enumerate(indexed) if orig_i == start_idx)
    rotated = indexed[pos:] + indexed[:pos]
    out, used = [], set()
    for _, it in rotated:
        if it[0] not in used:
            out.append(it[0])
            used.add(it[0])
    return out


def gen_r5_R5_spatial(seen_entropies, stats):
    """R5: Pure spatial reading orders from Duck A / Duck B (skipping cat) + exact 11->12th completion."""
    # Construct object pools: Tier1+badges, Tier1+Tier2+badges, and synonym-swapped Tier1+badges
    alt_t1 = [
        ("guitar" if w == "leaf" else "shoe" if w == "sock" else "cup" if w == "trophy" else w, x, y)
        for w, x, y in SPATIAL_OBJECTS_T1
    ]
    pools = [SPATIAL_OBJECTS_T1, SPATIAL_OBJECTS_T1 + SPATIAL_OBJECTS_T2, alt_t1]

    prefixes11 = []
    seen_p11 = set()

    def add_chain(chain):
        if len(chain) >= 12:
            idxs12 = tuple(WIDX[w] for w in chain[:12])
            p = _emit_if_valid_idxs(idxs12, seen_entropies, stats)
            if p:
                return [p]
        if len(chain) >= 11:
            p11 = tuple(WIDX[w] for w in chain[:11])
            if p11 not in seen_p11:
                seen_p11.add(p11)
                prefixes11.append(p11)
        return []

    for pool in pools:
        for duck_idx in (0, 1):  # Duck A (1119,853), Duck B (847,1097)
            chains = [
                _nn_chain(pool, duck_idx, dedup_words=True),
                _nn_chain(pool, duck_idx, dedup_words=False),
                _angular_order(pool, duck_idx, clockwise=True),
                _angular_order(pool, duck_idx, clockwise=False),
                _axis_order(pool, duck_idx, key_fn=lambda it: (it[2], it[1]), reverse=False),
                _axis_order(pool, duck_idx, key_fn=lambda it: (it[2], it[1]), reverse=True),
                _axis_order(pool, duck_idx, key_fn=lambda it: (it[1], it[2]), reverse=False),
                _axis_order(pool, duck_idx, key_fn=lambda it: (it[1], it[2]), reverse=True),
            ]
            for ch in chains:
                for p in add_chain(ch):
                    yield p
                # Also 11-word prefix starting at duck + sliding windows skipping 1-2 noisy items
                if len(ch) >= 12:
                    for skip in range(1, min(6, len(ch) - 10)):
                        sub = [ch[0]] + ch[1:skip] + ch[skip + 1:]
                        for p in add_chain(sub):
                            yield p

    # Right-column (1,5,9) vs left-column (3,4,6,12) badge groupings starting with duck
    col_orders = [
        ["duck", "parrot", "book", "sock", "leaf", "panda", "tower", "trophy"],
        ["duck", "parrot", "book", "sock", "trophy", "tower", "panda", "leaf"],
        ["duck", "sock", "book", "parrot", "trophy", "tower", "panda", "leaf"],
        ["duck", "leaf", "panda", "tower", "trophy", "parrot", "book", "sock"],
    ]
    for base8 in col_orders:
        for tail3 in itertools.permutations(["coin", "clock", "alarm", "dice", "key"], 3):
            p11 = tuple(WIDX[w] for w in base8 + list(tail3))
            if p11 not in seen_p11:
                seen_p11.add(p11)
                prefixes11.append(p11)

    # Cap unrestricted 11->12th-word completions at 250 prefixes (250 * 128 = 32k valid max)
    for p11 in prefixes11[:250]:
        stats["raw"] += 2048
        for ent, i12 in complete_12th_indices(p11):
            p = _emit_valid_tuple(ent, p11 + (i12,), seen_entropies, stats)
            if p:
                yield p


def gen_r5_R6_idx_arith_leaf(seen_entropies, stats):
    """R6: Corrected BIP39 index-arithmetic with 3=leaf & slot 2 unlocked."""
    n = len(WORDLIST)
    t1_20 = _wi(TIER1)
    t1_10 = _wi(TIER1_NO_DUCK[:10])
    t12_40 = _wi(TIER12)
    fixed_leaf = {
        3: [WIDX["leaf"]],
        4: [WIDX["panda"]],
        5: [WIDX["book"]],
        6: [WIDX["tower"]],
        9: [WIDX["sock"]],
        12: [WIDX["trophy"]],
    }

    # 6a. idx(w8) = (idx(w1) + idx(w7) + off) % 2048, primary 3=leaf, w1 in {duck, parrot}
    # 2 * 2 * 20 * 40 * 10 * 10 = 320,000 raw -> ~20,000 valid
    for w1 in _wi(["duck", "parrot"]):
        for off in (0, 1):
            for w7 in t12_40:
                w8 = (w1 + w7 + off) % n
                slots = {**fixed_leaf, 1: [w1], 2: t1_20, 7: [w7], 8: [w8], 10: t1_10, 11: t1_10}
                yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)

    # 6b. idx(w8) = (idx(w1) + 7 + off) % 2048, primary 3=leaf, {2,7,10,11} from top-10 unmarked
    # 2 * 2 * 10^4 = 40,000 raw -> ~2,500 valid
    for w1 in _wi(["duck", "parrot"]):
        for off in (0, 1):
            w8 = (w1 + 7 + off) % n
            slots = {**fixed_leaf, 1: [w1], 2: t1_10, 7: t1_10, 8: [w8], 10: t1_10, 11: t1_10}
            yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)

    # 6c. Top-2 badge alternatives on idx(w8) = (idx(w1) + idx(w7)) % 2048 with w1=duck
    # 12 * 8^4 = 49,152 raw -> ~3,072 valid
    t1_8 = _wi(TIER1_NO_DUCK[:8])
    duck_i = WIDX["duck"]
    for w3, w9, w12 in itertools.product(
        _wi(["leaf", "palm", "guitar"]),
        _wi(["sock", "shoe"]),
        _wi(["trophy", "cup"]),
    ):
        for w7 in t1_8:
            w8 = (duck_i + w7) % n
            slots = {
                1: [duck_i], 2: t1_8, 3: [w3], 4: [WIDX["panda"]], 5: [WIDX["book"]],
                6: [WIDX["tower"]], 7: [w7], 8: [w8], 9: [w9], 10: t1_8, 11: t1_8, 12: [w12],
            }
            yield from _product_valid_from_slots(slots, ORDER_ASC, seen_entropies, stats)


def gen_r5_R7_canonical_leaf(seen_entropies, stats):
    """R7_LEAF: Corrected Round-5 primary canonical 7-badge mapping (3=leaf, slot 2 unlocked)."""
    t1_8 = _wi(TIER1[:8])
    slots = {s: [WIDX[w]] for s, w in R5_PRIMARY.items()}
    for s in (2, 7, 8, 10, 11):
        slots[s] = t1_8
    for order in (ORDER_ASC, ORDER_DESC, ORDER_STEP7_1, ORDER_STEP7_9, ORDER_STEP7_NEG1, ORDER_ROT_DUCK9):
        yield from _product_valid_from_slots(slots, order, seen_entropies, stats)
    # Also w1=duck replacing badge 1 (leaving 6 other badges in place), ASC order
    slots_d1 = {**slots, 1: [WIDX["duck"]]}
    yield from _product_valid_from_slots(slots_d1, ORDER_ASC, seen_entropies, stats)


# Ordered family registry: (name, generator_fn, include_standard_modes)
# Prior families run ONLY on NEW_MODES (12 modes) so zero (phrase, path) pairs are repeated.
# New Round-5 Stage-0 families run on ALL_MODES (21 modes) and deduplicate against prior entropies.
FAMILY_SPECS = [
    ("prior_phase5", gen_prior_phase5, False),
    ("prior_round3", gen_prior_round3, False),
    ("r5_R1a_relocate", gen_r5_R1a_relocate, True),
    ("r5_R2_cardinality", gen_r5_R2_cardinality, True),
    ("r5_R3_mod_shift", gen_r5_R3_mod_shift, True),
    ("r5_R4_numeric_ranked", gen_r5_R4_numeric_ranked, True),
    ("r5_R5_spatial", gen_r5_R5_spatial, True),
    ("r5_R6_idx_arith_leaf", gen_r5_R6_idx_arith_leaf, True),
    ("r5_R7_canonical_leaf", gen_r5_R7_canonical_leaf, True),
]
FAMILY_MAP = {name: (fn, inc_std) for name, fn, inc_std in FAMILY_SPECS}


# ---------------------------------------------------------------------------
# Cross-checks & self-tests
# ---------------------------------------------------------------------------


def self_test():
    """Cross-check BIP39 checksum, 11->12th completion, SLIP-0010, BIP32, and raw seed[:32]."""
    # 1. BIP39 4-bit checksum + 11-word -> 128 valid 12th-word completion vs Mnemonic.check
    prefix = [WIDX["abandon"]] * 11
    c12 = complete_12th_indices(prefix)
    assert len(c12) == 128, f"Expected 128 completions, got {len(c12)}"
    valid_set = {i12 for _, i12 in c12}
    assert WIDX["about"] in valid_set
    for w12 in range(2048):
        phrase = idxs_to_phrase(prefix + [w12])
        expected = MNEM.check(phrase)
        got = entropy_if_valid_12(prefix + [w12]) is not None
        assert got == expected, f"Checksum mismatch on w12={w12}"
        assert (w12 in valid_set) == expected, f"complete_12th mismatch on w12={w12}"

    # 2. SLIP-0010 Ed25519 Test Vector 1
    tv_seed = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    km, cm = master_key(tv_seed)
    assert km.hex() == "2b4be7f19ee27bbf30c667b642d5f4aa69fd169872f8fc3059c08ebae2eb19e7"
    assert cm.hex() == "90046a93de5380a72b5e45010748567d5ea02bbf6522f979e05c0d8d8ca9fffb"
    k0h, c0h = derive_child(km, cm, HARDENED)
    assert k0h.hex() == "68e0fe46dfb67e368c75379acec591dad19df3cde26e63b93a8e704f1dade7a3"
    assert c0h.hex() == "8b59aa11380b624e81507a27fedda59fea6d0b779a778918a2fd3590e16e9c69"

    # 3. BIP32 secp256k1 Test Vector 1 (legacy Sollet)
    if HAS_COINCURVE:
        assert _bip32_secp256k1_derive(tv_seed, "m/0'").hex() == (
            "edb2e14f9ee77d26dd93b4ecede8d16ed408ce149b6cd80b0715a2d911a0afea"
        )
        assert _bip32_secp256k1_derive(tv_seed, "m/0'/1").hex() == (
            "3c6cb8d0f6a264c91ea8b5030fadaa8e538b020f0a387421a12de9319dc93368"
        )

    # 4. Known Solana pubkey vectors for "abandon ... about" (verified against solana-keygen 4.1.1)
    vec_phrase = " ".join(["abandon"] * 11 + ["about"])
    expected_vectors = {
        "raw:seed[:32]": "EHqmfkN89RJ7Y33CXM6uCzhVeuywHoJXZZLszBHHZy7o",
        "m/44'/501'": "D2PPQSYFe83nDzk96FqGumVU8JA7J8vj2Rhjc2oXzEi5",
        "m/44'/501'/0'": "GjJyeC1r2RgkuoCWMyPYkCWSGSGLcz266EaAkLA27AhL",
        "m/44'/501'/0'/0'": "HAgk14JpMQLgt6rVgv7cBQFJWFto5Dqxi472uT3DKpqk",
        "m/501'/0'/0'/0'": "DaYoLHpp7RRyAqn1HBPZYZpsKVEAmCDWemW18GABpT5",
        "m/501'/0'/0/0": "FjC92pLhBCfsNPLAd4LfY1dwtFdWcJJrRL2pYrcYiGV5",
    }
    if HAS_COINCURVE:
        expected_vectors["bip32:m/501'/0'/0/0"] = "FTt72dUEL1X9pPs9V9q4Eh5ejKXEbPD6snaHSQAmnJGU"
    for mode, exp_pk in expected_vectors.items():
        got_pk = derive_mode_pubkey(vec_phrase, "", mode)
        assert got_pk == exp_pk, f"Vector mismatch on {mode}: {got_pk} != {exp_pk}"

    # 5. Cross-check fast PBKDF2 + tree derivation against reference derive_mode_pubkey on ALL 21 modes!
    seed_ref = MNEM.to_seed(vec_phrase, passphrase="")
    seed_fast = hashlib.pbkdf2_hmac("sha512", vec_phrase.encode("utf-8"), b"mnemonic", 2048)
    assert seed_fast == seed_ref, "PBKDF2 fast seed != Mnemonic.to_seed"
    for mode in ALL_MODES:
        ref_pk = derive_mode_pubkey(vec_phrase, "", mode)
        ref_bytes = base58.b58decode(ref_pk)
        inc_std = mode in STANDARD_MODES
        hit = _check_seed_modes(seed_fast, include_standard=inc_std, target_bytes=ref_bytes)
        assert hit == mode, f"Fast tree miss for {mode}: got {hit}"
        if not inc_std:
            assert _check_seed_modes(seed_fast, include_standard=True, target_bytes=ref_bytes) == mode

    # Ensure real TARGET is not matched by test vector and Ed25519 backend matches PyNaCl
    assert _ed25519_pub_bytes(seed_fast[:32]) == SigningKey(seed_fast[:32]).verify_key.encode()
    assert _check_seed_modes(seed_fast, include_standard=True, target_bytes=TARGET_BYTES) is None
    print(
        f"self-test OK ({ED25519_BACKEND}): BIP39 checksum (2048/2048), SLIP-0010 TV1, "
        f"{'BIP32 TV1, ' if HAS_COINCURVE else ''}solana-keygen raw/SLIP-0010 vectors, "
        f"and fast tree parity across all {len(ALL_MODES)} modes.",
        flush=True,
    )


# ---------------------------------------------------------------------------
# Batched runner with hard wall-clock time cap (reuses Pool per mode)
# ---------------------------------------------------------------------------


def _batch_iter(gen, batch_size=64):
    buf = []
    for item in gen:
        buf.append(item)
        if len(buf) >= batch_size:
            yield buf
            buf = []
    if buf:
        yield buf


def run_family(name, gen_fn, include_standard, passphrases, workers, seen_entropies, deadline,
               dry_run=False, pool=None):
    t0 = time.time()
    stats = {"raw": 0, "valid": 0, "unique": 0}
    n_modes = len(ALL_MODES) if include_standard else len(NEW_MODES)
    mode_label = f"ALL({n_modes})" if include_standard else f"NEW({n_modes})"

    if dry_run:
        for _ in gen_fn(seen_entropies, stats):
            pass
        dt = time.time() - t0
        derivs = stats["unique"] * len(passphrases) * n_modes
        extra = f" skipped_non12={stats['skipped_non12']}" if stats.get("skipped_non12") else ""
        print(
            f"[DRY {name:22s}] modes={mode_label:7s} raw={stats['raw']:9,d} "
            f"valid={stats['valid']:7,d} unique={stats['unique']:7,d} "
            f"derivs={derivs:10,d} ({dt:.2f}s){extra}",
            flush=True,
        )
        return None, stats, 0, False

    checked = 0
    found = None
    timed_out = False
    own_pool = pool is None
    if own_pool:
        pool = Pool(workers, initializer=_worker_init, initargs=(include_standard, passphrases, TARGET_BYTES))
    try:
        batches = _batch_iter(gen_fn(seen_entropies, stats), batch_size=64)
        pending = []
        max_inflight = workers * 4
        for batch in batches:
            if time.time() >= deadline:
                timed_out = True
                break
            pending.append((len(batch), pool.apply_async(_worker_check_batch, (batch,))))
            if len(pending) >= max_inflight:
                blen, fut = pending.pop(0)
                res = fut.get()
                checked += blen
                if res is not None:
                    found = res
                    break
        if found is None and not timed_out:
            for blen, fut in pending:
                if time.time() >= deadline:
                    timed_out = True
                    break
                res = fut.get()
                checked += blen
                if res is not None:
                    found = res
                    break
    finally:
        if own_pool:
            if found is not None or timed_out:
                pool.terminate()
            else:
                pool.close()
            pool.join()

    dt = time.time() - t0
    derivs = checked * len(passphrases) * n_modes
    status = "MATCH" if found else ("TIMEOUT" if timed_out else "no match")
    extra = f" skipped_non12={stats['skipped_non12']}" if stats.get("skipped_non12") else ""
    print(
        f"[{name:22s}] modes={mode_label:7s} raw={stats['raw']:9,d} "
        f"valid={stats['valid']:7,d} unique_checked={checked:7,d} "
        f"x {len(passphrases)}pp x {n_modes}m = {derivs:10,d} derivs "
        f"in {dt:5.1f}s ({status}){extra}",
        flush=True,
    )
    if found is not None:
        phrase, pp, mode = found
        confirm_pk = derive_mode_pubkey(phrase, pp, mode)
        ok = confirm_pk == TARGET
        print("MATCH FOUND", flush=True)
        print("mode:", mode, "passphrase:", repr(pp), "confirmed:", ok, confirm_pk, flush=True)
        if not ok:
            raise RuntimeError(f"Reference confirmation failed: {confirm_pk} != {TARGET}")
    return found, stats, checked, timed_out


def main():
    ap = argparse.ArgumentParser(description="Round-5 Stage-1 BIP39 checksum-accelerated Solana sweep")
    ap.add_argument("--self-test", action="store_true", help="run vector cross-checks and exit")
    ap.add_argument("--dry-run", action="store_true", help="count raw/valid/unique phrases without PBKDF2")
    ap.add_argument("--family", default="all", choices=["all", "prior", "stage0"] + [n for n, _, _ in FAMILY_SPECS])
    ap.add_argument("--passphrases", action="store_true", help="also test 9 image-hinted passphrases")
    ap.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1))
    ap.add_argument("--max-seconds", type=float, default=280.0, help="hard wall-clock cap (default 280s <= 300s)")
    args = ap.parse_args()

    if not HAS_COINCURVE:
        print("WARN: coincurve not installed; skipping bip32:m/501'/0'/0/0 mode.", file=sys.stderr, flush=True)

    self_test()
    if args.self_test:
        return

    pps = PASSPHRASES if args.passphrases else [""]
    if args.family == "all":
        selected = FAMILY_SPECS
    elif args.family == "prior":
        selected = [s for s in FAMILY_SPECS if not s[2]]
    elif args.family == "stage0":
        selected = [s for s in FAMILY_SPECS if s[2]]
    else:
        fn, inc_std = FAMILY_MAP[args.family]
        selected = [(args.family, fn, inc_std)]

    print(
        f"target={TARGET} new_modes={len(NEW_MODES)} standard_modes={len(STANDARD_MODES)} "
        f"total_modes={len(ALL_MODES)} passphrases={len(pps)} workers={args.workers} "
        f"max_seconds={args.max_seconds:.0f}s",
        flush=True,
    )

    t_start = time.time()
    deadline = t_start + args.max_seconds
    seen_entropies = set()
    tot_raw = tot_valid = tot_checked = tot_derivs = 0

    # Group contiguous families by include_standard to reuse worker pools cleanly.
    for inc_std, group in itertools.groupby(selected, key=lambda s: s[2]):
        group_list = list(group)
        if args.dry_run:
            for name, fn, _ in group_list:
                _, stats, _, _ = run_family(
                    name, fn, inc_std, pps, args.workers, seen_entropies, deadline, dry_run=True
                )
                n_modes = len(ALL_MODES) if inc_std else len(NEW_MODES)
                tot_raw += stats["raw"]
                tot_valid += stats["valid"]
                tot_checked += stats["unique"]
                tot_derivs += stats["unique"] * len(pps) * n_modes
            continue

        pool = Pool(args.workers, initializer=_worker_init, initargs=(inc_std, pps, TARGET_BYTES))
        terminated = False
        try:
            for name, fn, _ in group_list:
                if time.time() >= deadline:
                    print(f"[{name:22s}] SKIPPED (hard cap {args.max_seconds:.0f}s reached)", flush=True)
                    continue
                found, stats, checked, timed_out = run_family(
                    name, fn, inc_std, pps, args.workers, seen_entropies, deadline,
                    dry_run=False, pool=pool
                )
                n_modes = len(ALL_MODES) if inc_std else len(NEW_MODES)
                tot_raw += stats["raw"]
                tot_valid += stats["valid"]
                tot_checked += checked
                tot_derivs += checked * len(pps) * n_modes
                if found is not None or timed_out:
                    pool.terminate()
                    terminated = True
                    if found is not None:
                        return
                    break
        finally:
            if not terminated:
                pool.close()
            pool.join()

    dt_all = time.time() - t_start
    print(
        f"TOTAL: raw={tot_raw:,d} valid={tot_valid:,d} unique_checked={tot_checked:,d} "
        f"derivations={tot_derivs:,d} in {dt_all:.1f}s -> NO MATCH",
        flush=True,
    )


if __name__ == "__main__":
    main()
