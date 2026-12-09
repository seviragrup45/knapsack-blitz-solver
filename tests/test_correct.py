"""Correctness tests for main.py: solver vs independent references.

References (written independently of main.py, textbook style):
  - brute force (n <= 15)
  - plain-loop DP over capacities (small W)
  - plain-loop DP over values (small total value)
  - independent meet-in-the-middle (n <= 30, huge weights/values)
"""
import random
import sys
from bisect import bisect_right

import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import solve_case


def ref_bruteforce(items, W):
    best = 0
    n = len(items)
    for mask in range(1 << n):
        w = v = 0
        for i in range(n):
            if mask >> i & 1:
                w += items[i][0]
                v += items[i][1]
        if w <= W and v > best:
            best = v
    return best


def ref_dp_weight(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        for cap in range(W, w - 1, -1):
            if dp[cap - w] + v > dp[cap]:
                dp[cap] = dp[cap - w] + v
    return dp[W]


def ref_dp_value(items, W):
    total_v = sum(v for _, v in items)
    INF = float('inf')
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        for val in range(total_v, v - 1, -1):
            if dp[val - v] + w < dp[val]:
                dp[val] = dp[val - v] + w
    best = 0
    for val in range(total_v + 1):
        if dp[val] <= W:
            best = val
    return best


def ref_mitm(items, W):
    # Independent MITM: recursive subset enumeration, dict-based merge.
    n = len(items)
    mid = n // 2

    def gen(part):
        out = {0: 0}
        for w, v in part:
            for sw, sv in list(out.items()):
                nw = sw + w
                if nw <= W and sv + v > out.get(nw, -1):
                    out[nw] = sv + v
        return out

    left = gen(items[:mid])
    lw = sorted(left)
    bestv = []
    m = -1
    for w in lw:
        m = max(m, left[w])
        bestv.append(m)
    ans = 0
    for w, v in gen(items[mid:]).items():
        i = bisect_right(lw, W - w) - 1
        if i >= 0:
            ans = max(ans, v + bestv[i])
    return ans


def ref(items, W):
    """Pick an independent reference method for this instance."""
    n = len(items)
    if n <= 15:
        return ref_bruteforce(items, W)
    if W <= 5000:
        return ref_dp_weight(items, W)
    if sum(v for _, v in items) <= 5000:
        return ref_dp_value(items, W)
    return ref_mitm(items, W)


def main():
    random.seed(12345)
    fails = 0
    total = 0

    def check(items, W, tag):
        nonlocal fails, total
        total += 1
        got = solve_case(items, W)
        exp = ref(items, W)
        if got != exp:
            fails += 1
            print(f"FAIL {tag} n={len(items)} W={W} got={got} exp={exp}")

    # A: small random (like hidden 1500-case test)
    for _ in range(120):
        n = random.randint(0, 12)
        W = random.randint(0, 60)
        check([(random.randint(1, 40), random.randint(0, 100))
               for _ in range(n)], W, "A")
    # B: MITM regime, n 13..30, huge weights/values
    for _ in range(60):
        n = random.randint(13, 30)
        W = random.randint(10 ** 10, 10 ** 12)
        check([(random.randint(10 ** 10, 10 ** 12), random.randint(0, 10 ** 9))
               for _ in range(n)], W, "B")
    # C: DP-by-value regime (tiny values, huge weights)
    for _ in range(40):
        n = random.randint(20, 60)
        W = random.randint(10 ** 8, 10 ** 12)
        check([(random.randint(10 ** 8, 10 ** 12), random.randint(0, 10))
               for _ in range(n)], W, "C")
    # D: DP-by-weight regime (small W)
    for _ in range(40):
        n = random.randint(20, 100)
        W = random.randint(0, 500)
        check([(random.randint(1, W // 2 + 1) if W else 1, random.randint(0, 10 ** 6))
               for _ in range(n)], W, "D")
    # E: hand-made edges
    edges = [
        ([], 0), ([], 5), ([(5, 10)], 0), ([(10, 100)], 5),
        ([(3, 5), (4, 6)], 7), ([(2, 0), (3, 0)], 6),
        ([(5, 50), (3, 27), (3, 27)], 6), ([(10 ** 12, 10 ** 9)] * 4, 10 ** 18),
        ([(1, 1), (1, 1), (1, 1)], 2), ([(4, 10), (3, 9), (5, 11)], 7),
        ([(6, 30), (5, 20), (5, 20)], 10), ([(7, 100), (3, 40), (3, 40)], 6),
        ([(0, 5), (2, 7)], 2),
    ]
    for items, W in edges:
        check(items, W, "E")
    print(f"TOTAL {total} instances, FAILS {fails}")


if __name__ == "__main__":
    main()
