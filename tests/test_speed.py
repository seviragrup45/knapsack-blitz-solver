"""Speed tests: synthetic batches mimicking the 10 hidden tests.

Each batch is written to a file, main.py is run on it as a subprocess
(through the KNAPSACK_INPUT/OUTPUT env protocol), timed wall-clock
including interpreter start, and its answers are checked against the
in-process solver.
"""
import os
import random
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from main import solve_case

random.seed(999)


def run_batch(cases, name):
    lines = [str(len(cases))]
    for W, items in cases:
        lines.append(f"{len(items)} {W}")
        lines += [f"{w} {v}" for w, v in items]
    inp = f"/tmp/speed-{name}.in"
    outp = f"/tmp/speed-{name}.out"
    with open(inp, "w") as f:
        f.write("\n".join(lines) + "\n")
    env = dict(os.environ, KNAPSACK_INPUT=inp, KNAPSACK_OUTPUT=outp)
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, os.path.join(ROOT, "main.py")], env=env)
    dt = time.perf_counter() - t0
    ok = False
    if r.returncode == 0:
        ans = open(outp).read().strip().split("\n")
        exp = [str(solve_case(items, W)) for W, items in cases]
        ok = ans == exp
    return dt, ok


def check(name, cases, cap):
    dt, ok = run_batch(cases, name)
    print(f"{name}: {dt * 1000:.0f} ms (cap {cap * 1000:.0f} ms) "
          f"answers-match={ok} cases={len(cases)}")


cases = []
for _ in range(1500):
    n = random.randint(1, 12)
    W = random.randint(0, 60)
    cases.append((W, [(random.randint(1, 40), random.randint(0, 100))
                      for _ in range(n)]))
check("h1-1500small", cases, 1.5)

items = [(random.randint(1, 10 ** 12), random.randint(0, 10 ** 9))
         for _ in range(15000)]
tot = sum(w for w, _ in items)
# Faithful to the hidden test: in case 3 the usable items must ALL fit
# in W = 9e11, so the usable ones are light (total <= 9e11) and the
# other 5000 are heavier than W.
light = [(random.randint(1, 9 * 10 ** 7), random.randint(0, 10 ** 9))
         for _ in range(10000)]
heavy = [(random.randint(9 * 10 ** 11 + 1, 10 ** 12), random.randint(0, 10 ** 9))
         for _ in range(5000)]
case3 = light + heavy
random.shuffle(case3)
check("h2-15000fit", [(tot, items), (10 ** 18, items), (9 * 10 ** 11, case3)], 1.5)

items = [(random.randint(1, 4000), random.randint(0, 10 ** 9)) for _ in range(250)]
items += [(random.randint(4001, 10 ** 12), random.randint(0, 10 ** 9))
          for _ in range(19750)]
random.shuffle(items)
check("h3-20000-w4000", [(4000, items)], 1.5)

cases = []
for _ in range(10):
    n = random.randint(40, 80)
    W = random.randint(200, 500)
    cases.append((W, [(random.randint(1, W), random.randint(0, 10 ** 6))
                      for _ in range(n)]))
for _ in range(10):
    n = random.randint(40, 80)
    cases.append((random.randint(10 ** 8, 10 ** 12),
                  [(random.randint(10 ** 8, 10 ** 12), random.randint(0, 10))
                   for _ in range(n)]))
for _ in range(10):
    n = random.randint(12, 26)
    cases.append((random.randint(10 ** 11, 10 ** 12),
                  [(random.randint(10 ** 11, 10 ** 12),
                    random.randint(10 ** 8, 10 ** 9)) for _ in range(n)]))
for _ in range(10):
    n = random.randint(50, 300)
    cases.append((10 ** 18, [(random.randint(1, 10 ** 12),
                               random.randint(0, 10 ** 9)) for _ in range(n)]))
check("h4-40mixed", cases, 1.5)

cases = []
for n in (26, 28, 30):
    its = [(random.randint(10 ** 11, 10 ** 12), random.randint(10 ** 8, 10 ** 9))
           for _ in range(n)]
    W = int(sum(w for w, _ in its) * random.uniform(0.4, 0.6))
    cases.append((W, its))
check("h5-mitm", cases, 1.6)

its = []
for _ in range(150):
    w = random.randint(1, 4000)
    its.append((w, w + 800 + random.randint(-5, 5)))
check("h6-v-w-plus-800", [(8000, its)], 1.6)

its = [(random.randint(1, 60), random.randint(0, 10 ** 9)) for _ in range(20000)]
check("h7-20000-w60", [(60, its)], 1.6)

cases = []
for _ in range(20):
    n = random.randint(80, 120)
    W = random.randint(500, 800)
    cases.append((W, [(random.randint(1, W // 2), random.randint(0, 10 ** 6))
                      for _ in range(n)]))
check("h8-20cases", cases, 1.6)

cases = []
for _ in range(2):
    its = [(random.randint(10 ** 9, 10 ** 12), random.randint(1, 4))
           for _ in range(500)]
    W = int(sum(w for w, _ in its) * 0.3)
    cases.append((W, its))
check("h9-500tinyvals", cases, 1.6)

cases = [
    (0, []), (5, []), (0, [(1, 5), (2, 6)]), (3, [(4, 10), (9, 20)]),
    (8, [(8, 13), (9, 50)]), (6, [(2, 0), (3, 0), (1, 0)]),
    (6, [(5, 50), (3, 27), (3, 27)]), (9, [(5, 4)]),
    (10 ** 18, [(10 ** 12, 10 ** 9)] * 5), (10 ** 12, [(10 ** 12, 10 ** 9)]),
]
check("h0-edges", cases, 1.0)
print("speed tests done")
