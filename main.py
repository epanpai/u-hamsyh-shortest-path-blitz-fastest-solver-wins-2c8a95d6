#!/usr/bin/env python3
"""Exact shortest paths for a batch of queries on one directed graph.

Reads the only file in /input (N M Q, then M edges "u v w", then Q
queries "s t") and writes one answer per query to /output/<id>.out:
the least total weight of a directed s->t path, or -1 if unreachable.

Method: queries are grouped by source (repeated pairs deduplicated),
and one Dijkstra search runs per distinct source, stopping as soon as
every target asked from that source is settled.  Distances are exact
Python integers, so answers past 2**53 stay exact.  Edges are stored
as single ints (weight << 15 | head) and heap entries likewise
(distance << 15 | node; N <= 25000 < 2**15), which keeps the inner
loop free of tuple packing.  When every weight is small (<= 64) the
search uses Dial buckets keyed by distance instead of a heap of
nodes: small integer weights mean few distinct distances, so the
heap only ever holds bucket keys.  A shared dist array is reset via
the list of touched nodes, never rebuilt per source.

Parsing: the input format is fixed (decimal integers separated by
one space, LF after every line), so the separators are rewritten to
commas and the whole file is read as one JSON array by the C scanner
in _json -- about twice as fast as split()+int() on these sizes,
without importing the json package.  Any surprise falls back to
split()+int().
"""

import os
from heapq import heappop, heappush

INF = 1 << 62
MASK = (1 << 15) - 1

try:
    from _json import make_scanner as _make_scanner

    class _ScanContext:
        object_hook = None
        parse_float = float
        parse_int = int
        parse_constant = float
        strict = True
        object_pairs_hook = None

        def __init__(self):
            self.memo = {}

    _scan = _make_scanner(_ScanContext())
except ImportError:  # pragma: no cover - _json ships with CPython
    _scan = None


def parse_numbers(data):
    if _scan is not None:
        try:
            text = data.replace(b"\n", b",").replace(b" ", b",")
            if text.endswith(b","):
                text = text[:-1]
            return _scan((b"[" + text + b"]").decode(), 0)[0]
        except Exception:
            pass
    return list(map(int, data.split()))


def solve(data):
    nums = parse_numbers(data)
    n, m, q = nums[0], nums[1], nums[2]
    answers = [-1] * q
    if m == 0:
        # No edges: only s == t is reachable, at distance 0.
        base = 3
        for i in range(q):
            if nums[base] == nums[base + 1]:
                answers[i] = 0
            base += 2
        return answers

    adj = [[] for _ in range(n)]
    edge_end = 3 + 3 * m
    max_w = 0
    for u, v, w in zip(nums[3:edge_end:3], nums[4:edge_end:3],
                       nums[5:edge_end:3]):
        # Self-loops are kept: with w >= 0 they can never improve a
        # distance, so filtering them would only cost a branch.
        adj[u].append((w << 15) | v)
        if w > max_w:
            max_w = w

    # Group queries by source, deduplicating repeated (s, t) pairs.
    # s == t needs no special case: the source settles first at 0.
    by_source = {}
    for i, s, t in zip(range(q), nums[edge_end::2],
                       nums[edge_end + 1::2]):
        targets = by_source.get(s)
        if targets is None:
            by_source[s] = {t: [i]}
        else:
            idxs = targets.get(t)
            if idxs is None:
                targets[t] = [i]
            else:
                idxs.append(i)
    del nums

    dist = [INF] * n
    is_target = bytearray(n)
    small_weights = max_w <= 64
    mask = MASK
    inf = INF

    for source, targets in by_source.items():
        for t in targets:
            is_target[t] = 1
        remaining = len(targets)
        touched = [source]
        dist[source] = 0
        if small_weights:
            # Dial buckets: dict distance -> nodes, heap of distances.
            done = bytearray(n)
            buckets = {0: [source]}
            keys = [0]
            while keys:
                d = heappop(keys)
                for v in buckets.pop(d):
                    if dist[v] != d or done[v]:
                        continue
                    done[v] = 1
                    if is_target[v]:
                        remaining -= 1
                        if remaining == 0:
                            keys = []
                            break
                    for e in adj[v]:
                        nd = d + (e >> 15)
                        to = e & mask
                        if nd < dist[to]:
                            if dist[to] == inf:
                                touched.append(to)
                            dist[to] = nd
                            bucket = buckets.get(nd)
                            if bucket is None:
                                buckets[nd] = [to]
                                heappush(keys, nd)
                            else:
                                bucket.append(to)
            for v in touched:
                done[v] = 0
        else:
            heap = [source]  # encoded (0 << 15) | source
            while heap:
                entry = heappop(heap)
                v = entry & mask
                d = entry >> 15
                if d != dist[v]:
                    continue
                if is_target[v]:
                    remaining -= 1
                    if remaining == 0:
                        break
                for e in adj[v]:
                    nd = d + (e >> 15)
                    to = e & mask
                    if nd < dist[to]:
                        if dist[to] == inf:
                            touched.append(to)
                        dist[to] = nd
                        heappush(heap, (nd << 15) | to)
        for t, idxs in targets.items():
            is_target[t] = 0
            d = dist[t]
            if d != inf:
                for i in idxs:
                    answers[i] = d
        for v in touched:
            dist[v] = inf
    return answers


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        data = handle.read()
    answers = solve(data)
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "wb") as handle:
        handle.write(("\n".join(map(str, answers)) + "\n").encode())


if __name__ == "__main__":
    main()
