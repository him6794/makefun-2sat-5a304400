# Fastest exact 2-SAT: iterative Kosaraju SCC, stdlib only.
# Literal v (1..n) -> node 2*(v-1) (true), literal -v -> node 2*(v-1)+1 (false).
# Clause (a or b) adds edges ~a -> b and ~b -> a.
import os, sys


def solve_instance(n, clauses):
    """clauses: list of (a, b) literal pairs. Returns assignment list of 0/1 or None."""
    N = 2 * n
    g = [[] for _ in range(N)]
    def nid(lit):
        v = abs(lit) - 1
        return 2 * v if lit > 0 else 2 * v + 1
    for a, b in clauses:
        na, nb = nid(a), nid(b)
        g[na ^ 1].append(nb)
        g[nb ^ 1].append(na)

    # Iterative Tarjan SCC on g only.
    index = [-1] * N
    low = [0] * N
    onstk = bytearray(N)
    stk = []
    comp = [-1] * N
    counter = 0
    label = 0
    for s in range(N):
        if index[s] >= 0:
            continue
        work = [(s, 0)]
        while work:
            node, ci = work[-1]
            if ci == 0:
                index[node] = low[node] = counter
                counter += 1
                stk.append(node)
                onstk[node] = 1
            recurse = False
            nbrs = g[node]
            while ci < len(nbrs):
                nxt = nbrs[ci]
                ci += 1
                if index[nxt] < 0:
                    work[-1] = (node, ci)
                    work.append((nxt, 0))
                    recurse = True
                    break
                if onstk[nxt] and index[nxt] < low[node]:
                    low[node] = index[nxt]
            if recurse:
                continue
            work.pop()
            if work:
                parent = work[-1][0]
                if low[node] < low[parent]:
                    low[parent] = low[node]
            if low[node] == index[node]:
                while True:
                    w = stk.pop()
                    onstk[w] = 0
                    comp[w] = label
                    if w == node:
                        break
                label += 1

    assign = [0] * n
    for v in range(n):
        ct, cf = comp[2 * v], comp[2 * v + 1]
        if ct == cf:
            return None
        # Components are emitted in topological order of the original graph
        # (first = source SCC); the variable is true when its true-literal
        # component comes after its false-literal component.
        assign[v] = 1 if ct < cf else 0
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
