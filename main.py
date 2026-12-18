"""Maximum Flow Blitz: exact maximum s-t flow for a batch of networks.

Reads from stdin (or the single /input/<id>.in file when present):
T, then per network "N M S D" followed by M lines "u v cap" for
directed edges. Prints one integer per network: the exact maximum
flow from S to D. A single network without the leading T is also
accepted when that is the only parse consuming every integer.

Method: Dinic's algorithm (BFS level graph, DFS blocking flow with
current-arc pointers) with an iterative deepening stack, so deep
level graphs cannot hit the recursion limit. Standard library
only, deterministic, no network.
"""

import os
import sys
from collections import deque


def max_flow(n, edges, source, sink):
    # graph[u] = list of [to, rev_index, capacity]
    graph = [[] for _ in range(n)]
    for u, v, cap in edges:
        if cap <= 0 or u == v:
            continue
        graph[u].append([v, len(graph[v]), cap])
        graph[v].append([u, len(graph[u]) - 1, 0])
    flow = 0
    level = [0] * n
    while True:
        for i in range(n):
            level[i] = -1
        level[source] = 0
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for to, _rev, cap in graph[u]:
                if cap > 0 and level[to] < 0:
                    level[to] = level[u] + 1
                    queue.append(to)
        if level[sink] < 0:
            return flow
        it = [0] * n
        # Iterative DFS for one augmenting path at a time in the
        # level graph; current-arc pointers keep total scanning low.
        while True:
            stack = [source]
            path = []  # (node, edge_index) pairs from source
            while stack and stack[-1] != sink:
                u = stack[-1]
                advanced = False
                gu = graph[u]
                i = it[u]
                while i < len(gu):
                    to, _rev, cap = gu[i]
                    if cap > 0 and level[to] == level[u] + 1:
                        it[u] = i
                        path.append((u, i))
                        stack.append(to)
                        advanced = True
                        break
                    i += 1
                if not advanced:
                    it[u] = len(gu)
                    level[u] = -1  # dead end in this phase
                    stack.pop()
                    if path:
                        path.pop()
            if not stack:
                break
            bottleneck = min(graph[u][i][2] for u, i in path)
            for u, i in path:
                edge = graph[u][i]
                edge[2] -= bottleneck
                graph[edge[0]][edge[1]][2] += bottleneck
            flow += bottleneck


def parse_networks(nums):
    """Return list of (n, edges, source, sink) or None if not exact."""
    if not nums:
        return []
    # Try leading-T form first.
    for with_t in (True, False):
        idx = 0
        t = 1
        if with_t:
            t = nums[0]
            idx = 1
            if t < 1 or t > 10000:
                continue
        networks = []
        ok = True
        for _ in range(t):
            if idx + 4 > len(nums):
                ok = False
                break
            n, m, s, d = nums[idx:idx + 4]
            idx += 4
            if n < 1 or m < 0 or not (0 <= s < n) or not (0 <= d < n):
                ok = False
                break
            if idx + 3 * m > len(nums):
                ok = False
                break
            edges = []
            for _ in range(m):
                u, v, cap = nums[idx], nums[idx + 1], nums[idx + 2]
                idx += 3
                if 0 <= u < n and 0 <= v < n:
                    edges.append((u, v, cap))
            networks.append((n, edges, s, d))
        if ok and idx == len(nums):
            return networks
    return None


def solve(data):
    nums = list(map(int, data.split()))
    networks = parse_networks(nums)
    if networks is None:
        return ""
    out = [str(max_flow(n, edges, s, d)) for n, edges, s, d in networks]
    return "\n".join(out) + ("\n" if out else "")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        names = []
    inputs = [n for n in names if n.endswith(".in")]
    if inputs:
        os.makedirs(out_dir, exist_ok=True)
        for name in inputs:
            with open(os.path.join(in_dir, name)) as fh:
                result = solve(fh.read())
            out_name = name[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.read()))


if __name__ == "__main__":
    main()
