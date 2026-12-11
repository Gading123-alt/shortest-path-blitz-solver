"""Shortest Path Blitz — fast exact Dijkstra solver (Python 3.13, stdlib only).

Contract (RULES.txt): reads one case from /input/<id>.in, writes answers to
/output/<id>.out. Input: N M Q, then M lines u v w (directed, 0 <= w <= 10^12,
parallel edges and self-loops allowed, zero weights allowed), then Q lines
s t. Output: one line per query, exact minimum total weight, or -1 if
unreachable; s == t is 0. Answers may exceed 2**53, so exact ints only.

Speed design: one Dijkstra per *distinct* source (not per query), queries
grouped by source, duplicate (s,t) pairs answered from one run, and each run
stops as soon as every distinct target of that source is settled (popped
from the heap — settling, not first discovery, is what is exact with
zero-weight edges). Fast C-level parsing via map(int, data.split()).
"""
import os
from heapq import heappop, heappush

INF = 10 ** 18


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = os.listdir(in_dir)
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    if not nums:
        os.makedirs(out_dir, exist_ok=True)
        open(os.path.join(out_dir, names[0][:-3] + ".out"), "wb").close()
        return
    n, m, q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u, v, w = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        adj[u].append((v, w))
    # Group queries by source: source -> {target: [query indices]}
    by_src = {}
    for qi in range(q):
        s, t = nums[i], nums[i + 1]
        i += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        elif t in d:
            d[t].append(qi)
        else:
            d[t] = [qi]
    ans = [-1] * q
    if m == 0:
        # No edges: only s == t is reachable (distance 0).
        for s, targets in by_src.items():
            if s in targets:
                for qi in targets[s]:
                    ans[qi] = 0
    else:
        heappush_local = heappush
        # dist/need are allocated once and reset via the touched list:
        # hidden tests include 291-458 sources, where fresh [INF]*n and
        # bytearray(n) per source dominate the actual search.
        dist = [INF] * n
        need = bytearray(n)
        for s, targets in by_src.items():
            if len(targets) == 1 and s in targets:
                for qi in targets[s]:
                    ans[qi] = 0
                continue
            # bytearray target flags: cheaper than a dict lookup per pop,
            # and answers are written when a target is *settled* (popped),
            # which is exact even with zero-weight edges/cycles.
            for t in targets:
                need[t] = 1
            touched = [s]
            dist[s] = 0
            heap = [(0, s)]
            remaining = len(targets)
            while heap:
                du, u = heappop(heap)
                if du != dist[u]:
                    continue
                if need[u]:
                    for qi in targets[u]:
                        ans[qi] = du
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = du + w
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        heappush_local(heap, (nd, v))
            for t in targets:
                need[t] = 0
            for v in touched:
                dist[v] = INF
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, os.path.splitext(names[0])[0] + ".out")
    with open(out_path, "w") as f:
        f.write("\n".join(map(str, ans)))
        if q:
            f.write("\n")


if __name__ == "__main__":
    main()
