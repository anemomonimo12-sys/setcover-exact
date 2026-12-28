"""Exact minimum set cover solver.

Reads a batch of instances and writes, per instance, the exact minimum
number of subsets covering the universe, or -1 if impossible.

Method: bitmask subsets with duplicate/dominated subsets removed, a
greedy upper bound (with redundant subsets dropped), then iterative
deepening from a lower bound.  The decision search branches on the
uncovered element covered by the fewest subsets and prunes with a
disjoint-packing bound (elements no two of which share a subset each
need their own subset) and a top-gains bound (the largest `depth`
subset gains must reach the number of uncovered elements).  Failed
uncovered masks are memoised with the largest depth already proven
insufficient.
"""

import os
import sys


def solve_instance(u, masks):
    full = (1 << u) - 1
    uniq = [m for m in set(masks) if m]
    if not uniq:
        return -1
    union = 0
    for m in uniq:
        union |= m
    if union != full:
        return -1
    if full in uniq:
        return 1

    # Remove subsets dominated by a strictly larger subset.
    uniq.sort(key=int.bit_count, reverse=True)
    counts = [m.bit_count() for m in uniq]
    if counts[0] != counts[-1]:
        sets = []
        kept_counts = []
        for m, c in zip(uniq, counts):
            dominated = False
            for k, kc in zip(sets, kept_counts):
                if kc > c and m & k == m:
                    dominated = True
                    break
            if not dominated:
                sets.append(m)
                kept_counts.append(c)
    else:
        sets = uniq
    max_size = counts[0]

    # Per element: indices of subsets covering it, and the mask of
    # elements that can share a subset with it (packing bound).
    elem_idx = [[] for _ in range(u)]
    conf = [0] * u
    for i, s in enumerate(sets):
        m = s
        while m:
            lsb = m & -m
            e = lsb.bit_length() - 1
            elem_idx[e].append(i)
            conf[e] |= s
            m ^= lsb
    # Branch on the uncovered element with the fewest covering subsets.
    order_bits = [(1 << e, e)
                  for e in sorted(range(u), key=lambda e: len(elem_idx[e]))]
    # Packing order: elements conflicting with fewest others first.
    pack_bits = [(1 << e, e)
                 for e in sorted(range(u), key=lambda e: conf[e].bit_count())]

    def packing(uncovered, limit):
        bound = 0
        avail = uncovered
        for bit, e in pack_bits:
            if avail & bit:
                bound += 1
                if bound > limit:
                    return bound
                avail &= ~conf[e]
                if not avail:
                    break
        return bound

    # Greedy upper bound, then drop redundant subsets.
    uncovered = full
    chosen = []
    while uncovered:
        best = max(sets, key=lambda s: (s & uncovered).bit_count())
        chosen.append(best)
        uncovered &= ~best
    for i in range(len(chosen) - 1, -1, -1):
        rest = 0
        for j, s in enumerate(chosen):
            if j != i:
                rest |= s
        if rest == full:
            del chosen[i]
    upper = len(chosen)

    lower = packing(full, upper)
    cover_bound = -(-u // max_size)
    if cover_bound > lower:
        lower = cover_bound
    if lower >= upper:
        return upper

    failed = {}  # uncovered mask -> largest depth proven insufficient
    failed_get = failed.get

    def dfs(uncovered, depth):
        if not uncovered:
            return True
        if depth == 0:
            return False
        seen_depth = failed_get(uncovered)
        if seen_depth is not None and seen_depth >= depth:
            return False
        n = uncovered.bit_count()
        if n > depth * max_size or packing(uncovered, depth) > depth:
            failed[uncovered] = depth
            return False
        gains = [(s & uncovered).bit_count() for s in sets]
        if sum(sorted(gains, reverse=True)[:depth]) < n:
            failed[uncovered] = depth
            return False
        if depth == 1:
            ok = max(gains) == n
            if not ok:
                failed[uncovered] = depth
            return ok
        for bit, e in order_bits:
            if uncovered & bit:
                break
        cands = [(gains[i], sets[i] & uncovered) for i in elem_idx[e]]
        cands.sort(reverse=True)
        min_gain = n - (depth - 1) * max_size
        tried = []
        for gain, cand in cands:
            if gain < min_gain:
                break
            dominated = False
            for t in tried:
                if cand & t == cand:
                    dominated = True
                    break
            if dominated:
                continue
            tried.append(cand)
            if depth == 2:
                rem = uncovered & ~cand
                if any(s & rem == rem for s in sets):
                    return True
                continue
            if dfs(uncovered & ~cand, depth - 1):
                return True
        if seen_depth is None or depth > seen_depth:
            failed[uncovered] = depth
        return False

    for k in range(lower, upper):
        if dfs(full, k):
            return k
    return upper


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        u = nums[pos]
        m = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(m):
            k = nums[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << nums[pos]
                pos += 1
            masks.append(mask)
        answers.append(str(solve_instance(u, masks)))
    return ("\n".join(answers) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
                f.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
