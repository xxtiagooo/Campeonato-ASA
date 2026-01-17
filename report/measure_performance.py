import subprocess
import glob
import time
import os
import sys


def get_n_m(filepath):
    with open(filepath, 'r') as f:
        line = f.readline()
        if not line:
            return "?", "?"
        parts = line.split()
        if len(parts) >= 2:
            return parts[0], parts[1]
    return "?", "?"


def run_tests():
    test_files = sorted(glob.glob("tests/gen_spec_*.txt"))

    print("| Test File | n | m | Time (s) | Status |")
    print("|---|---|---|---|---|")

    for test_file in test_files:
        n, m = get_n_m(test_file)
        start_time = time.time()
        try:
            # Use the same python interpreter as this script
            result = subprocess.run(
                [sys.executable, "p3.py"],
                stdin=open(test_file, 'r'),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True
            )
            elapsed = time.time() - start_time

            print(
                f"| {os.path.basename(test_file)} | {n} | {m} | {elapsed:.4f} | OK |")
        except subprocess.CalledProcessError:
            print(f"| {os.path.basename(test_file)} | {n} | {m} | - | Error |")
        except Exception as e:
            print(f"| {os.path.basename(test_file)} | {n} | {m} | - | {str(e)} |")


if __name__ == "__main__":
    run_tests()
