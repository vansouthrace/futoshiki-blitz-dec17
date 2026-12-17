import os
import sys

sys.setrecursionlimit(10000)

# Per-size tables shared by every puzzle of the same N in a test file:
# peers, row/column units, and the lt/gt trim masks.
_CACHE = {}


def tables(n):
    hit = _CACHE.get(n)
    if hit is not None:
        return hit
    full = (1 << n) - 1
    lt = [0] * (n + 2)
    gt = [0] * (n + 2)
    for v in range(1, n + 2):
        lt[v] = (1 << (v - 1)) - 1
        gt[v] = full & ~((1 << v) - 1)
    peers = []
    for r in range(n):
        for c in range(n):
            ps = []
            base = r * n
            for k in range(n):
                if k != c:
                    ps.append(base + k)
                if k != r:
                    ps.append(k * n + c)
            peers.append(ps)
    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])
    hit = (full, lt, gt, peers, units)
    _CACHE[n] = hit
    return hit


def solve_one(n, grid, ineqs):
    m = n * n
    full, lt, gt, peers, units = tables(n)

    # inequality adjacency: (other, 1) means cell < other, -1 means cell > other
    adj = [[] for _ in range(m)]
    lo = [1] * m
    hi = [n] * m
    pairs = []
    for a, b in ineqs:
        adj[a].append((b, 1))
        adj[b].append((a, -1))
        pairs.append((a, b))
    # chain bounds by relaxation over the inequality DAG
    for _ in range(m):
        changed = False
        for a, b in pairs:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break

    degree = [len(adj[i]) for i in range(m)]

    def propagate(dom, queue):
        inq = bytearray(m)
        for q in queue:
            inq[q] = 1
        head = 0
        while True:
            while head < len(queue):
                cell = queue[head]
                head += 1
                inq[cell] = 0
                d = dom[cell]
                if d == 0:
                    return False
                if d & (d - 1) == 0:
                    nd_bit = ~d
                    for p in peers[cell]:
                        pd = dom[p]
                        if pd & d:
                            pd &= nd_bit
                            if pd == 0:
                                return False
                            dom[p] = pd
                            if not inq[p]:
                                inq[p] = 1
                                queue.append(p)
                for other, direction in adj[cell]:
                    od = dom[other]
                    d = dom[cell]
                    if direction == 1:
                        # cell < other
                        new_od = od & gt[(d & -d).bit_length()]
                        new_d = d & lt[od.bit_length()]
                    else:
                        # cell > other
                        new_od = od & lt[d.bit_length()]
                        new_d = d & gt[(od & -od).bit_length()]
                    if new_od != od:
                        if new_od == 0:
                            return False
                        dom[other] = new_od
                        if not inq[other]:
                            inq[other] = 1
                            queue.append(other)
                    if new_d != d:
                        if new_d == 0:
                            return False
                        dom[cell] = new_d
                        if not inq[cell]:
                            inq[cell] = 1
                            queue.append(cell)
            # queue drained: hidden singles in rows and columns
            found = False
            for unit in units:
                seen = 0
                twice = 0
                for cell in unit:
                    d = dom[cell]
                    twice |= seen & d
                    seen |= d
                if seen != full:
                    return False
                hidden = seen & ~twice
                if hidden:
                    for cell in unit:
                        d = dom[cell]
                        h = d & hidden
                        if h and h != d:
                            if h & (h - 1):
                                return False
                            dom[cell] = h
                            if not inq[cell]:
                                inq[cell] = 1
                                queue.append(cell)
                            found = True
            if not found:
                return True

    def search(dom):
        # MRV branching
        best = -1
        best_count = 99
        best_deg = -1
        for i in range(m):
            d = dom[i]
            if d & (d - 1):
                cnt = d.bit_count()
                if cnt < best_count or (cnt == best_count and degree[i] > best_deg):
                    best = i
                    best_count = cnt
                    best_deg = degree[i]
        if best == -1:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, [best]):
                result = search(child)
                if result is not None:
                    return result
        return None

    dom = [0] * m
    for i in range(m):
        g = grid[i]
        if g:
            dom[i] = 1 << (g - 1)
        else:
            # values lo[i]..hi[i] from the inequality-chain bounds
            dom[i] = ((1 << hi[i]) - 1) & ~((1 << (lo[i] - 1)) - 1)
    if not propagate(dom, list(range(m))):
        return grid
    solved = search(dom)
    if solved is None:
        return grid
    return [d.bit_length() for d in solved]


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        grid = nums[pos:pos + m]
        pos += m
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        solved = solve_one(n, grid, ineqs)
        for r in range(n):
            out_lines.append(" ".join(map(str, solved[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    try:
        for entry in sorted(os.listdir(in_dir)):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is None:
        sys.stdout.write(run(sys.stdin.buffer.read()))
        return
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    result = run(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
