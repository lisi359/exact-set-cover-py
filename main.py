"""Exact minimum set cover, batch solver.

Reads the single batch file in /input and writes answers to the matching
file in /output (falling back to stdin/stdout when /input is absent, which
keeps the brief's sample runnable locally).

Method per instance:
  * subsets as Python int bitmasks; duplicates, empty sets and dominated
    sets (a subset of another subset) are dropped;
  * a greedy cover gives an upper bound;
  * lower bounds: ceil(uncovered / largest set) and a packing bound
    (elements no two of which share a subset each need their own subset);
  * if the bounds meet, that is the answer; otherwise an iterative
    deepening decision search ("coverable with k subsets?") runs for
    k = lower bound, lower bound + 1, ... branching on an uncovered
    element with the fewest covering subsets (found via precomputed
    degree masks), pruning with both lower bounds and memoising failed
    (uncovered, k) states.
"""
import os
import sys


def solve_one(universe, masks):
    full = (1 << universe) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1

    # Drop empties/duplicates, then dominated sets: scanning largest
    # first, a set survives only if no already-kept set contains it.
    uniq = sorted({m for m in masks if m}, key=int.bit_count, reverse=True)
    sets = []
    for m in uniq:
        for kept in sets:
            if m & ~kept == 0:
                break
        else:
            sets.append(m)
    if sets[0] == full:
        return 1
    max_size = sets[0].bit_count()

    # Covering sets per element (largest first, as `sets` is sorted),
    # and each element's conflict mask: elements sharing a subset with it.
    elem_sets = [[] for _ in range(universe)]
    for m in sets:
        mm = m
        while mm:
            low = mm & -mm
            elem_sets[low.bit_length() - 1].append(m)
            mm ^= low
    conflict = [0] * universe
    for e in range(universe):
        c = 0
        for m in elem_sets[e]:
            c |= m
        conflict[e] = c
    # Packing-bound scan order: most constrained element first.
    pack_list = [(1 << e, conflict[e]) for e in
                 sorted(range(universe), key=lambda e: conflict[e].bit_count())]
    # Degree masks let the search find a minimum-degree uncovered element
    # with a few big-int ANDs instead of scanning every element.
    deg_masks = [0] * (max(len(c) for c in elem_sets) + 1)
    for e in range(universe):
        deg_masks[len(elem_sets[e])] |= 1 << e

    def packing(uncovered, cap):
        rem = uncovered
        cnt = 0
        for bit, conf in pack_list:
            if rem & bit:
                cnt += 1
                if cnt > cap:
                    return cnt
                rem &= ~conf
                if not rem:
                    break
        return cnt

    # Greedy upper bound.
    uncovered = full
    best = 0
    while uncovered:
        pick = 0
        pick_gain = -1
        for m in sets:
            gain = (m & uncovered).bit_count()
            if gain > pick_gain:
                pick_gain = gain
                pick = m
        uncovered &= ~pick
        best += 1

    lower = -(-universe // max_size)
    pack = packing(full, best)
    if pack > lower:
        lower = pack
    if lower >= best:
        return best

    failed = {}

    def coverable(uncovered, k):
        if not uncovered:
            return True
        if k == 0:
            return False
        seen = failed.get(uncovered)
        if seen is not None and seen >= k:
            return False
        if uncovered.bit_count() > k * max_size:
            failed[uncovered] = k
            return False
        if k == 1:
            for m in sets:
                if uncovered & ~m == 0:
                    return True
            failed[uncovered] = 1
            return False
        if packing(uncovered, k) > k:
            failed[uncovered] = k
            return False
        cand = None
        for dm in deg_masks:
            inter = uncovered & dm
            if inter:
                cand = elem_sets[(inter & -inter).bit_length() - 1]
                break
        for m in cand:
            if coverable(uncovered & ~m, k - 1):
                return True
        if failed.get(uncovered, -1) < k:
            failed[uncovered] = k
        return False

    for k in range(lower, best):
        if coverable(full, k):
            return k
    return best


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out = []
    for _ in range(nums[0]):
        universe, count = nums[pos], nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            k = nums[pos]
            pos += 1
            mask = 0
            for e in nums[pos:pos + k]:
                mask |= 1 << e
            pos += k
            masks.append(mask)
        out.append(str(solve_one(universe, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    names = []
    if os.path.isdir("/input"):
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    if names:
        os.makedirs("/output", exist_ok=True)
        for name in names:
            with open(os.path.join("/input", name), "rb") as fh:
                answer = solve(fh.read())
            with open(os.path.join("/output", name[:-3] + ".out"), "wb") as fh:
                fh.write(answer)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
