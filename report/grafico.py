import glob
import os
import subprocess
import sys
import time

import matplotlib.pyplot as plt

TEST_PATTERN = "tests/gen_spec_*.txt"


def analyze_instance(path):
    with open(path, "r") as f:
        tokens = f.read().split()
    if not tokens:
        return 0, 0, 0, 0

    it = iter(map(int, tokens))
    try:
        n = next(it)
        m = next(it)
    except StopIteration:
        return 0, 0, 0, 0

    pts = [0] * (n + 1)
    played = set()
    for _ in range(m):
        try:
            u = next(it)
            v = next(it)
            r = next(it)
        except StopIteration:
            break
        played.add((u, v))
        if r == 0:
            pts[u] += 1
            pts[v] += 1
        else:
            pts[r] += 3

    missing = []
    per_team = [[] for _ in range(n + 1)]
    for u in range(1, n + 1):
        for v in range(1, n + 1):
            if u != v and (u, v) not in played:
                idx = len(missing)
                missing.append((u, v))
                per_team[u].append(idx)
                per_team[v].append(idx)

    lp_count = 0
    for i in range(1, n + 1):
        idx_i = per_team[i]
        max_pts = pts[i] + 3 * len(idx_i)
        if any(pts[j] > max_pts for j in range(1, n + 1) if j != i):
            continue
        lp_count += 1

    return n, m, len(missing), lp_count


def measure_runtime(path):
    start = time.time()
    try:
        with open(path, "r") as fh:
            subprocess.run(
                [sys.executable, "p3.py"],
                stdin=fh,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
        elapsed = time.time() - start
        return elapsed, "OK"
    except subprocess.CalledProcessError:
        return None, "Error"


def effective_complexity(n, missing, lp_count):
    per_lp = 3 * missing + n
    return lp_count * per_lp


def main():
    test_files = sorted(glob.glob(TEST_PATTERN))
    if not test_files:
        print("No test files matched", TEST_PATTERN)
        return

    rows = []
    print("| Test | n | m | Missing | LPs | Complexity | Time (s) | Status |")
    print("|---|---|---|---|---|---|---|---|")

    for path in test_files:
        n, m, missing, lp_count = analyze_instance(path)
        comp = effective_complexity(n, missing, lp_count)
        elapsed, status = measure_runtime(path)
        time_str = f"{elapsed:.4f}" if elapsed is not None else "-"
        print(
            f"| {os.path.basename(path)} | {n} | {m} | {missing} | {lp_count} | {comp} | {time_str} | {status} |"
        )
        rows.append((n, m, comp, elapsed, status))

    filtered = [row for row in rows if row[3] is not None and row[4] == "OK"]
    if len(filtered) < 2:
        print("Not enough OK data points to plot.")
        return

    filtered.sort(key=lambda row: row[2])
    complexities = [row[2] for row in filtered]
    times = [row[3] for row in filtered]
    labels = [f"({row[0]},{row[1]})" for row in filtered]

    plt.figure(figsize=(10, 6))
    plt.plot(complexities, times, marker="o", linestyle="-", color="b")
    for x, y, lbl in zip(complexities, times, labels):
        plt.annotate(lbl, (x, y), textcoords="offset points",
                     xytext=(0, 10), ha="center", fontsize=8, rotation=45)

    plt.xlabel("Complexidade Teórica = f(n,m) = LPs * (3*Jogos em Falta + n)")
    plt.ylabel("Tempo de execução (s)")
    plt.title("Tempo vs Complexidade Teórica")
    plt.grid(True)
    plt.tight_layout()

    output_path = "grafico_complexidade_linear.png"
    plt.savefig(output_path)
    print(f"\nGrafico guardado como '{output_path}'")


if __name__ == "__main__":
    main()
