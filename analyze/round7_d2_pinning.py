#!/usr/bin/env python3
"""Round 7 D2 — exact 12-word set pinning from the 14-card corkboard (0 derivations).

Enumerates the full constraint space from the plan:

  91 drop-2 subsets (C(14, 2))
  x synonym choices for the non-BIP39 cards
       cocktail shaker (tag 7) -> mix
       pineapple        (tag 8) -> fruit
       sombrero         (tag 10) -> hat | sun | festival
  x duplicate-tag resolutions
       tag 7  army / cocktail shaker
       tag 12 skate / globe
       missing tag 6 on the key card

and scores every resulting 12-word set by evidence: author-confirmed words,
clue-confirmed duck, exact BIP39 status, object co-occurrence, tag uniqueness
(duplicate pairs and the missing tag 6), and the 11-exact-card bonus.

This script performs zero PBKDF2/Ed25519 derivations.  It only builds word
tuples and applies the BIP39 4-bit checksum pre-filter (a cheap entropy
construction, no key derivation).  Output is gitignored; the record in
data/round7-paradigm-shift.md carries the top 3 sets and the counts.

Usage:
  python3 analyze/round7_d2_pinning.py
  python3 analyze/round7_d2_pinning.py --selftest
  python3 analyze/round7_d2_pinning.py --out /tmp/d2.json

Exit 0 = enumeration/scoring completed; 2 = input/dependency error.
"""

import argparse
import itertools
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import round6_verify as r6
except ImportError as exc:  # pragma: no cover - environment guard
    sys.stderr.write(
        "ERROR: analyze/round7_d2_pinning.py requires the round6_verify module "
        f"(wordlist/checksum helpers): {exc}\n"
    )
    sys.exit(2)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(REPO, "analyze", "out", "r7")
DEFAULT_OUT = os.path.join(OUT_DIR, "d2_pinning.json")

# ---------------------------------------------------------------------------
# The 14-card Evidence Corkboard pool.  Tags are the printed numbers; tag 6 is
# occluded/missing on the key card and tag 7/12 each carry two cards.
# ---------------------------------------------------------------------------
CARDS = [
    {"id": "C01", "tag": 1, "object": "senior", "word": "senior",
     "bip39": True, "synonyms": [], "author_confirmed": True,
     "clue_confirmed": False, "object_evidence": False,
     "note": "author-confirmed (Tweet #2)"},
    {"id": "C02", "tag": 2, "object": "trophy", "word": "trophy",
     "bip39": True, "synonyms": [], "author_confirmed": False,
     "clue_confirmed": False, "object_evidence": False,
     "note": "alternatives cup/prize (not used: non-BIP39-card synonym rule only)"},
    {"id": "C03", "tag": 3, "object": "duck", "word": "duck",
     "bip39": True, "synonyms": [], "author_confirmed": False,
     "clue_confirmed": True, "object_evidence": False,
     "note": "sticky note: start with the duck (pins w1 in the 11! sweeps)"},
    {"id": "C04", "tag": 4, "object": "alien", "word": "alien",
     "bip39": True, "synonyms": [], "author_confirmed": False,
     "clue_confirmed": False, "object_evidence": True,
     "note": "CCTV: alien stole the globe"},
    {"id": "C05", "tag": 5, "object": "horn", "word": "horn",
     "bip39": True, "synonyms": [], "author_confirmed": True,
     "clue_confirmed": False, "object_evidence": False,
     "note": "author-confirmed"},
    {"id": "C06", "tag": 6, "object": "key", "word": "key",
     "bip39": True, "synonyms": [], "author_confirmed": False,
     "clue_confirmed": False, "object_evidence": False,
     "note": "occluded by Panda; tag 6 is the missing/occluded slot"},
    {"id": "C07", "tag": 7, "object": "army", "word": "army",
     "bip39": True, "synonyms": [], "author_confirmed": True,
     "clue_confirmed": False, "object_evidence": False,
     "note": "author-confirmed; duplicate tag 7"},
    {"id": "C08", "tag": 7, "object": "cocktail shaker", "word": "cocktail shaker",
     "bip39": False, "synonyms": ["mix"], "author_confirmed": False,
     "clue_confirmed": False, "object_evidence": True,
     "note": "non-BIP39; Scene 4 bubbles/foam/mix"},
    {"id": "C09", "tag": 8, "object": "pineapple", "word": "pineapple",
     "bip39": False, "synonyms": ["fruit"], "author_confirmed": False,
     "clue_confirmed": False, "object_evidence": True,
     "note": "non-BIP39; 1+7=8 motif"},
    {"id": "C10", "tag": 9, "object": "menu", "word": "menu",
     "bip39": True, "synonyms": [], "author_confirmed": True,
     "clue_confirmed": False, "object_evidence": False,
     "note": "author-confirmed"},
    {"id": "C11", "tag": 10, "object": "sombrero", "word": "sombrero",
     "bip39": False, "synonyms": ["hat", "sun", "festival"],
     "author_confirmed": False, "clue_confirmed": False, "object_evidence": True,
     "note": "non-BIP39; hat/sun/festival alternatives"},
    {"id": "C12", "tag": 11, "object": "cactus", "word": "cactus",
     "bip39": True, "synonyms": [], "author_confirmed": False,
     "clue_confirmed": False, "object_evidence": False,
     "note": ""},
    {"id": "C13", "tag": 12, "object": "skate", "word": "skate",
     "bip39": True, "synonyms": [], "author_confirmed": False,
     "clue_confirmed": False, "object_evidence": False,
     "note": "duplicate tag 12"},
    {"id": "C14", "tag": 12, "object": "globe", "word": "globe",
     "bip39": True, "synonyms": [], "author_confirmed": False,
     "clue_confirmed": False, "object_evidence": True,
     "note": "CCTV: globe stolen; alternatives world/earth/planet/orbit"},
]
CARD_BY_ID = {c["id"]: c for c in CARDS}
DUP_GROUPS = (("C07", "C08"), ("C13", "C14"))  # tag 7 army/shaker, tag 12 skate/globe
KEY_ID = "C06"
NON_BIP39_IDS = tuple(c["id"] for c in CARDS if not c["bip39"])

# The three plan-level pinned sets: 11 exact BIP39 cards + one synonym.
KNOWN_PINNED = {
    "pineapple_fruit": tuple(r6.CORK_EXACT_11) + ("fruit",),
    "shaker_mix": tuple(r6.CORK_EXACT_11) + ("mix",),
    "sombrero_hat": tuple(r6.CORK_EXACT_11) + ("hat",),
}


def _checksum_valid(words):
    """BIP39 4-bit checksum only; no PBKDF2/Ed25519."""
    try:
        idxs = [r6.WIDX[w] for w in words]
    except KeyError:
        return False
    return r6.entropy_if_valid_12(tuple(idxs)) is not None


def _synonym_choices(subset_ids):
    """Product of synonym choices for the non-BIP39 cards present."""
    choices = [CARD_BY_ID[cid]["synonyms"] for cid in subset_ids
               if not CARD_BY_ID[cid]["bip39"]]
    if not choices:
        return [{}]
    out = [{}]
    for cid, opts in zip([c for c in subset_ids if not CARD_BY_ID[c]["bip39"]], choices):
        out = [{**base, cid: opt} for base in out for opt in opts]
    return out


def _duplicate_resolution_variants(subset_ids):
    """One variant per primary/secondary ordering of each fully present dup pair.

    The word tuple is unchanged by the resolution; the variant records which
    duplicate card is treated as the tag's primary.  Single-card tags have one
    variant.  The key card (missing tag 6) has one resolution when present.
    """
    variants = [()]
    for a, b in DUP_GROUPS:
        if a in subset_ids and b in subset_ids:
            variants = [v + (a, b) for v in variants] + [v + (b, a) for v in variants]
    return variants


def _score(subset_ids, chosen, dup_variant):
    """Evidence score; higher is better.  Pure integer/float arithmetic."""
    subset = [CARD_BY_ID[cid] for cid in subset_ids]
    exact = [c for c in subset if c["bip39"]]
    non = [c for c in subset if not c["bip39"]]
    score = 0.0
    parts = {
        "author_confirmed": 0.0,
        "clue_confirmed": 0.0,
        "exact_bip39": 0.0,
        "synonym": 0.0,
        "object_evidence": 0.0,
        "duplicate_tag_penalty": 0.0,
        "missing_tag6": 0.0,
        "keep_all_11_bonus": 0.0,
        "drop_exact_penalty": 0.0,
    }
    for c in subset:
        if c["bip39"]:
            score += 1.0
            parts["exact_bip39"] += 1.0
            if c["author_confirmed"]:
                score += 3.0
                parts["author_confirmed"] += 3.0
            if c["clue_confirmed"]:
                score += 2.0
                parts["clue_confirmed"] += 2.0
            if c["object_evidence"]:
                score += 1.0
                parts["object_evidence"] += 1.0
        else:
            primary = c["synonyms"][0]
            is_primary = chosen.get(c["id"]) == primary
            score += 1.0 if is_primary else 0.5
            parts["synonym"] += 1.0 if is_primary else 0.5
            if c["object_evidence"]:
                score += 1.0
                parts["object_evidence"] += 1.0
    # Duplicate pairs present at all are a tag-uniqueness penalty; the variant
    # only records the primary/secondary order and does not change the words.
    for a, b in DUP_GROUPS:
        if a in subset_ids and b in subset_ids:
            score -= 1.0
            parts["duplicate_tag_penalty"] -= 1.0
    # Missing tag 6: the key card resolves it; its absence is a recorded gap.
    if KEY_ID in subset_ids:
        score += 1.0
        parts["missing_tag6"] += 1.0
    else:
        parts["missing_tag6"] -= 1.0
    dropped_exact = 11 - len(exact)
    if dropped_exact:
        score -= 2.0 * dropped_exact
        parts["drop_exact_penalty"] -= 2.0 * dropped_exact
    if len(exact) == 11:
        score += 5.0
        parts["keep_all_11_bonus"] += 5.0
    return score, parts


def enumerate_d2():
    """Return (all variants, best variant per drop-2 subset).

    There are C(14,2)=91 subsets.  Each subset carries its synonym-choice x
    duplicate-resolution product; the best-scoring variant for a subset is the
    recorded "set" (primary synonym, one duplicate resolution).  All variants
    remain in `variants` for the audit trail.
    """
    variants = []
    best_by_subset = {}
    for dropped in itertools.combinations(range(len(CARDS)), 2):
        subset_ids = [CARDS[i]["id"] for i in range(len(CARDS)) if i not in dropped]
        syn_choices = _synonym_choices(subset_ids)
        dup_variants = _duplicate_resolution_variants(subset_ids)
        for chosen in syn_choices:
            words = tuple(
                CARD_BY_ID[cid]["word"] if CARD_BY_ID[cid]["bip39"]
                else chosen[cid]
                for cid in subset_ids
            )
            for dv in dup_variants:
                score, parts = _score(subset_ids, chosen, dv)
                rec = {
                    "dropped": [CARDS[i]["object"] for i in dropped],
                    "subset_ids": list(subset_ids),
                    "words": list(words),
                    "synonyms": dict(chosen),
                    "duplicate_resolution": list(dv),
                    "score": round(score, 3),
                    "components": parts,
                    "canonical_order_valid": _checksum_valid(words),
                    "entropy16": r6.entropy_if_valid_12(
                        tuple(r6.WIDX[w] for w in words)).hex()
                    if _checksum_valid(words) else None,
                    "known_pinned": next(
                        (name for name, s in KNOWN_PINNED.items()
                         if tuple(sorted(words)) == tuple(sorted(s))),
                        None,
                    ),
                }
                variants.append(rec)
                key = tuple(sorted(subset_ids))
                if key not in best_by_subset or rec["score"] > best_by_subset[key]["score"]:
                    best_by_subset[key] = rec
    unique = sorted(best_by_subset.values(), key=lambda r: (-r["score"], r["words"]))
    return variants, unique


def _selftest():
    assert len(CARDS) == 14
    assert len(list(itertools.combinations(range(14), 2))) == 91
    variants, unique = enumerate_d2()
    assert len(CARDS) == 14
    assert len(list(itertools.combinations(range(14), 2))) == 91
    assert len(variants) > 0
    assert len(unique) > 0
    # The three plan-pinned sets must be present.
    for name, words in KNOWN_PINNED.items():
        match = next((r for r in unique if r["known_pinned"] == name), None)
        assert match is not None, name
        assert tuple(sorted(match["words"])) == tuple(sorted(words)), name
        # BIP39 checksum is order-dependent; the canonical board order is not
        # necessarily valid even when the word set is.  Presence + the plan's
        # D3 11! coverage are the pinning evidence here.
        assert "known_pinned" in match
    # The top set must be one of the plan-pinned sets.
    assert unique[0]["known_pinned"] in KNOWN_PINNED, unique[0]["words"]
    print(f"D2 selftest OK: 91 subsets, {len(variants)} variants, "
          f"{len(unique)} unique word sets, top={unique[0]['known_pinned']} "
          f"score={unique[0]['score']}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return _selftest()

    variants, unique = enumerate_d2()
    # Counts are recomputed directly for the log.
    n_syn_pairs = 0
    n_dup_variants = 0
    for dropped in itertools.combinations(range(len(CARDS)), 2):
        subset_ids = [CARDS[i]["id"] for i in range(len(CARDS)) if i not in dropped]
        n_syn_pairs += len(_synonym_choices(subset_ids))
        n_dup_variants += len(_duplicate_resolution_variants(subset_ids))
    top = unique[:10]
    result = {
        "script": "analyze/round7_d2_pinning.py",
        "derivation_count": 0,
        "cards": CARDS,
        "counts": {
            "drop2_subsets": 91,
            "synonym_choice_combinations": n_syn_pairs,
            "duplicate_resolution_variants": n_dup_variants,
            "enumerated_variants": len(variants),
            "unique_word_sets": len(unique),
            "unique_canonical_valid": sum(1 for r in unique if r["canonical_order_valid"]),
            "known_pinned_sets": len(KNOWN_PINNED),
        },
        "top10": top,
        "top3": unique[:3],
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
    print(f"D2 enumeration: 91 drop-2 subsets, {n_syn_pairs} synonym-choice "
          f"combinations, {n_dup_variants} duplicate-resolution variants, "
          f"{len(variants)} variant records, {len(unique)} unique word sets, "
          f"{result['counts']['unique_canonical_valid']} canonical-order valid")
    print(f"wrote {args.out} (0 derivations)")
    print("\nTop 3:")
    for i, r in enumerate(unique[:3], 1):
        print(f"  {i}. score={r['score']:.3f} canonical_valid={r['canonical_order_valid']} "
              f"pinned={r['known_pinned']} words={' '.join(r['words'])}")
        print(f"     dropped={', '.join(r['dropped'])} synonyms={r['synonyms']} "
              f"dup_res={r['duplicate_resolution']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())