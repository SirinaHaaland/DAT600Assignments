import random
import time
import csv
import matplotlib.pyplot as plt

# ---------- Merge sort (Python) ----------
def merge(left, right):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

def merge_sort(A):
    if len(A) <= 1:
        return A[:]
    mid = len(A) // 2
    left = merge_sort(A[:mid])
    right = merge_sort(A[mid:])
    return merge(left, right)

# ---------- Timing ----------
def time_merge_sort(n, repeats=5):
    times = []
    for _ in range(repeats):
        arr = [random.randint(0, 10**6) for _ in range(n)]
        start = time.perf_counter()
        merge_sort(arr)
        end = time.perf_counter()
        times.append(end - start)
    return sum(times) / len(times)

def main():
    # Use sizes that work nicely and include 10,000 (as task text suggests)
    ns = [500, 1000, 2000, 4000, 8000, 10000]
    repeats = 5

    out_csv = "Assignment1\Plots\python_times.csv"

    with open(out_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "python_seconds"])

        for n in ns:
            avg = time_merge_sort(n, repeats=repeats)
            print(f"Python: n={n}, avg={avg:.6f} seconds")
            writer.writerow([n, avg])

    # Optional: plot python alone (not required, but nice)
    # We'll also do a combined plot later with C results.
    xs = []
    ys = []
    with open(out_csv, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            xs.append(int(row["n"]))
            ys.append(float(row["python_seconds"]))

    plt.plot(xs, ys, marker="o", label="Merge sort (Python)")
    plt.xlabel("Input size n")
    plt.ylabel("Time (seconds)")
    plt.title("Task 2: Execution time vs n (Python merge sort)")
    plt.grid(True)
    plt.legend()
    plt.savefig("Assignment1\Plots\task2_python.png", dpi=200)
    # plt.show()

if __name__ == "__main__":
    main()
