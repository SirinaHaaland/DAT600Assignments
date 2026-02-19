import csv
import matplotlib.pyplot as plt

def read_csv(filename, time_col):
    xs, ys = [], []
    with open(filename, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            xs.append(int(row["n"]))
            ys.append(float(row[time_col]))
    return xs, ys

py_file = "Plots/python_times.csv"
cs_file = "Plots/csharp_times.csv"

py_n, py_t = read_csv(py_file, "python_seconds")
cs_n, cs_t = read_csv(cs_file, "csharp_seconds")

plt.plot(py_n, py_t, marker="o", label="Merge sort (Python)")
plt.plot(cs_n, cs_t, marker="o", label="Merge sort (C#)")
plt.xlabel("Input size n")
plt.ylabel("Time (seconds)")
plt.title("Task 2: True execution time vs n (Merge sort)")
plt.legend()
plt.grid(True)
plt.savefig("Assignment1\Plots\task2_compare.png", dpi=200)
# plt.show()
