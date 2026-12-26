# Fastest exact 2-SAT: iterative Kosaraju SCC, stdlib only.
# Literal v (1..n) -> node 2*(v-1) (true), literal -v -> node 2*(v-1)+1 (false).
# Clause (a or b) adds edges ~a -> b and ~b -> a.
import os, sys


def solve_instance(n, clauses):
    """clauses: list of (a, b) literal pairs. Returns assignment list of 0/1 or None."""
    N = 2 * n
    g = [[] for _ in range(N)]
    rg = [[] for _ in range(N)]
    def nid(lit):
        v = abs(lit) - 1
        return 2 * v if lit > 0 else 2 * v + 1
    for a, b in clauses:
        na, nb = nid(a), nid(b)
        g[na ^ 1].append(nb)
        rg[nb].append(na ^ 1)
        g[nb ^ 1].append(na)
        rg[na].append(nb ^ 1)

    # First pass: iterative DFS, record finish order.
    visited = bytearray(N)
    order = []
    for s in range(N):
        if visited[s]:
            continue
        visited[s] = 1
        stack = [(s, 0)]  # (node, next-neighbour index)
        while stack:
            node, idx = stack[-1]
            if idx < len(g[node]):
                stack[-1] = (node, idx + 1)
                nxt = g[node][idx]
                if not visited[nxt]:
                    visited[nxt] = 1
                    stack.append((nxt, 0))
            else:
                order.append(node)
                stack.pop()

    # Second pass: assign components on the reversed graph, decreasing finish order.
    comp = [-1] * N
    label = 0
    for s in reversed(order):
        if comp[s] >= 0:
            continue
        comp[s] = label
        stack = [s]
        while stack:
            node = stack.pop()
            for nxt in rg[node]:
                if comp[nxt] < 0:
                    comp[nxt] = label
                    stack.append(nxt)
        label += 1

    assign = [0] * n
    for v in range(n):
        ct, cf = comp[2 * v], comp[2 * v + 1]
        if ct == cf:
            return None
        # Components are emitted in topological order of the original graph
        # (first = source SCC); the variable is true when its true-literal
        # component comes after its false-literal component.
        assign[v] = 1 if ct > cf else 0
    return assign


def solve_text(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n, m = nums[pos], nums[pos + 1]
        pos += 2
        clauses = []
        for _ in range(m):
            clauses.append((nums[pos], nums[pos + 1]))
            pos += 2
        res = solve_instance(n, clauses)
        if res is None:
            out.append("UNSAT")
        else:
            out.append("SAT")
            out.append(" ".join(map(str, res)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir):
        for name in sorted(os.listdir(in_dir)):
            if not name.endswith(".in"):
                continue
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read().decode()
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
                fh.write(solve_text(data))
        return
    sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
