#!/usr/bin/env python3
"""Round 7 Phase 3 — unclaimed L3: French / non-English BIP39 mnemonics + passphrases.

Implements the Phase 3 contract in brain/plans/round7-frontier/phases.md:

  A3a  French mnemonics from the 14-card corkboard pool.
       Enumerate C(14,12) = 91 drop-2 subsets, translate each card to the closest
       French BIP39 word (only words that actually exist in the French BIP39 list),
       rank the top 3 sets by evidence, and either
         * run 11! on every set with >= 11 pinned words, or
         * run the bounded 2M-phrase completion on the top set only when fewer
           than 11 anchors translate.
       Tier 2 (42 modes on the top 20k/set) is descheduled when fewer than 11
       anchors translate (contract, Phase 3 deschedule rule).
  A3b  ~20k stratified R6 phrases x 25 non-English passphrases x 3 primary paths.
       "humain" is one of R6's 19 passphrases, so it is applied only to the 20k
       phrases immediately AFTER the R6-B3 slice (never on the B3 slice), which
       keeps every (phrase, passphrase, path) triple new. The other 24 are new
       strings applied to the R6-B3 slice. "use your humain brain" is owned by
       R7-A2 and is therefore not repeated here.

Verification: SLIP-0010 m/44'/501'/0'/0' (and m/44'/501'/0', raw:seed[:32]) against
6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV. Only exact equality counts.

Exit codes: 0 = completed with no exact match (or an already-recorded match skipped),
2 = premise failure (missing French wordlist / R6 pool / crypto deps), 4 = exact match.

No seed phrase, private key, or keypair is committed. A match is written to the
gitignored analyze/out/r7/found.txt for the next cook; logs are gitignored too.

Usage:
  python3 analyze/round7_french_verify.py --self-test
  python3 analyze/round7_french_verify.py --max-seconds 2400 --workers 10
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import sys
import time
from typing import Iterable, Iterator, List, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import base58  # noqa: F401  (dependency check; derivation uses round6 helpers)
    from mnemonic import Mnemonic
    import round6_verify as r6
    import round5_verify as r5
except ImportError as exc:  # pragma: no cover
    sys.stderr.write(f"ERROR: missing required dependency: {exc}\n")
    sys.exit(2)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "analyze", "out", "r7")
FOUND_FILE = os.path.join(OUT_DIR, "found.txt")
RESULT_JSON = os.path.join(OUT_DIR, "french_result.json")
LOG_JSONL = os.path.join(OUT_DIR, "french_verify.jsonl")

TARGET = r6.TARGET
TARGET_BYTES = r6.TARGET_BYTES
MNEM_EN = r5.MNEM
WORDLIST_EN = r5.WORDLIST
PBKDF2 = r6._pbkdf2_sha512
CHECK_TIER_A = r6._check_tier_a_seed
TIER_A_PATHS = r6.TIER_A_MODES  # 3 primary Solana paths

# R6's 19 non-empty passphrases (data/round6-paradigm-shift.md §4.3) — must not repeat.
R6_PASSPHRASES = list(r6.R6_PASSPHRASES_NONEMPTY)

# R7-A2 passphrases owned by the in-flight round7-paradigm-shift-1-execute order
# (analyze/round7_verify.py in that worktree). Not re-run here.
R7_A2_PASSPHRASES = [
    "If you are reading this, you're smart.",
    "No one claimed the 100 USDC, so let's make it a simple giveaway",
    "100 USDC for 2 people (only verified accounts)",
    "Reply or quote tweet with what you're expecting from crypto in 2027",
    "send the tweet to a friend",
    "Thank you for the support, we'll win and have more fun in 2027 together",
    "Happy new year!",
    "see you next year",
    "use your humain brain",
    "good luck human",
    "start with the duck",
    "not the cat",
    "It's going to be hard, but i'll be okay.",
    "everything you need to unlock the wallet with 100 USDC is here",
    "good luck and remember: use your humain brain!",
    "we'll win and have more fun in 2027 together",
    "only verified accounts",
    "what you're expecting from crypto in 2027",
    "No one claimed the 100 USDC",
    "100",
    "100 USDC",
    "100usdc",
    "2027",
    "17.8",
    "17800",
    "1+7=8",
    "1 + 7 = 8",
    "100 USDC for 2 people",
    "for 2 people",
    "only verified",
]

# The 14 Polaroid cards in R6-A's physical 2x7 order (top row then bottom row).
# (tag, name, exact English BIP39?, French candidates, evidence weight, note)
CARDS = [
    (1, "trophy", True, ["podium", "cup", "prize", "trophy"], 2, ""),
    (2, "horn", True, ["corne", "sifflet", "trombone", "horn"], 4, "author-confirmed"),
    (3, "duck", True, ["canard", "caneton", "oie", "pato"], 3, "clue: start with the duck"),
    (4, "army", True, ["armee", "soldat", "army"], 4, "author-confirmed"),
    (5, "cactus", True, ["cactus", "cacte"], 2, ""),
    (6, "menu", True, ["menu", "carte", "liste"], 4, "author-confirmed"),
    (7, "pineapple", False, ["fruit", "apple", "sweet", "yellow", "mango", "juice", "fresh", "food"], 1, "non-BIP39"),
    (8, "key", True, ["clef", "clefs", "key"], 2, ""),
    (9, "alien", True, ["alien", "etranger", "visage"], 2, ""),
    (10, "skate", True, ["skate", "patinoire", "roller", "planche", "board"], 2, ""),
    (11, "senior", True, ["seigneur", "senior"], 4, "author-confirmed"),
    (12, "sombrero", False, ["hat", "sun", "festival", "party", "holiday", "dance", "sunny"], 1, "non-BIP39; alternatives hat/sun/festival"),
    (13, "globe", True, ["globe", "world", "earth", "planet", "orbit"], 2, ""),
    (14, "shaker", False, ["bubble", "foam", "mix", "drink", "color", "magic", "party", "bar",
                         "soap", "fox", "liquid", "drop", "water", "napkin", "cover", "cloth",
                         "spray", "mixed", "mixture", "soda", "spirit", "toast", "club", "glass",
                         "follow", "hard", "okay", "start"], 1, "non-BIP39; Scene-4 bubbles/foam/mix"),
]

# 24 new non-English passphrases for A3b (none may equal an R6 or R7-A2 passphrase).
NEW_24_PASSPHRASES = [
    "ton cerveau",
    "utilise ton cerveau",
    "utilise ton cerveau humain",
    "le cerveau",
    "mon cerveau",
    "cerveau humain",
    "pense humain",
    "je suis humain",
    "salut humain",
    "bonjour humain",
    "humain brain",
    "brain humain",
    "le mot de passe",
    "voici le mot de passe",
    "le mot secret",
    "mon secret",
    "passphrase humain",
    "utilise ton brain",
    "ton brain",
    "cerveau",
    "bonjour",
    "merci",
    "au revoir",
    "salut",
]

# "humain" is one of R6's 19, so it is legal only on post-B3 phrases (A3b-B).
HUMAIN_PASSPHRASE = "humain"

R6_FAMILY_ORDER = [
    "gen_R6_A_corkboard",
    "gen_R6_B_counts_dups",
    "gen_R6_C_wider_badges",
    "gen_R6_D_rebus_length_letter",
    "gen_R6_E_banner_arith",
    "gen_R6_G_unordered",
]
R6_B3_CAPS = {
    "gen_R6_A_corkboard": 16000,
    "gen_R6_B_counts_dups": 5000,
    "gen_R6_C_wider_badges": 5000,
    "gen_R6_D_rebus_length_letter": 4000,
    "gen_R6_E_banner_arith": 10000,
    "gen_R6_G_unordered": 5000,
}
B3_LIMIT = 20542
POST_LIMIT = 20000
R6_PRIOR_ENTROPIES = 458412


class PremiseFailure(Exception):
    pass


# ---------------------------------------------------------------------------
# French BIP39 helpers (same algorithm as round5, French wordlist indices)
# ---------------------------------------------------------------------------

_FR_WORDLIST: Optional[List[str]] = None
_FR_WIDX: Optional[dict] = None


def load_french_wordlist() -> Tuple[List[str], dict]:
    global _FR_WORDLIST, _FR_WIDX
    if _FR_WORDLIST is None:
        try:
            wl = Mnemonic("french").wordlist
        except Exception as exc:
            raise PremiseFailure(f"French BIP39 wordlist unavailable: {exc}")
        if len(wl) != 2048:
            raise PremiseFailure(f"French BIP39 wordlist has {len(wl)} words, expected 2048")
        _FR_WORDLIST = wl
        _FR_WIDX = {w: i for i, w in enumerate(wl)}
    return _FR_WORDLIST, _FR_WIDX


def fr_entropy_if_valid_12(idxs: Sequence[int]) -> Optional[bytes]:
    """Return 16-byte BIP39 entropy if 12 French word indices pass the 4-bit checksum."""
    if len(idxs) != 12:
        return None
    b11 = 0
    for i in idxs[:11]:
        b11 = (b11 << 11) | i
    ent = ((b11 << 7) | (idxs[11] >> 4)).to_bytes(16, "big")
    if (hashlib.sha256(ent).digest()[0] >> 4) == (idxs[11] & 0xF):
        return ent
    return None


def fr_complete_12th(prefix11: Sequence[int]) -> List[Tuple[bytes, int]]:
    """All 128 checksum-valid (entropy, 12th index) completions for 11 French indices."""
    b = 0
    for i in prefix11:
        b = (b << 11) | i
    b <<= 7
    out = []
    for top7 in range(128):
        ent = (b | top7).to_bytes(16, "big")
        cs = hashlib.sha256(ent).digest()[0] >> 4
        out.append((ent, (top7 << 4) | cs))
    return out


def fr_phrase(idxs: Sequence[int]) -> str:
    _wl, _widx = load_french_wordlist()
    return " ".join(_wl[i] for i in idxs)


# ---------------------------------------------------------------------------
# A3a — 14-card pool, 91 drop-2 subsets, French translations, evidence ranking
# ---------------------------------------------------------------------------

def build_card_table() -> List[dict]:
    _wl, widx = load_french_wordlist()
    cards = []
    for tag, name, exact, candidates, weight, note in CARDS:
        fr = next((c for c in candidates if c in widx), None)
        cards.append({
            "tag": tag,
            "name": name,
            "exact_en": exact,
            "fr_candidates": candidates,
            "fr": fr,
            "pinned": fr is not None,
            "weight": weight,
            "note": note,
        })
    return cards


def enumerate_subsets(cards: Sequence[dict]) -> List[dict]:
    out = []
    for drop in itertools.combinations(range(len(cards)), 2):
        keep = [c for i, c in enumerate(cards) if i not in drop]
        words = [c["fr"] for c in keep]
        pinned = sum(1 for w in words if w is not None)
        score = sum(c["weight"] for c in keep) + 2 * pinned
        out.append({
            "drop": list(drop),
            "kept": keep,
            "words": words,
            "pinned": pinned,
            "score": score,
        })
    return out


def a3a_slices(slice_seconds: float, deadline: float, workers: int, a3a_cap: int, log) -> Tuple[str, dict]:
    """Returns (status, info). status: match | bounded | timeout | complete."""
    cards = build_card_table()
    subsets = enumerate_subsets(cards)
    if len(subsets) != 91:
        raise PremiseFailure(f"expected 91 drop-2 subsets, built {len(subsets)}")

    pinned_dist: dict = {}
    for s in subsets:
        pinned_dist[s["pinned"]] = pinned_dist.get(s["pinned"], 0) + 1
    top = sorted(subsets, key=lambda s: (s["pinned"], s["score"]), reverse=True)[:3]
    pinned_max = max(s["pinned"] for s in subsets)

    log("A3a_pin", {
        "subsets": len(subsets),
        "pinned_distribution": {str(k): v for k, v in sorted(pinned_dist.items())},
        "pinned_max": pinned_max,
        "canard_in_french_list": "canard" in _FR_WIDX,
        "top3": [
            {
                "drop": s["drop"],
                "kept": [c["name"] for c in s["kept"]],
                "words": s["words"],
                "pinned": s["pinned"],
                "score": s["score"],
            }
            for s in top
        ],
    })
    info = {
        "subsets": len(subsets),
        "pinned_max": pinned_max,
        "pinned_distribution": pinned_dist,
        "top3": top,
    }

    # Contract branch 1: a set with >= 11 pinned words -> 11! (duck pinned when a
    # French duck word exists; otherwise the unpinned 12! is the conservative case).
    eligible = [s for s in top if s["pinned"] >= 11]
    if eligible:
        for s in eligible:
            words = [w for w in s["words"] if w is not None]
            if len(words) != 12:
                raise PremiseFailure(f"set with {s['pinned']} pinned is not fully filled")
            duck_fr = next((c["fr"] for c in s["kept"] if c["name"] == "duck"), None)
            t0 = time.time()
            found, checked, timed_out = run_phrase_stream(
                iter_permuted_fr(words, pin=duck_fr is not None),
                workers, min(deadline, t0 + slice_seconds), batch_size=64)
            factor = 1 if duck_fr is not None else 2  # pinned duck vs pinned+unpinned
            derivs = checked * len(TIER_A_PATHS) * factor
            log("A3a_11!", {
                "drop": s["drop"],
                "kept": [c["name"] for c in s["kept"]],
                "duck_pinned": duck_fr is not None,
                "raw": checked, "valid": checked, "unique": checked,
                "derivs": derivs, "seconds": round(time.time() - t0, 1),
                "result": "MATCH" if found else ("TIMEOUT" if timed_out else "no_match"),
            })
            info["pinned_sets_run"] = info.get("pinned_sets_run", 0) + 1
            info["derivs"] = derivs
            if found:
                return "match", info
            if timed_out:
                return "timeout", info
        return "complete", info

    # Contract branch 2: fewer than 11 pinned -> bounded completion on the top set.
    # Unknown cards are placed after the pinned ones, and the final unknown position
    # is the checksum-determined 12th word, so every generated phrase is a valid
    # French mnemonic. The remaining unknown slots are enumerated over the 2048-word
    # list; coverage of the full 2048^u space is logged honestly.
    s = top[0]
    pinned_words = [w for w in s["words"] if w is not None]
    unknown_names = [c["name"] for c, w in zip(s["kept"], s["words"]) if w is None]
    n_pinned, n_unknown = len(pinned_words), len(unknown_names)
    if n_pinned + n_unknown != 12:
        raise PremiseFailure(f"top set is not a 12-card set ({n_pinned}+{n_unknown})")
    pinned_idx = [_FR_WIDX[w] for w in pinned_words]

    t0 = time.time()
    slice_deadline = min(deadline, t0 + slice_seconds)
    stats = {"generated": 0, "raw": 0, "valid": 0, "unique": 0}

    def gen() -> Iterator[str]:
        # 11-word prefix: pinned words + (u-1) free slots; the 12th word is the
        # checksum completion. Enumerating u-1 free slots over 2048 and taking all
        # 128 completions per prefix is the exact bounded completion.
        prefix_base = pinned_idx + [0] * max(0, n_unknown - 1)
        free = n_unknown - 1
        seen_phrases = set()
        for combo in itertools.product(range(2048), repeat=free):
            if time.time() >= slice_deadline or stats["generated"] >= a3a_cap:
                return
            prefix = prefix_base[:len(pinned_idx)] + list(combo)
            for _ent, i12 in fr_complete_12th(prefix):
                if stats["generated"] >= a3a_cap:
                    return
                phrase = fr_phrase(prefix + [i12])
                if phrase in seen_phrases:
                    continue
                seen_phrases.add(phrase)
                stats["generated"] += 1
                stats["raw"] += 1
                stats["valid"] += 1
                stats["unique"] += 1
                yield phrase

    found, checked, timed_out = run_phrase_stream(gen(), workers, slice_deadline, batch_size=64)
    checked = min(checked, stats["generated"])
    derivs = checked * len(TIER_A_PATHS)
    coverage = (checked / (2048 ** n_unknown)) if n_unknown else 1.0
    log("A3a_bounded", {
        "drop": s["drop"],
        "kept": [c["name"] for c in s["kept"]],
        "pinned": n_pinned,
        "unknown": n_unknown,
        "unknown_cards": unknown_names,
        "raw": checked, "valid": checked, "unique": checked,
        "derivs": derivs, "seconds": round(time.time() - t0, 1),
        "cap": a3a_cap, "coverage_of_2048^unknown": coverage,
        "result": "MATCH" if found else ("TIMEOUT" if timed_out else "no_match"),
    })
    info.update({"bounded_phrases": checked, "coverage": coverage,
                "unknown_cards": unknown_names, "pinned": n_pinned, "unknown": n_unknown,
                "derivs": derivs})
    if found:
        return "match", info
    if timed_out:
        return "timeout", info
    # Fewer than 11 anchors translate -> A3a Tier 2 (42 modes on top 20k) is
    # descheduled per the contract; record the negative.
    log("A3a_tier2", {
        "descheduled": True,
        "reason": f"pinned_max={pinned_max} < 11; Tier 2 requires a fully pinned set",
        "pinned_distribution": pinned_dist,
    })
    return "bounded", info


def iter_permuted_fr(words: Sequence[str], pin: bool) -> Iterator[str]:
    """Yield 12-word permutations of a fully pinned French set.

    pin=True fixes the duck translation at the front (11!); pin=False yields the
    unpinned 12! (used when no French duck word exists to pin).
    """
    _wl, widx = load_french_wordlist()
    idxs = [widx[w] for w in words]
    duck_fr = next((c["fr"] for c in build_card_table() if c["name"] == "duck"), None)
    duck_pos = next((i for i, w in enumerate(words) if w == duck_fr), None)
    if pin and duck_pos is not None:
        head = idxs[duck_pos]
        free = [i for i in range(12) if i != duck_pos]
        for perm in itertools.permutations(free):
            out = [0] * 12
            out[duck_pos] = head
            for pos, src in zip(free, perm):
                out[pos] = idxs[src]
            yield " ".join(_wl[i] for i in out)
    else:
        for perm in itertools.permutations(idxs):
            yield " ".join(_wl[i] for i in perm)


# ---------------------------------------------------------------------------
# A3b — R6 phrase pools and passphrases
# ---------------------------------------------------------------------------

def build_r6_phrase_pools(post_limit: int = POST_LIMIT) -> Tuple[List[str], List[str], dict]:
    """Rebuild the exact R6-B3 slice (20,542) and the 20k phrases immediately after it."""
    t0 = time.time()
    seen, b2, s0_added, _dt = r6.preload_prior_entropies()
    fam = {}
    for name in R6_FAMILY_ORDER:
        lst = []
        st = {"raw": 0, "valid": 0, "unique": 0}
        for _ in getattr(r6, name)(seen, st, tier_b_sink=lst, tier_b_cap=300000):
            pass
        fam[name] = [p for p, _ in lst]

    b3_raw = [p for name in R6_FAMILY_ORDER for p in fam[name][:R6_B3_CAPS[name]]]
    if s0_added:
        b3_raw.extend(p for p, _ in b2[-s0_added:])
    b3: List[str] = []
    b3_seen = set()
    for p in b3_raw:
        if p not in b3_seen:
            b3_seen.add(p)
            b3.append(p)
            if len(b3) >= B3_LIMIT:
                break
    if len(b3) != B3_LIMIT:
        raise PremiseFailure(f"R6-B3 rebuild produced {len(b3)}, expected {B3_LIMIT}")

    allp: List[str] = []
    all_seen = set()
    for name in R6_FAMILY_ORDER:
        for p in fam[name]:
            if p not in all_seen:
                all_seen.add(p)
                allp.append(p)
    post = [p for p in allp[B3_LIMIT:B3_LIMIT + post_limit]]
    if len(post) != post_limit:
        raise PremiseFailure(f"post-B3 pool produced {len(post)}, expected {post_limit}")
    overlap = len(set(post) & b3_seen)
    if overlap:
        raise PremiseFailure(f"post-B3 pool overlaps R6-B3 by {overlap}")
    info = {
        "b3": len(b3),
        "post": len(post),
        "build_seconds": round(time.time() - t0, 1),
        "r6_new_entropies": len(seen) - R6_PRIOR_ENTROPIES,
    }
    return b3, post, info


def validate_passphrases() -> None:
    blocked = set(R6_PASSPHRASES) | set(R7_A2_PASSPHRASES)
    bad = [p for p in NEW_24_PASSPHRASES if p in blocked]
    if bad:
        raise PremiseFailure(f"new passphrases collide with R6/R7-A2: {bad}")
    if len(NEW_24_PASSPHRASES) != 24:
        raise PremiseFailure(f"expected 24 new passphrases, got {len(NEW_24_PASSPHRASES)}")
    if HUMAIN_PASSPHRASE not in R6_PASSPHRASES:
        raise PremiseFailure("'humain' is not in R6's 19-passphrase list; A3b-B would repeat R6-B3")


# ---------------------------------------------------------------------------
# Worker pool plumbing (reuses round6's exact Tier-A / passphrase workers)
# ---------------------------------------------------------------------------

def run_phrase_stream(phrases: Iterable[str], workers: int, deadline: float,
                     batch_size: int = 128):
    """Run passphrase-less phrases through the 3 primary paths.

    Returns (found, checked, timed_out) where checked = phrases consumed.
    """
    pool = r6._make_pool(workers, "tier_a", [])
    try:
        found, checked, timed_out = r6._run_pooled_stream(
            pool, iter(phrases), workers, deadline, batch_size=batch_size)
    finally:
        pool.terminate()
        pool.join()
    return found, checked, timed_out


def run_pp_stream(phrases: Iterable[str], passphrases: Sequence[str], workers: int,
                  deadline: float, batch_size: int = 16):
    """Run phrases x passphrases through the 3 primary paths.

    Returns (found, checked_phrases, timed_out); each checked phrase covers
    len(passphrases) x 3 derivations.
    """
    pool = r6._make_pool(workers, "tier_b_pp", list(passphrases))
    try:
        found, checked, timed_out = r6._run_pooled_stream(
            pool, iter(phrases), workers, deadline, batch_size=batch_size)
    finally:
        pool.terminate()
        pool.join()
    return found, checked, timed_out


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

def self_test() -> None:
    wl, widx = load_french_wordlist()
    assert len(wl) == 2048

    # 1. French mnemonic round-trip: 11 indices -> 128 valid completions -> entropy.
    prefix = [widx[wl[0]]] * 11
    comps = fr_complete_12th(prefix)
    assert len(comps) == 128
    ent16, i12 = comps[0]
    phrase = fr_phrase(prefix + [i12])
    assert fr_entropy_if_valid_12(prefix + [i12]) == ent16
    assert Mnemonic("french").check(phrase)
    assert Mnemonic("french").to_entropy(phrase) == ent16

    # 2. 91 subsets and the pinning distribution.
    cards = build_card_table()
    subsets = enumerate_subsets(cards)
    assert len(subsets) == 91
    pinned_max = max(s["pinned"] for s in subsets)
    assert pinned_max <= 11

    # 3. R6-B3 rebuild is exact and the post-B3 pool is disjoint.
    b3, post, info = build_r6_phrase_pools()
    assert len(b3) == B3_LIMIT and len(post) == POST_LIMIT
    assert not (set(b3) & set(post))

    # 4. Passphrase disjointness.
    validate_passphrases()

    # 5. Control: the canonical vector must not match the target (negative sanity).
    ctrl = "abandon " * 11 + "about"
    seed = PBKDF2(ctrl.encode("utf-8"), b"mnemonic")
    assert CHECK_TIER_A(seed, TARGET_BYTES) is None

    print(
        f"self-test OK: French wordlist={len(wl)} (canard={'canard' in widx}, "
        f"caneton={'caneton' in widx}), subsets={len(subsets)}, "
        f"pinned_max={pinned_max}, R6-B3={len(b3)}, post-B3={len(post)} disjoint, "
        f"passphrases=24 new + 'humain'(post-B3 only), control negative OK",
        flush=True,
    )


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

def log(name: str, payload: dict) -> None:
    record = {"slice": name, **payload, "ts": round(time.time(), 3)}
    print("|".join(f"{k}={v}" for k, v in record.items()), flush=True)
    try:
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(LOG_JSONL, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass


def write_result(summary: dict) -> None:
    try:
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(RESULT_JSON, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2, ensure_ascii=False)
    except OSError:
        pass


def write_found(phrase: str, passphrase: str, mode: str, pubkey: str) -> None:
    try:
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(FOUND_FILE, "w", encoding="utf-8") as fh:
            fh.write("MATCH\n")
            fh.write(f"phrase: {phrase}\n")
            fh.write(f"passphrase: {passphrase!r}\n")
            fh.write(f"mode: {mode}\n")
            fh.write(f"pubkey: {pubkey}\n")
            fh.write(f"target: {TARGET}\n")
            fh.write(f"utc: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
    except OSError as exc:
        print(f"WARNING: could not write {FOUND_FILE}: {exc}", file=sys.stderr, flush=True)


def emit_match(found) -> None:
    phrase, pp, mode = found
    confirm_pk = r6.derive_mode_pubkey_r6(phrase, pp, mode)
    if confirm_pk != TARGET:
        raise RuntimeError(f"reference confirmation failed: {confirm_pk} != {TARGET}")
    write_found(phrase, pp, mode, confirm_pk)
    print("MATCH FOUND", flush=True)
    print(f"mode: {mode} passphrase: {pp!r}", flush=True)
    print(f"phrase: {phrase}", flush=True)
    print(f"pubkey: {confirm_pk}", flush=True)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description="Round 7 Phase 3: French/non-English L3 verifier")
    ap.add_argument("--self-test", action="store_true", help="run candidate/self checks and exit")
    ap.add_argument("--max-seconds", type=float, default=2400.0, help="hard wall-clock cap")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 1)), help="worker processes")
    ap.add_argument("--a3a-cap", type=int, default=2_000_000, help="A3a bounded completion phrase cap")
    ap.add_argument("--a3a-seconds", type=float, default=300.0, help="A3a slice sub-cap")
    ap.add_argument("--skip-a3a", action="store_true", help="skip the A3a mnemonic slice")
    ap.add_argument("--skip-a3b", action="store_true", help="skip the A3b passphrase slice")
    ap.add_argument("--post-limit", type=int, default=POST_LIMIT, help="A3b post-B3 phrase count")
    ap.add_argument("--a3b-a-limit", type=int, default=B3_LIMIT, help="A3b-A phrase cap (smoke test)")
    ap.add_argument("--a3b-b-limit", type=int, default=POST_LIMIT, help="A3b-B phrase cap (smoke test)")
    args = ap.parse_args()

    t_start = time.time()
    deadline = t_start + args.max_seconds

    try:
        load_french_wordlist()
    except PremiseFailure as exc:
        print(f"PREMISE FAILURE: {exc}", file=sys.stderr, flush=True)
        return 2

    if os.path.exists(FOUND_FILE):
        print(f"SKIP: exact match already recorded in {FOUND_FILE}:", flush=True)
        print(FOUND_FILE.read(encoding="utf-8", errors="replace"), flush=True)
        return 0

    try:
        self_test()
    except PremiseFailure as exc:
        print(f"PREMISE FAILURE during self-test: {exc}", file=sys.stderr, flush=True)
        return 2
    except AssertionError as exc:
        print(f"SELF-TEST FAILURE: {exc}", file=sys.stderr, flush=True)
        return 2

    log("run", {
        "target": TARGET,
        "max_seconds": args.max_seconds,
        "workers": args.workers,
        "a3a_cap": args.a3a_cap,
        "a3a_seconds": args.a3a_seconds,
        "python": sys.version.split()[0],
    })

    summary = {
        "target": TARGET,
        "max_seconds": args.max_seconds,
        "workers": args.workers,
        "a3a": {"status": "skipped"},
        "a3b": {"status": "skipped"},
        "total_derivations": 0,
        "total_seconds": 0.0,
        "result": "NO_MATCH",
    }

    # ------------------------------------------------------------------
    # A3a — French mnemonics
    # ------------------------------------------------------------------
    if not args.skip_a3a:
        a3a_deadline = min(deadline, t_start + args.a3a_seconds)
        try:
            status, info = a3a_slices(args.a3a_seconds, a3a_deadline, args.workers,
                                     args.a3a_cap, log)
        except PremiseFailure as exc:
            log("A3a", {"status": "premise_failure", "error": str(exc)})
            summary["a3a"] = {"status": "premise_failure", "error": str(exc)}
            status = "premise_failure"
            info = {}
        if status == "match":
            summary["a3a"] = {"status": "match"}
            summary["result"] = "MATCH"
            summary["total_seconds"] = round(time.time() - t_start, 1)
            write_result(summary)
            return 4
        summary["a3a"] = {
            "status": status,
            "pinned_max": info.get("pinned_max"),
            "pinned_distribution": info.get("pinned_distribution"),
            "bounded_phrases": info.get("bounded_phrases"),
            "coverage": info.get("coverage"),
            "derivs": info.get("derivs", 0),
        }
        summary["total_derivations"] += info.get("derivs", 0)
        if status == "timeout":
            log("A3a", {"status": "budget_cap", "note": "A3a slice sub-cap reached; descheduled"})

    # ------------------------------------------------------------------
    # A3b — non-English passphrases on R6 phrase pools
    # ------------------------------------------------------------------
    if not args.skip_a3b:
        try:
            b3_phrases, post_phrases, pool_info = build_r6_phrase_pools(args.post_limit)
        except PremiseFailure as exc:
            log("A3b", {"status": "premise_failure", "error": str(exc)})
            summary["a3b"] = {"status": "premise_failure", "error": str(exc)}
            write_result(summary)
            return 2

        log("A3b_pools", pool_info)
        log("A3b_passphrases", {
            "new_24": len(NEW_24_PASSPHRASES),
            "humain_only_on_post": True,
            "r6_19_blocked": len(R6_PASSPHRASES),
            "r7_a2_blocked": len(R7_A2_PASSPHRASES),
            "excluded_owned_by_r7_a2": sorted(set(NEW_24_PASSPHRASES) & set(R7_A2_PASSPHRASES)),
        })

        b3_run = b3_phrases[:args.a3b_a_limit]
        post_run = post_phrases[:args.a3b_b_limit]
        derivs_total = summary.get("total_derivations", 0)
        slice_budget = max(0.0, deadline - time.time())

        # A3b-A: R6-B3 20,542 phrases x 24 new passphrases x 3 paths.
        t0 = time.time()
        found, checked, timed_out = run_pp_stream(
            iter(b3_run), NEW_24_PASSPHRASES, args.workers,
            min(deadline, t0 + slice_budget), batch_size=16)
        derivs_a = checked * len(NEW_24_PASSPHRASES) * len(TIER_A_PATHS)
        derivs_total += derivs_a
        log("A3b_a", {
            "phrases": len(b3_run), "passphrases": len(NEW_24_PASSPHRASES),
            "paths": len(TIER_A_PATHS), "raw": len(b3_run),
            "valid": len(b3_run), "unique": len(b3_run),
            "checked_phrases": checked, "derivs": derivs_a,
            "seconds": round(time.time() - t0, 1),
            "result": "MATCH" if found else ("TIMEOUT" if timed_out else "no_match"),
        })
        if found:
            emit_match(found)
            summary["a3b"] = {"status": "match", "slice": "A3b_a"}
            summary["result"] = "MATCH"
            summary["total_derivations"] = derivs_total
            summary["total_seconds"] = round(time.time() - t_start, 1)
            write_result(summary)
            return 4
        if timed_out:
            summary["a3b"] = {"status": "budget_cap", "slice": "A3b_a",
                             "derivs": derivs_total}
            summary["total_derivations"] = derivs_total
            summary["total_seconds"] = round(time.time() - t_start, 1)
            write_result(summary)
            return 0

        # A3b-B: post-B3 20k phrases x 'humain' x 3 paths (disjoint from R6-B3).
        t0 = time.time()
        found, checked, timed_out = run_pp_stream(
            iter(post_run), [HUMAIN_PASSPHRASE], args.workers,
            min(deadline, t0 + max(0.0, deadline - time.time())), batch_size=16)
        derivs_b = checked * 1 * len(TIER_A_PATHS)
        derivs_total += derivs_b
        log("A3b_b", {
            "phrases": len(post_run), "passphrases": 1, "paths": len(TIER_A_PATHS),
            "raw": len(post_run), "valid": len(post_run), "unique": len(post_run),
            "checked_phrases": checked, "derivs": derivs_b,
            "seconds": round(time.time() - t0, 1),
            "result": "MATCH" if found else ("TIMEOUT" if timed_out else "no_match"),
        })
        if found:
            emit_match(found)
            summary["a3b"] = {"status": "match", "slice": "A3b_b"}
            summary["result"] = "MATCH"
            summary["total_derivations"] = derivs_total
            summary["total_seconds"] = round(time.time() - t_start, 1)
            write_result(summary)
            return 4

        summary["a3b"] = {
            "status": "complete" if not timed_out else "budget_cap",
            "b3_phrases": len(b3_run), "post_phrases": len(post_run),
            "new_24_derivs": derivs_a, "humain_derivs": derivs_b,
            "total_derivs": derivs_total,
            "pools": pool_info,
        }
        summary["total_derivations"] = derivs_total

    summary["total_seconds"] = round(time.time() - t_start, 1)
    summary["result"] = "NO_MATCH"
    log("TOTAL", {
        "a3a": summary["a3a"].get("status"),
        "a3b": summary["a3b"].get("status"),
        "derivs": summary.get("total_derivations", 0),
        "seconds": summary["total_seconds"],
        "result": summary["result"],
    })
    write_result(summary)
    print(f"TOTAL result={summary['result']} "
          f"derivations={summary.get('total_derivations', 0):,d} "
          f"seconds={summary['total_seconds']:.1f}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())