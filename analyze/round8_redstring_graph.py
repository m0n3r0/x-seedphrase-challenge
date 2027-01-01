#!/usr/bin/env python3
"""Round 8 Phase 2 - card-level red-string graph segmentation + multi-frame linking.

Evidence-only: 0 bulk PBKDF2/Ed25519 derivations.  The script segments the 14
Polaroid cards in the cached scene-2 frames, maps red-string endpoints to card
centroids, accumulates edges across frames with a repeatability threshold, and
emits graph statistics plus candidate walks/phrases.  Emitted phrases are checked
with the exact SLIP-0010 m/44'/501'/0'/0' pubkey equality (max 2,000 checks).

Exit codes:
  0 = completed with no exact match (or budget exhaustion / partial coverage)
  2 = premise failure (G1/G2/G3) or fatal input/dependency error
  4 = exact pubkey match (phrase written to gitignored analyze/out/r8/found.txt)
"""

import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter, defaultdict

try:
    import numpy as np
    import cv2
except ImportError as exc:  # pragma: no cover - environment guard
    sys.stderr.write(
        "ERROR: analyze/round8_redstring_graph.py requires numpy and opencv-python "
        "(+ cv2); install them or run in an environment with them.\n(%s)\n" % exc)
    sys.exit(2)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import verify as V                      # noqa: E402  (exact SLIP-0010 checker)
import round6_verify as r6              # noqa: E402  (wordlist / entropy / CORK_ORDERS)
import round7_permute_verify as r7p     # noqa: E402  (capture-only R6 entropy manifest)
from manifest_guard import (            # noqa: E402  (fail-closed 917,196 guard)
    ManifestGuardError,
    load_r1_r6_manifest,
)

TARGET = "6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV"
DEFAULT_PATH = "m/44'/501'/0'/0'"

# 14-card Evidence Corkboard pool, row-major 2x7 grid order (overview.md s3).
# C08/C09/C11 are the non-BIP39 cards; their resolved BIP39 substitutions are
# used only when that card is the chosen 12th card.
CARDS = [
    {"id": "C01", "tag": 1, "object": "senior", "word": "senior", "bip39": True,
     "sub": None, "note": "author-confirmed"},
    {"id": "C02", "tag": 2, "object": "trophy", "word": "trophy", "bip39": True,
     "sub": None, "note": "alternatives cup/prize"},
    {"id": "C03", "tag": 3, "object": "duck", "word": "duck", "bip39": True,
     "sub": None, "note": "sticky note: start with the duck"},
    {"id": "C04", "tag": 4, "object": "alien", "word": "alien", "bip39": True,
     "sub": None, "note": "CCTV: alien stole the globe"},
    {"id": "C05", "tag": 5, "object": "horn", "word": "horn", "bip39": True,
     "sub": None, "note": "author-confirmed"},
    {"id": "C06", "tag": 6, "object": "key", "word": "key", "bip39": True,
     "sub": None, "note": "occluded by Panda; tag 6 missing/occluded slot"},
    {"id": "C07", "tag": 7, "object": "army", "word": "army", "bip39": True,
     "sub": None, "note": "author-confirmed; duplicate tag 7"},
    {"id": "C08", "tag": 7, "object": "cocktail shaker", "word": "cocktail shaker",
     "bip39": False, "sub": "mix", "note": "non-BIP39; Scene 4 bubbles/foam/mix"},
    {"id": "C09", "tag": 8, "object": "pineapple", "word": "pineapple",
     "bip39": False, "sub": "fruit", "note": "non-BIP39; 1+7=8 motif"},
    {"id": "C10", "tag": 9, "object": "menu", "word": "menu", "bip39": True,
     "sub": None, "note": "author-confirmed"},
    {"id": "C11", "tag": 10, "object": "sombrero", "word": "sombrero",
     "bip39": False, "sub": "hat", "note": "non-BIP39; hat/sun/festival alternatives"},
    {"id": "C12", "tag": 11, "object": "cactus", "word": "cactus", "bip39": True,
     "sub": None, "note": ""},
    {"id": "C13", "tag": 12, "object": "skate", "word": "skate", "bip39": True,
     "sub": None, "note": "duplicate tag 12"},
    {"id": "C14", "tag": 12, "object": "globe", "word": "globe", "bip39": True,
     "sub": None, "note": "CCTV: globe stolen; alternatives world/earth/planet/orbit"},
]
CARD_BY_ID = {c["id"]: c for c in CARDS}
CORE_IDS = {c["id"] for c in CARDS if c["bip39"]}
NONCORE_IDS = {c["id"] for c in CARDS if not c["bip39"]}
DUCK_ID = "C03"
PINNED_SETS = [set(r6.CORK_EXACT_11 + [s]) for s in ("fruit", "mix", "hat")]
WORDLIST = r6.WORDLIST


def log(msg):
    print(msg, flush=True)


def die(msg, code=2):
    log("ERROR: " + msg)
    sys.exit(code)


# ---------------------------------------------------------------------------
# Card segmentation
# ---------------------------------------------------------------------------

def detect_cards(img):
    """Segment Polaroid cards by near-white template/color/edge criteria.

    Returns detections with centroid, size, area and a 32x32 normalized
    grayscale descriptor (interior photo) used for cross-frame tracking.
    """
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 2] > 130) & (hsv[..., 1] < 90)).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, _lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = (int(v) for v in stats[i])
        if a < 8000:
            continue
        if not (0.55 <= w / h <= 1.20):
            continue
        if w < 110 or h < 140:
            continue
        pad_x, pad_y = int(w * 0.18), int(h * 0.22)
        inner = img[y + pad_y:y + h - pad_y, x + pad_x:x + w - pad_x]
        g = cv2.cvtColor(inner, cv2.COLOR_BGR2GRAY)
        g = cv2.resize(g, (32, 32)).astype(np.float32)
        g -= g.mean()
        g /= (g.std() + 1e-6)
        out.append({
            "cx": float(cent[i][0]), "cy": float(cent[i][1]),
            "w": w, "h": h, "area": a, "desc": g,
        })
    return out


def assign_grid_ids(dets):
    """Order detections into the documented 2x7 grid, row-major, C01..C14."""
    if not dets:
        return []
    ys = sorted(d["cy"] for d in dets)
    # Split into two rows at the largest vertical gap when the layout is 2x7.
    gap, idx = max((ys[i + 1] - ys[i], i) for i in range(len(ys) - 1))
    if gap > 200 and len(dets) >= 10:
        rows = [sorted(dets[:idx + 1], key=lambda d: d["cx"]),
                sorted(dets[idx + 1:], key=lambda d: d["cx"])]
    else:
        rows = [sorted(dets, key=lambda d: (d["cy"], d["cx"]))]
    cards = []
    n = 0
    for row in rows:
        for d in row:
            n += 1
            d["id"] = "C%02d" % n
            cards.append(d)
    return cards


def track_cards(atlas, dets, max_dist=300.0, desc_thresh=0.92):
    """Match detections to atlas cards; return {card_id: (cx, cy)} present now."""
    unused = list(atlas)
    present = {}
    for d in dets:
        best, best_d = None, 1e18
        for c in unused:
            dist = np.hypot(c["cx"] - d["cx"], c["cy"] - d["cy"])
            if dist < best_d:
                best_d, best = dist, c
        if best is not None and best_d <= max_dist:
            present[best["id"]] = (d["cx"], d["cy"])
            unused.remove(best)
            continue
        # descriptor fallback (camera move / partial occlusion)
        best_c, best_s = None, -1.0
        for c in unused:
            s = float((c["desc"] * d["desc"]).mean())
            if s > best_s:
                best_s, best_c = s, c
        if best_c is not None and best_s >= desc_thresh:
            present[best_c["id"]] = (d["cx"], d["cy"])
            unused.remove(best_c)
    return present


# ---------------------------------------------------------------------------
# Red-string segments and card-to-card edges
# ---------------------------------------------------------------------------

def red_mask(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    b, g, r = img[..., 0].astype(int), img[..., 1].astype(int), img[..., 2].astype(int)
    return ((r > 110) & (r > g * 1.4) & (r > b * 1.4)
            & (hsv[..., 1] > 90) & (hsv[..., 2] > 60)).astype(np.uint8) * 255


def frame_edges(img, present, min_len=100, snap=180, min_red=0.70,
                min_mid_gap=70):
    """Return (edges, loops, dangling) for one frame.

    Endpoints snap to the nearest present card centroid within snap px.  A
    segment is kept only if it is long enough, predominantly red, both ends
    attach to cards, and its midpoint is not on a card.  Self-loops are counted
    but excluded from the card-level walk graph.
    """
    red = red_mask(img)
    lines = cv2.HoughLinesP(red, 1, np.pi / 180, threshold=40,
                           minLineLength=min_len, maxLineGap=10)
    edges, loops, dangling = set(), 0, 0
    if lines is None:
        return edges, loops, dangling
    for x1, y1, x2, y2 in lines.reshape(-1, 4):
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        if np.hypot(x2 - x1, y2 - y1) < min_len:
            continue
        # red support along the segment
        n = 40
        good = 0
        for t in np.linspace(0, 1, n):
            px, py = int(x1 + (x2 - x1) * t), int(y1 + (y2 - y1) * t)
            if 0 <= px < red.shape[1] and 0 <= py < red.shape[0] and red[py, px] > 0:
                good += 1
        if good / n < min_red:
            continue
        attached = []
        ok = True
        for px, py in ((x1, y1), (x2, y2)):
            best, bd = None, 1e18
            for cid, (cx, cy) in present.items():
                d = np.hypot(cx - px, cy - py)
                if d < bd:
                    bd, best = d, cid
            if bd > snap:
                ok = False
                break
            attached.append(best)
        if not ok:
            dangling += 1
            continue
        if attached[0] == attached[1]:
            loops += 1
            continue
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if min(np.hypot(cx - mx, cy - my) for _, (cx, cy) in present.items()) < min_mid_gap:
            continue
        edges.add(tuple(sorted(attached)))
    return edges, loops, dangling


# ---------------------------------------------------------------------------
# Graph / walks
# ---------------------------------------------------------------------------

def connected_components(nodes, adj):
    parent = {n: n for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for n in nodes:
        for m in adj[n]:
            union(n, m)
    comps = defaultdict(set)
    for n in nodes:
        comps[find(n)].add(n)
    return list(comps.values())


def eulerian_walks(adj, start, cap=2000):
    """All Eulerian circuits/paths from start (capped). Returns (walks, note)."""
    nodes = list(adj)
    if not nodes:
        return [], "empty"
    odd = [n for n in nodes if len(adj[n]) % 2 == 1]
    comps = connected_components(nodes, adj)
    if len(comps) != 1:
        return [], "disconnected"
    if len(odd) > 2:
        return [], "more_than_two_odd"
    if len(odd) == 2 and start not in odd:
        # an Eulerian trail must start at an odd vertex
        start = odd[0]
    if len(odd) == 2 and start not in odd:
        return [], "start_not_odd"
    # edge multiset
    mult = defaultdict(list)
    for u in nodes:
        for v in adj[u]:
            if u < v:
                mult[frozenset((u, v))].append((u, v))
    # Hierholzer with backtracking over edge choices, capped
    walks = []
    edge_use = defaultdict(int)

    def dfs(u, path):
        if len(walks) >= cap:
            return
        if all(edge_use[e] >= len(mult[e]) for e in mult):
            walks.append(path[:])
            return
        for e, pairs in mult.items():
            if edge_use[e] >= len(pairs):
                continue
            u2, v2 = pairs[edge_use[e]]
            nxt = v2 if u2 == u else u2
            edge_use[e] += 1
            path.append(nxt)
            dfs(nxt, path)
            path.pop()
            edge_use[e] -= 1
            if len(walks) >= cap:
                return

    dfs(start, [start])
    note = "eulerian" if walks else "none"
    return walks[:cap], note


def hamiltonian_walks(adj, start, cap=2000):
    """All Hamiltonian paths from start (capped), simple paths visiting all nodes."""
    nodes = list(adj)
    if start not in adj:
        return []
    target = len(nodes)
    walks = []

    def dfs(u, path, seen):
        if len(walks) >= cap:
            return
        if len(path) == target:
            walks.append(path[:])
            return
        for v in sorted(adj[u]):
            if v not in seen:
                seen.add(v)
                path.append(v)
                dfs(v, path, seen)
                path.pop()
                seen.remove(v)
                if len(walks) >= cap:
                    return

    dfs(start, [start], {start})
    return walks[:cap]


def dfs_walks(adj, start, cap=2000):
    """Greedy DFS preorder orders with several neighbour orderings (capped)."""
    nodes = list(adj)
    if start not in adj:
        return []
    walks = []
    orderings = {
        "asc": lambda u: sorted(adj[u]),
        "deg_desc": lambda u: sorted(adj[u], key=lambda v: (-len(adj[v]), v)),
        "rev": lambda u: sorted(adj[u], reverse=True),
    }
    for name, order_fn in orderings.items():
        if len(walks) >= cap:
            break
        path, seen = [start], {start}

        def dfs(u):
            if len(walks) >= cap:
                return
            for v in order_fn(u):
                if v not in seen:
                    seen.add(v)
                    path.append(v)
                    walks.append(path[:])
                    dfs(v)
                    path.pop()
                    seen.remove(v)
                    if len(walks) >= cap:
                        return

        dfs(start)
    return walks[:cap]


# ---------------------------------------------------------------------------
# Candidate construction
# ---------------------------------------------------------------------------

def phrase_word(card_id):
    c = CARD_BY_ID[card_id]
    return c["word"] if c["bip39"] else c["sub"]


def phrases_from_walk(walk, duck_pinned=False):
    """Return 12-word candidate phrases for one card walk.

    The 12-word set is the 11 exact core cards plus one chosen non-BIP39 card
    (C08 shaker->mix, C09 pineapple->fruit, or C11 sombrero->hat).  Other
    non-BIP39 cards in the walk are dropped.  If the walk has all 11 core but no
    non-BIP39 card, the 12th slot is completed over the 2048-word list at the
    end (documented unknown-slot convention).  If exactly one core card is
    missing and the pool knows its word, insert it at every position except the
    lead when the walk is duck-pinned (the unknown is its place in the walk,
    not its identity); otherwise complete the slot over the 2048-word list.
    More than one missing core yields no phrase (ambiguous >1 unknown slots).
    """
    core_in = [c for c in walk if c in CORE_IDS]
    noncore_in = [c for c in walk if c in NONCORE_IDS]
    choices = noncore_in if noncore_in else [None]
    positions = range(12)
    if duck_pinned and walk and walk[0] == DUCK_ID:
        positions = range(1, 12)
    out = []
    for chosen in choices:
        selected = set(core_in)
        if chosen is not None:
            selected.add(chosen)
        seq = [c for c in walk if c in selected]
        missing_core = [c for c in CORE_IDS if c not in selected]
        if len(missing_core) > 1:
            continue
        if chosen is None:
            if len(core_in) != 11:
                continue
            base = [phrase_word(c) for c in seq]
            for w in WORDLIST:
                out.append(base + [w])
            continue
        if len(seq) != 12:
            # Exactly one core card is missing.  If the pool knows that card's
            # word, insert it at every allowed position; otherwise complete the
            # slot over the 2048-word English list at every allowed position.
            if len(missing_core) != 1:
                continue
            m = missing_core[0]
            base = [phrase_word(c) for c in seq]
            if CARD_BY_ID[m]["bip39"]:
                w = phrase_word(m)
                for pos in positions:
                    out.append(base[:pos] + [w] + base[pos:])
            else:
                for pos in positions:
                    for w in WORDLIST:
                        out.append(base[:pos] + [w] + base[pos:])
            continue
        out.append([phrase_word(c) for c in seq])
    return out


def phrase_entropy(phrase):
    try:
        idxs = [r6.WIDX[w] for w in phrase]
    except KeyError:
        return None
    return r6.entropy_if_valid_12(idxs)


def build_seen_manifest():
    """Capture-only 917,196-entropy prior set (0 PBKDF2/Ed25519 calls).

    Fails closed (ManifestGuardError -> exit 2) if the manifest is missing or
    short; the in-memory manifest is rebuilt from the R1-R6 generators every run.
    """
    seen, _tier_b2_prior, _s0_added, dt, cap_stats, cap_dt = load_r1_r6_manifest(
        label="R1-R6 manifest")
    return seen, len(seen), dt, cap_dt, cap_stats


def is_exhausted_duck(phrase):
    """True if the phrase is in one of the three R7-exhausted 11! (w1=duck) sets."""
    return bool(phrase) and phrase[0] == "duck" and any(set(phrase) == S for S in PINNED_SETS)


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def _verify_cli_worker(phrase):
    """Exact check through the repo's analyze/verify.py CLI (fallback: V.check)."""
    cmd = [sys.executable, os.path.join(REPO, "analyze", "verify.py")]
    cmd += list(phrase) + ["", DEFAULT_PATH]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return p.returncode == 0, phrase
    except Exception:
        try:
            ok, _pk = V.check(phrase, "", DEFAULT_PATH)
            return ok, phrase
        except Exception:
            return False, phrase


def _verify_worker(phrase):
    ok, _pk = V.check(phrase, "", DEFAULT_PATH)
    return ok, phrase


def verify_phrases(phrases, workers=10, max_checks=2000, deadline=None):
    """Exact SLIP-0010 m/44'/501'/0'/0' checks. Returns (hits, checked, skipped_budget)."""
    import multiprocessing as mp

    phrases = list(phrases)[:max_checks]
    checked = 0
    hits = []
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        it = pool.imap_unordered(_verify_cli_worker, phrases, chunksize=4)
        for ok, phrase in it:
            checked += 1
            if ok:
                hits.append(phrase)
                pool.terminate()
                return hits, checked, False
            if deadline is not None and time.time() > deadline:
                pool.terminate()
                return hits, checked, True
    return hits, checked, False


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frames", default="analyze/out/r7/frames")
    ap.add_argument("--out", default="analyze/out/r8/redstring_graph.json")
    ap.add_argument("--min-cards", type=int, default=12)
    ap.add_argument("--max-seconds", type=float, default=600)
    ap.add_argument("--repeat-frames", type=int, default=2)
    ap.add_argument("--snap-radius", type=int, default=180)
    ap.add_argument("--max-phrases", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--no-verify", action="store_true",
                    help="emit graph/walks/candidates without exact checks")
    args = ap.parse_args()

    t0 = time.time()
    deadline = t0 + args.max_seconds
    frames_dir = args.frames if os.path.isabs(args.frames) else os.path.join(REPO, args.frames)
    if not os.path.isdir(frames_dir):
        die("frames directory not found: %s" % frames_dir)
    files = sorted(f for f in os.listdir(frames_dir) if f.lower().endswith(".png"))
    if not files:
        die("no PNG frames in %s" % frames_dir)

    log("Phase 2 card-level red-string graph")
    log("frames=%d min-cards=%d repeat-frames=%d snap=%d max-phrases=%d"
        % (len(files), args.min_cards, args.repeat_frames, args.snap_radius, args.max_phrases))

    # ---- per-frame card detection / tracking ---------------------------------
    atlas = None
    per_frame_present = []
    per_frame_edges = {}
    loops_total = dangling_total = 0
    detection_counts = []
    for fi, fn in enumerate(files):
        img = cv2.imread(os.path.join(frames_dir, fn))
        if img is None:
            die("cannot read frame %s" % fn)
        dets = detect_cards(img)
        detection_counts.append(len(dets))
        if atlas is None and len(dets) >= 14:
            atlas = assign_grid_ids(dets)
            log("atlas built from %s: %d cards in 2x7 grid" % (fn, len(atlas)))
        if atlas is None:
            continue
        present = track_cards(atlas, dets)
        per_frame_present.append(present)
        edges, loops, dangling = frame_edges(img, present, snap=args.snap_radius)
        per_frame_edges[fi] = edges
        loops_total += loops
        dangling_total += dangling

    if atlas is None:
        # fall back to the frame with the most detections, assigned row-major
        best_fi = max(range(len(files)), key=lambda i: detection_counts[i])
        img = cv2.imread(os.path.join(frames_dir, files[best_fi]))
        atlas = assign_grid_ids(detect_cards(img))
        log("atlas built from the max-card frame %s (%d cards; no 14-card frame)"
            % (files[best_fi], len(atlas)))
        for fi, fn in enumerate(files):
            img = cv2.imread(os.path.join(frames_dir, fn))
            present = track_cards(atlas, detect_cards(img))
            per_frame_present.append(present)
            edges, loops, dangling = frame_edges(img, present, snap=args.snap_radius)
            per_frame_edges[fi] = edges
            loops_total += loops
            dangling_total += dangling

    n_frames = len(files)
    presence = Counter()
    for present in per_frame_present:
        presence.update(present.keys())
    stable = sorted(cid for cid, n in presence.items() if n >= max(4, int(0.2 * n_frames)))
    log("cards: expected=%d atlas=%d stable(>=%d frames)=%d detections/frame min=%d max=%d"
        % (len(CARDS), len(atlas), max(4, int(0.2 * n_frames)), len(stable),
           min(detection_counts), max(detection_counts)))

    # ---- edge accumulation ---------------------------------------------------
    edge_frames = defaultdict(set)
    for fi, edges in per_frame_edges.items():
        for e in edges:
            edge_frames[e].add(fi)
    repeatable = {e: sorted(fs) for e, fs in edge_frames.items()
                  if len(fs) >= args.repeat_frames}
    nodes = sorted({n for e in repeatable for n in e})
    adj = {n: set() for n in nodes}
    for e in repeatable:
        adj[e[0]].add(e[1])
        adj[e[1]].add(e[0])
    degree = {n: len(adj[n]) for n in nodes}
    degree_hist = dict(sorted(Counter(degree.values()).items()))
    comps = connected_components(nodes, adj) if nodes else []
    largest = max((len(c) for c in comps), default=0)
    log("edges: unique=%d repeatable(>=%d frames)=%d self_loops=%d dangling=%d"
        % (len(edge_frames), args.repeat_frames, len(repeatable), loops_total, dangling_total))
    log("graph: nodes=%d degree_hist=%s components=%d largest=%d"
        % (len(nodes), degree_hist, len(comps), largest))

    # ---- premise gates -------------------------------------------------------
    g1 = len(stable) >= args.min_cards
    g2 = len(repeatable) >= 1
    g3 = largest >= args.min_cards
    gates = {"G1_cards": g1, "G2_repeatable_edge": g2, "G3_connected_walk": g3}
    log("gates: G1=%s G2=%s G3=%s" % (g1, g2, g3))
    if not (g1 and g2 and g3):
        result = {
            "script": "analyze/round8_redstring_graph.py",
            "frames": n_frames, "cards_expected": len(CARDS), "cards_atlas": len(atlas),
            "stable_cards": len(stable), "detection_counts": detection_counts,
            "edges_unique": len(edge_frames), "edges_repeatable": len(repeatable),
            "self_loops": loops_total, "dangling": dangling_total,
            "graph_nodes": len(nodes), "degree_histogram": degree_hist,
            "components": len(comps), "largest_component": largest,
            "gates": gates, "result": "premise_failure",
            "seconds": round(time.time() - t0, 2),
        }
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w") as fh:
            json.dump(result, fh, indent=2, sort_keys=True)
        log("PREMISE FAILURE -> exit 2; exact counts logged to %s" % args.out)
        return 2

    # ---- walks ----------------------------------------------------------------
    # Walks from the Duck card (duck-pinned) and from the highest-degree card
    # (no duck pin), per the phase contract.
    starts = []
    if DUCK_ID in adj:
        starts.append((DUCK_ID, True))
    high = max(nodes, key=lambda n: degree[n])
    if high not in [s for s, _ in starts]:
        starts.append((high, False))
    walk_pool = []
    seen_walks = set()
    walk_stats = {}
    for start, duck_pinned in starts:
        euler, euler_note = eulerian_walks(adj, start, cap=2000)
        ham = hamiltonian_walks(adj, start, cap=2000)
        dfs = dfs_walks(adj, start, cap=2000)
        walk_stats[start] = {"duck_pinned": duck_pinned, "eulerian": len(euler),
                            "eulerian_note": euler_note, "hamiltonian": len(ham),
                            "dfs": len(dfs)}
        for w in euler + ham + dfs:
            key = (start, tuple(w))
            if key not in seen_walks:
                seen_walks.add(key)
                walk_pool.append((w, start, duck_pinned))
    # Prefer full walks (visit every graph node) over DFS prefixes so the
    # 2,000-phrase budget is spent on complete orderings first.
    full_walks = [(w, s, p) for w, s, p in walk_pool if len(w) == len(nodes)]
    partial_walks = [(w, s, p) for w, s, p in walk_pool if len(w) < len(nodes)]
    walk_pool = full_walks + partial_walks
    log("walks: starts=%s full=%d partial=%d unique=%d"
        % ([(s, "duck-pinned" if p else "no-duck-pin") for s, p in starts],
           len(full_walks), len(partial_walks), len(walk_pool)))
    for s, st in walk_stats.items():
        log("  start=%s duck_pinned=%s eulerian=%d (%s) hamiltonian=%d dfs=%d"
            % (s, st["duck_pinned"], st["eulerian"], st["eulerian_note"],
               st["hamiltonian"], st["dfs"]))

    # ---- candidates -----------------------------------------------------------
    raw = 0
    valid = 0
    candidates = []
    candidate_meta = []
    seen_phrases = set()
    per_walk_cap = 512
    candidates_by_start = {}
    for w, start, duck_pinned in walk_pool:
        made = 0
        for phrase in phrases_from_walk(w, duck_pinned=duck_pinned):
            raw += 1
            made += 1
            key = tuple(phrase)
            if key in seen_phrases:
                continue
            seen_phrases.add(key)
            ent = phrase_entropy(phrase)
            if ent is None:
                continue
            valid += 1
            candidates.append(phrase)
            candidate_meta.append((phrase, start, duck_pinned))
            candidates_by_start[(start, duck_pinned)] = \
                candidates_by_start.get((start, duck_pinned), 0) + 1
            if len(candidates) >= args.max_phrases:
                break
        if made >= per_walk_cap:
            log("per-walk cap %d reached; skipping further phrases from one walk" % per_walk_cap)
        if len(candidates) >= args.max_phrases:
            break

    # ---- zero-repeat manifest (capture-only, 0 derivations) --------------------
    t_manifest = time.time()
    try:
        seen, manifest_total, preload_dt, cap_dt, cap_stats = build_seen_manifest()
    except ManifestGuardError as exc:
        die(f"zero-repeat manifest guard failure (exit 2): {exc}")
    except Exception as exc:
        die("zero-repeat manifest build failed (filter is mandatory): %s" % exc)
    log("manifest: prior+capture=%d unique 16-byte entropies (preload %.1fs, capture %.1fs)"
        % (manifest_total, preload_dt, cap_dt))

    duplicates = 0
    exhausted_duck = 0
    unique_candidates = []
    unique_by_start = {}
    for phrase, start, duck_pinned in candidate_meta:
        ent = phrase_entropy(phrase)
        if ent in seen:
            duplicates += 1
            continue
        if is_exhausted_duck(phrase):
            exhausted_duck += 1
            continue
        unique_candidates.append(phrase)
        unique_by_start[(start, duck_pinned)] = \
            unique_by_start.get((start, duck_pinned), 0) + 1
    log("candidates: raw=%d checksum_valid=%d zero_repeat_duplicates=%d exhausted_duck=%d unique=%d"
        % (raw, valid, duplicates, exhausted_duck, len(unique_candidates)))
    prov = {f"{s}{'_duck' if p else '_noduck'}":
            (candidates_by_start.get((s, p), 0), unique_by_start.get((s, p), 0))
        for (s, p) in sorted(set(candidates_by_start) | set(unique_by_start))}
    log("candidate provenance (generated / unique): %s" % prov)

    # ---- exact verification ---------------------------------------------------
    hits = []
    checked = 0
    skipped_budget = False
    if args.no_verify:
        log("verify: disabled by --no-verify")
        result = "completed_negative_no_verify"
    else:
        remaining_deadline = min(deadline, time.time() + max(0, args.max_seconds - (time.time() - t0)))
        hits, checked, skipped_budget = verify_phrases(
            unique_candidates, workers=args.workers,
            max_checks=args.max_phrases, deadline=remaining_deadline)
        if hits:
            out_dir = os.path.dirname(args.out) or "."
            os.makedirs(out_dir, exist_ok=True)
            found = os.path.join(out_dir, "found.txt")
            with open(found, "w") as fh:
                fh.write("\n".join(hits) + "\n")
            log("EXACT MATCH -> phrase(s) in gitignored %s; exit 4" % found)
            result = "exact_match"
        elif skipped_budget:
            result = "budget_exhausted_partial"
        else:
            result = "completed_negative"

    elapsed = time.time() - t0
    log("summary: frames=%d cards_stable=%d edges_repeatable=%d graph_nodes=%d "
        "walks=%d raw=%d valid=%d unique=%d checked=%d derivs=%d seconds=%.1f result=%s"
        % (n_frames, len(stable), len(repeatable), len(nodes), len(walk_pool),
           raw, valid, len(unique_candidates), checked, checked, elapsed, result))

    out = {
        "script": "analyze/round8_redstring_graph.py",
        "target": TARGET,
        "path": DEFAULT_PATH,
        "frames": n_frames,
        "frame_files": files,
        "cards_expected": len(CARDS),
        "cards_atlas": len(atlas),
        "stable_cards": len(stable),
        "stable_card_ids": stable,
        "presence_counts": dict(presence),
        "detection_counts_min_max": [min(detection_counts), max(detection_counts)],
        "edges_unique": len(edge_frames),
        "edges_repeatable": len(repeatable),
        "repeat_frames": args.repeat_frames,
        "self_loops": loops_total,
        "dangling_endpoints": dangling_total,
        "graph_nodes": len(nodes),
        "degree_histogram": degree_hist,
        "components": len(comps),
        "largest_component": largest,
        "adjacency": {n: sorted(adj[n]) for n in nodes},
        "repeatable_edges": { "%s-%s" % e: len(fs) for e, fs in sorted(repeatable.items())},
        "gates": gates,
        "walks": {
            "starts": [
                {"start": s, "duck_pinned": st["duck_pinned"],
                 "eulerian": st["eulerian"], "eulerian_note": st["eulerian_note"],
                 "hamiltonian": st["hamiltonian"], "dfs": st["dfs"]}
                for s, st in walk_stats.items()
            ],
            "unique_walks": len(walk_pool),
            "full_walks": len(full_walks),
            "partial_walks": len(partial_walks),
            "truncated": len(walk_pool) >= 5000,
        },
        "candidates": {
            "raw": raw,
            "checksum_valid": valid,
            "zero_repeat_duplicates": duplicates,
            "exhausted_duck_duplicates": exhausted_duck,
            "unique_after_filter": len(unique_candidates),
            "verified": checked,
            "derivations": checked,
            "by_start_generated": {f"{s}{'_duck' if p else '_noduck'}": n
                                   for (s, p), n in sorted(candidates_by_start.items())},
            "by_start_unique": {f"{s}{'_duck' if p else '_noduck'}": n
                                for (s, p), n in sorted(unique_by_start.items())},
        },
        "manifest": {
            "total_entropies": manifest_total,
            "preload_seconds": round(preload_dt, 2),
            "capture_seconds": round(cap_dt, 2),
            "capture_stats": cap_stats,
        },
        "seconds": round(elapsed, 2),
        "result": result,
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
    log("wrote %s" % args.out)

    if hits:
        return 4
    if skipped_budget:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())