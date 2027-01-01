#!/usr/bin/env python3
"""Round-6 Stage-1 two-tier BIP39 checksum-accelerated Solana verification sweep.

Consumes the Stage-0 external/on-chain recon, OpenCV compositing forensics, and
disjoint paradigm specifications in data/round6-paradigm-shift.md.

Reuses analyze/round5_verify.py's packed 128-bit BIP39 4-bit checksum pre-filter,
16-byte entropy deduplication, and exact O(128) 11->12th-word completion across
the entire 2048-word English BIP39 wordlist, guaranteeing ZERO repeated
(phrase, passphrase, path) evaluations against Phase 5, Round 3, Round 4,
Round 5, and the two Round-6 Stage-0 sanity probes.

Two-tier architecture (within --max-seconds 280):
  - Tier A (bulk): 3 primary Solana paths per PBKDF2 seed (m/44'/501'/0'/0',
    m/44'/501'/0', raw:seed[:32]) over Stage-0's disjoint families R6-A..R6-G
    (empty passphrase "").
  - Tier B (deep):
      * B1: 39 remaining modes (all 18 remaining R5 modes + all 21 NEW R6 modes,
        including sha256:phrase, sha256:entropy, slip0010:m, raw:seed[32:],
        Ledger/Solflare 1'..5', change/5-level, unhardened/short Sollet, and
        BIP32-secp256k1 m/44'/501'/*) on top high-conviction Stage-0 phrases.
      * B2: 21 NEW R6 modes ONLY on prior high-conviction Round-5 anchors
        (R5_R1a, R5_R7) and Stage-0 probes (r6_s0_cork_direct, r6_s0_hint1_badges).
      * B3: 19 non-empty image/video/banner passphrases x 3 primary Solana paths
        on top highest-conviction Round-6 phrases.

Only an exact pubkey match to verify.TARGET counts as solved. Never writes secrets.

Usage:
    python3 analyze/round6_verify.py [--self-test] [--dry-run] [--tier all|a|b]
                                     [--family NAME] [--workers N]
                                     [--max-seconds 280] [--skip-prior-preload]
"""
import argparse
import ctypes
import hashlib
import hmac
import itertools
import math
import multiprocessing as mp
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import base58
    from nacl.signing import SigningKey
    from verify import HARDENED, TARGET, derive_child, master_key, pubkey_from_words
    import round5_verify as r5
except ImportError as exc:
    sys.stderr.write(f"ERROR: missing required crypto dependency: {exc}\n")
    sys.exit(2)

MNEM = r5.MNEM
WORDLIST = r5.WORDLIST
WIDX = r5.WIDX
TARGET_BYTES = r5.TARGET_BYTES
HAS_COINCURVE = r5.HAS_COINCURVE
SECP256K1_N = r5.SECP256K1_N
_SecpPrivateKey = r5._SecpPrivateKey
_ed25519_pub_bytes = r5._ed25519_pub_bytes
entropy_if_valid_12 = r5.entropy_if_valid_12
complete_12th_indices = r5.complete_12th_indices
complete_slot_indices = r5.complete_slot_indices
idxs_to_phrase = r5.idxs_to_phrase

_sha256 = hashlib.sha256

# ---------------------------------------------------------------------------
# Fast macOS CommonCrypto PBKDF2-HMAC-SHA512 (graceful fallback to hashlib)
# ---------------------------------------------------------------------------

try:
    _cc_lib = ctypes.CDLL("/usr/lib/system/libcommonCrypto.dylib")
    _cc_pbkdf2_fn = _cc_lib.CCKeyDerivationPBKDF
    _cc_pbkdf2_fn.argtypes = [
        ctypes.c_uint32,
        ctypes.c_char_p,
        ctypes.c_size_t,
        ctypes.c_char_p,
        ctypes.c_size_t,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_char_p,
        ctypes.c_size_t,
    ]
    _cc_pbkdf2_fn.restype = ctypes.c_int

    def _pbkdf2_sha512(pw_bytes: bytes, salt_bytes: bytes) -> bytes:
        buf = ctypes.create_string_buffer(64)
        # kCCPBKDF2 = 2, kCCPRFHmacAlgSHA512 = 5
        rc = _cc_pbkdf2_fn(2, pw_bytes, len(pw_bytes), salt_bytes, len(salt_bytes), 5, 2048, buf, 64)
        if rc != 0:
            return hashlib.pbkdf2_hmac("sha512", pw_bytes, salt_bytes, 2048)
        return buf.raw

    PBKDF2_BACKEND = "CommonCrypto"
except Exception:
    def _pbkdf2_sha512(pw_bytes: bytes, salt_bytes: bytes) -> bytes:
        return hashlib.pbkdf2_hmac("sha512", pw_bytes, salt_bytes, 2048)

    PBKDF2_BACKEND = "hashlib"


# ---------------------------------------------------------------------------
# Mode registry: Tier A (3) + R5 other (18) + R6 NEW (21) = 42 distinct modes
# ---------------------------------------------------------------------------

TIER_A_MODES = [
    "raw:seed[:32]",
    "m/44'/501'/0'",
    "m/44'/501'/0'/0'",
]

R5_OTHER_MODES = [m for m in r5.ALL_MODES if m not in TIER_A_MODES]

R6_NEW_MODES = (
    [
        # Raw / Hash (4)
        "slip0010:m",
        "raw:seed[32:]",
        "sha256:phrase",
        "sha256:entropy",
        # Ledger / Solflare 3-level accounts 1'..5' (5)
        "m/44'/501'/1'",
        "m/44'/501'/2'",
        "m/44'/501'/3'",
        "m/44'/501'/4'",
        "m/44'/501'/5'",
        # Change / 5-level variants (5)
        "m/44'/501'/0'/1'/0'",
        "m/44'/501'/1'/0'/0'",
        "m/44'/501'/1'/1'",
        "m/44'/501'/0'/2'",
        "m/44'/501'/0'/3'",
        # Unhardened / Short Sollet (4)
        "m/44'/501'/0/0",
        "m/44'/501'/0",
        "m/501'/0'",
        "m/501'",
    ]
    + (
        [
            "bip32:m/44'/501'/0'/0'",
            "bip32:m/44'/501'/0'",
            "bip32:m/44'/501'/0'/0",
        ]
        if HAS_COINCURVE
        else []
    )
)

TIER_B_REMAINING_MODES = R5_OTHER_MODES + R6_NEW_MODES
ALL_42_MODES = TIER_A_MODES + TIER_B_REMAINING_MODES

# 19 non-empty image/video/banner passphrases from data/round6-paradigm-shift.md §4.3
R6_PASSPHRASES_NONEMPTY = [
    "inno",
    "@inno_sol",
    "inno_sol",
    "1+7=8",
    "1 + 7 = 8",
    "17.8K",
    "17.8k",
    "17800",
    "hard",
    "okay",
    "follow",
    "duck",
    "start with the duck",
    "not the cat",
    "human",
    "humain",
    "alien",
    "globe",
    "It's going to be hard, but i'll be okay.",
]

# Empirically verified §4.3 test vectors on "abandon"*11 + "about" (passphrase="")
R6_NEW_TEST_VECTORS = {
    "slip0010:m": "GiAiwXD6TQUqsf4pvRLtPPmVma7oGmRusLvo58SBNn1e",
    "raw:seed[32:]": "BEWiuisYRFcTuXqMPH6bcPN4kyzqsM2JZKt7CYCwkWyY",
    "sha256:phrase": "AwMhMYpW3Wf2gRRR3JZwzphK9fZhfRi63nnN8BV8edEE",
    "sha256:entropy": "DuQKTVP4HYvCLaAnFEp7rTf1UFR3Zu4ccyxGEVNraYNt",
    "m/44'/501'/1'": "ANf3TEKFL6jPWjzkndo4CbnNdUNkBk4KHPggJs2nu8Xi",
    "m/44'/501'/2'": "Ag74i82rUZBTgMGLacCA1ZLnotvAca8CLscXcrG6Nwem",
    "m/44'/501'/3'": "weCFpgyyyrzum6nA8XdmJXjDGDTXmG5P2DdgHv59hgQ",
    "m/44'/501'/4'": "4w6V162fV7HJQNma7vZvxjunqmkie8hM2x1DqaFQqxqL",
    "m/44'/501'/5'": "6wcdfzPVDy7jEoxMMREwGjaZ2CW7PoqCR8zoJtFvDZHL",
    "m/44'/501'/0'/1'/0'": "9pedgei8s5tZ7S4FpLjg2WXAs5cG9SFvfgPig5RhcGdU",
    "m/44'/501'/1'/0'/0'": "H6r4dUP9Jj3CLx9NyarxjDiE1HGeWMHDv2MUTAq9nYzt",
    "m/44'/501'/1'/1'": "w1L9AA4k2S5urt9mrsdPzMYn5xpkv2kFMNVPxv63nWh",
    "m/44'/501'/0'/2'": "9RYreF1nBs8Gvq94ACMBtVSVAVUBKSB9p6xdJBFyGApo",
    "m/44'/501'/0'/3'": "EbRros2uDEJC6pnyrkj6woipb4PSejP7Q4sWuPyFopZN",
    "m/44'/501'/0/0": "7xu7XTVLdMnCYTJfui8HLy3PDSS2j7DERj7jpKrBtb8t",
    "m/44'/501'/0": "6D5JfTGbww6W3Y3Rt91n951qAtHDtdizEtZ7mopaDPAq",
    "m/501'/0'": "9N418eUkD78de3UXjzA6Kpgh6QrZD44fLevcJKTuSbqH",
    "m/501'": "6duEWA17iqYN5YTqNdBWE6fnWh9rjYb6vDzrLvbooYd",
    "bip32:m/44'/501'/0'/0'": "4nFZgXtZAEwbfA56LRVRdsDGNeW3U55gr5hL9c5E5de5",
    "bip32:m/44'/501'/0'": "DQHLf7bvGqK9EHGVoyME8xm4uYDETHwYHvrt2hW4h68j",
    "bip32:m/44'/501'/0'/0": "98dzvY3frgc1fiWSRpXnD7d6Meo5VUz3whU9nyKtZ2XH",
}


# ---------------------------------------------------------------------------
# Reference & fast shared-tree derivation across all 42 modes
# ---------------------------------------------------------------------------


def _bip32_child(k: bytes, c: bytes, idx: int):
    if idx & HARDENED:
        data = b"\x00" + k + idx.to_bytes(4, "big")
    else:
        pub = _SecpPrivateKey(k).public_key.format(compressed=True)
        data = pub + idx.to_bytes(4, "big")
    digest = hmac.new(c, data, hashlib.sha512).digest()
    k_int = (int.from_bytes(digest[:32], "big") + int.from_bytes(k, "big")) % SECP256K1_N
    return k_int.to_bytes(32, "big"), digest[32:]


def phrase_to_entropy(phrase: str):
    idxs = [WIDX[w] for w in phrase.split()]
    return entropy_if_valid_12(idxs)


def derive_mode_pubkey_r6(phrase: str, passphrase: str, mode: str) -> str:
    """Reference pubkey derivation for any of the 42 modes."""
    if mode == "slip0010:m":
        seed = MNEM.to_seed(phrase, passphrase=passphrase)
        mk, _ = master_key(seed)
        return base58.b58encode(SigningKey(mk).verify_key.encode()).decode()
    if mode == "raw:seed[32:]":
        seed = MNEM.to_seed(phrase, passphrase=passphrase)
        return base58.b58encode(SigningKey(seed[32:]).verify_key.encode()).decode()
    if mode == "sha256:phrase":
        sk = _sha256(phrase.encode("utf-8")).digest()
        return base58.b58encode(SigningKey(sk).verify_key.encode()).decode()
    if mode == "sha256:entropy":
        ent = phrase_to_entropy(phrase)
        if ent is None:
            raise ValueError("Invalid BIP39 checksum for sha256:entropy")
        sk = _sha256(ent).digest()
        return base58.b58encode(SigningKey(sk).verify_key.encode()).decode()
    return r5.derive_mode_pubkey(phrase, passphrase, mode)


def _check_tier_a_seed(seed: bytes, target_bytes: bytes):
    """Fast Tier-A check: 3 primary Solana paths per PBKDF2 seed."""
    pub = _ed25519_pub_bytes
    if pub(seed[:32]) == target_bytes:
        return "raw:seed[:32]"
    mk, mc = master_key(seed)
    k44, c44 = derive_child(mk, mc, 44 | HARDENED)
    k501, c501 = derive_child(k44, c44, 501 | HARDENED)
    k0, c0 = derive_child(k501, c501, 0 | HARDENED)
    if pub(k0) == target_bytes:
        return "m/44'/501'/0'"
    k00h, _ = derive_child(k0, c0, 0 | HARDENED)
    if pub(k00h) == target_bytes:
        return "m/44'/501'/0'/0'"
    return None


def _check_r6_new_21(seed: bytes, phrase_bytes: bytes, ent16: bytes, target_bytes: bytes):
    """Fast shared-tree check for ONLY the 21 NEW Round-6 modes (0 overlap with R5)."""
    pub = _ed25519_pub_bytes

    # Raw / Hash (4)
    if pub(_sha256(phrase_bytes).digest()) == target_bytes:
        return "sha256:phrase"
    if pub(_sha256(ent16).digest()) == target_bytes:
        return "sha256:entropy"
    if pub(seed[32:]) == target_bytes:
        return "raw:seed[32:]"

    mk, mc = master_key(seed)
    if pub(mk) == target_bytes:
        return "slip0010:m"

    # SLIP-0010 m/44'/501'/*
    k44, c44 = derive_child(mk, mc, 44 | HARDENED)
    k501, c501 = derive_child(k44, c44, 501 | HARDENED)

    # 0' branch: 0'/1'/0', 0'/2', 0'/3'
    k0, c0 = derive_child(k501, c501, 0 | HARDENED)
    k01h, c01h = derive_child(k0, c0, 1 | HARDENED)
    k01h0h, _ = derive_child(k01h, c01h, 0 | HARDENED)
    if pub(k01h0h) == target_bytes:
        return "m/44'/501'/0'/1'/0'"
    k02h, _ = derive_child(k0, c0, 2 | HARDENED)
    if pub(k02h) == target_bytes:
        return "m/44'/501'/0'/2'"
    k03h, _ = derive_child(k0, c0, 3 | HARDENED)
    if pub(k03h) == target_bytes:
        return "m/44'/501'/0'/3'"

    # 1' branch: 1', 1'/0'/0', 1'/1'
    k1, c1 = derive_child(k501, c501, 1 | HARDENED)
    if pub(k1) == target_bytes:
        return "m/44'/501'/1'"
    k10h, c10h = derive_child(k1, c1, 0 | HARDENED)
    k10h0h, _ = derive_child(k10h, c10h, 0 | HARDENED)
    if pub(k10h0h) == target_bytes:
        return "m/44'/501'/1'/0'/0'"
    k11h, _ = derive_child(k1, c1, 1 | HARDENED)
    if pub(k11h) == target_bytes:
        return "m/44'/501'/1'/1'"

    # Ledger / Solflare 3-level 2'..5'
    for acct in range(2, 6):
        ka, _ = derive_child(k501, c501, acct | HARDENED)
        if pub(ka) == target_bytes:
            return f"m/44'/501'/{acct}'"

    # Unhardened m/44'/501'/0 and m/44'/501'/0/0
    ku0, cu0 = derive_child(k501, c501, 0)
    if pub(ku0) == target_bytes:
        return "m/44'/501'/0"
    ku00, _ = derive_child(ku0, cu0, 0)
    if pub(ku00) == target_bytes:
        return "m/44'/501'/0/0"

    # Short Sollet m/501' and m/501'/0'
    s501, sc501 = derive_child(mk, mc, 501 | HARDENED)
    if pub(s501) == target_bytes:
        return "m/501'"
    s0, _ = derive_child(s501, sc501, 0 | HARDENED)
    if pub(s0) == target_bytes:
        return "m/501'/0'"

    # BIP32-secp256k1 shared prefix m/44'/501'/0' -> {0', 0}
    if HAS_COINCURVE:
        d = hmac.new(b"Bitcoin seed", seed, hashlib.sha512).digest()
        bk, bc = d[:32], d[32:]
        b44, bc44 = _bip32_child(bk, bc, 44 | HARDENED)
        b501, bc501 = _bip32_child(b44, bc44, 501 | HARDENED)
        b0, bc0 = _bip32_child(b501, bc501, 0 | HARDENED)
        if pub(b0) == target_bytes:
            return "bip32:m/44'/501'/0'"
        b00h, _ = _bip32_child(b0, bc0, 0 | HARDENED)
        if pub(b00h) == target_bytes:
            return "bip32:m/44'/501'/0'/0'"
        b00, _ = _bip32_child(b0, bc0, 0)
        if pub(b00) == target_bytes:
            return "bip32:m/44'/501'/0'/0"

    return None


def _check_tier_b_remaining_39(seed: bytes, phrase_bytes: bytes, ent16: bytes, target_bytes: bytes):
    """Fast shared-tree check for all 39 non-Tier-A modes (18 R5 remaining + 21 NEW R6)."""
    pub = _ed25519_pub_bytes

    # Raw / Hash (R6 new)
    if pub(_sha256(phrase_bytes).digest()) == target_bytes:
        return "sha256:phrase"
    if pub(_sha256(ent16).digest()) == target_bytes:
        return "sha256:entropy"
    if pub(seed[32:]) == target_bytes:
        return "raw:seed[32:]"

    mk, mc = master_key(seed)
    if pub(mk) == target_bytes:
        return "slip0010:m"

    k44, c44 = derive_child(mk, mc, 44 | HARDENED)
    k501, c501 = derive_child(k44, c44, 501 | HARDENED)
    if pub(k501) == target_bytes:
        return "m/44'/501'"

    # 0' branch (skip 0' and 0'/0' already checked in Tier A)
    k0, c0 = derive_child(k501, c501, 0 | HARDENED)
    k00h, c00h = derive_child(k0, c0, 0 | HARDENED)
    k000h, _ = derive_child(k00h, c00h, 0 | HARDENED)
    if pub(k000h) == target_bytes:
        return "m/44'/501'/0'/0'/0'"
    k000, _ = derive_child(k00h, c00h, 0)
    if pub(k000) == target_bytes:
        return "m/44'/501'/0'/0'/0"
    k00, _ = derive_child(k0, c0, 0)
    if pub(k00) == target_bytes:
        return "m/44'/501'/0'/0"
    k01h, c01h = derive_child(k0, c0, 1 | HARDENED)
    if pub(k01h) == target_bytes:
        return "m/44'/501'/0'/1'"
    k01h0h, _ = derive_child(k01h, c01h, 0 | HARDENED)
    if pub(k01h0h) == target_bytes:
        return "m/44'/501'/0'/1'/0'"
    k01, _ = derive_child(k0, c0, 1)
    if pub(k01) == target_bytes:
        return "m/44'/501'/0'/1"
    k02h, _ = derive_child(k0, c0, 2 | HARDENED)
    if pub(k02h) == target_bytes:
        return "m/44'/501'/0'/2'"
    k03h, _ = derive_child(k0, c0, 3 | HARDENED)
    if pub(k03h) == target_bytes:
        return "m/44'/501'/0'/3'"

    # 1' branch: 1' (R6), 1'/0' (R5), 1'/0'/0' (R6), 1'/1' (R6)
    k1, c1 = derive_child(k501, c501, 1 | HARDENED)
    if pub(k1) == target_bytes:
        return "m/44'/501'/1'"
    k10h, c10h = derive_child(k1, c1, 0 | HARDENED)
    if pub(k10h) == target_bytes:
        return "m/44'/501'/1'/0'"
    k10h0h, _ = derive_child(k10h, c10h, 0 | HARDENED)
    if pub(k10h0h) == target_bytes:
        return "m/44'/501'/1'/0'/0'"
    k11h, _ = derive_child(k1, c1, 1 | HARDENED)
    if pub(k11h) == target_bytes:
        return "m/44'/501'/1'/1'"

    # Accounts 2'..9': check ka for 2'..5' (R6) AND ka/0' for 2'..9' (R5) in one shared loop!
    for acct in range(2, 10):
        ka, ca = derive_child(k501, c501, acct | HARDENED)
        if acct <= 5 and pub(ka) == target_bytes:
            return f"m/44'/501'/{acct}'"
        ka0, _ = derive_child(ka, ca, 0 | HARDENED)
        if pub(ka0) == target_bytes:
            return f"m/44'/501'/{acct}'/0'"

    # Unhardened m/44'/501'/0 and m/44'/501'/0/0 (R6)
    ku0, cu0 = derive_child(k501, c501, 0)
    if pub(ku0) == target_bytes:
        return "m/44'/501'/0"
    ku00, _ = derive_child(ku0, cu0, 0)
    if pub(ku00) == target_bytes:
        return "m/44'/501'/0/0"

    # Sollet SLIP-0010 shared tree: m/501', m/501'/0', m/501'/0'/0'/0', m/501'/0'/0/0
    s501, sc501 = derive_child(mk, mc, 501 | HARDENED)
    if pub(s501) == target_bytes:
        return "m/501'"
    s0, sc0 = derive_child(s501, sc501, 0 | HARDENED)
    if pub(s0) == target_bytes:
        return "m/501'/0'"
    s0h, sc0h = derive_child(s0, sc0, 0 | HARDENED)
    s0h0h, _ = derive_child(s0h, sc0h, 0 | HARDENED)
    if pub(s0h0h) == target_bytes:
        return "m/501'/0'/0'/0'"
    s0u, sc0u = derive_child(s0, sc0, 0)
    s0u0u, _ = derive_child(s0u, sc0u, 0)
    if pub(s0u0u) == target_bytes:
        return "m/501'/0'/0/0"

    # BIP32-secp256k1 shared master: 4 paths (1 R5 + 3 R6)
    if HAS_COINCURVE:
        d = hmac.new(b"Bitcoin seed", seed, hashlib.sha512).digest()
        bk, bc = d[:32], d[32:]
        b44, bc44 = _bip32_child(bk, bc, 44 | HARDENED)
        b501, bc501 = _bip32_child(b44, bc44, 501 | HARDENED)
        b0, bc0 = _bip32_child(b501, bc501, 0 | HARDENED)
        if pub(b0) == target_bytes:
            return "bip32:m/44'/501'/0'"
        b00h, _ = _bip32_child(b0, bc0, 0 | HARDENED)
        if pub(b00h) == target_bytes:
            return "bip32:m/44'/501'/0'/0'"
        b00, _ = _bip32_child(b0, bc0, 0)
        if pub(b00) == target_bytes:
            return "bip32:m/44'/501'/0'/0"

        bs501, bsc501 = _bip32_child(bk, bc, 501 | HARDENED)
        bs0, bsc0 = _bip32_child(bs501, bsc501, 0 | HARDENED)
        bs00, bsc00 = _bip32_child(bs0, bsc0, 0)
        bs000, _ = _bip32_child(bs00, bsc00, 0)
        if pub(bs000) == target_bytes:
            return "bip32:m/501'/0'/0/0"

    return None


# ---------------------------------------------------------------------------
# Multiprocessing worker state & batch workers
# ---------------------------------------------------------------------------

_W = {}


def _worker_init(kind: str, passphrases, target_bytes: bytes):
    _W["kind"] = kind
    _W["passphrases"] = [(pp, b"mnemonic" + pp.encode("utf-8")) for pp in passphrases]
    _W["target_bytes"] = target_bytes


def _worker_run_batch(batch):
    kind = _W["kind"]
    pps = _W["passphrases"]
    tbytes = _W["target_bytes"]
    pbkdf2 = _pbkdf2_sha512

    if kind == "tier_a":
        salt = b"mnemonic"
        for phrase in batch:
            seed = pbkdf2(phrase.encode("utf-8"), salt)
            hit = _check_tier_a_seed(seed, tbytes)
            if hit is not None:
                return (phrase, "", hit)
        return None

    if kind == "tier_b_rem39":
        salt = b"mnemonic"
        for phrase, ent16 in batch:
            pbytes = phrase.encode("utf-8")
            seed = pbkdf2(pbytes, salt)
            hit = _check_tier_b_remaining_39(seed, pbytes, ent16, tbytes)
            if hit is not None:
                return (phrase, "", hit)
        return None

    if kind == "tier_b_new21":
        salt = b"mnemonic"
        for phrase, ent16 in batch:
            pbytes = phrase.encode("utf-8")
            seed = pbkdf2(pbytes, salt)
            hit = _check_r6_new_21(seed, pbytes, ent16, tbytes)
            if hit is not None:
                return (phrase, "", hit)
        return None

    if kind == "tier_b_pp":
        for phrase in batch:
            pbytes = phrase.encode("utf-8")
            for pp, salt in pps:
                seed = pbkdf2(pbytes, salt)
                hit = _check_tier_a_seed(seed, tbytes)
                if hit is not None:
                    return (phrase, pp, hit)
        return None

    raise ValueError(f"Unknown worker kind: {kind}")


# ---------------------------------------------------------------------------
# Curated Round-6 Stage-0 verified BIP39 vocabularies
# ---------------------------------------------------------------------------

def _wi(words):
    return [WIDX[w] for w in words]


# Confirmed Hint #1 words (Tweet 2138682599203639712)
HINT1_WORDS = ["army", "menu", "senior", "horn"]
HINT1_IDXS = _wi(HINT1_WORDS)

# Corkboard pools (14 Polaroid cards from Final Hint 2138698716211257439)
CORK_EXACT_11 = [
    "senior", "trophy", "duck", "alien", "horn", "key",
    "army", "menu", "cactus", "skate", "globe",
]
SHAKER_WORDS = [
    "bubble", "foam", "mix", "drink", "color", "magic", "party", "bar",
    "soap", "fox", "liquid", "drop", "water", "napkin", "cover", "cloth",
    "spray", "mixed", "mixture", "soda", "spirit", "toast", "club", "glass",
    "follow", "hard", "okay", "start",
]
PINEAPPLE_WORDS = ["fruit", "apple", "sweet", "yellow", "mango", "juice", "fresh", "food"]
SOMBRERO_WORDS = ["hat", "sun", "festival", "party", "holiday", "dance", "sunny"]
GLOBE_WORDS = ["globe", "world", "earth", "planet", "orbit"]
SKATE_WORDS = ["skate", "board"]
TROPHY_WORDS = ["trophy", "cup", "prize"]

# Count-encoded pools for missing puzzle.jpg badge slots {2,7,8,10,11} (R6-B)
COUNT_SLOT_POOLS = {
    2: ["duck", "clock", "dice", "key", "cactus", "wine", "hat", "coffee", "cup", "shoe", "two", "pair", "double", "twin"],
    7: ["seven", "army", "number", "circle", "note", "book", "color", "mix", "bubble", "foam"],
    8: ["eight", "dice", "token", "fruit", "parrot", "senior", "menu", "horn", "alien", "globe"],
    10: ["army", "soldier", "bulb", "light", "clock", "ten", "hat", "lamp", "party"],
    11: ["dice", "cactus", "book", "key", "horn", "menu", "senior", "skate"],
}

# Wider semantic badge pools (R6-C), including 36 NEW Badge-6 words disjoint from R5's 5
BADGE6_NEW_36 = [
    "laptop", "system", "screen", "monitor", "power", "memory", "program", "digital",
    "engine", "unit", "core", "network", "desk", "drive", "panel", "gadget",
    "plug", "wire", "cable", "black", "base", "stand", "cube", "robot",
    "code", "electric", "office", "metal", "switch", "frame", "input", "output",
    "logic", "work", "alien", "scissors",
]
WIDER_BADGES = {
    1: ["parrot", "bird", "wing", "wall", "bright", "blue", "yellow", "orange", "color",
        "fly", "pet", "animal", "speak", "talk", "jungle", "art", "frame", "lamp", "light", "vivid", "wild", "voice", "call"],
    3: ["leaf", "guitar", "palm", "tree", "flower", "green", "stem", "nature", "jungle",
        "forest", "wood", "music", "song", "play", "sound", "rhythm", "melody", "concert", "acoustic", "note", "garden", "bamboo", "grass"],
    4: ["panda", "leg", "foot", "couch", "cushion", "animal", "sleep", "dream", "lazy",
        "tired", "black", "cute", "giant", "zoo", "chair", "lounge", "calm", "soft", "warm", "relax", "comfort"],
    5: ["book", "page", "fruit", "wood", "paper", "story", "novel", "library", "write",
        "horse", "flight", "fly", "airport", "apple", "sweet", "yellow", "food", "learn", "school", "author", "letter", "text", "desk", "globe"],
    6: BADGE6_NEW_36,
    9: ["sock", "shoe", "duck", "wing", "foot", "walk", "step", "run", "wear",
        "pair", "cloth", "cotton", "blue", "floor", "toe", "fabric", "dress", "color"],
    12: ["trophy", "cup", "prize", "gold", "soldier", "army", "win", "winner", "champion",
         "medal", "first", "best", "hero", "glory", "success", "reward", "battle", "team",
         "victory", "pride", "weapon", "gun", "rifle", "helmet", "tank", "camp", "guard", "patrol"],
}

# Rebus / Compound words (R6-D1)
REBUS_COMPOUND_WORDS = [
    "sunset", "laptop", "artwork", "cupboard", "airport", "party", "suspect",
    "discover", "network", "midnight", "welcome", "awesome", "income", "mushroom",
    "drop", "water", "napkin", "cover", "cloth", "hidden", "bubble", "foam",
    "soap", "mix", "fox", "escape", "chase", "crime", "puzzle", "unlock", "secret", "mystery",
]

# Word-length buckets for D2 badge-as-length
LEN_BUCKETS = {
    3: ["key", "cup", "hat", "pig", "ice", "can", "rug", "box", "art", "fox", "fly", "win", "sun", "man"],
    4: ["duck", "army", "menu", "horn", "leaf", "book", "sock", "shoe", "coin", "dice", "lamp", "desk",
        "wine", "ball", "fish", "bird", "wing", "wall", "tree", "palm", "gold", "wood", "hard", "okay"],
    5: ["panda", "tower", "alien", "globe", "skate", "clock", "alarm", "horse", "apple", "fruit", "lemon",
        "pizza", "chair", "paper", "glass", "glove", "prize", "start", "water", "magic", "party", "color", "drink", "cover", "cloth"],
    6: ["senior", "parrot", "trophy", "cactus", "guitar", "banana", "laptop", "follow", "bubble", "napkin",
        "sunset", "coffee", "magnet", "ribbon", "orange", "yellow", "monkey", "donkey"],
}

# Monitor Banner & 17.8K index words (R6-E)
BANNER_WORDS = ["follow", "hard", "okay", "start", "will", "duck"]
IDX_178K_WORDS = ["acquire", "across", "abstract", "absurd", "bike", "bind", "biology", "bird", "taxi", "teach", "team"]

# Scene 3-6 extra words
SCENE_EXTRA_WORDS = [
    "parrot", "panda", "book", "leaf", "guitar", "sock", "tower",
    "glove", "shoe", "traffic", "sunset", "city", "roof",
    "follow", "hard", "okay", "start", "fox", "bubble", "foam", "mix",
    "drop", "water", "napkin", "cover", "cloth", "hidden", "hat", "fruit",
]

# Official coordinates in puzzle.jpg for R6-G spatial orderings (cat excluded)
R6_SPATIAL_COORDS = {
    "duck": (1119, 853),        # Duck A
    "senior": (485, 987),       # Hint 1
    "menu": (270, 1145),        # Hint 1
    "army": (95, 990),          # Hint 1
    "horn": (965, 1186),        # Hint 1
    "alien": (516, 686),        # Emerged under desk (CAM 02)
    "globe": (1180, 740),       # Stolen from bookshelf (CAM 02)
    "trophy": (156, 817),       # Badge 12 / Corkboard 2
    "key": (530, 920),          # Floor / Corkboard 6
    "cactus": (970, 890),       # Floor / Corkboard 11
    "skate": (1160, 1200),      # Floor / Corkboard 12
    "hat": (760, 845),          # Sombrero / Corkboard 10
    "fruit": (1195, 785),       # Pineapple / Corkboard 8
    "bubble": (640, 640),       # Center / Video
    "foam": (640, 640),
    "mix": (640, 640),
    "fox": (640, 640),
    "follow": (640, 480),       # Monitor X profile
    "hard": (640, 445),         # Monitor banner
    "okay": (640, 460),         # Monitor banner
    "parrot": (1161, 448),      # Badge 1
    "panda": (46, 655),         # Badge 4
    "book": (1223, 769),        # Badge 5
    "leaf": (281, 593),         # Badge 3
    "guitar": (340, 660),       # Near Badge 3
    "tower": (516, 686),        # Badge 6
    "laptop": (516, 686),       # Badge 6 alt
    "sock": (1067, 943),        # Badge 9
    "shoe": (1067, 900),        # Near Badge 9
    "glove": (390, 750),        # Floor / Scene 5 UFO
    "traffic": (355, 1135),     # Cone / Scene 5 UFO
    "drop": (270, 1145),        # Menu cover Scene 4
    "water": (270, 1145),
    "napkin": (1180, 740),      # Covering globe Scene 4
}

# Verify every single configured word exists in BIP39 English wordlist at import time!
_ALL_CHECK_WORDS = (
    HINT1_WORDS + CORK_EXACT_11 + SHAKER_WORDS + PINEAPPLE_WORDS + SOMBRERO_WORDS
    + GLOBE_WORDS + SKATE_WORDS + TROPHY_WORDS
    + [w for ws in COUNT_SLOT_POOLS.values() for w in ws]
    + [w for ws in WIDER_BADGES.values() for w in ws]
    + REBUS_COMPOUND_WORDS
    + [w for ws in LEN_BUCKETS.values() for w in ws]
    + BANNER_WORDS + IDX_178K_WORDS + SCENE_EXTRA_WORDS
    + list(R6_SPATIAL_COORDS.keys())
)
for _w in _ALL_CHECK_WORDS:
    assert _w in WIDX, f"Not in BIP39 wordlist: {_w}"

# Reading orders for 12 numbered slots (1..12)
CORK_ORDERS = {
    "asc": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    "rot_duck3": [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2],
    "duck_front_asc": [3, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    "step7_3": [3, 10, 5, 12, 7, 2, 9, 4, 11, 6, 1, 8],
    "step7_1": [1, 8, 3, 10, 5, 12, 7, 2, 9, 4, 11, 6],
    "step5_3": [3, 8, 1, 6, 11, 4, 9, 2, 7, 12, 5, 10],
    "step5_1": [1, 6, 11, 4, 9, 2, 7, 12, 5, 10, 3, 8],
    "rev": [12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1],
    "duck_rev": [3, 2, 1, 12, 11, 10, 9, 8, 7, 6, 5, 4],
    "odd_then_even": [1, 3, 5, 7, 9, 11, 2, 4, 6, 8, 10, 12],
    "duck_odd_even": [3, 5, 7, 9, 11, 1, 2, 4, 6, 8, 10, 12],
    "even_then_odd": [2, 4, 6, 8, 10, 12, 1, 3, 5, 7, 9, 11],
}
CORK_ORDERS_CORE = [
    CORK_ORDERS["asc"],
    CORK_ORDERS["rot_duck3"],
    CORK_ORDERS["duck_front_asc"],
    CORK_ORDERS["step7_3"],
    CORK_ORDERS["step7_1"],
    CORK_ORDERS["step5_3"],
]

# Precompute BIP39 words by length and by initial letter for R6-D
WORDS_BY_LEN = {}
WORDS_BY_INIT = {}
for _i, _w in enumerate(WORDLIST):
    WORDS_BY_LEN.setdefault(len(_w), set()).add(_i)
    WORDS_BY_INIT.setdefault(_w[0], set()).add(_i)


# ---------------------------------------------------------------------------
# Emission & deduplication helpers (with optional Tier-B capture sink)
# ---------------------------------------------------------------------------


def _emit_idxs(idxs, seen_entropies, stats, tier_b_sink=None, tier_b_cap=0):
    stats["raw"] += 1
    ent = entropy_if_valid_12(idxs)
    if ent is not None:
        stats["valid"] += 1
        if ent not in seen_entropies:
            seen_entropies.add(ent)
            stats["unique"] += 1
            phrase = idxs_to_phrase(idxs)
            if tier_b_sink is not None and len(tier_b_sink) < tier_b_cap:
                tier_b_sink.append((phrase, ent))
            return phrase
    return None


def _emit_ent_tuple(ent, idxs, seen_entropies, stats, tier_b_sink=None, tier_b_cap=0):
    stats["valid"] += 1
    if ent not in seen_entropies:
        seen_entropies.add(ent)
        stats["unique"] += 1
        phrase = idxs_to_phrase(idxs)
        if tier_b_sink is not None and len(tier_b_sink) < tier_b_cap:
            tier_b_sink.append((phrase, ent))
        return phrase
    return None


def _product_from_slots(slot_idx_lists, order, seen_entropies, stats, tier_b_sink=None, tier_b_cap=0):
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
                phrase = idxs_to_phrase(idxs)
                if tier_b_sink is not None and len(tier_b_sink) < tier_b_cap:
                    tier_b_sink.append((phrase, ent))
                yield phrase


def _rotate_to_idx(idxs, target_idx):
    if target_idx in idxs:
        pos = idxs.index(target_idx)
        if pos != 0:
            return idxs[pos:] + idxs[:pos]
    return None


def _emit_single_moves_and_swaps(idxs, seen_entropies, stats, tier_b_sink=None, tier_b_cap=0):
    """Emit all C(12,2)=66 pairwise swaps and all 12*11 single-element moves of a 12-tuple."""
    arr = list(idxs)
    for i in range(12):
        for j in range(i + 1, 12):
            arr[i], arr[j] = arr[j], arr[i]
            p = _emit_idxs(tuple(arr), seen_entropies, stats, tier_b_sink, tier_b_cap)
            if p:
                yield p
            arr[i], arr[j] = arr[j], arr[i]
    for i in range(12):
        val = arr[i]
        rem = arr[:i] + arr[i + 1:]
        for j in range(12):
            if j == i:
                continue
            cand = tuple(rem[:j] + [val] + rem[j:])
            p = _emit_idxs(cand, seen_entropies, stats, tier_b_sink, tier_b_cap)
            if p:
                yield p


def _emit_all_rotations(idxs, seen_entropies, stats, tier_b_sink=None, tier_b_cap=0):
    """Emit all 12 forward and 12 reversed cyclic rotations of a 12-tuple."""
    for base in (idxs, idxs[::-1]):
        for k in range(12):
            tup = base[k:] + base[:k]
            p = _emit_idxs(tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
            if p:
                yield p


# ---------------------------------------------------------------------------
# Prior-round & Stage-0 probe zero-repeat preloaders
# ---------------------------------------------------------------------------


def collect_round4_entropies(seen_entropies):
    """Add exact valid 12-word BIP39 entropies tested in analyze/round4_tweet_hint.py."""
    by_initial = {}
    for w in WORDLIST:
        by_initial.setdefault(w[0], []).append(w)
    # Family B from round4_tweet_hint.py
    first_per_letter = [by_initial[chr(97 + i)][0] for i in range(12)]
    cand_lists = [first_per_letter, first_per_letter[::-1]]
    rule_r = {1: "parrot", 2: "coin", 3: "guitar", 4: "panda", 5: "book", 6: "tower", 9: "sock", 12: "trophy"}
    for include_coin2 in (False, True):
        fixed = dict(rule_r)
        if not include_coin2:
            fixed.pop(2)
        slots = [fixed[n] if n in fixed else by_initial[chr(96 + n)][0] for n in range(1, 13)]
        cand_lists.append(slots)
        cand_lists.append(slots[::-1])
    # Family A from data/tweet-hint.md if present
    th_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "tweet-hint.md")
    if os.path.exists(th_path):
        try:
            import round4_tweet_hint as r4
            raw = open(th_path).read()
            m = re.search(r"```\n(.*?)\n```", raw, re.S)
            if m:
                tokens = [t.strip() for line in m.group(1).strip().splitlines() for t in line.split("/") if t.strip()]
                decoded_tokens = [next(iter(r4.classify(t).values())) for t in tokens]
                tweet_words = re.findall(r"[A-Za-z]+", " ".join(decoded_tokens))
                bip_words = [w.lower() for w in tweet_words if w.lower() in WIDX]
                for seq in (bip_words, bip_words[::-1]):
                    for i in range(max(0, len(seq) - 11)):
                        cand_lists.append(seq[i:i + 12])
        except Exception:
            pass
    added = 0
    for words in cand_lists:
        if len(words) == 12 and all(w in WIDX for w in words):
            ent = entropy_if_valid_12([WIDX[w] for w in words])
            if ent is not None and ent not in seen_entropies:
                seen_entropies.add(ent)
                added += 1
    return added


def collect_stage0_probe_entropies(seen_entropies, capture_list=None, capture_cap=20000):
    """Reconstruct exact Stage-0 sanity probes (r6_s0_cork_direct & r6_s0_hint1_badges)
    so Tier A skips them (zero repeat on R5's 21 modes) and Tier B2 sweeps a high-conviction
    slice ONLY on the 21 NEW Round-6 modes.
    """
    added = 0
    # 1. r6_s0_cork_direct core (matching Stage-0 §3)
    s0_cork_slots = {
        1: _wi(["senior"]),
        2: _wi(["trophy", "cup", "prize"]),
        3: _wi(["duck"]),
        4: _wi(["alien"]),
        5: _wi(["horn"]),
        6: _wi(["key"]),
        7: _wi(["army", "bubble", "foam", "mix", "drink", "color", "magic", "party"]),
        8: _wi(["fruit", "apple", "sweet", "yellow"]),
        9: _wi(["menu"]),
        10: _wi(["hat", "sun", "festival"]),
        11: _wi(["cactus"]),
        12: _wi(["skate", "globe", "world", "earth", "planet"]),
    }
    s0_orders = [
        CORK_ORDERS["asc"], CORK_ORDERS["rot_duck3"], CORK_ORDERS["step7_1"],
        CORK_ORDERS["step7_3"], CORK_ORDERS["step5_3"], CORK_ORDERS["step5_1"],
        CORK_ORDERS["rev"], CORK_ORDERS["duck_rev"],
        [2, 5, 3, 7, 11, 9, 8, 6, 4, 12, 1, 10],  # row_order
    ]
    for order in s0_orders:
        pos_lists = [s0_cork_slots[s] for s in order]
        for idxs in itertools.product(*pos_lists):
            ent = entropy_if_valid_12(idxs)
            if ent is not None and ent not in seen_entropies:
                seen_entropies.add(ent)
                added += 1
                if capture_list is not None and len(capture_list) < capture_cap:
                    capture_list.append((idxs_to_phrase(idxs), ent))

    # 2. r6_s0_hint1_badges core (R1a + Direct + R3 with primary R5 badges + Hint1 + duck)
    duck_i = WIDX["duck"]
    h4 = HINT1_IDXS
    h5 = h4 + [duck_i]
    pc35 = _wi(["tower", "case", "machine", "box", "device"] + BADGE6_NEW_36[:30])
    # R1a: w1=duck, 8=parrot, {2,7,10,11}=perm(h4)
    for b6 in pc35:
        for perm in itertools.permutations(h4):
            idxs = (
                duck_i, perm[0], WIDX["leaf"], WIDX["panda"], WIDX["book"],
                b6, perm[1], WIDX["parrot"], WIDX["sock"], perm[2], perm[3], WIDX["trophy"],
            )
            ent = entropy_if_valid_12(idxs)
            if ent is not None and ent not in seen_entropies:
                seen_entropies.add(ent)
                added += 1
                if capture_list is not None and len(capture_list) < capture_cap:
                    capture_list.append((idxs_to_phrase(idxs), ent))
    # Direct: {2,7,8,10,11}=perm(h5), ASC + rot_duck
    for b6 in pc35[:10]:
        for perm in itertools.permutations(h5):
            idxs = (
                WIDX["parrot"], perm[0], WIDX["leaf"], WIDX["panda"], WIDX["book"],
                b6, perm[1], perm[2], WIDX["sock"], perm[3], perm[4], WIDX["trophy"],
            )
            for tup in (idxs, _rotate_to_idx(idxs, duck_i)):
                if tup is None:
                    continue
                ent = entropy_if_valid_12(tup)
                if ent is not None and ent not in seen_entropies:
                    seen_entropies.add(ent)
                    added += 1
                    if capture_list is not None and len(capture_list) < capture_cap:
                        capture_list.append((idxs_to_phrase(tup), ent))
    return added


def preload_prior_entropies(skip_r5=False):
    """Build exact 16-byte entropy exclusion set across Phase 5, R3, R4, R5, and Stage 0.
    Also captures high-conviction prior anchors (R5_R1a, R5_R7, Stage-0 probes) for Tier B2
    (21 NEW Round-6 modes ONLY -> zero repeated (phrase, path) pairs).
    """
    t0 = time.time()
    seen = set()
    tier_b2_prior = []
    if not skip_r5:
        for name, fn, _ in r5.FAMILY_SPECS:
            st = {"raw": 0, "valid": 0, "unique": 0}
            cap_this = 5000 if name in ("r5_R1a_relocate", "r5_R7_canonical_leaf") else 0
            taken = 0
            for phrase in fn(seen, st):
                if taken < cap_this:
                    ent = phrase_to_entropy(phrase)
                    if ent is not None:
                        tier_b2_prior.append((phrase, ent))
                        taken += 1
    collect_round4_entropies(seen)
    s0_added = collect_stage0_probe_entropies(seen, capture_list=tier_b2_prior, capture_cap=len(tier_b2_prior) + 15000)
    dt = time.time() - t0
    return seen, tier_b2_prior, s0_added, dt


# ---------------------------------------------------------------------------
# Family R6-A: Corkboard 14-Choose-12 Resolutions, Odd/Even Perms & 1+7=8
# ---------------------------------------------------------------------------


def gen_R6_A_corkboard(seen_entropies, stats, tier_b_sink=None, tier_b_cap=16000):
    """Highest-priority family: Corkboard 14->12 resolutions, 6-odd-fixed x 6! even perms,
    Corkboard 1+7=8 slot relocation & index-arith, and Video-Scene story chronology.
    """
    duck_i = WIDX["duck"]
    senior_i = WIDX["senior"]
    trophy_i = WIDX["trophy"]
    alien_i = WIDX["alien"]
    horn_i = WIDX["horn"]
    key_i = WIDX["key"]
    army_i = WIDX["army"]
    menu_i = WIDX["menu"]
    cactus_i = WIDX["cactus"]
    skate_i = WIDX["skate"]
    globe_i = WIDX["globe"]

    shaker_i = _wi(SHAKER_WORDS)
    globe_i_list = _wi(GLOBE_WORDS)
    skate_i_list = _wi(SKATE_WORDS)
    hat_i_list = _wi(SOMBRERO_WORDS)
    fruit_i_list = _wi(PINEAPPLE_WORDS)
    trophy_i_list = _wi(TROPHY_WORDS)

    # --- A1a: Drop pineapple & sombrero, keep ALL 11 exact BIP39 cards + W12 from shaker/banner ---
    # Assign {globe, W12} into vacated {8, 10} (both ways) AND {skate, globe} swaps into {8,10,12}
    base_11 = {
        1: [senior_i], 2: trophy_i_list[:2], 3: [duck_i], 4: [alien_i],
        5: [horn_i], 6: [key_i], 7: [army_i], 9: [menu_i], 11: [cactus_i],
    }
    a1a_configs = [
        {**base_11, 8: globe_i_list, 10: shaker_i, 12: skate_i_list},
        {**base_11, 8: shaker_i, 10: globe_i_list, 12: skate_i_list},
        {**base_11, 8: skate_i_list, 10: shaker_i, 12: globe_i_list},
        {**base_11, 8: shaker_i, 10: skate_i_list, 12: globe_i_list},
    ]
    for cfg in a1a_configs:
        for order in CORK_ORDERS.values():
            yield from _product_from_slots(cfg, order, seen_entropies, stats, tier_b_sink, tier_b_cap)

    # Physical 2x7 corkboard orders: ALL C(14, 12) = 91 drop-2 subsets of the 14 Polaroid cards!
    # Top row: (trophy, horn, duck, army, cactus, menu, pineapple)
    # Bot row: (key, alien, skate, senior, sombrero, globe, shaker)
    cards_14_alts = [
        ("trophy", [trophy_i]),
        ("horn", [horn_i]),
        ("duck", [duck_i]),
        ("army", [army_i]),
        ("cactus", [cactus_i]),
        ("menu", [menu_i]),
        ("pineapple", _wi(["fruit", "apple"])),
        ("key", [key_i]),
        ("alien", [alien_i]),
        ("skate", [skate_i]),
        ("senior", [senior_i]),
        ("sombrero", _wi(["hat", "party"])),
        ("globe", [globe_i]),
        ("shaker", _wi(["bubble", "mix", "foam", "follow"])),
    ]
    for drop_a, drop_b in itertools.combinations(range(14), 2):
        # Never drop any of the 5 author-confirmed/duck cards (horn=1, duck=2, army=3, menu=5, senior=10)
        if drop_a in (1, 2, 3, 5, 10) or drop_b in (1, 2, 3, 5, 10):
            continue
        kept_top = [cards_14_alts[i][1] for i in range(7) if i not in (drop_a, drop_b)]
        kept_bot = [cards_14_alts[i][1] for i in range(7, 14) if i not in (drop_a, drop_b)]
        for top_vals in itertools.product(*kept_top):
            for bot_vals in itertools.product(*kept_bot):
                tl = list(top_vals)
                bl = list(bot_vals)
                # Interleaved column order
                inter_tb, inter_bt = [], []
                for k in range(max(len(tl), len(bl))):
                    if k < len(tl):
                        inter_tb.append(tl[k])
                    if k < len(bl):
                        inter_tb.append(bl[k])
                    if k < len(bl):
                        inter_bt.append(bl[k])
                    if k < len(tl):
                        inter_bt.append(tl[k])
                for seq in (
                    tuple(tl + bl),
                    tuple(bl + tl),
                    tuple(tl + bl[::-1]),
                    tuple(bl + tl[::-1]),
                    tuple(inter_tb),
                    tuple(inter_bt),
                ):
                    for tup in (seq, _rotate_to_idx(seq, duck_i)):
                        if tup is None:
                            continue
                        p = _emit_idxs(tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
                        if p:
                            yield p

    # Extended shaker-pool physical 2x7 + pushpin-color orders (dropping pineapple & sombrero)
    for w_sh in shaker_i:
        top6 = [trophy_i, horn_i, duck_i, army_i, cactus_i, menu_i]
        bot6 = [key_i, alien_i, skate_i, senior_i, globe_i, w_sh]
        phys_seqs = [
            tuple(top6 + bot6),
            tuple(bot6 + top6),
            tuple(top6 + bot6[::-1]),
            tuple([x for pair in zip(top6, bot6) for x in pair]),
            tuple([x for pair in zip(bot6, top6) for x in pair]),
            # Pushpin color groups: Red(duck,menu,globe) Blue(trophy,army,skate) Yellow(senior,horn,key,cactus,shaker) Green(alien)
            (duck_i, menu_i, globe_i, trophy_i, army_i, skate_i, senior_i, horn_i, key_i, cactus_i, w_sh, alien_i),
            (duck_i, menu_i, globe_i, alien_i, trophy_i, army_i, skate_i, senior_i, horn_i, key_i, cactus_i, w_sh),
        ]
        for seq in phys_seqs:
            for tup in (seq, _rotate_to_idx(seq, duck_i)):
                if tup is None:
                    continue
                p = _emit_idxs(tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # Exact 1-slot 2048-word unrestricted completion on the 11 exact BIP39 corkboard words!
    # Put globe in {8, 10} (and skate/globe swapped), leave the other slot open -> ALL 2048 words!
    core11_maps = [
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: globe_i, 9: menu_i, 10: -1, 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: -1, 9: menu_i, 10: globe_i, 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: skate_i, 9: menu_i, 10: -1, 11: cactus_i, 12: globe_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: -1, 9: menu_i, 10: skate_i, 11: cactus_i, 12: globe_i},
        # Also keep hat at 10, leave 8 open (or fruit at 8, leave 10 open)
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: -1, 9: menu_i, 10: WIDX["hat"], 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: -1, 9: menu_i, 10: WIDX["hat"], 11: cactus_i, 12: globe_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: WIDX["fruit"], 9: menu_i, 10: -1, 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: WIDX["fruit"], 9: menu_i, 10: -1, 11: cactus_i, 12: globe_i},
    ]
    for cmap in core11_maps:
        for order in CORK_ORDERS.values():
            arr = [cmap[s] for s in order]
            mpos = arr.index(-1)
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr, mpos):
                p = _emit_ent_tuple(ent, full, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # --- A1b: Drop pineapple & shaker, keep sombrero->hat + BOTH skate & globe (and pineapple-kept dual) ---
    a1b_configs = [
        {**base_11, 8: globe_i_list, 10: hat_i_list, 12: skate_i_list},
        {**base_11, 8: skate_i_list, 10: hat_i_list, 12: globe_i_list},
        {**base_11, 8: hat_i_list, 10: globe_i_list, 12: skate_i_list},
        {**base_11, 8: fruit_i_list, 10: globe_i_list, 12: skate_i_list},
        {**base_11, 8: fruit_i_list, 10: skate_i_list, 12: globe_i_list},
    ]
    for cfg in a1b_configs:
        for order in CORK_ORDERS.values():
            yield from _product_from_slots(cfg, order, seen_entropies, stats, tier_b_sink, tier_b_cap)

    # Single-transposition (all 66 swaps), all 132 single-element moves, all 24 cyclic rotations,
    # AND exhaustive 12-slot 2048-word unrestricted completion around top Corkboard cores!
    primary_a1_cores = [
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: globe_i, 9: menu_i, 10: WIDX["hat"], 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: skate_i, 9: menu_i, 10: WIDX["hat"], 11: cactus_i, 12: globe_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: globe_i, 9: menu_i, 10: WIDX["follow"], 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: globe_i, 9: menu_i, 10: WIDX["bubble"], 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: globe_i, 9: menu_i, 10: WIDX["mix"], 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: WIDX["fruit"], 9: menu_i, 10: globe_i, 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: WIDX["fruit"], 9: menu_i, 10: WIDX["hat"], 11: cactus_i, 12: skate_i},
        {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: WIDX["hard"], 9: menu_i, 10: WIDX["okay"], 11: cactus_i, 12: WIDX["follow"]},
        {1: duck_i, 2: trophy_i, 3: globe_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: senior_i, 9: menu_i, 10: WIDX["hat"], 11: cactus_i, 12: skate_i},
        {1: duck_i, 2: trophy_i, 3: senior_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: globe_i, 9: menu_i, 10: WIDX["hat"], 11: cactus_i, 12: skate_i},
    ]
    for cmap in primary_a1_cores:
        # All 24 forward/backward cyclic rotations + zigzag orders
        asc_tup = tuple(cmap[s] for s in CORK_ORDERS["asc"])
        yield from _emit_all_rotations(asc_tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
        for zz in (
            [1, 12, 2, 11, 3, 10, 4, 9, 5, 8, 6, 7],
            [1, 7, 2, 8, 3, 9, 4, 10, 5, 11, 6, 12],
            [3, 9, 4, 10, 5, 11, 6, 12, 1, 7, 2, 8],
        ):
            p = _emit_idxs(tuple(cmap[s] for s in zz), seen_entropies, stats, tier_b_sink, tier_b_cap)
            if p:
                yield p
        for order in CORK_ORDERS_CORE[:5]:
            base_tup = tuple(cmap[s] for s in order)
            yield from _emit_single_moves_and_swaps(base_tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
            # Exhaustive 12-slot 2048-word unrestricted completion across ALL 12 positions!
            arr = list(base_tup)
            for mpos in range(12):
                stats["raw"] += 2048
                for ent, full in complete_slot_indices(arr, mpos):
                    p = _emit_ent_tuple(ent, full, seen_entropies, stats)
                    if p:
                        yield p

    # --- A1c: Fix ALL 6 ODD Corkboard slots {1:senior, 3:duck, 5:horn, 7:army, 9:menu, 11:cactus}
    #          x ALL 6! = 720 permutations of even slots {2,4,6,8,10,12},
    #          PLUS fix ONLY the 5 author-confirmed slots {1:senior, 3:duck, 5:horn, 7:army, 9:menu}
    #          x ALL 7! = 5,040 permutations of {trophy, alien, key, cactus, skate, globe, W12}! ---
    w12_even_pool = _wi([
        "hat", "fruit", "bubble", "foam", "mix", "drink", "color", "magic",
        "party", "bar", "soap", "fox", "liquid", "drop", "water", "napkin",
        "cover", "cloth", "hidden", "follow", "hard", "okay", "start",
        "parrot", "panda", "book", "leaf", "sock", "tower", "glove", "shoe", "sunset",
    ])
    even_fixed5 = (trophy_i, alien_i, key_i, skate_i, globe_i)
    odd_orders = [CORK_ORDERS["asc"], CORK_ORDERS["rot_duck3"], CORK_ORDERS["duck_front_asc"], CORK_ORDERS["step7_3"]]
    for w12 in w12_even_pool:
        even6 = even_fixed5 + (w12,)
        for perm in itertools.permutations(even6):
            smap = {
                1: senior_i, 2: perm[0], 3: duck_i, 4: perm[1],
                5: horn_i, 6: perm[2], 7: army_i, 8: perm[3],
                9: menu_i, 10: perm[4], 11: cactus_i, 12: perm[5],
            }
            for order in odd_orders:
                tup = tuple(smap[s] for s in order)
                p = _emit_idxs(tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # 5 author-confirmed fixed ({1:senior, 3:duck, 5:horn, 7:army, 9:menu}) x 7! = 5,040 perms of remaining 7
    w12_7fact_pool = _wi([
        "hat", "fruit", "follow", "bubble", "mix", "foam", "fox", "hard",
        "okay", "napkin", "drop", "parrot", "panda", "book", "leaf", "sock",
    ])
    rem7_base = (trophy_i, alien_i, key_i, cactus_i, skate_i, globe_i)
    for w12 in w12_7fact_pool:
        for perm in itertools.permutations(rem7_base + (w12,)):
            # 1) Corkboard asc, rot_duck3, duck_front_asc
            asc_t = (
                senior_i, perm[0], duck_i, perm[1], horn_i, perm[2],
                army_i, perm[3], menu_i, perm[4], perm[5], perm[6],
            )
            rot_t = asc_t[2:] + asc_t[:2]
            front_t = (duck_i, senior_i, perm[0], perm[1], horn_i, perm[2], army_i, perm[3], menu_i, perm[4], perm[5], perm[6])
            for tup in (asc_t, rot_t, front_t):
                p = _emit_idxs(tup, seen_entropies, stats)
                if p:
                    yield p
            # 2) Relocated 1+7=8: w1=duck, 5=horn, 7=army, 8=senior, 9=menu, remaining 7 slots {2,3,4,6,10,11,12}
            rel_t = (
                duck_i, perm[0], perm[1], perm[2], horn_i, perm[3],
                army_i, senior_i, menu_i, perm[4], perm[5], perm[6],
            )
            p = _emit_idxs(rel_t, seen_entropies, stats)
            if p:
                yield p

    # Also drop any 1 of {trophy, alien, key, skate, globe} and fill vacated {8,10,dropped} from Scene 3-6
    refill_scene = _wi(SCENE_EXTRA_WORDS[:18])
    drop_slots = (2, 4, 6, 12)
    base_12_ref = {
        1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i,
        7: army_i, 8: globe_i, 9: menu_i, 10: WIDX["hat"], 11: cactus_i, 12: skate_i,
    }
    for dslot in drop_slots:
        cfg = {s: [v] for s, v in base_12_ref.items()}
        cfg[dslot] = refill_scene
        cfg[10] = _wi(["hat", "follow", "hard", "okay", "bubble", "mix", "foam", "globe", "fruit"])
        for order in CORK_ORDERS_CORE[:4]:
            yield from _product_from_slots(cfg, order, seen_entropies, stats)

    # --- A2: Corkboard 1 + 7 = 8 relocation (w1=duck, senior(1)->8 replacing pineapple!) & shifts ---
    slot3_fill = _wi([
        "globe", "skate", "hat", "follow", "hard", "okay", "leaf", "guitar",
        "bubble", "foam", "mix", "fox", "drop", "water", "napkin", "fruit",
        "alien", "parrot", "panda", "book", "tower", "sock", "glove", "shoe", "sunset",
    ])
    slot10_fill = _wi(["hat", "globe", "skate", "follow", "hard", "okay", "bubble", "foam", "mix", "fox", "fruit", "napkin", "drop", "water"])
    # Relocate senior(1)->8, w1=duck, sweep slot 3 x slot 10 x {12: skate/globe}
    reloc_cfg = {
        1: [duck_i], 2: trophy_i_list[:2], 3: slot3_fill, 4: [alien_i],
        5: [horn_i], 6: [key_i], 7: [army_i], 8: [senior_i],
        9: [menu_i], 10: slot10_fill, 11: [cactus_i], 12: [skate_i, globe_i],
    }
    for order in (CORK_ORDERS["asc"], CORK_ORDERS["step7_1"], CORK_ORDERS["step5_1"]):
        yield from _product_from_slots(reloc_cfg, order, seen_entropies, stats, tier_b_sink, tier_b_cap)

    # Unrestricted 2048-word completion on slot 3 OR slot 10 of w1=duck, senior(1)->8!
    for w10 in _wi(["hat", "globe", "follow", "bubble", "mix", "hard", "okay", "fruit"]):
        for w12 in (skate_i, globe_i):
            arr = [duck_i, trophy_i, -1, alien_i, horn_i, key_i, army_i, senior_i, menu_i, w10, cactus_i, w12]
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr, 2):
                p = _emit_ent_tuple(ent, full, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p
    for w3 in _wi(["globe", "leaf", "guitar", "follow", "bubble", "mix", "hat", "parrot"]):
        for w12 in (skate_i, globe_i):
            arr = [duck_i, trophy_i, w3, alien_i, horn_i, key_i, army_i, senior_i, menu_i, -1, cactus_i, w12]
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr, 9):
                p = _emit_ent_tuple(ent, full, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # Swap 1<->3 (w1=duck, w3=senior) with all 2048 completions at slot 8 & slot 10
    for w_other in _wi(["hat", "globe", "skate", "follow", "bubble", "mix", "fruit", "hard", "okay"]):
        for w12 in (skate_i, globe_i):
            # Slot 8 open
            arr8 = [duck_i, trophy_i, senior_i, alien_i, horn_i, key_i, army_i, -1, menu_i, w_other, cactus_i, w12]
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr8, 7):
                p = _emit_ent_tuple(ent, full, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p
            # Slot 10 open
            arr10 = [duck_i, trophy_i, senior_i, alien_i, horn_i, key_i, army_i, w_other, menu_i, -1, cactus_i, w12]
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr10, 9):
                p = _emit_ent_tuple(ent, full, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # Global +7 / -7 mod 12 shift of ALL 12 corkboard tags
    for shift in (7, -7):
        shifted = {}
        for orig_s, vals in {
            1: [senior_i], 2: [trophy_i], 3: [duck_i], 4: [alien_i], 5: [horn_i], 6: [key_i],
            7: [army_i], 8: [globe_i, WIDX["fruit"], WIDX["bubble"], WIDX["follow"]],
            9: [menu_i], 10: [WIDX["hat"], globe_i, WIDX["follow"], WIDX["mix"]],
            11: [cactus_i], 12: [skate_i, globe_i],
        }.items():
            ns = ((orig_s + shift - 1) % 12) + 1
            shifted[ns] = vals
        for idxs in itertools.product(*(shifted[s] for s in range(1, 13))):
            for tup in (idxs, _rotate_to_idx(idxs, duck_i)):
                if tup is None:
                    continue
                p = _emit_idxs(tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # Corkboard idx(w8) = (idx(w1) + idx(w7) + off) % 2048
    n_wl = len(WORDLIST)
    w1_arith = _wi(["duck", "senior", "start", "follow"])
    w7_arith = _wi(["army", "horn", "menu", "key", "cactus", "alien", "globe", "bubble", "mix", "follow", "okay", "skate", "hat"])
    for w1 in w1_arith:
        for w7 in w7_arith:
            for off in (0, 1):
                w8 = (w1 + w7 + off) % n_wl
                cfg = {
                    1: [w1], 2: [trophy_i], 3: [senior_i if w1 == duck_i else duck_i], 4: [alien_i],
                    5: [horn_i], 6: [key_i], 7: [w7], 8: [w8],
                    9: [menu_i], 10: _wi(["hat", "globe", "follow", "army", "bubble", "mix"]),
                    11: [cactus_i], 12: [skate_i, globe_i, WIDX["follow"]],
                }
                yield from _product_from_slots(cfg, CORK_ORDERS["asc"], seen_entropies, stats)

    # --- A3: Video-Scene Chronology & Story Orders (Scene 1 -> 6) + 11->12th completion ---
    # Scene 1: duck | Scene 3: senior, horn, parrot, army | Scene 4: alien, menu, drop/water, globe, napkin/cover, fox, bubble/foam/mix
    # Scene 5: skate, glove, shoe, key, traffic, hat, sunset/city | Scene 6: hard, okay, follow
    story_slots_11 = [
        _wi(["duck"]),
        _wi(["senior", "trophy", "panda"]),
        _wi(["horn", "senior", "parrot"]),
        _wi(["army", "horn", "parrot"]),
        _wi(["alien", "menu"]),
        _wi(["menu", "alien", "drop", "water"]),
        _wi(["globe", "napkin", "cover", "fox"]),
        _wi(["bubble", "foam", "mix", "fox", "globe"]),
        _wi(["skate", "key", "cactus"]),
        _wi(["key", "glove", "hat", "cactus", "skate"]),
        _wi(["hat", "sunset", "hard", "okay", "cactus", "trophy"]),
    ]
    # Sample high-signal distinct-word 11-word story prefixes -> ALL 128 valid 12th words!
    s3_choices = [("senior", "horn", "army"), ("senior", "horn", "parrot"), ("trophy", "senior", "horn")]
    s4_choices = [
        ("alien", "menu", "globe", "bubble"),
        ("alien", "menu", "globe", "mix"),
        ("alien", "menu", "globe", "fox"),
        ("alien", "menu", "drop", "globe"),
        ("alien", "menu", "napkin", "globe"),
        ("menu", "alien", "globe", "foam"),
    ]
    s5_choices = [
        ("skate", "key", "hat"),
        ("skate", "cactus", "key"),
        ("key", "cactus", "skate"),
        ("skate", "glove", "hat"),
        ("cactus", "key", "hat"),
        ("skate", "key", "sunset"),
        ("trophy", "cactus", "skate"),
        ("key", "hat", "hard"),
    ]
    story_p11_seen = set()
    for s3 in s3_choices:
        for s4 in s4_choices:
            for s5 in s5_choices:
                p11 = tuple(WIDX[w] for w in ("duck",) + s3 + s4 + s5)
                if p11 in story_p11_seen:
                    continue
                story_p11_seen.add(p11)
                stats["raw"] += 2048
                for ent, i12 in complete_12th_indices(p11):
                    p = _emit_ent_tuple(ent, p11 + (i12,), seen_entropies, stats, tier_b_sink, tier_b_cap)
                    if p:
                        yield p
                # Also explicit Scene-6 tail words with army/trophy/cactus swapped in
                for tail in _wi(["follow", "okay", "hard", "globe", "skate", "trophy", "cactus"]):
                    p = _emit_idxs(p11 + (tail,), seen_entropies, stats, tier_b_sink, tier_b_cap)
                    if p:
                        yield p


# ---------------------------------------------------------------------------
# Family R6-B: Count-Encoded Slots {2,7,8,10,11} & Duplicate-Word Hypotheses
# ---------------------------------------------------------------------------


def gen_R6_B_counts_dups(seen_entropies, stats, tier_b_sink=None, tier_b_cap=5000):
    """B1: Count-mapped {2,7,8,10,11} requiring >=2 confirmed Hint-1/CCTV words.
    B2: Explicit duplicate-word hypotheses (2x duck/cactus/key/clock/hat/wine, w8==w1/w7).
    """
    duck_i = WIDX["duck"]
    confirm_set = set(HINT1_IDXS) | {WIDX["alien"], WIDX["globe"]}

    c2 = _wi(COUNT_SLOT_POOLS[2])
    c7 = _wi(COUNT_SLOT_POOLS[7])
    c8 = _wi(COUNT_SLOT_POOLS[8])
    c10 = _wi(COUNT_SLOT_POOLS[10])
    c11 = _wi(COUNT_SLOT_POOLS[11])

    # --- B1a: Count pools on puzzle.jpg 7-badge anchors (ASC, STEP7_1, STEP7_9, rot_duck) ---
    # Filter to tuples with >=2 words from {army, menu, senior, horn, alien, globe} -> disjoint from R5!
    badge_anchors = [
        {1: WIDX["parrot"], 3: WIDX["leaf"], 4: WIDX["panda"], 5: WIDX["book"], 6: WIDX["tower"], 9: WIDX["sock"], 12: WIDX["trophy"]},
        {1: WIDX["parrot"], 3: WIDX["guitar"], 4: WIDX["panda"], 5: WIDX["book"], 6: WIDX["tower"], 9: WIDX["sock"], 12: WIDX["trophy"]},
        {1: WIDX["parrot"], 3: WIDX["leaf"], 4: WIDX["panda"], 5: WIDX["book"], 6: WIDX["laptop"], 9: WIDX["sock"], 12: WIDX["trophy"]},
        {1: WIDX["parrot"], 3: WIDX["leaf"], 4: WIDX["panda"], 5: WIDX["globe"], 6: WIDX["alien"], 9: WIDX["sock"], 12: WIDX["trophy"]},
    ]
    orders_b = [r5.ORDER_ASC, r5.ORDER_STEP7_1, r5.ORDER_STEP7_9]
    for bmap in badge_anchors:
        for w2, w7, w8, w10, w11 in itertools.product(c2, c7, c8, c10, c11):
            hits = (
                (w2 in confirm_set) + (w7 in confirm_set) + (w8 in confirm_set)
                + (w10 in confirm_set) + (w11 in confirm_set)
            )
            if hits < 2:
                continue
            smap = {**bmap, 2: w2, 7: w7, 8: w8, 10: w10, 11: w11}
            for order in orders_b:
                tup = tuple(smap[s] for s in order)
                p = _emit_idxs(tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p
            # Also cyclic rotation starting at duck if duck present
            asc_tup = tuple(smap[s] for s in r5.ORDER_ASC)
            rot = _rotate_to_idx(asc_tup, duck_i)
            if rot is not None:
                p = _emit_idxs(rot, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # --- B1b: Count pools on R1a (w1=duck, 8=parrot, unknowns {2,7,10,11}) + R3 (-7 mod 12) ---
    for w3 in (WIDX["leaf"], WIDX["guitar"]):
        for w6 in (WIDX["tower"], WIDX["laptop"], WIDX["alien"]):
            for w2, w7, w10, w11 in itertools.product(c2, c7, c10, c11):
                if ((w7 in confirm_set) + (w10 in confirm_set) + (w11 in confirm_set)) < 2:
                    continue
                tup = (
                    duck_i, w2, w3, WIDX["panda"], WIDX["book"], w6,
                    w7, WIDX["parrot"], WIDX["sock"], w10, w11, WIDX["trophy"],
                )
                p = _emit_idxs(tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # --- B1c: Count pools on Corkboard {1,3,4,5,6,9,12} anchors! ---
    cork_7 = {
        1: [WIDX["senior"]], 3: [duck_i], 4: [WIDX["alien"]], 5: [WIDX["horn"]],
        6: [WIDX["key"]], 9: [WIDX["menu"]], 12: _wi(["skate", "globe", "trophy"]),
    }
    cork_b_slots = {**cork_7, 2: c2, 7: c7, 8: c8, 10: c10, 11: c11}
    for order in (CORK_ORDERS["asc"], CORK_ORDERS["rot_duck3"]):
        yield from _product_from_slots(cork_b_slots, order, seen_entropies, stats, tier_b_sink, tier_b_cap)

    # --- B2: Explicit duplicate-word hypotheses ---
    # B2a: Repeated duck / cactus / key / clock / hat / wine on Corkboard core
    cork_core = {
        1: WIDX["senior"], 2: WIDX["trophy"], 3: duck_i, 4: WIDX["alien"],
        5: WIDX["horn"], 6: WIDX["key"], 7: WIDX["army"], 8: WIDX["globe"],
        9: WIDX["menu"], 10: WIDX["hat"], 11: WIDX["cactus"], 12: WIDX["skate"],
    }
    dup_words = _wi(["duck", "cactus", "key", "clock", "hat", "wine", "senior", "army", "globe"])
    for dw in dup_words:
        # Place duplicate dw into any 1 or 2 slots among {1,2,3,7,8,9,10,12}
        for s1, s2 in itertools.combinations((1, 2, 3, 7, 8, 9, 10, 11, 12), 2):
            smap = dict(cork_core)
            smap[s1] = dw
            smap[s2] = dw
            for order in CORK_ORDERS_CORE[:4]:
                p = _emit_idxs(tuple(smap[s] for s in order), seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # B2b: 1+7=8 literal repetition (w8==w1, w8==w7, w1==w7==duck) on Corkboard & Badge+Hint1 anchors
    # Badge+Hint1 with duplicate duck in (1,2),(1,3),(1,9),(3,9),(1,8) and {2,7,8,10,11} from Hint1
    h4 = HINT1_IDXS
    for d_pair in ((1, 2), (1, 3), (1, 7), (1, 8), (1, 9), (3, 9), (7, 8)):
        for w6 in _wi(["tower", "laptop", "alien", "system", "monitor", "desk"]):
            base = {
                1: WIDX["parrot"], 3: WIDX["leaf"], 4: WIDX["panda"], 5: WIDX["book"],
                6: w6, 9: WIDX["sock"], 12: WIDX["trophy"],
            }
            for ds in d_pair:
                base[ds] = duck_i
            rem = [s for s in range(1, 13) if s not in base]
            if len(rem) == 4:
                for perm in itertools.permutations(h4):
                    smap = dict(base)
                    for s, v in zip(rem, perm):
                        smap[s] = v
                    p = _emit_idxs(tuple(smap[s] for s in r5.ORDER_ASC), seen_entropies, stats, tier_b_sink, tier_b_cap)
                    if p:
                        yield p
            elif len(rem) == 5:
                for extra in _wi(["globe", "alien", "key", "cactus", "follow", "hat", "skate"]):
                    for perm in itertools.permutations(h4 + [extra]):
                        smap = dict(base)
                        for s, v in zip(rem, perm):
                            smap[s] = v
                        p = _emit_idxs(tuple(smap[s] for s in r5.ORDER_ASC), seen_entropies, stats)
                        if p:
                            yield p

    # Corkboard w8 == w1 or w8 == w7 (1+7=8 literal copy) with 10/12 swept
    for w10 in _wi(["hat", "globe", "skate", "follow", "bubble", "mix", "fruit", "hard", "okay"]):
        for w12 in _wi(["skate", "globe", "trophy", "follow"]):
            for w8_src in (1, 7):
                smap = dict(cork_core)
                smap[10] = w10
                smap[12] = w12
                smap[8] = smap[w8_src]
                for order in CORK_ORDERS.values():
                    p = _emit_idxs(tuple(smap[s] for s in order), seen_entropies, stats, tier_b_sink, tier_b_cap)
                    if p:
                        yield p


# ---------------------------------------------------------------------------
# Family R6-C: Wider Semantic Badge Words (36 NEW Badge-6) + Hint-1 Anchors
# ---------------------------------------------------------------------------


def gen_R6_C_wider_badges(seen_entropies, stats, tier_b_sink=None, tier_b_cap=5000):
    """C1: Single-badge & dual-badge wider-semantic sweep with Hint-1 {army,menu,senior,horn}+duck.
    C2: CAM-02 CCTV model (Badge-6=alien, Badge-5=globe/world/earth/planet/fruit).
    C3: Exhaustive 1-badge 2048-word unrestricted completion at Badge 6 and each other badge slot.
    """
    duck_i = WIDX["duck"]
    h4 = HINT1_IDXS
    h5 = h4 + [duck_i]
    b6_new = _wi(BADGE6_NEW_36)
    wider_i = {s: _wi(ws) for s, ws in WIDER_BADGES.items()}
    prim = {s: WIDX[w] for s, w in r5.R5_PRIMARY.items()}

    # --- C1a: R1a (w1=duck, 8=b1, {2,7,10,11}=perm(h4)) x 36 NEW Badge-6 x top-3 alts on {1,3,4,5,9,12} ---
    # 24 perms x 36 b6 x (2*2*2*2*2 = 32 top-2 badge alts) = 27,648 raw (Wait: 24*36*32 = 27,648! Let's do top-2 on all 6 = 64 -> 55,296 raw!)
    for perm in itertools.permutations(h4):
        slots = {
            1: [duck_i],
            2: [perm[0]],
            3: wider_i[3][:2],
            4: wider_i[4][:2],
            5: wider_i[5][:2],
            6: b6_new,
            7: [perm[1]],
            8: wider_i[1][:2],
            9: wider_i[9][:2],
            10: [perm[2]],
            11: [perm[3]],
            12: wider_i[12][:2],
        }
        yield from _product_from_slots(slots, r5.ORDER_ASC, seen_entropies, stats, tier_b_sink, tier_b_cap)

    # --- C1b: R1a single-badge FULL wider semantic sweep x top-8 Badge-6 (disjoint from R5) ---
    top8_b6 = _wi(["tower", "laptop", "system", "screen", "monitor", "desk", "alien", "power"])
    for bslot in (1, 3, 4, 5, 9, 12):
        target_slot = 8 if bslot == 1 else bslot
        for perm in itertools.permutations(h4):
            slots = {
                1: [duck_i], 2: [perm[0]], 3: [prim[3]], 4: [prim[4]],
                5: [prim[5]], 6: top8_b6, 7: [perm[1]], 8: [prim[1]],
                9: [prim[9]], 10: [perm[2]], 11: [perm[3]], 12: [prim[12]],
            }
            slots[target_slot] = wider_i[bslot]
            yield from _product_from_slots(slots, r5.ORDER_ASC, seen_entropies, stats)

    # --- C1c: R3 (-7 mod 12: w1=duck, 1->6,3->8,4->9,5->10,6->11,9->2,12->5; unknowns {3,4,7,12}=perm(h4)) ---
    for perm in itertools.permutations(h4):
        slots = {
            1: [duck_i],
            2: wider_i[9][:2],
            3: [perm[0]],
            4: [perm[1]],
            5: wider_i[12][:2],
            6: wider_i[1][:2],
            7: [perm[2]],
            8: wider_i[3][:2],
            9: wider_i[4][:2],
            10: wider_i[5][:2],
            11: b6_new,
            12: [perm[3]],
        }
        yield from _product_from_slots(slots, r5.ORDER_ASC, seen_entropies, stats)

    # --- C1d: Direct {2,7,8,10,11}=perm(h5) x 36 NEW Badge-6 x top-2 on {3,9,12} (ASC + rot_duck) ---
    for perm in itertools.permutations(h5):
        slots = {
            1: [prim[1]], 2: [perm[0]], 3: wider_i[3][:2], 4: [prim[4]],
            5: [prim[5]], 6: b6_new, 7: [perm[1]], 8: [perm[2]],
            9: wider_i[9][:2], 10: [perm[3]], 11: [perm[4]], 12: wider_i[12][:2],
        }
        pos_lists = [slots[s] for s in r5.ORDER_ASC]
        for idxs in itertools.product(*pos_lists):
            p = _emit_idxs(idxs, seen_entropies, stats)
            if p:
                yield p
            rot = _rotate_to_idx(idxs, duck_i)
            if rot is not None:
                p2 = _emit_idxs(rot, seen_entropies, stats)
                if p2:
                    yield p2

    # --- C2: CAM-02 CCTV model — Badge-6=alien AND/OR Badge-5=globe/world/earth/planet/fruit ---
    b5_cctv = _wi(["globe", "world", "earth", "planet", "orbit", "fruit", "book"])
    b6_cctv = _wi(["alien", "tower", "laptop", "desk", "scissors"])
    # C2a: R1a with CAM-02 badges
    for perm in itertools.permutations(h4):
        slots = {
            1: [duck_i], 2: [perm[0]], 3: wider_i[3][:3], 4: wider_i[4][:2],
            5: b5_cctv, 6: b6_cctv, 7: [perm[1]], 8: wider_i[1][:3],
            9: wider_i[9][:3], 10: [perm[2]], 11: [perm[3]], 12: wider_i[12][:3],
        }
        yield from _product_from_slots(slots, r5.ORDER_ASC, seen_entropies, stats, tier_b_sink, tier_b_cap)
    # C2b: Direct (+ rot_duck + STEP7_1) with CAM-02 badges
    for perm in itertools.permutations(h5):
        slots = {
            1: [prim[1]], 2: [perm[0]], 3: wider_i[3][:2], 4: [prim[4]],
            5: b5_cctv[:5], 6: b6_cctv[:3], 7: [perm[1]], 8: [perm[2]],
            9: wider_i[9][:2], 10: [perm[3]], 11: [perm[4]], 12: wider_i[12][:2],
        }
        for idxs in itertools.product(*(slots[s] for s in r5.ORDER_ASC)):
            for tup in (idxs, _rotate_to_idx(idxs, duck_i)):
                if tup is None:
                    continue
                p = _emit_idxs(tup, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # --- C3: Exhaustive 1-badge 2048-word unrestricted completion on primary Badge+Hint1 anchors ---
    # 1. R1a: all 24 perms of h4, complete EVERY badge slot {3,4,5,6,8,9,12} across ALL 2048 words!
    #    24 * 7 = 168 prefixes x 2048 = 344,064 raw (~21,504 valid)!
    for perm in itertools.permutations(h4):
        arr = [
            duck_i, perm[0], prim[3], prim[4], prim[5], prim[6],
            perm[1], prim[1], prim[9], perm[2], perm[3], prim[12],
        ]
        for mpos in (2, 3, 4, 5, 7, 8, 11):
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr, mpos):
                p = _emit_ent_tuple(ent, full, seen_entropies, stats)
                if p:
                    yield p
        # Also with 3=guitar, complete badge 6 across all 2048 words
        arr_g = list(arr)
        arr_g[2] = WIDX["guitar"]
        stats["raw"] += 2048
        for ent, full in complete_slot_indices(arr_g, 5):
            p = _emit_ent_tuple(ent, full, seen_entropies, stats)
            if p:
                yield p

    # 2. R3 (-7 mod 12): all 24 perms of h4, complete shifted badge 6 (slot 11) + badge 5 (slot 10)
    for perm in itertools.permutations(h4):
        arr = [
            duck_i, prim[9], perm[0], perm[1], prim[12], prim[1],
            perm[2], prim[3], prim[4], prim[5], prim[6], perm[3],
        ]
        for mpos in (10, 9, 7, 5):
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr, mpos):
                p = _emit_ent_tuple(ent, full, seen_entropies, stats)
                if p:
                    yield p

    # 3. Direct (ASC + rot_duck): all 120 perms of h5, complete Badge 6 across ALL 2048 words!
    #    120 * 2 * 2048 = 491,520 raw (~30,720 valid)!
    for perm in itertools.permutations(h5):
        arr = [
            prim[1], perm[0], prim[3], prim[4], prim[5], prim[6],
            perm[1], perm[2], prim[9], perm[3], perm[4], prim[12],
        ]
        stats["raw"] += 2048
        for ent, full in complete_slot_indices(arr, 5):
            p = _emit_ent_tuple(ent, full, seen_entropies, stats)
            if p:
                yield p
        # Rotated to duck -> find where badge 6 (idx 5 before rotation) landed
        dpos = arr.index(duck_i)
        rot_arr = arr[dpos:] + arr[:dpos]
        b6_rot_pos = (5 - dpos) % 12
        stats["raw"] += 2048
        for ent, full in complete_slot_indices(rot_arr, b6_rot_pos):
            p = _emit_ent_tuple(ent, full, seen_entropies, stats)
            if p:
                yield p


# ---------------------------------------------------------------------------
# Family R6-D: Rebus, Compound-Word, Word-Length & Letter-Index Rules
# ---------------------------------------------------------------------------


def gen_R6_D_rebus_length_letter(seen_entropies, stats, tier_b_sink=None, tier_b_cap=4000):
    """D1: Verified BIP39 compound/rebus scene words injected into Corkboard & Badge+Hint1 anchors.
    D2: Word-length encoding (len(w1)+len(w7)==len(w8) & badge-digit-as-length).
    D3: Letter-index / acrostic / A1Z26 initial-letter sum from sticky notes & monitor banner.
    """
    duck_i = WIDX["duck"]
    senior_i = WIDX["senior"]
    trophy_i = WIDX["trophy"]
    alien_i = WIDX["alien"]
    horn_i = WIDX["horn"]
    key_i = WIDX["key"]
    army_i = WIDX["army"]
    menu_i = WIDX["menu"]
    cactus_i = WIDX["cactus"]
    skate_i = WIDX["skate"]
    globe_i = WIDX["globe"]
    rebus_i = _wi(REBUS_COMPOUND_WORDS)

    # --- D1: Compound & Rebus words replacing 1-2 uncertain slots in Corkboard & Badge+Hint1 ---
    cork_base = {
        1: [senior_i], 2: [trophy_i], 3: [duck_i], 4: [alien_i], 5: [horn_i], 6: [key_i],
        7: [army_i], 8: rebus_i, 9: [menu_i], 10: rebus_i, 11: [cactus_i], 12: [skate_i, globe_i],
    }
    for order in (CORK_ORDERS["asc"], CORK_ORDERS["rot_duck3"], CORK_ORDERS["duck_front_asc"], CORK_ORDERS["step7_3"]):
        yield from _product_from_slots(cork_base, order, seen_entropies, stats, tier_b_sink, tier_b_cap)

    # Replace 1 of {2,4,6,11,12} + slot 8/10 with rebus words on Corkboard (asc & rot_duck3)
    for rslot in (2, 4, 6, 11, 12):
        cfg = {
            1: [senior_i], 2: [trophy_i], 3: [duck_i], 4: [alien_i], 5: [horn_i], 6: [key_i],
            7: [army_i], 8: [globe_i, WIDX["drop"], WIDX["bubble"], WIDX["napkin"]],
            9: [menu_i], 10: [WIDX["hat"], globe_i, WIDX["follow"], WIDX["party"]],
            11: [cactus_i], 12: [skate_i, globe_i],
        }
        cfg[rslot] = rebus_i
        for order in (CORK_ORDERS["asc"], CORK_ORDERS["rot_duck3"]):
            yield from _product_from_slots(cfg, order, seen_entropies, stats)

    # Badge+Hint1 with rebus words on Badge 6 / Badge 5 / Slot 8
    h4 = HINT1_IDXS
    for perm in itertools.permutations(h4):
        slots = {
            1: [duck_i], 2: [perm[0]], 3: [WIDX["leaf"]], 4: [WIDX["panda"]],
            5: _wi(["book", "cupboard", "airport", "globe"]), 6: rebus_i,
            7: [perm[1]], 8: _wi(["parrot", "artwork", "sunset"]),
            9: [WIDX["sock"]], 10: [perm[2]], 11: [perm[3]], 12: [trophy_i],
        }
        yield from _product_from_slots(slots, r5.ORDER_ASC, seen_entropies, stats)

    # --- D2a: Exact length-sum rule len(w1) + len(w7) == len(w8) -> ALL matching BIP39 words at slot 8 ---
    w1_len_cands = _wi(["duck", "key", "hat", "fox", "cup", "bar", "mix", "sun", "hard", "okay", "army", "menu", "horn"])
    w7_len_cands = _wi(["army", "horn", "menu", "duck", "key", "hat", "mix", "fox", "bar", "foam", "drop", "alien", "globe", "skate", "start", "hard", "okay"])
    for w1 in w1_len_cands:
        l1 = len(WORDLIST[w1])
        for w7 in w7_len_cands:
            target_len = l1 + len(WORDLIST[w7])
            if target_len not in WORDS_BY_LEN:
                continue
            valid_len_set = WORDS_BY_LEN[target_len]
            # Anchor A: Corkboard with w1 at 1 (senior moved to 3 if w1!=senior), w7 at 7, slot 8 completed
            for w10, w12 in [(WIDX["hat"], skate_i), (globe_i, skate_i), (WIDX["follow"], globe_i), (WIDX["hat"], globe_i)]:
                w3 = senior_i if w1 != senior_i else duck_i
                arr = [w1, trophy_i, w3, alien_i, horn_i, key_i, w7, -1, menu_i, w10, cactus_i, w12]
                stats["raw"] += len(valid_len_set)
                for ent, full in complete_slot_indices(arr, 7):
                    if full[7] in valid_len_set:
                        p = _emit_ent_tuple(ent, full, seen_entropies, stats, tier_b_sink, tier_b_cap)
                        if p:
                            yield p
            # Anchor B: Badge+Hint1 with w1 at 1, w7 at 7, slot 8 completed
            rem_h = [x for x in (senior_i, army_i, menu_i, horn_i) if x not in (w1, w7)]
            if len(rem_h) >= 3:
                arr_b = [w1, rem_h[0], WIDX["leaf"], WIDX["panda"], WIDX["book"], WIDX["tower"], w7, -1, WIDX["sock"], rem_h[1], rem_h[2], trophy_i]
                stats["raw"] += len(valid_len_set)
                for ent, full in complete_slot_indices(arr_b, 7):
                    if full[7] in valid_len_set:
                        p = _emit_ent_tuple(ent, full, seen_entropies, stats)
                        if p:
                            yield p

    # --- D2b: Badge-digit as word-length filter (3->3-len, 4->4-len, 5->5-len, 6->6-len) ---
    # Anchored with confirmed {army, menu, senior, horn, duck}
    len_slots = {
        1: [duck_i],
        2: _wi(["senior", "menu", "horn", "army"]),
        3: _wi(LEN_BUCKETS[3][:8]),   # 3-letter words
        4: _wi(["menu", "horn", "army", "leaf", "book", "sock", "hard", "okay"]),  # 4-letter
        5: _wi(["panda", "alien", "globe", "skate", "tower", "fruit", "start"]),   # 5-letter
        6: _wi(["senior", "trophy", "cactus", "follow", "parrot", "laptop", "sunset"]),  # 6-letter
        7: [army_i],
        8: _wi(["parrot", "senior", "globe", "alien", "festival", "umbrella", "scissors"]),
        9: [menu_i],
        10: _wi(["hat", "army", "horn"]),
        11: [cactus_i],
        12: _wi(["trophy", "skate", "globe", "follow"]),
    }
    # Require all 4 Hint-1 words or >=3 present
    h4_set = set(h4)
    for idxs in itertools.product(*(len_slots[s] for s in range(1, 13))):
        if len(h4_set.intersection(idxs)) < 3:
            continue
        p = _emit_idxs(idxs, seen_entropies, stats)
        if p:
            yield p

    # --- D3: Letter-Index / Acrostic / A1Z26 initial-letter sum from sticky notes & banner ---
    # D3a: A1Z26(w1[0]) + A1Z26(w7[0]) mod 26 -> initial of w8 on Corkboard + Hint-1 anchors!
    for w1 in _wi(["duck", "senior", "start", "follow", "parrot"]):
        a1 = ord(WORDLIST[w1][0]) - 96
        for w7 in _wi(["army", "horn", "menu", "cactus", "key", "alien", "globe", "bubble", "mix", "follow", "okay"]):
            a7 = ord(WORDLIST[w7][0]) - 96
            a8 = ((a1 + a7 - 1) % 26) + 1
            ch8 = chr(96 + a8)
            valid_init_set = WORDS_BY_INIT.get(ch8, set())
            for w10, w12 in [(WIDX["hat"], skate_i), (globe_i, skate_i), (WIDX["follow"], globe_i), (WIDX["hat"], globe_i)]:
                w3 = senior_i if w1 != senior_i else duck_i
                arr = [w1, trophy_i, w3, alien_i, horn_i, key_i, w7, -1, menu_i, w10, cactus_i, w12]
                stats["raw"] += len(valid_init_set)
                for ent, full in complete_slot_indices(arr, 7):
                    if full[7] in valid_init_set:
                        p = _emit_ent_tuple(ent, full, seen_entropies, stats, tier_b_sink, tier_b_cap)
                        if p:
                            yield p

    # D3b: Sticky-note & banner letter-index extraction constraining slot 8 & slot 10 initials
    texts = [
        re.sub(r"[^a-z]", "", "start with the duck"),
        re.sub(r"[^a-z]", "", "not the cat"),
        re.sub(r"[^a-z]", "", "Its going to be hard but ill be okay".lower()),
        "".join(w[0] for w in "start with the duck not the cat its going to be hard but ill be okay".split()),
    ]
    for txt in texts:
        if len(txt) < 12:
            continue
        # Use txt[7] for slot 8 initial, txt[9] for slot 10 initial (0-based)
        i8_set = WORDS_BY_INIT.get(txt[7], set())
        i10_set = WORDS_BY_INIT.get(txt[9], set())
        # Fill slot 10 from i10_set scene/corkboard candidates (or first 30) and complete slot 8!
        c10_pool = [i for i in _wi(SCENE_EXTRA_WORDS + SHAKER_WORDS + PINEAPPLE_WORDS + SOMBRERO_WORDS + GLOBE_WORDS) if i in i10_set]
        if not c10_pool:
            c10_pool = sorted(i10_set)[:12]
        for w10 in c10_pool:
            for order in (CORK_ORDERS["asc"], CORK_ORDERS["rot_duck3"]):
                smap = {1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i, 7: army_i, 8: -1, 9: menu_i, 10: w10, 11: cactus_i, 12: skate_i}
                arr = [smap[s] for s in order]
                mpos = arr.index(-1)
                stats["raw"] += len(i8_set)
                for ent, full in complete_slot_indices(arr, mpos):
                    if full[mpos] in i8_set:
                        p = _emit_ent_tuple(ent, full, seen_entropies, stats)
                        if p:
                            yield p


# ---------------------------------------------------------------------------
# Family R6-E: Monitor Banner (follow, hard, okay, start, will, 17.8K) & 1+7=8
# ---------------------------------------------------------------------------


def gen_R6_E_banner_arith(seen_entropies, stats, tier_b_sink=None, tier_b_cap=10000):
    """E1: Inject follow, hard, okay, start, will into Corkboard & Badge+Hint1 anchors
    (highlighting follow at slot 12 per Scene 6 glowing orange ring!).
    E2: 17.8K index words & 1+7=8 BIP39 index arithmetic with Hint-1 + Corkboard anchors.
    """
    duck_i = WIDX["duck"]
    senior_i = WIDX["senior"]
    trophy_i = WIDX["trophy"]
    alien_i = WIDX["alien"]
    horn_i = WIDX["horn"]
    key_i = WIDX["key"]
    army_i = WIDX["army"]
    menu_i = WIDX["menu"]
    cactus_i = WIDX["cactus"]
    skate_i = WIDX["skate"]
    globe_i = WIDX["globe"]
    follow_i = WIDX["follow"]
    hard_i = WIDX["hard"]
    okay_i = WIDX["okay"]
    start_i = WIDX["start"]

    banner_i = _wi(BANNER_WORDS)
    idx178_i = _wi(IDX_178K_WORDS)

    # --- E1a: Corkboard with `follow` pinned at slot 12 (Scene 6 final scene!), slot 1, 8, or 10 ---
    # 1. follow at slot 12, sweep slots {8, 10} from {globe, skate, hat, fruit, hard, okay, start, bubble, mix, foam, fox}
    e1_fill = _wi(["globe", "skate", "hat", "fruit", "hard", "okay", "start", "will", "bubble", "foam", "mix", "fox", "trophy", "napkin", "drop"])
    for cfg in [
        # follow at 12
        {1: [senior_i], 2: [trophy_i, skate_i, globe_i], 3: [duck_i], 4: [alien_i], 5: [horn_i], 6: [key_i],
         7: [army_i], 8: e1_fill, 9: [menu_i], 10: e1_fill, 11: [cactus_i], 12: [follow_i]},
        # follow at 10, skate/globe at 8/12
        {1: [senior_i], 2: [trophy_i], 3: [duck_i], 4: [alien_i], 5: [horn_i], 6: [key_i],
         7: [army_i], 8: e1_fill, 9: [menu_i], 10: [follow_i], 11: [cactus_i], 12: [skate_i, globe_i, hard_i, okay_i]},
        # follow at 8
        {1: [senior_i], 2: [trophy_i], 3: [duck_i], 4: [alien_i], 5: [horn_i], 6: [key_i],
         7: [army_i], 8: [follow_i], 9: [menu_i], 10: e1_fill, 11: [cactus_i], 12: [skate_i, globe_i, hard_i, okay_i]},
        # hard + okay + follow together on Corkboard!
        {1: [senior_i, start_i], 2: [trophy_i, hard_i], 3: [duck_i], 4: [alien_i], 5: [horn_i], 6: [key_i],
         7: [army_i], 8: [hard_i, globe_i, okay_i], 9: [menu_i], 10: [okay_i, hard_i, globe_i, skate_i],
         11: [cactus_i], 12: [follow_i, skate_i, globe_i]},
    ]:
        for order in CORK_ORDERS_CORE:
            yield from _product_from_slots(cfg, order, seen_entropies, stats, tier_b_sink, tier_b_cap)

    # 2. Exact 11->12th unrestricted 2048-word completion with banner words {follow, hard, okay, start}
    #    injected into Corkboard (e.g., hard at 8, okay at 10, complete 12; or globe at 8, follow at 10, complete 12)
    banner_pairs = [
        (hard_i, okay_i), (okay_i, hard_i), (globe_i, follow_i), (follow_i, globe_i),
        (hard_i, follow_i), (okay_i, follow_i), (start_i, follow_i), (skate_i, follow_i),
        (WIDX["hat"], follow_i), (WIDX["fruit"], follow_i), (WIDX["bubble"], follow_i),
    ]
    for w8, w10 in banner_pairs:
        smap = {
            1: senior_i, 2: trophy_i, 3: duck_i, 4: alien_i, 5: horn_i, 6: key_i,
            7: army_i, 8: w8, 9: menu_i, 10: w10, 11: cactus_i, 12: -1,
        }
        for order in CORK_ORDERS.values():
            arr = [smap[s] for s in order]
            mpos = arr.index(-1)
            stats["raw"] += 2048
            for ent, full in complete_slot_indices(arr, mpos):
                p = _emit_ent_tuple(ent, full, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # --- E1b: Badge+Hint1 anchors with banner words {follow, hard, okay, start, will} ---
    # Test replacing 1 badge (esp badge 12=follow or badge 6=follow/hard/okay/start) across R1a & R3
    h4 = HINT1_IDXS
    prim = {s: WIDX[w] for s, w in r5.R5_PRIMARY.items()}
    for perm in itertools.permutations(h4):
        # R1a with banner word in slot 12 or slot 6 or slot 8
        for cfg in [
            {1: [duck_i], 2: [perm[0]], 3: [prim[3]], 4: [prim[4]], 5: [prim[5], globe_i],
             6: [prim[6], alien_i, WIDX["laptop"]], 7: [perm[1]], 8: [prim[1], hard_i, okay_i],
             9: [prim[9]], 10: [perm[2]], 11: [perm[3]], 12: banner_i},
            {1: [duck_i], 2: [perm[0]], 3: [prim[3]], 4: [prim[4]], 5: [prim[5], globe_i],
             6: banner_i, 7: [perm[1]], 8: [prim[1]], 9: [prim[9]],
             10: [perm[2]], 11: [perm[3]], 12: [prim[12], follow_i]},
        ]:
            yield from _product_from_slots(cfg, r5.ORDER_ASC, seen_entropies, stats, tier_b_sink, tier_b_cap)

    # --- E1c: Pure Confirmed (duck, senior, army, menu, horn) + Banner (hard, okay, follow) + 4 Corkboard ---
    # Ordered by Corkboard tags + banner at end (Scene 6) or front (start, duck, ...)
    cork_4_pool = _wi(["alien", "globe", "trophy", "key", "cactus", "skate", "hat", "fruit", "bubble", "mix"])
    for c4 in itertools.combinations(cork_4_pool, 4):
        # Put duck first, then 4 confirmed + 4 corkboard in natural order, ending with hard, okay, follow!
        for seq_tail in [(hard_i, okay_i, follow_i), (okay_i, hard_i, follow_i), (follow_i, hard_i, okay_i)]:
            for mid in [
                (senior_i, horn_i, army_i, menu_i) + c4,
                (senior_i, c4[0], horn_i, c4[1], army_i, c4[2], menu_i, c4[3]),
                c4 + (senior_i, horn_i, army_i, menu_i),
                tuple(sorted((senior_i, horn_i, army_i, menu_i) + c4)),
            ]:
                p = _emit_idxs((duck_i,) + mid + seq_tail, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # --- E2a: 1+7=8 BIP39 index arithmetic with Hint-1 + Corkboard anchors ---
    # idx(w8) = (idx(w1) + idx(w7) + off) % 2048  AND  idx(w8) = (idx(w1) + 7 + off) % 2048
    n_wl = len(WORDLIST)
    w1_e2 = _wi(["duck", "senior", "start", "follow", "hard"])
    w7_e2 = _wi(["army", "horn", "menu", "cactus", "key", "alien", "globe", "follow", "okay", "bubble", "mix", "trophy", "skate", "hat"])
    for w1 in w1_e2:
        for w7 in w7_e2:
            for off in (0, 1):
                w8_sum = (w1 + w7 + off) % n_wl
                w8_p7 = (w1 + 7 + off) % n_wl
                for w8 in (w8_sum, w8_p7):
                    # Corkboard anchor
                    w3 = senior_i if w1 != senior_i else duck_i
                    cfg_c = {
                        1: [w1], 2: [trophy_i], 3: [w3], 4: [alien_i], 5: [horn_i], 6: [key_i],
                        7: [w7], 8: [w8], 9: [menu_i],
                        10: _wi(["hat", "globe", "follow", "okay", "hard", "army", "bubble", "mix"]),
                        11: [cactus_i], 12: _wi(["skate", "globe", "follow", "trophy"]),
                    }
                    yield from _product_from_slots(cfg_c, CORK_ORDERS["asc"], seen_entropies, stats, tier_b_sink, tier_b_cap)
                    # Badge+Hint1 anchor (for perms where w7 is in Hint1 or remaining 3 Hint1 fill {2,10,11})
                    rem = [x for x in h4 if x not in (w1, w7)]
                    if len(rem) == 3:
                        for perm in itertools.permutations(rem):
                            cfg_b = {
                                1: [w1], 2: [perm[0]], 3: [prim[3]], 4: [prim[4]],
                                5: [prim[5], globe_i], 6: [prim[6], alien_i, WIDX["laptop"]],
                                7: [w7], 8: [w8], 9: [prim[9]], 10: [perm[1]], 11: [perm[2]],
                                12: [prim[12], follow_i],
                            }
                            yield from _product_from_slots(cfg_b, r5.ORDER_ASC, seen_entropies, stats)

    # --- E2b: Literal 17.8K BIP39 index words slotted into {7, 8, 10, 11, 12} ---
    for tslot in (7, 8, 10, 11, 12):
        cfg = {
            1: [senior_i], 2: [trophy_i], 3: [duck_i], 4: [alien_i], 5: [horn_i], 6: [key_i],
            7: [army_i], 8: [globe_i, WIDX["fruit"], follow_i], 9: [menu_i],
            10: [WIDX["hat"], globe_i, follow_i], 11: [cactus_i], 12: [skate_i, globe_i, follow_i],
        }
        cfg[tslot] = idx178_i
        for order in CORK_ORDERS_CORE[:4]:
            yield from _product_from_slots(cfg, order, seen_entropies, stats, tier_b_sink, tier_b_cap)


# ---------------------------------------------------------------------------
# Family R6-G: Non-Numbered Orderings of the Official 12-Word Pool
# ---------------------------------------------------------------------------


def _spatial_orderings(words12, duck_xy):
    """Return 12 deterministic spatial orderings of a 12-word subset using puzzle.jpg coords."""
    items = [(w, R6_SPATIAL_COORDS[w][0], R6_SPATIAL_COORDS[w][1]) for w in words12]
    # Replace duck's coords with requested duck_xy (Duck A or Duck B)
    items = [(w, duck_xy[0], duck_xy[1]) if w == "duck" else (w, x, y) for w, x, y in items]
    d_idx = next((i for i, it in enumerate(items) if it[0] == "duck"), 0)

    out = []
    # 1-4: Y asc/desc, X asc/desc (both unrotated and rotated to duck)
    for key_fn in (lambda it: (it[2], it[1]), lambda it: (it[1], it[2])):
        for rev in (False, True):
            s = sorted(items, key=key_fn, reverse=rev)
            seq = tuple(WIDX[it[0]] for it in s)
            out.append(seq)
            rot = _rotate_to_idx(seq, WIDX["duck"])
            if rot is not None:
                out.append(rot)

    # 5-6: CW and CCW polar angle around (640, 640) starting at duck
    for cw in (True, False):
        s = sorted(items, key=lambda it: math.atan2(it[2] - 640.0, it[1] - 640.0), reverse=not cw)
        seq = tuple(WIDX[it[0]] for it in s)
        out.append(_rotate_to_idx(seq, WIDX["duck"]) or seq)

    # 7-8: Spiral inward (dist from center desc) & outward (dist asc), + duck-first
    for rev in (False, True):
        s = sorted(items, key=lambda it: (it[1] - 640.0) ** 2 + (it[2] - 640.0) ** 2, reverse=rev)
        seq = tuple(WIDX[it[0]] for it in s)
        out.append(seq)
        rot = _rotate_to_idx(seq, WIDX["duck"])
        if rot is not None:
            out.append(rot)

    # 9: Greedy nearest-neighbor chain starting from duck
    rem = list(range(len(items)))
    cur = d_idx
    rem.remove(cur)
    nn = [WIDX[items[cur][0]]]
    cx, cy = items[cur][1], items[cur][2]
    while rem:
        nxt = min(rem, key=lambda i: (items[i][1] - cx) ** 2 + (items[i][2] - cy) ** 2)
        rem.remove(nxt)
        nn.append(WIDX[items[nxt][0]])
        cx, cy = items[nxt][1], items[nxt][2]
    out.append(tuple(nn))
    return out


def gen_R6_G_unordered(seen_entropies, stats, tier_b_sink=None, tier_b_cap=5000):
    """G1: Spatial orders in puzzle.jpg across official 12-word pool subsets.
    G2: Intrinsic lexical/numeric orders (A->Z, Z->A, word-length asc/desc, +/- duck front-pin).
    G3: Exhaustive 11->12th unrestricted 2048-word completion on G1/G2 11-word candidates.
    """
    duck_i = WIDX["duck"]
    core5 = ["duck", "army", "menu", "senior", "horn"]
    # Ranked remaining official words (Corkboard + CCTV + Video + Banner + Room)
    pool17 = [
        "alien", "globe", "cactus", "key", "trophy", "skate",
        "hat", "fruit", "bubble", "foam", "mix", "fox",
        "follow", "hard", "okay", "parrot", "panda",
    ]
    pool13_spatial = pool17[:13]  # C(13,7) = 1,716 sets

    # --- G1: Spatial orders in puzzle.jpg across C(13,7) = 1,716 subsets (Duck A & Duck B) ---
    for comb7 in itertools.combinations(pool13_spatial, 7):
        words12 = core5 + list(comb7)
        for duck_xy in ((1119, 853), (847, 1097)):
            for seq in _spatial_orderings(words12, duck_xy):
                p = _emit_idxs(seq, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p

    # --- G2: Intrinsic lexical / BIP39-index / word-length orders across C(17,7) = 19,448 subsets ---
    for comb7 in itertools.combinations(pool17, 7):
        words12 = core5 + list(comb7)
        az = sorted(words12)
        za = az[::-1]
        no_duck_az = [w for w in az if w != "duck"]
        no_duck_za = no_duck_az[::-1]
        len_asc = sorted(words12, key=lambda w: (len(w), w))
        len_desc = sorted(words12, key=lambda w: (-len(w), w))
        no_duck_lasc = [w for w in len_asc if w != "duck"]
        no_duck_ldesc = [w for w in len_desc if w != "duck"]

        seqs = [
            az, za,
            ["duck"] + no_duck_az,
            ["duck"] + no_duck_za,
            len_asc, len_desc,
            ["duck"] + no_duck_lasc,
            ["duck"] + no_duck_ldesc,
        ]
        for seq in seqs:
            p = _emit_idxs(tuple(WIDX[w] for w in seq), seen_entropies, stats, tier_b_sink, tier_b_cap)
            if p:
                yield p

    # Also subsets WITHOUT duck (4 confirmed + 8 from top 13: C(13,8) = 1,287 x 4 lexical orders)
    for comb8 in itertools.combinations(pool13_spatial, 8):
        words12 = ["army", "menu", "senior", "horn"] + list(comb8)
        az = sorted(words12)
        for seq in (az, az[::-1], sorted(words12, key=lambda w: (len(w), w)), sorted(words12, key=lambda w: (-len(w), w))):
            p = _emit_idxs(tuple(WIDX[w] for w in seq), seen_entropies, stats)
            if p:
                yield p

    # Also explicitly test the exact 12-word set: 7 badged objects + 4 Hint-1 + duck (with key badge alts)
    # across ALL spatial orders (Duck A & B) and ALL 8 lexical/length orders!
    for b3, b5, b6, b9, b12 in itertools.product(
        ("leaf", "guitar"),
        ("book", "globe", "fruit"),
        ("tower", "laptop", "alien"),
        ("sock", "shoe"),
        ("trophy", "follow"),
    ):
        words12 = core5 + ["parrot", b3, "panda", b5, b6, b9, b12]
        if len(set(words12)) != 12:
            continue
        for duck_xy in ((1119, 853), (847, 1097)):
            for seq in _spatial_orderings(words12, duck_xy):
                p = _emit_idxs(seq, seen_entropies, stats, tier_b_sink, tier_b_cap)
                if p:
                    yield p
        az = sorted(words12)
        no_duck_az = [w for w in az if w != "duck"]
        for seq in (
            az, az[::-1], ["duck"] + no_duck_az, ["duck"] + no_duck_az[::-1],
            sorted(words12, key=lambda w: (len(w), w)),
            ["duck"] + sorted(no_duck_az, key=lambda w: (len(w), w)),
        ):
            p = _emit_idxs(tuple(WIDX[w] for w in seq), seen_entropies, stats, tier_b_sink, tier_b_cap)
            if p:
                yield p

    # --- G3: Exhaustive 11->12th unrestricted 2048-word completion on core G1/G2 11-word prefixes ---
    # C(9, 6) = 84 subsets of 6 from {alien, globe, cactus, key, trophy, skate, hat, fruit, follow}
    # x 7 orders (Y_asc, X_asc, CW_duckA, NN_duckA, duck+AZ, AZ, duck+len_asc) = ~588 prefixes x 128 valid (~75k valid)
    pool9 = ["alien", "globe", "cactus", "key", "trophy", "skate", "hat", "fruit", "follow"]
    seen_p11 = set()
    for comb6 in itertools.combinations(pool9, 6):
        w11 = core5 + list(comb6)
        items = [(w, R6_SPATIAL_COORDS[w][0], R6_SPATIAL_COORDS[w][1]) for w in w11]
        az = sorted(w11)
        no_duck_az = [w for w in az if w != "duck"]
        y_ord = [it[0] for it in sorted(items, key=lambda it: (it[2], it[1]))]
        x_ord = [it[0] for it in sorted(items, key=lambda it: (it[1], it[2]))]
        cw_ord = [it[0] for it in sorted(items, key=lambda it: math.atan2(it[2] - 640.0, it[1] - 640.0))]
        # Rotate cw_ord to duck
        dpos = cw_ord.index("duck")
        cw_rot = cw_ord[dpos:] + cw_ord[:dpos]
        # NN from Duck A
        rem = list(range(len(items)))
        cur = next(i for i, it in enumerate(items) if it[0] == "duck")
        rem.remove(cur)
        nn_ord = ["duck"]
        cx, cy = items[cur][1], items[cur][2]
        while rem:
            nxt = min(rem, key=lambda i: (items[i][1] - cx) ** 2 + (items[i][2] - cy) ** 2)
            rem.remove(nxt)
            nn_ord.append(items[nxt][0])
            cx, cy = items[nxt][1], items[nxt][2]

        for seq in (
            ["duck"] + no_duck_az,
            az,
            y_ord,
            x_ord,
            cw_rot,
            nn_ord,
            ["duck"] + sorted(no_duck_az, key=lambda w: (len(w), w)),
        ):
            p11 = tuple(WIDX[w] for w in seq)
            if p11 in seen_p11:
                continue
            seen_p11.add(p11)
            stats["raw"] += 2048
            for ent, i12 in complete_12th_indices(p11):
                p = _emit_ent_tuple(ent, p11 + (i12,), seen_entropies, stats)
                if p:
                    yield p


# Registry of Tier-A disjoint Stage-0 families: (name, gen_fn, tier_b1_cap, tier_b3_pp_cap)
FAMILY_SPECS = [
    ("R6-A_corkboard", gen_R6_A_corkboard, 22000, 8000),
    ("R6-E_banner_arith", gen_R6_E_banner_arith, 12000, 4000),
    ("R6-B_counts_dups", gen_R6_B_counts_dups, 5000, 1500),
    ("R6-C_wider_badges", gen_R6_C_wider_badges, 6000, 2000),
    ("R6-D_rebus_len_ltr", gen_R6_D_rebus_length_letter, 4000, 1500),
    ("R6-G_unordered", gen_R6_G_unordered, 6000, 2500),
]
FAMILY_MAP = {name: (fn, b1_cap, b3_cap) for name, fn, b1_cap, b3_cap in FAMILY_SPECS}


# ---------------------------------------------------------------------------
# Self-test: parity on ALL 42 modes, BIP39 checksum, PBKDF2 backend, disjointness
# ---------------------------------------------------------------------------


def self_test():
    """Verify BIP39 checksum/completion, PBKDF2 backend parity, §4.3 vectors,
    and fast shared-tree parity across ALL 42 modes (21 R5 + 21 NEW R6).
    """
    # 1. BIP39 4-bit checksum + 11->12th completion
    prefix = [WIDX["abandon"]] * 11
    c12 = complete_12th_indices(prefix)
    assert len(c12) == 128
    assert WIDX["about"] in {i12 for _, i12 in c12}
    vec_phrase = " ".join(["abandon"] * 11 + ["about"])
    vec_idxs = [WIDX[w] for w in vec_phrase.split()]
    vec_ent = entropy_if_valid_12(vec_idxs)
    assert vec_ent is not None and len(vec_ent) == 16
    assert MNEM.check(vec_phrase)

    # 2. Fast PBKDF2 backend exact parity vs Mnemonic.to_seed & hashlib on empty + non-empty passphrases
    for pp in ("", "inno_sol", "It's going to be hard, but i'll be okay."):
        salt = b"mnemonic" + pp.encode("utf-8")
        s_ref = MNEM.to_seed(vec_phrase, passphrase=pp)
        s_fast = _pbkdf2_sha512(vec_phrase.encode("utf-8"), salt)
        assert s_fast == s_ref, f"PBKDF2 parity mismatch for passphrase={pp!r}"

    # 3. Exact mode set partition & disjointness (3 Tier A + 18 R5 other + 21 R6 new = 42)
    assert set(TIER_A_MODES) & set(R5_OTHER_MODES) == set()
    assert set(r5.ALL_MODES) & set(R6_NEW_MODES) == set()
    assert set(TIER_A_MODES) | set(R5_OTHER_MODES) == set(r5.ALL_MODES)
    expected_total = 42 if HAS_COINCURVE else 38
    assert len(ALL_42_MODES) == expected_total, f"Expected {expected_total} modes, got {len(ALL_42_MODES)}"

    # 4. Assert exact pubkey match against ALL §4.3 NEW Round-6 test vectors AND 42 distinct pubkeys
    seed0 = _pbkdf2_sha512(vec_phrase.encode("utf-8"), b"mnemonic")
    pbytes = vec_phrase.encode("utf-8")
    all_pks = {}
    for mode in ALL_42_MODES:
        pk = derive_mode_pubkey_r6(vec_phrase, "", mode)
        all_pks[mode] = pk
        if mode in R6_NEW_TEST_VECTORS:
            assert pk == R6_NEW_TEST_VECTORS[mode], f"§4.3 vector mismatch on {mode}: {pk} != {R6_NEW_TEST_VECTORS[mode]}"
    assert len(set(all_pks.values())) == len(ALL_42_MODES), "Duplicate derived pubkey among 42 modes!"

    # 5. Assert fast tree parity for EVERY mode in its respective worker function
    for mode in TIER_A_MODES:
        tb = base58.b58decode(all_pks[mode])
        assert _check_tier_a_seed(seed0, tb) == mode, f"Tier-A fast miss on {mode}"
        assert _check_tier_b_remaining_39(seed0, pbytes, vec_ent, tb) is None, f"Tier-B rem39 overlapped Tier-A mode {mode}"
    for mode in TIER_B_REMAINING_MODES:
        tb = base58.b58decode(all_pks[mode])
        assert _check_tier_a_seed(seed0, tb) is None, f"Tier-A overlapped Tier-B mode {mode}"
        assert _check_tier_b_remaining_39(seed0, pbytes, vec_ent, tb) == mode, f"Tier-B rem39 fast miss on {mode}"
    for mode in R6_NEW_MODES:
        tb = base58.b58decode(all_pks[mode])
        assert _check_r6_new_21(seed0, pbytes, vec_ent, tb) == mode, f"Tier-B new21 fast miss on {mode}"
    for mode in r5.ALL_MODES:
        tb = base58.b58decode(all_pks[mode])
        assert _check_r6_new_21(seed0, pbytes, vec_ent, tb) is None, f"R6 new21 overlapped R5 mode {mode}"

    # 6. Passphrase parity check on non-empty passphrase
    pp_seed = _pbkdf2_sha512(pbytes, b"mnemonic" + b"follow")
    for mode in TIER_A_MODES:
        pp_pk = derive_mode_pubkey_r6(vec_phrase, "follow", mode)
        assert _check_tier_a_seed(pp_seed, base58.b58decode(pp_pk)) == mode

    # 7. Ensure real TARGET is not matched by test vector
    assert _check_tier_a_seed(seed0, TARGET_BYTES) is None
    assert _check_tier_b_remaining_39(seed0, pbytes, vec_ent, TARGET_BYTES) is None

    print(
        f"self-test OK ({PBKDF2_BACKEND} PBKDF2, {r5.ED25519_BACKEND} Ed25519): "
        f"BIP39 checksum/11->12th, all {len(ALL_42_MODES)}/{len(ALL_42_MODES)} distinct modes "
        f"(TierA={len(TIER_A_MODES)}, R5other={len(R5_OTHER_MODES)}, R6new={len(R6_NEW_MODES)}), "
        f"all §4.3 vectors, and zero-overlap tree parity verified.",
        flush=True,
    )


# ---------------------------------------------------------------------------
# Batched Pool runner with hard wall-clock deadline
# ---------------------------------------------------------------------------


def _batch_iter(gen, batch_size=128):
    buf = []
    for item in gen:
        buf.append(item)
        if len(buf) >= batch_size:
            yield buf
            buf = []
    if buf:
        yield buf


def _make_pool(workers, kind, passphrases):
    ctx = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else mp.get_context()
    return ctx.Pool(workers, initializer=_worker_init, initargs=(kind, passphrases, TARGET_BYTES))


def _confirm_match(found):
    phrase, pp, mode = found
    confirm_pk = derive_mode_pubkey_r6(phrase, pp, mode)
    ok = confirm_pk == TARGET
    print("MATCH FOUND", flush=True)
    print(f"mode: {mode}  passphrase: {pp!r}  confirmed: {ok}  pubkey: {confirm_pk}", flush=True)
    if not ok:
        raise RuntimeError(f"Reference confirmation failed: {confirm_pk} != {TARGET}")


def _run_pooled_stream(pool, item_iter, workers, deadline, batch_size=128):
    checked = 0
    found = None
    timed_out = False
    pending = []
    max_inflight = workers * 4
    for batch in _batch_iter(item_iter, batch_size=batch_size):
        if time.time() >= deadline:
            timed_out = True
            break
        pending.append((len(batch), pool.apply_async(_worker_run_batch, (batch,))))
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
    return found, checked, timed_out


# ---------------------------------------------------------------------------
# Main two-tier orchestrator
# ---------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser(description="Round-6 Stage-1 two-tier BIP39 Solana verification sweep")
    ap.add_argument("--self-test", action="store_true", help="run all 42-mode vector & parity checks and exit")
    ap.add_argument("--dry-run", action="store_true", help="count raw/valid/unique/Tier-B phrases without PBKDF2")
    ap.add_argument("--tier", default="all", choices=["all", "a", "b"], help="which tiers to execute")
    ap.add_argument("--family", default="all", choices=["all"] + [n for n, _, _, _ in FAMILY_SPECS])
    ap.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1))
    ap.add_argument("--max-seconds", type=float, default=280.0, help="hard wall-clock cap (default 280s)")
    ap.add_argument("--skip-prior-preload", action="store_true", help="skip R5 entropy preload (faster dry debugging)")
    ap.add_argument("--pp-limit", type=int, default=21000, help="max stratified phrases for Tier B3 19-passphrase sweep")
    args = ap.parse_args()

    if not HAS_COINCURVE:
        print("WARN: coincurve not installed; skipping 4 bip32:* modes.", file=sys.stderr, flush=True)

    self_test()
    if args.self_test:
        return

    t_start = time.time()
    deadline = t_start + args.max_seconds

    selected = FAMILY_SPECS if args.family == "all" else [(args.family, *FAMILY_MAP[args.family])]

    print(
        f"target={TARGET} tier={args.tier} tierA_modes={len(TIER_A_MODES)} "
        f"tierB_rem_modes={len(TIER_B_REMAINING_MODES)} r6_new_modes={len(R6_NEW_MODES)} "
        f"nonempty_pp={len(R6_PASSPHRASES_NONEMPTY)} workers={args.workers} "
        f"max_seconds={args.max_seconds:.0f}s",
        flush=True,
    )

    # Preload prior entropies for exact zero-repeat guarantee
    seen_entropies, tier_b2_prior, s0_added, dt_pre = preload_prior_entropies(skip_r5=args.skip_prior_preload)
    print(
        f"[preload_prior      ] excluded={len(seen_entropies):,d} prior entropies "
        f"(incl. stage0={s0_added:,d}), captured_B2_prior={len(tier_b2_prior):,d} in {dt_pre:.2f}s",
        flush=True,
    )

    tier_b1_pool = []  # (phrase, ent16) from high-conviction new Round-6 families
    tier_b3_pool = []  # stratified top phrases across ALL 6 families + Stage-0 probes for 19 passphrases
    tot_raw = tot_valid = tot_a_checked = tot_a_derivs = 0
    tot_b1_checked = tot_b1_derivs = 0
    tot_b2_checked = tot_b2_derivs = 0
    tot_b3_checked = tot_b3_derivs = 0

    # -----------------------------------------------------------------------
    # TIER A: Bulk 3-mode sweep over disjoint Stage-0 families R6-A..R6-G
    # -----------------------------------------------------------------------
    if args.tier in ("all", "a"):
        print("=== TIER A (Bulk: 3 primary Solana paths, passphrase='') ===", flush=True)
        if args.dry_run:
            for name, fn, b1_cap, b3_cap in selected:
                t0 = time.time()
                stats = {"raw": 0, "valid": 0, "unique": 0}
                fam_b = []
                for _ in fn(seen_entropies, stats, tier_b_sink=fam_b, tier_b_cap=b1_cap):
                    pass
                tier_b1_pool.extend(fam_b)
                tier_b3_pool.extend(p for p, _ in fam_b[:b3_cap])
                dt = time.time() - t0
                derivs = stats["unique"] * len(TIER_A_MODES)
                tot_raw += stats["raw"]
                tot_valid += stats["valid"]
                tot_a_checked += stats["unique"]
                tot_a_derivs += derivs
                print(
                    f"[DRY {name:19s}] raw={stats['raw']:9,d} valid={stats['valid']:7,d} "
                    f"unique={stats['unique']:7,d} B1_cap={len(fam_b):6,d} B3_cap={min(len(fam_b), b3_cap):5,d} "
                    f"derivs={derivs:9,d} ({dt:.2f}s)",
                    flush=True,
                )
        else:
            # Reserve time for Tier B when running --tier all
            tier_a_deadline = t_start + (args.max_seconds * 0.55 if args.tier == "all" else args.max_seconds)
            pool_a = _make_pool(args.workers, "tier_a", [""])
            terminated = False
            try:
                for name, fn, b1_cap, b3_cap in selected:
                    if time.time() >= tier_a_deadline:
                        print(f"[{name:19s}] SKIPPED Tier A (time budget reserved for Tier B)", flush=True)
                        continue
                    t0 = time.time()
                    stats = {"raw": 0, "valid": 0, "unique": 0}
                    fam_b = []
                    found, checked, timed_out = _run_pooled_stream(
                        pool_a,
                        fn(seen_entropies, stats, tier_b_sink=fam_b, tier_b_cap=b1_cap),
                        args.workers,
                        tier_a_deadline,
                        batch_size=128,
                    )
                    tier_b1_pool.extend(fam_b)
                    tier_b3_pool.extend(p for p, _ in fam_b[:b3_cap])
                    dt = time.time() - t0
                    derivs = checked * len(TIER_A_MODES)
                    tot_raw += stats["raw"]
                    tot_valid += stats["valid"]
                    tot_a_checked += checked
                    tot_a_derivs += derivs
                    status = "MATCH" if found else ("BUDGET_CAP" if timed_out else "no match")
                    print(
                        f"[{name:19s}] raw={stats['raw']:9,d} valid={stats['valid']:7,d} "
                        f"unique_chk={checked:7,d} x {len(TIER_A_MODES)}m = {derivs:9,d} derivs "
                        f"(B1={len(fam_b):5,d}, B3={min(len(fam_b), b3_cap):4,d}) in {dt:5.1f}s ({status})",
                        flush=True,
                    )
                    if found is not None:
                        pool_a.terminate()
                        terminated = True
                        _confirm_match(found)
                        return
                    if timed_out:
                        pool_a.terminate()
                        terminated = True
                        break
            finally:
                if not terminated:
                    pool_a.close()
                pool_a.join()
    else:
        # --tier b only: generate Tier-B1/B3 candidate slice quickly without running Tier A PBKDF2
        for name, fn, b1_cap, b3_cap in selected:
            stats = {"raw": 0, "valid": 0, "unique": 0}
            fam_b = []
            for _ in fn(seen_entropies, stats, tier_b_sink=fam_b, tier_b_cap=b1_cap):
                if len(fam_b) >= b1_cap:
                    break
            tier_b1_pool.extend(fam_b)
            tier_b3_pool.extend(p for p, _ in fam_b[:b3_cap])

    # -----------------------------------------------------------------------
    # TIER B: Deep 42-mode alt derivations + R6-F prior 21-new-modes + 19 passphrases
    # -----------------------------------------------------------------------
    if args.tier in ("all", "b"):
        print("=== TIER B (Deep: 39 remaining modes + R6-F prior 21-new-modes + 19 passphrases) ===", flush=True)

        # Deduplicate tier_b1_pool by ent16 (already unique across families, belt-and-suspenders)
        b1_seen = set()
        b1_items = []
        for phrase, ent in tier_b1_pool:
            if ent not in b1_seen:
                b1_seen.add(ent)
                b1_items.append((phrase, ent))

        b2_seen = set()
        b2_items = []
        for phrase, ent in tier_b2_prior:
            if ent not in b2_seen:
                b2_seen.add(ent)
                b2_items.append((phrase, ent))

        # Stratified top phrases across ALL 6 new Round-6 families + Stage-0 Corkboard/Hint1 probes!
        # (Stage-0 probes only ran with passphrase="" so non-empty passphrases are 100% zero-repeat!)
        s0_tail = [p for p, _ in b2_items[-s0_added:]] if s0_added > 0 else []
        b3_seen_p = set()
        b3_phrases = []
        for p in tier_b3_pool + s0_tail:
            if p not in b3_seen_p:
                b3_seen_p.add(p)
                b3_phrases.append(p)
                if len(b3_phrases) >= args.pp_limit:
                    break

        if args.dry_run:
            d_b1 = len(b1_items) * len(TIER_B_REMAINING_MODES)
            d_b2 = len(b2_items) * len(R6_NEW_MODES)
            d_b3 = len(b3_phrases) * len(R6_PASSPHRASES_NONEMPTY) * len(TIER_A_MODES)
            print(f"[DRY TierB1_rem39  ] unique={len(b1_items):7,d} x {len(TIER_B_REMAINING_MODES)}m = {d_b1:10,d} derivs", flush=True)
            print(f"[DRY TierB2_prior21] unique={len(b2_items):7,d} x {len(R6_NEW_MODES)}m = {d_b2:10,d} derivs", flush=True)
            print(
                f"[DRY TierB3_19pp   ] unique={len(b3_phrases):7,d} x {len(R6_PASSPHRASES_NONEMPTY)}pp "
                f"x {len(TIER_A_MODES)}m = {d_b3:10,d} derivs",
                flush=True,
            )
            dt_all = time.time() - t_start
            print(
                f"DRY TOTAL: raw={tot_raw:,d} valid={tot_valid:,d} tierA_unique={tot_a_checked:,d} "
                f"planned_derivs={tot_a_derivs + d_b1 + d_b2 + d_b3:,d} ({dt_all:.1f}s)",
                flush=True,
            )
            return

        # --- B1: 39 remaining modes on top new Round-6 phrases ---
        if b1_items and time.time() < deadline:
            t0 = time.time()
            pool_b1 = _make_pool(args.workers, "tier_b_rem39", [""])
            terminated = False
            try:
                found, checked, timed_out = _run_pooled_stream(pool_b1, iter(b1_items), args.workers, deadline, batch_size=64)
                tot_b1_checked = checked
                tot_b1_derivs = checked * len(TIER_B_REMAINING_MODES)
                dt = time.time() - t0
                status = "MATCH" if found else ("TIMEOUT" if timed_out else "no match")
                print(
                    f"[TierB1_rem39       ] unique_chk={checked:7,d} x {len(TIER_B_REMAINING_MODES)}m = "
                    f"{tot_b1_derivs:10,d} derivs in {dt:5.1f}s ({status})",
                    flush=True,
                )
                if found is not None or timed_out:
                    pool_b1.terminate()
                    terminated = True
                    if found is not None:
                        _confirm_match(found)
                        return
            finally:
                if not terminated:
                    pool_b1.close()
                pool_b1.join()

        # --- B2: 21 NEW Round-6 modes ONLY on prior R5 + Stage-0 anchors ---
        if b2_items and time.time() < deadline:
            t0 = time.time()
            pool_b2 = _make_pool(args.workers, "tier_b_new21", [""])
            terminated = False
            try:
                found, checked, timed_out = _run_pooled_stream(pool_b2, iter(b2_items), args.workers, deadline, batch_size=64)
                tot_b2_checked = checked
                tot_b2_derivs = checked * len(R6_NEW_MODES)
                dt = time.time() - t0
                status = "MATCH" if found else ("TIMEOUT" if timed_out else "no match")
                print(
                    f"[TierB2_prior_new21 ] unique_chk={checked:7,d} x {len(R6_NEW_MODES)}m = "
                    f"{tot_b2_derivs:10,d} derivs in {dt:5.1f}s ({status})",
                    flush=True,
                )
                if found is not None or timed_out:
                    pool_b2.terminate()
                    terminated = True
                    if found is not None:
                        _confirm_match(found)
                        return
            finally:
                if not terminated:
                    pool_b2.close()
                pool_b2.join()

        # --- B3: 19 non-empty image/video/banner passphrases x 3 primary Solana paths ---
        if b3_phrases and time.time() < deadline:
            t0 = time.time()
            pool_b3 = _make_pool(args.workers, "tier_b_pp", R6_PASSPHRASES_NONEMPTY)
            terminated = False
            try:
                found, checked, timed_out = _run_pooled_stream(pool_b3, iter(b3_phrases), args.workers, deadline, batch_size=16)
                tot_b3_checked = checked
                tot_b3_derivs = checked * len(R6_PASSPHRASES_NONEMPTY) * len(TIER_A_MODES)
                dt = time.time() - t0
                status = "MATCH" if found else ("TIMEOUT" if timed_out else "no match")
                print(
                    f"[TierB3_19passphrase] unique_chk={checked:7,d} x {len(R6_PASSPHRASES_NONEMPTY)}pp "
                    f"x {len(TIER_A_MODES)}m = {tot_b3_derivs:10,d} derivs in {dt:5.1f}s ({status})",
                    flush=True,
                )
                if found is not None or timed_out:
                    pool_b3.terminate()
                    terminated = True
                    if found is not None:
                        _confirm_match(found)
                        return
            finally:
                if not terminated:
                    pool_b3.close()
                pool_b3.join()

    dt_all = time.time() - t_start
    grand_derivs = tot_a_derivs + tot_b1_derivs + tot_b2_derivs + tot_b3_derivs
    print(
        f"TOTAL: raw={tot_raw:,d} valid={tot_valid:,d} tierA_unique={tot_a_checked:,d} "
        f"tierB1={tot_b1_checked:,d} tierB2={tot_b2_checked:,d} tierB3={tot_b3_checked:,d} "
        f"derivations={grand_derivs:,d} in {dt_all:.1f}s -> NO MATCH",
        flush=True,
    )


if __name__ == "__main__":
    main()
