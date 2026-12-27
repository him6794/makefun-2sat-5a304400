# Fastest exact 2-SAT: iterative Kosaraju SCC, stdlib only.
# Literal v (1..n) -> node 2*(v-1) (true), literal -v -> node 2*(v-1)+1 (false).
# Clause (a or b) adds edges ~a -> b and ~b -> a.
import os, sys


def solve_instance(n, nums, pos, m):
    """Read m clause pairs from nums[pos:]; returns (assignment or None, new pos)."""
    N = 2 * n
    g = [[] for _ in range(N)]
    for _ in range(m):
        a = nums[pos]; b = nums[pos + 1]; pos += 2
        na = 2 * a - 2 if a > 0 else -2 * a - 1
        nb = 2 * b - 2 if b > 0 else -2 * b - 1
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
    _idx = index; _low = low; _on = onstk; _stk = stk; _comp = comp; _g = g
    _spop = _stk.pop
    for s in range(N):
        if _idx[s] >= 0:
            continue
        w_nodes = [s]
        w_ci = [0]
        while w_nodes:
            node = w_nodes[-1]
            ci = w_ci[-1]
            if ci == 0:
                _idx[node] = _low[node] = counter
                counter += 1
                _stk.append(node)
                _on[node] = 1
            nbrs = _g[node]
            ln = len(nbrs)
            while ci < ln:
                nxt = nbrs[ci]
                ci += 1
                if _idx[nxt] < 0:
                    w_ci[-1] = ci
                    w_nodes.append(nxt)
                    w_ci.append(0)
                    break
                if _on[nxt] and _idx[nxt] < _low[node]:
                    _low[node] = _idx[nxt]
            else:
                w_nodes.pop()
                w_ci.pop()
                if w_nodes:
                    parent = w_nodes[-1]
                    if _low[node] < _low[parent]:
                        _low[parent] = _low[node]
                if _low[node] == _idx[node]:
                    while True:
                        w = _spop()
                        _on[w] = 0
                        _comp[w] = label
                        if w == node:
                            break
                    label += 1
                continue
            # descended into a child: resume this frame later
            continue

    assign = [0] * n
    for v in range(n):
        ct, cf = comp[2 * v], comp[2 * v + 1]
        if ct == cf:
            return None, pos
        # Components are emitted in topological order of the original graph
        # (first = source SCC); the variable is true when its true-literal
        # component comes after its false-literal component.
        assign[v] = 1 if ct < cf else 0
    return assign, pos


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
        res, pos = solve_instance(n, nums, pos, m)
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
