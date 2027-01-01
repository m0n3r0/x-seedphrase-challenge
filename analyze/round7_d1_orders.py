#!/usr/bin/env python3
"""Round 7 D1 — physical 2x7 grid + red-string graph orders (bounded sweep).

Generates the D1 candidate orders from the plan and sweeps them on the three
primary Solana paths (m/44'/501'/0'/0', m/44'/501'/0', raw:seed[:32]) with an
empty passphrase, against the 917,196-entropy R1-R6 manifest.  Hard caps:
--max-derivations (default 3,000,000) and --max-seconds (default 1200),
--workers 8.  Stops immediately on an exact pubkey match, re-verifies it
independently, writes the gitignored found.txt, and exits 4.

Order sources:
  * physical 14-card 2x7 grid: row-major, column-major, serpentine, spiral,
    pushpin-color, interleaved (plus one pin-color color-order variant);
  * red-string graph reconstructed in R8 Phase 2 (analyze/out/r7/
    redstring_graph.json): Eulerian trails (0: the graph has >2 odd nodes),
    Hamiltonian paths from Duck/tag 3 (C03) and the highest-degree card
    (C12), BFS shortest paths, and length-11 DFS partial orders;
  * drop-2 resolutions: all C(14,2)=91 card subsets for the 14-card physical
    orders, with the D2 primary synonym for each non-BIP39 card;
  * 11 confirmed + 1 unknown: 2048 candidate completions per unknown slot
    (only ~128 pass the BIP39 checksum), at position 8 and at the end for
    physical orders, and at every position for full 12-card graph orders;
  * the 1+7=8 rule: w8 = idx(w1)+idx(w7) mod 2048 and w8 = idx(w1)+7 mod 2048,
    plus a graph-distance-8 reorder when the Duck start has a node at distance 8.

D3 guard: the three pinned 12-word sets with w1 in {duck, senior} are skipped
as already covered by the orphan 11! sweep (the engine pins base[0]; the log
labels it duck-pinned, so both pins are excluded conservatively).  The orphan
log must show all three sets complete with a SUMMARY, otherwise the script
exits 2 with instructions rather than silently re-running D3.

Exit 0 = completed/negative; 2 = premise/input error; 4 = exact match.
"""

import argparse
import itertools
import json
import os
import sys
import time
from collections import Counter, deque, defaultdict
from multiprocessing import get_context

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import round6_verify as r6
    import round7_permute_verify as r7p
    import round7_d2_pinning as d2
except ImportError as exc:  # pragma: no cover - environment guard
    sys.stderr.write(
        "ERROR: analyze/round7_d1_orders.py requires round6_verify, "
        f"round7_permute_verify, and round7_d2_pinning: {exc}\n"
    )
    sys.exit(2)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(REPO, "analyze", "out", "r7")
DEFAULT_GRAPH = os.path.join(OUT_DIR, "redstring_graph.json")
DEFAULT_D3_LOG = os.path.join(OUT_DIR, "r7_permute.log")
DEFAULT_OUT = os.path.join(OUT_DIR, "d1_orders.json")
FOUND_FILE = os.path.join(OUT_DIR, "found.txt")

TARGET = r6.TARGET
PRIMARY_PATHS = 3  # Tier A: 0'/0', 0', raw:seed[:32]
CORE_IDS = {c["id"] for c in d2.CARDS if c["bip39"]}
PRIMARY_SYNONYM = {"C08": "mix", "C09": "fruit", "C11": "hat"}
PINNED_SETS = [set(r6.CORK_EXACT_11) | {s} for s in ("fruit", "mix", "hat")]
D3_PINS = {"duck", "senior"}  # claimed/actual 11! leading words; excluded conservatively
GRID = [c["id"] for c in d2.CARDS]  # C01..C14 row-major
ROW0, ROW1 = GRID[:7], GRID[7:]
BATCH = 2000


# ---------------------------------------------------------------------------
# Card words / graph helpers
# ---------------------------------------------------------------------------

def word(cid):
    c = d2.CARD_BY_ID[cid]
    return c["word"] if c["bip39"] else PRIMARY_SYNONYM[cid]


def resolve(seq):
    return tuple(word(c) for c in seq)


def load_graph(path):
    if not os.path.isfile(path):
        raise SystemExit(
            f"ERROR: red-string graph not found: {path}\n"
            "D1 needs the recorded R8 Phase-2 graph (analyze/out/r7/redstring_graph.json). "
            "Media re-fetch is out of scope; copy the existing graph or pass --graph-json."
        )
    with open(path) as fh:
        d = json.load(fh)
    adj = {k: set(v) for k, v in d["adjacency"].items()}
    return adj, d


def bfs(adj, start):
    dist = {start: 0}
    prev = {start: None}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in sorted(adj[u]):
            if v not in dist:
                dist[v] = dist[u] + 1
                prev[v] = u
                q.append(v)
    return dist, prev


def shortest_path(adj, start, target):
    dist, prev = bfs(adj, start)
    if target not in dist:
        return None
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    return path[::-1]


def hamiltonian_paths(adj, start, cap=2000):
    target = len(adj)
    out = []

    def dfs(u, path, seen):
        if len(out) >= cap:
            return
        if len(path) == target:
            out.append(tuple(path))
            return
        for v in sorted(adj[u]):
            if v not in seen:
                seen.add(v)
                path.append(v)
                dfs(v, path, seen)
                path.pop()
                seen.remove(v)
                if len(out) >= cap:
                    return

    dfs(start, [start], {start})
    return out


def dfs_paths_length(adj, start, length, cap=2000):
    """All simple paths of exactly `length` nodes, three neighbour orderings."""
    out = []

    def order_fn(u, name):
        neigh = list(adj[u])
        if name == "asc":
            return sorted(neigh)
        if name == "deg_desc":
            return sorted(neigh, key=lambda v: (-len(adj[v]), v))
        return sorted(neigh, reverse=True)

    def dfs(u, path, seen, oname):
        if len(out) >= cap:
            return
        if len(path) == length:
            out.append(tuple(path))
            return
        for v in order_fn(u, oname):
            if v not in seen:
                seen.add(v)
                path.append(v)
                dfs(v, path, seen, oname)
                path.pop()
                seen.remove(v)
                if len(out) >= cap:
                    return

    for oname in ("asc", "deg_desc", "rev"):
        dfs(start, [start], {start}, oname)
        if len(out) >= cap:
            break
    return out[:cap]


def eulerian_trails(adj, start, cap=2000):
    """Eulerian circuits/paths from start; [] when the graph is not Eulerian."""
    nodes = list(adj)
    odd = [n for n in nodes if len(adj[n]) % 2 == 1]
    if len(odd) > 2:
        return []
    if len(odd) == 2 and start not in odd:
        return []
    mult = defaultdict(list)
    for u in nodes:
        for v in adj[u]:
            if u < v:
                mult[frozenset((u, v))].append((u, v))
    edge_use = defaultdict(int)
    out = []

    def dfs(u, path):
        if len(out) >= cap:
            return
        if all(edge_use[e] >= len(mult[e]) for e in mult):
            out.append(path[:])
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
            if len(out) >= cap:
                return

    dfs(start, [start])
    return out


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

def physical_orders():
    return [
        ("row_major", tuple(GRID)),
        ("col_major", tuple(GRID[r * 7 + c] for c in range(7) for r in range(2))),
        ("serpentine", tuple(ROW0 + ROW1[::-1])),
        # A 2x7 spiral is the same walk as serpentine (two rows); recorded once.
        ("spiral", tuple(ROW0 + ROW1[::-1])),
        ("pin_color", tuple(["C03", "C10", "C14", "C02", "C07", "C13",
                            "C01", "C05", "C06", "C12", "C08", "C04",
                            "C09", "C11"])),
        ("pin_color_alt", tuple(["C03", "C10", "C14", "C02", "C07", "C13",
                                "C04", "C01", "C05", "C06", "C12", "C08",
                                "C09", "C11"])),
        ("interleaved", tuple(x for pair in zip(ROW0, ROW1) for x in pair)),
    ]


def build_orders(adj):
    physical = list(physical_orders())
    euler = []
    for start in ("C03", "C12"):
        for p in eulerian_trails(adj, start):
            euler.append((f"graph:eulerian:{start}", p))
    ham = []
    for start in ("C03", "C12"):
        for p in hamiltonian_paths(adj, start):
            ham.append((f"graph:hamiltonian:{start}", p))
    short = []
    for start in ("C03", "C12"):
        for target in sorted(adj):
            if target == start:
                continue
            p = shortest_path(adj, start, target)
            if p:
                short.append((f"graph:shortest:{start}->{target}", tuple(p)))
    dfs = []
    for start in ("C03", "C12"):
        for p in dfs_paths_length(adj, start, 11, cap=2000):
            dfs.append((f"graph:dfs11:{start}", p))

    seen = set()
    out = []
    for name, seq in physical + euler + ham + short + dfs:
        if seq not in seen:
            seen.add(seq)
            out.append((name, seq))
    return out, {
        "physical": len(physical),
        "eulerian": len(euler),
        "hamiltonian": len(ham),
        "shortest": len(short),
        "dfs11": len(dfs),
        "unique_orders": len(out),
    }


# ---------------------------------------------------------------------------
# Candidate generation
# ---------------------------------------------------------------------------

def arithmetic_variants(words12):
    if len(words12) != 12:
        return []
    w1, w7 = words12[0], words12[6]
    i1, i7 = r6.WIDX[w1], r6.WIDX[w7]
    new_sum = r6.WORDLIST[(i1 + i7) % 2048]
    new_step = r6.WORDLIST[(i1 + 7) % 2048]
    return [
        ("1+7=sum", words12[:7] + (new_sum,) + words12[8:]),
        ("1+7=step", words12[:7] + (new_step,) + words12[8:]),
    ]


def distance8_order(adj, seq, start):
    """Reorder so a node at graph distance 8 from start sits at position 8."""
    dist, _ = bfs(adj, start)
    targets = [n for n, d in dist.items() if d == 8 and n in seq]
    if not targets:
        return None
    target = targets[0]
    path = shortest_path(adj, start, target)
    if not path:
        return None
    rest = [c for c in seq if c not in path]
    new = tuple(path + rest)
    if len(new) == len(seq) and set(new) == set(seq):
        return new
    return None


def d3_covered(phrase):
    words = phrase.split() if isinstance(phrase, str) else tuple(phrase)
    if len(words) != 12 or words[0] not in D3_PINS:
        return False
    return any(set(words) == S for S in PINNED_SETS)


class CandidateBuilder:
    def __init__(self, manifest, max_derivs, max_seconds, t0):
        self.manifest = manifest
        self.max_derivs = max_derivs
        self.max_seconds = max_seconds
        self.t0 = t0
        self.buf = []
        self._local = set()
        self.stats = {
            "raw": 0,
            "checksum_valid": 0,
            "unique": 0,
            "d3_skipped": 0,
            "by_order": Counter(),
            "by_slice": Counter(),
        }
        self.budget_stop = False
        self.time_stop = False
        self.exhausted = False

    def add(self, phrase, order_name, slice_name):
        """Return a full batch when the buffer fills, else None."""
        self.stats["raw"] += 1
        self.stats["by_order"][order_name] += 1
        self.stats["by_slice"][slice_name] += 1
        words = phrase.split() if isinstance(phrase, str) else tuple(phrase)
        try:
            idxs = tuple(r6.WIDX[w] for w in words)
        except KeyError:
            return None
        ent = r6.entropy_if_valid_12(idxs)
        if ent is None:
            return None
        self.stats["checksum_valid"] += 1
        if ent in self.manifest or ent in self._local:
            return None
        if d3_covered(phrase):
            self.stats["d3_skipped"] += 1
            return None
        self._local.add(ent)
        self.stats["unique"] += 1
        self.buf.append((phrase, ent))
        if len(self.buf) >= BATCH:
            b = self.buf
            self.buf = []
            return b
        return None

    def remaining_derivs(self):
        return self.max_derivs - (self.stats["unique"] * PRIMARY_PATHS + len(self.buf) * PRIMARY_PATHS)

    def time_up(self):
        return time.time() - self.t0 > self.max_seconds

    def budget_up(self):
        return self.remaining_derivs() <= 0

    def flush(self):
        if self.buf:
            b = self.buf
            self.buf = []
            return b
        return None


def _unknown_completions(builder, arr_indices, missing_pos, order_name, slice_name):
    for _ent, full in r6.complete_slot_indices(arr_indices, missing_pos):
        b = builder.add(r6.idxs_to_phrase(full), order_name, slice_name)
        if b is not None:
            yield b


def _check_stall(builder):
    if builder.time_up():
        builder.time_stop = True
        return True
    if builder.budget_up():
        builder.budget_stop = True
        return True
    return False


def iter_batches(orders, manifest, max_derivs, max_seconds, t0):
    """Yield batches of (phrase, ent16) in priority order, with stats on exit."""
    builder = CandidateBuilder(manifest, max_derivs, max_seconds, t0)
    iter_batches.last_stats = builder.stats
    iter_batches.last_flags = {"budget_stop": False, "time_stop": False, "exhausted": False}

    def physical_gen():
        for name, seq in orders:
            if len(seq) != 14:
                continue
            if _check_stall(builder):
                return
            for dropped in itertools.combinations(seq, 2):
                subset = [c for c in seq if c not in dropped]
                words = resolve(subset)
                b = builder.add(" ".join(words), name, "drop2")
                if b is not None:
                    yield b
                for label, alt in arithmetic_variants(words):
                    b = builder.add(" ".join(alt), name, f"1+7:{label}")
                    if b is not None:
                        yield b
            core = [c for c in seq if c in CORE_IDS]
            if len(core) == 11:
                core_idx = [r6.WIDX[word(c)] for c in core]
                arr8 = [0] * 12
                arr8[:7] = core_idx[:7]
                arr8[8:] = core_idx[7:]
                yield from _unknown_completions(builder, arr8, 7, name, "unknown_pos8")
                yield from _unknown_completions(builder, core_idx + [0], 11, name, "unknown_end")

    def graph12_gen():
        for name, seq in orders:
            if len(seq) != 12:
                continue
            if _check_stall(builder):
                return
            words = resolve(seq)
            b = builder.add(" ".join(words), name, "graph12_resolved")
            if b is not None:
                yield b
            for label, alt in arithmetic_variants(words):
                b = builder.add(" ".join(alt), name, "1+7:graph12")
                if b is not None:
                    yield b
            d8 = distance8_order(adj_global, seq, seq[0])
            if d8 is not None and d8 != seq:
                b = builder.add(" ".join(resolve(d8)), name, "graph12_distance8")
                if b is not None:
                    yield b
            idxs = [r6.WIDX[w] for w in words]
            for p in range(12):
                yield from _unknown_completions(builder, idxs, p, name, f"unknown_pos{p}")

    def graph11_gen():
        for name, seq in orders:
            if len(seq) != 11:
                continue
            if _check_stall(builder):
                return
            words = resolve(seq)
            # The 11-card order is the known prefix; the 12th slot is the
            # unknown completed below.  An 11-word string is not a mnemonic.
            idxs = [r6.WIDX[w] for w in words] + [0]
            yield from _unknown_completions(builder, idxs, 11, name, "unknown_end")

    try:
        yield from physical_gen()
        yield from graph12_gen()
        yield from graph11_gen()
        final = builder.flush()
        if final is not None:
            yield final
        builder.exhausted = True
    finally:
        iter_batches.last_flags["budget_stop"] = builder.budget_stop
        iter_batches.last_flags["time_stop"] = builder.time_stop
        iter_batches.last_flags["exhausted"] = builder.exhausted


# The graph adjacency is used by distance8_order; set by main before iteration.
adj_global = {}


def run_selftest():
    assert len(GRID) == 14
    phys = dict(physical_orders())
    assert len(phys) == 7  # six named + one pin-color variant; spiral == serpentine
    # 2x7 geometry makes column-major == interleaved and serpentine == spiral.
    assert phys["col_major"] == phys["interleaved"]
    assert phys["serpentine"] == phys["spiral"]
    assert len(set(phys.values())) == 5
    assert all(len(v) == 14 for v in phys.values())
    assert len(list(itertools.combinations(GRID, 2))) == 91
    adj, _meta = load_graph(DEFAULT_GRAPH)
    assert len(adj) == 12, len(adj)
    odd = [n for n in adj if len(adj[n]) % 2 == 1]
    assert len(odd) > 2, odd
    assert eulerian_trails(adj, "C03") == []
    assert hamiltonian_paths(adj, "C03"), "expected Hamiltonian paths from C03"
    assert dfs_paths_length(adj, "C03", 11, cap=50), "expected length-11 DFS paths"
    _orders, counts = build_orders(adj)
    assert counts["hamiltonian"] > 0
    assert counts["dfs11"] > 0
    arr = [r6.WIDX[w] for w in r6.CORK_EXACT_11] + [0]
    comps = list(r6.complete_slot_indices(arr, 7))
    assert 100 <= len(comps) <= 160, len(comps)
    # D3 overlap guard: pinned-set phrases with a duck/senior lead are skipped.
    assert d3_covered("senior trophy duck alien horn key army fruit menu cactus skate globe")
    assert d3_covered("duck senior trophy alien horn key army mix menu cactus skate globe")
    assert not d3_covered("trophy senior duck alien horn key army fruit menu cactus skate globe")
    print(f"D1 selftest OK: physical={len(phys)} unique={len(set(phys.values()))} "
          f"(col_major==interleaved, serpentine==spiral) "
          f"orders={counts['unique_orders']} eulerian={counts['eulerian']} "
          f"hamiltonian={counts['hamiltonian']} dfs11={counts['dfs11']} "
          f"unknown_slot_completions={len(comps)}")
    return 0


def _reverify(phrase, mode):
    import subprocess
    chk = subprocess.run(
        [sys.executable, os.path.join(REPO, "analyze", "verify.py"),
         *phrase.split(), "", mode],
        capture_output=True, text=True)
    return chk.returncode == 0 and "MATCH" in chk.stdout, chk


_W = {}


def _w_init(target):
    _W["target"] = target


def _w_batch(batch):
    target = _W["target"]
    pbkdf2 = r6._pbkdf2_sha512
    out = []
    for phrase, _ent in batch:
        seed = pbkdf2(phrase.encode("utf-8"), b"mnemonic")
        hit = r6._check_tier_a_seed(seed, target)
        if hit is not None:
            out.append((phrase, hit))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-derivations", type=int, default=3_000_000)
    ap.add_argument("--max-seconds", type=float, default=1200)
    ap.add_argument("--graph-json", default=DEFAULT_GRAPH)
    ap.add_argument("--d3-log", default=DEFAULT_D3_LOG)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        return run_selftest()

    global adj_global
    adj_global, graph_meta = load_graph(args.graph_json)
    orders, order_counts = build_orders(adj_global)
    print(f"target={TARGET}")
    print(f"graph: nodes={len(adj_global)} edges={sum(len(v) for v in adj_global.values())//2} "
          f"orders={order_counts['unique_orders']} "
          f"(eulerian={order_counts['eulerian']} ham={order_counts['hamiltonian']} "
          f"shortest={order_counts['shortest']} dfs11={order_counts['dfs11']})")

    d3_status = "unknown"
    if os.path.isfile(args.d3_log):
        with open(args.d3_log, errors="replace") as fh:
            log = fh.read()
        complete = all(s in log for s in ("pineapple_fruit", "shaker_mix", "sombrero_hat"))
        has_summary = "=== SUMMARY ===" in log and "TOTAL" in log
        if complete and has_summary:
            d3_status = "skip_orphan_complete"
        else:
            d3_status = "incomplete_missing_set"
    else:
        d3_status = "log_missing"
    print(f"D3 guard: {d3_status} ({args.d3_log})")
    if d3_status != "skip_orphan_complete":
        sys.stderr.write(
            "ERROR: D3 is not proven complete by the orphan log; this order does "
            "not run D3.  Inspect the log / orphan process and record the gap.\n"
        )
        return 2

    # Zero-repeat manifest (capture-only, 0 PBKDF2/Ed25519).
    t_manifest = time.time()
    seen, _tier_b2_prior, s0_added, preload_dt = r6.preload_prior_entropies()
    cap_stats, cap_dt = r7p.capture_r6_entropies(seen)
    print(f"manifest: total={len(seen):,} stage0_added={s0_added:,} "
          f"preload={preload_dt:.1f}s R6capture_raw={cap_stats['raw']:,} "
          f"valid={cap_stats['valid']:,} capture={cap_dt:.1f}s")

    t0 = time.time()
    batches = 0
    checked = 0
    derivs = 0
    hits = []
    ctx = get_context("fork")

    pool = ctx.Pool(args.workers, initializer=_w_init, initargs=(r6.TARGET_BYTES,))
    budget_stop = time_stop = False
    try:
        for batch in iter_batches(orders, seen, args.max_derivations, args.max_seconds, t0):
            if time.time() - t0 > args.max_seconds:
                time_stop = True
                break
            if derivs + len(batch) * PRIMARY_PATHS > args.max_derivations:
                budget_stop = True
                break
            batches += 1
            checked += len(batch)
            derivs += len(batch) * PRIMARY_PATHS
            res = pool.apply(_w_batch, (batch,))
            if res:
                hits.extend(res)
                break
    finally:
        pool.terminate()
        pool.join()

    elapsed = time.time() - t0
    stats = getattr(iter_batches, "last_stats", {})
    flags = getattr(iter_batches, "last_flags", {})
    budget_stop = budget_stop or flags.get("budget_stop", False)
    time_stop = time_stop or flags.get("time_stop", False)
    exhausted = flags.get("exhausted", False)

    if hits:
        phrase, mode = hits[0]
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(FOUND_FILE, "w") as fh:
            fh.write(f"phrase={phrase}\npassphrase=\npath={mode}\ntarget={TARGET}\n")
        ok, chk = _reverify(phrase, mode)
        print(f"*** EXACT MATCH [{mode}] phrase={phrase}")
        print(f"independent re-verify: rc={chk.returncode} match={ok}")
        print(f"recorded gitignored: {FOUND_FILE}")
        if not ok:
            print("WARNING: match did not re-verify independently; not recording as success")
            result = "match_unverified"
        else:
            result = "exact_match"
    else:
        result = "budget_stop" if budget_stop else ("time_stop" if time_stop else ("completed_negative" if exhausted else "partial"))

    print(f"D1 {result}: orders={order_counts['unique_orders']} batches={batches} "
          f"checked={checked:,} derivs={derivs:,} seconds={elapsed:.1f} "
          f"d3_guard={d3_status} budget_stop={budget_stop} time_stop={time_stop} "
          f"exhausted={exhausted}")
    print(f"D1 stats: raw={stats.get('raw', 0):,} checksum_valid={stats.get('checksum_valid', 0):,} "
          f"unique={stats.get('unique', 0):,} d3_skipped={stats.get('d3_skipped', 0):,}")

    out = {
        "script": "analyze/round7_d1_orders.py",
        "target": TARGET,
        "paths": ["m/44'/501'/0'/0'", "m/44'/501'/0'", "raw:seed[:32]"],
        "passphrase": "",
        "graph": {
            "path": args.graph_json,
            "nodes": len(adj_global),
            "edges": sum(len(v) for v in adj_global.values()) // 2,
            "order_counts": order_counts,
        },
        "d3_guard": d3_status,
        "d3_log": args.d3_log,
        "budget": {
            "max_derivations": args.max_derivations,
            "max_seconds": args.max_seconds,
            "workers": args.workers,
            "derivs": derivs,
            "seconds": round(elapsed, 2),
            "budget_stop": budget_stop,
            "time_stop": time_stop,
            "exhausted": exhausted,
        },
        "candidates": {
            "raw": stats.get("raw", 0),
            "checksum_valid": stats.get("checksum_valid", 0),
            "unique": stats.get("unique", 0),
            "d3_skipped": stats.get("d3_skipped", 0),
            "by_slice": dict(stats.get("by_slice", {})),
            "by_order_top20": dict(Counter(stats.get("by_order", {})).most_common(20)),
        },
        "checked_phrases": checked,
        "derivations": derivs,
        "seconds": round(elapsed, 2),
        "result": result,
        "hits": hits[:5],
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=2, sort_keys=True, default=str)
    print(f"wrote {args.out}")
    return 4 if hits else 0


if __name__ == "__main__":
    sys.exit(main())