"""Fastest shortest-path solver for the make.fun grader.

Reads the single case in /input/<id>.in: N M Q, M directed edges
"u v w" (w >= 0), then Q queries "s t". Writes one answer per query
to /output/<id>.out: the shortest distance, or -1 if unreachable.

Strategy: group queries by source and run one Dijkstra per distinct
source, stopping as soon as every target of that source is settled.
Adjacency is stored in flat lists and input is parsed from raw bytes
with map(int, ...) so parsing stays cheap on 60k edges / 50k queries.
Zero-weight edges are handled naturally by Dijkstra. Self-queries
answer 0 without touching the heap, and self-loop edges are dropped
at parse time because they can never shorten a path.
"""

import heapq
import os
import sys


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    n, m, q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u, v, w = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        if u != v:
            adj[u].append((v, w))
    queries = []
    by_source = {}
    for qi in range(q):
        s, t = nums[i], nums[i + 1]
        i += 2
        queries.append((s, t))
        if s == t:
            continue
        by_source.setdefault(s, []).append(qi)
    ans = [0] * q
    if not by_source:
        return ("\n".join(map(str, ans)) + "\n").encode()
    INF = float("inf")
    heappop = heapq.heappop
    heappush = heapq.heappush
    for s, qidx in by_source.items():
        targets = {}
        for qi in qidx:
            targets.setdefault(queries[qi][1], []).append(qi)
        remaining = len(targets)
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        settled = bytearray(n)
        while heap and remaining:
            du, u = heappop(heap)
            if settled[u]:
                continue
            settled[u] = 1
            if u in targets:
                for qi in targets.pop(u):
                    ans[qi] = du
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                if not settled[v]:
                    nd = du + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd, v))
        for t, qis in targets.items():
            for qi in qis:
                ans[qi] = -1
    return ("\n".join(map(str, ans)) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")] if os.path.isdir(in_dir) else []
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                result = solve(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
                fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
