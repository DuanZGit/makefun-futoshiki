#!/usr/bin/env python3
"""Futoshiki solver: bitmask domains, constraint propagation, MRV backtracking."""
import os
import sys


def solve_puzzle(n, givens, ineqs):
    n2 = n * n
    full = (1 << n) - 1

    rows = [list(range(r * n, (r + 1) * n)) for r in range(n)]
    cols = [list(range(c, n2, n)) for c in range(n)]
    units = rows + cols
    num_units = 2 * n

    # inequality u means cell a < cell b
    ineq_cells = []
    cell_cons = [[r, n + c] for r in range(n) for c in range(n)]
    for idx, (r1, c1, r2, c2) in enumerate(ineqs):
        a = r1 * n + c1
        b = r2 * n + c2
        cid = num_units + idx
        ineq_cells.append((a, b))
        cell_cons[a].append(cid)
        cell_cons[b].append(cid)

    num_cons = num_units + len(ineq_cells)
    lower_mask = [(1 << k) - 1 for k in range(n + 1)]
    upper_mask = [full ^ ((1 << k) - 1) for k in range(n + 1)]

    dom = [full] * n2
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)

    def propagate(dom, seeds=None, units=units, cell_cons=cell_cons,
                  num_units=num_units, ineq_cells=ineq_cells,
                  lower_mask=lower_mask, upper_mask=upper_mask,
                  full=full, num_cons=num_cons):
        q = []
        inq = [0] * num_cons
        if seeds is None:
            for cid in range(num_cons):
                q.append(cid)
                inq[cid] = 1
        else:
            for cid in seeds:
                if not inq[cid]:
                    inq[cid] = 1
                    q.append(cid)

        while q:
            cid = q.pop()
            inq[cid] = 0
            if cid < num_units:
                cells = units[cid]
                sing = 0
                union = 0
                dup = 0
                for j in cells:
                    d = dom[j]
                    if not d:
                        return False
                    if not (d & (d - 1)):
                        if sing & d:
                            return False
                        sing |= d
                    dup |= union & d
                    union |= d
                if union != full:
                    return False
                unique = union & ~dup
                if sing or unique:
                    not_sing = ~sing
                    for j in cells:
                        d = dom[j]
                        if d & (d - 1):
                            nd = d & not_sing
                            h = nd & unique
                            if h:
                                if h & (h - 1):
                                    return False
                                nd = h
                            if not nd:
                                return False
                            if nd != d:
                                dom[j] = nd
                                for c2 in cell_cons[j]:
                                    if not inq[c2]:
                                        inq[c2] = 1
                                        q.append(c2)
            else:
                a, b = ineq_cells[cid - num_units]
                da = dom[a]
                db = dom[b]
                if not da or not db:
                    return False
                maxb = db.bit_length() - 1
                mina = (da & -da).bit_length() - 1
                na = da & lower_mask[maxb]
                nb = db & upper_mask[mina + 1]
                if not na or not nb:
                    return False
                if na != da:
                    dom[a] = na
                    for c2 in cell_cons[a]:
                        if not inq[c2]:
                            inq[c2] = 1
                            q.append(c2)
                if nb != db:
                    dom[b] = nb
                    for c2 in cell_cons[b]:
                        if not inq[c2]:
                            inq[c2] = 1
                            q.append(c2)
        return True

    if not propagate(dom):
        return None

    def search(dom, propagate=propagate, cell_cons=cell_cons, n=n):
        best = -1
        bestc = n + 1
        bestmask = 0
        for i, d in enumerate(dom):
            if d & (d - 1):
                c = d.bit_count()
                if c < bestc:
                    best = i
                    bestc = c
                    bestmask = d
                    if c == 2:
                        break
        if best < 0:
            return dom
        m = bestmask
        while m:
            bit = m & -m
            m ^= bit
            nd = dom.copy()
            nd[best] = bit
            if propagate(nd, cell_cons[best]):
                res = search(nd)
                if res is not None:
                    return res
        return None

    res = search(dom)
    if res is None:
        return None
    valstr = [""] + [str(i) for i in range(1, n + 1)]
    out = []
    for r in range(n):
        base = r * n
        out.append(" ".join(valstr[res[base + c].bit_length()] for c in range(n)))
    return "\n".join(out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read().split()
        pos = 0
        t = int(data[pos])
        pos += 1
        chunks = []
        for _ in range(t):
            n = int(data[pos])
            k = int(data[pos + 1])
            pos += 2
            givens = [int(x) for x in data[pos:pos + n * n]]
            pos += n * n
            ineqs = []
            for _ in range(k):
                r1 = int(data[pos])
                c1 = int(data[pos + 1])
                r2 = int(data[pos + 2])
                c2 = int(data[pos + 3])
                pos += 4
                ineqs.append((r1, c1, r2, c2))
            chunks.append(solve_puzzle(n, givens, ineqs))
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w", encoding="ascii", newline="\n") as f:
            f.write("\n".join(chunks))
            f.write("\n")


if __name__ == "__main__":
    main()
