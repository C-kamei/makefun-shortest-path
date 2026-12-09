"""Fastest single-source shortest path solver.

Reads one case (N M Q, M directed edges u v w, Q queries s t) from the
single file in /input and writes one answer per query to /output.
Queries are grouped by source so each distinct source runs Dijkstra
once, stopping when every target asked from it is settled (unless the
targets cover so much of the graph that the check costs more than it
saves). Heap entries and edges are packed into single integers, which
is measurably faster than tuples in CPython. When every edge weight
is small, Dial's bucket Dijkstra replaces the binary heap. With many
distinct sources, distances live in a timestamped array instead of a
fresh list per source.
"""

import os
from heapq import heappop, heappush

INF = 10 ** 30
WMASK = (1 << 40) - 1  # weights are at most 10**12 < 2**40


def solve(data):
    a = list(map(int, data.split()))
    n, m, q = a[0], a[1], a[2]
    adj = [[] for _ in range(n)]
    maxw = 0
    # One iterator zipped with itself walks the flat int list in triples
    # without index arithmetic; measured ~16% faster than a[i] indexing
    # on the practice case (12.6ms -> 10.5ms for the edge loop).
    it = iter(a[3:3 + 3 * m])
    for u, v, w in zip(it, it, it):
        if w > maxw:
            maxw = w
        adj[u].append((v << 40) | w)
    queries = {}
    ans = [-1] * q
    it = iter(a[3 + 3 * m:3 + 3 * m + 2 * q])
    for idx, (s, t) in enumerate(zip(it, it)):
        if s == t:
            ans[idx] = 0
        else:
            queries.setdefault(s, []).append((t, idx))

    shift = n.bit_length()
    nmask = (1 << shift) - 1
    many = len(queries) > 20
    use_dial = maxw <= 128 and not many
    dist = [0] * n
    seen = [0] * n
    mark = 0
    # Local bindings: the relaxation loops below run per edge, so global
    # lookups for the heap functions and the weight mask are worth
    # hoisting out of them.
    push = heappush
    pop = heappop
    wmask = WMASK

    for s, qs in queries.items():
        targets = {t for t, _ in qs}
        use_t = len(targets) * 4 <= n
        if many:
            mark += 1
            dist[s] = 0
            seen[s] = mark
            heap = [s]
            rem = len(targets)
            while heap:
                key = pop(heap)
                u = key & nmask
                d = key >> shift
                if d != dist[u]:
                    continue
                if use_t and u in targets:
                    rem -= 1
                    if rem == 0:
                        break
                for code in adj[u]:
                    v = code >> 40
                    nd = d + (code & wmask)
                    if seen[v] != mark or nd < dist[v]:
                        seen[v] = mark
                        dist[v] = nd
                        push(heap, (nd << shift) | v)
            for t, idx in qs:
                if seen[t] == mark:
                    ans[idx] = dist[t]
        elif use_dial:
            dist2 = [INF] * n
            dist2[s] = 0
            size = maxw + 1
            buckets = [[] for _ in range(size)]
            buckets[0].append(s)
            cur = 0
            bidx = 0
            pending = 1
            rem = len(targets)
            while pending:
                bucket = buckets[bidx]
                if not bucket:
                    cur += 1
                    bidx += 1
                    if bidx == size:
                        bidx = 0
                    continue
                u = bucket.pop()
                pending -= 1
                if dist2[u] != cur:
                    continue
                if use_t and u in targets:
                    rem -= 1
                    if rem == 0:
                        break
                for code in adj[u]:
                    v = code >> 40
                    w = code & wmask
                    nd = cur + w
                    if nd < dist2[v]:
                        dist2[v] = nd
                        # w < size, so one conditional subtract replaces
                        # the modulo for the target bucket.
                        j = bidx + w
                        if j >= size:
                            j -= size
                        buckets[j].append(v)
                        pending += 1
            for t, idx in qs:
                d = dist2[t]
                if d != INF:
                    ans[idx] = d
        else:
            dist2 = [INF] * n
            dist2[s] = 0
            heap = [s]
            rem = len(targets)
            while heap:
                key = pop(heap)
                u = key & nmask
                d = key >> shift
                if d != dist2[u]:
                    continue
                if use_t and u in targets:
                    rem -= 1
                    if rem == 0:
                        break
                for code in adj[u]:
                    v = code >> 40
                    nd = d + (code & wmask)
                    if nd < dist2[v]:
                        dist2[v] = nd
                        push(heap, (nd << shift) | v)
            for t, idx in qs:
                d = dist2[t]
                if d != INF:
                    ans[idx] = d
    return "\n".join(map(str, ans)) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    out = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(out)


if __name__ == "__main__":
    main()
