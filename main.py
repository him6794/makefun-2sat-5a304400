# Fastest exact 2-SAT: iterative Kosaraju SCC, stdlib only.
# Literal v (1..n) -> node 2*(v-1) (true), literal -v -> node 2*(v-1)+1 (false).
# Clause (a or b) adds edges ~a -> b and ~b -> a.
import os, sys


def solve_instance(n, nums, pos, m):
    """Read m clause pairs from nums[pos:]; returns (assignment or None, new pos)."""
    N = 2 * n
    g = [[] for _ in range(N)]
    lit = [0] * (2 * n + 1)
    for v in range(1, n + 1):
        lit[v] = 2 * v - 2
        lit[-v] = 2 * v - 1
    _nums = nums; _lit = lit; _g = g
    for _ in range(m):
        a = _nums[pos]; b = _nums[pos + 1]; pos += 2
        na = _lit[a]; nb = _lit[b]
        _g[na ^ 1].append(nb)
        _g[nb ^ 1].append(na)

    # Recursive Tarjan SCC on g only.
    sys.setrecursionlimit(1000000)
    index = [-1] * N
    low = [0] * N
    onstk = bytearray(N)
    stk = []
    comp = [-1] * N
    counter = 0
    label = 0
    def strongconnect(v, _g=g, _idx=index, _low=low, _stk=stk, _on=onstk, _comp=comp):
        nonlocal counter, label
        _idx[v] = _low[v] = counter
        counter += 1
        _stk.append(v)
        _on[v] = 1
        for w in _g[v]:
            if _idx[w] < 0:
                strongconnect(w)
                if _low[w] < _low[v]:
                    _low[v] = _low[w]
            elif _on[w] and _idx[w] < _low[v]:
                _low[v] = _idx[w]
        if _low[v] == _idx[v]:
            w = _stk.pop()
            _on[w] = 0
            _comp[w] = label
            while w != v:
                w = _stk.pop()
                _on[w] = 0
                _comp[w] = label
            label += 1
    for s in range(N):
        if index[s] < 0:
            strongconnect(s)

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
