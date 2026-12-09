#!/usr/bin/env python3
"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads one batch of cases from /input/<id>.in and writes one answer per
case to /output/<id>.out (make.fun program/v1 file protocol).

Input format: first line T, then per case a line "N W" followed by N lines
"weight value".  Every case meets at least one of four bounds, so the
solver picks, per case, the cheapest exact method:

  * all usable items fit            -> sum of values
  * n * W small                     -> DP over capacities
  * n * sum(values) small           -> DP over values (min-weight DP)
  * n <= ~34                        -> meet in the middle
  * anything else (should not occur)-> Pareto-frontier DP (exact fallback)

Both DPs use a C-level trick: each item update is
``dp[w:] = map(max, dp[w:], map(v.__add__, dp[:W + 1 - w]))``,
which computes the new row from a snapshot of the old row, so every item
is used at most once and the inner loop runs in C.
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_weight(items, W):
    """Max value for each capacity 0..W. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for w, v in items:
        add = v.__add__
        dp[w:] = map(max, dp[w:], map(add, dp[:W + 1 - w]))
    return dp[W]


def dp_value(items, W, sum_v):
    """Min weight to reach each exact value 0..sum_v; answer is the
    largest value whose min weight fits in W."""
    dp = [INF] * (sum_v + 1)
    dp[0] = 0
    for w, v in items:
        add = w.__add__
        dp[v:] = map(min, dp[v:], map(add, dp[:sum_v + 1 - v]))
    for x in range(sum_v, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _subsets(part, W):
    """All (weight, value) pairs of subsets of part with weight <= W."""
    res = [(0, 0)]
    for w, v in part:
        res += [(sw + w, sv + v) for sw, sv in res if sw + w <= W]
    return res


def meet_in_the_middle(items, W):
    """Exact meet in the middle. n should be at most ~36."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    left.sort()
    # Pareto-compress the left half: increasing weight, strictly
    # increasing best value, so a binary search finds the best partner.
    lw = []
    lv = []
    best = -1
    for w, v in left:
        if v > best:
            best = v
            lw.append(w)
            lv.append(v)
    ans = 0
    for w, v in _subsets(items[half:], W):
        i = bisect_right(lw, W - w) - 1
        if i >= 0:
            tot = v + lv[i]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, W):
    """Exact fallback: keep the list of non-dominated (weight, value)
    pairs, item by item.  Both lists stay sorted by weight, so each
    merge is linear.  Used only if no bound above applies."""
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in frontier if a + w <= W]
        merged = []
        i = 0
        j = 0
        nf = len(frontier)
        nc = len(cand)
        while i < nf and j < nc:
            if frontier[i][0] <= cand[j][0]:
                merged.append(frontier[i])
                i += 1
            else:
                merged.append(cand[j])
                j += 1
        if i < nf:
            merged.extend(frontier[i:])
        if j < nc:
            merged.extend(cand[j:])
        frontier = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                frontier.append((a, b))
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    # Usable items only (weight <= W); value-0 items never change the
    # answer, so they are dropped.
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0:
        return 0
    sum_w = 0
    sum_v = 0
    for w, v in usable:
        sum_w += w
        sum_v += v
    if sum_w <= W:
        return sum_v

    cost_w = n * W          # DP over capacities, in cells
    cost_v = n * sum_v      # DP over values, in cells
    # Meet in the middle: ~2^(n/2) subsets per half, times a small
    # constant for generation + sort, in cell-equivalent units.
    cost_m = ((1 << (n // 2)) + (1 << (n - n // 2))) * 6

    if n <= 34 and cost_m <= cost_w and cost_m <= cost_v:
        return meet_in_the_middle(usable, W)
    if cost_w <= cost_v:
        if cost_w <= 3000000 and W <= 5000000:
            return dp_weight(usable, W)
        if cost_v <= 3000000 and sum_v <= 5000000:
            return dp_value(usable, W, sum_v)
    else:
        if cost_v <= 3000000 and sum_v <= 5000000:
            return dp_value(usable, W, sum_v)
        if cost_w <= 3000000 and W <= 5000000:
            return dp_weight(usable, W)
    if n <= 40:
        return meet_in_the_middle(usable, W)
    return pareto(usable, W)


def locate_io():
    """Return (input_path, output_path) for the file protocol.

    KNAPSACK_INPUT / KNAPSACK_OUTPUT override (local testing only).
    Otherwise the only .in file under /input, answered at /output.
    Returns (None, None) when there is no /input file, meaning the
    caller should fall back to stdin/stdout (local use only).
    """
    inp = os.environ.get("KNAPSACK_INPUT")
    if inp:
        return inp, os.environ.get("KNAPSACK_OUTPUT", "out.out")
    try:
        names = sorted(os.listdir("/input"))
    except OSError:
        names = []
    ins = [nm for nm in names if nm.endswith(".in")]
    if ins:
        stem = ins[0][:-3]
        return os.path.join("/input", ins[0]), os.path.join("/output", stem + ".out")
    return None, None


def main():
    in_path, out_path = locate_io()
    if in_path is None:
        data = sys.stdin.buffer.read()
        write_stdout = True
    else:
        with open(in_path, "rb") as f:
            data = f.read()
        write_stdout = False

    nums = list(map(int, data.split()))
    if not nums:
        answers = []
    else:
        pos = 0
        t = nums[0]
        pos = 1
        answers = []
        for _ in range(t):
            n = nums[pos]
            w_cap = nums[pos + 1]
            pos += 2
            items = [(nums[pos + 2 * i], nums[pos + 2 * i + 1])
                     for i in range(n)]
            pos += 2 * n
            answers.append(str(solve_case(items, w_cap)))

    text = "\n".join(answers)
    if answers:
        text += "\n"
    if write_stdout:
        sys.stdout.write(text)
    else:
        out_dir = os.path.dirname(out_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w") as f:
            f.write(text)


if __name__ == "__main__":
    main()
