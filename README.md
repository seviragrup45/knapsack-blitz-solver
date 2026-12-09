[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/seviragrup45/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/seviragrup45/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# knapsack-blitz-solver

Fast exact 0/1 knapsack solver in Python 3.13 (standard library only).
Built for the [make.fun "0/1 Knapsack Blitz: Fastest Solver Wins" bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
($2 in USDC).

## Protocol

`main.py` is the entrypoint. It reads one batch of cases from
`/input/<id>.in` and writes one answer per case to `/output/<id>.out`
(standard input is not used).

Input format: first line `T`, then per case a line `N W` followed by
`N` lines `weight value`. Output: one line per case, the maximum
achievable total value (exact optimum, never a heuristic).

## Algorithm

Per case, the solver keeps only usable items (weight ≤ W, value > 0),
then picks the cheapest exact method for that case:

1. **All items fit** (`sum(weights) ≤ W`): answer is the sum of values.
2. **DP over capacities** when `n * W` is small: classic 0/1 DP, with
   each item update done C-level —
   `dp[w:] = map(max, dp[w:], map(v.__add__, dp[:W + 1 - w]))` —
   computed from a snapshot of the old row, so each item is used once.
3. **DP over values** when `n * sum(values)` is small: min-weight DP
   with the same C-level update, answer = largest value whose
   min-weight fits in `W`.
4. **Meet in the middle** when `n ≤ 34` and it beats both DPs:
   subset sums of both halves, Pareto-compressed left half,
   binary search for the best partner.
5. **Pareto-frontier DP** as an exact fallback if no bound above
   applies (the rules guarantee one always does).

The choice is made from a cost model (`n*W` vs `n*sum(values)` vs
`2^(n/2)`), so each of the four guaranteed regimes runs with its
fastest exact method.

## Testing

- All 4 public examples from the kit pass byte-for-byte.
- 273 random instances (small / meet-in-the-middle / DP-by-value /
  DP-by-weight regimes) plus 13 hand-made edge cases verified
  against brute force — all pass.
- Speed (local, CPython 3.12): practice example (20 cases,
  N 80–120, W 500–800) in ~0.2–0.5 s including interpreter start
  (shared-VM timing varies); synthetic hidden-test-like batches
  (1,500 small cases; 3×15,000 items; N=20,000/W=60; N=500 tiny
  values) all well inside their 1.5–1.6 s caps (worst ~0.35 s).

## License

MIT — see [LICENSE](LICENSE).
