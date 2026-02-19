import math
import random
import matplotlib.pyplot as plt

def worst_case_array(n):
    # Reverse-sorted: tends to trigger worst-case behavior in insertion sort
    # and in simple quicksort pivot choices.
    return list(range(n, 0, -1))


def insertion_sort_steps(A):
    A = A[:]  # copy
    steps = 0

    for i in range(1, len(A)):
        key = A[i]
        steps += 1  # assignment/read of key

        j = i - 1
        steps += 1  # assignment of j

        # compare and shift
        while j >= 0:
            steps += 1  # comparison: j >= 0
            steps += 1  # comparison: A[j] > key (counted even if false next line checks)
            if A[j] > key:
                A[j + 1] = A[j]
                steps += 1  # assignment/shift
                j -= 1
                steps += 1  # decrement
            else:
                break

        A[j + 1] = key
        steps += 1  # insertion assignment

    return A, steps


def merge_steps(left, right):
    merged = []
    i = j = 0
    steps = 0

    while i < len(left) and j < len(right):
        steps += 1  # comparison i<len(left) and j<len(right) (treated as one step here)
        steps += 1  # compare left[i] <= right[j]
        if left[i] <= right[j]:
            merged.append(left[i])
            steps += 1  # append
            i += 1
            steps += 1  # increment
        else:
            merged.append(right[j])
            steps += 1
            j += 1
            steps += 1

    # copy leftovers
    while i < len(left):
        steps += 1
        merged.append(left[i]); steps += 1
        i += 1; steps += 1

    while j < len(right):
        steps += 1
        merged.append(right[j]); steps += 1
        j += 1; steps += 1

    return merged, steps

def merge_sort_steps(A):
    steps = 0
    n = len(A)
    if n <= 1:
        return A[:], steps

    mid = n // 2
    steps += 1  # computing mid

    left_sorted, left_steps = merge_sort_steps(A[:mid])
    right_sorted, right_steps = merge_sort_steps(A[mid:])
    steps += left_steps + right_steps

    merged, merge_count = merge_steps(left_sorted, right_sorted)
    steps += merge_count
    return merged, steps


def heapify_steps(A, n, i):
    steps = 0
    largest = i; steps += 1
    l = 2*i + 1; steps += 1
    r = 2*i + 2; steps += 1

    if l < n:
        steps += 1
        steps += 1  # compare A[l] > A[largest]
        if A[l] > A[largest]:
            largest = l; steps += 1

    if r < n:
        steps += 1
        steps += 1  # compare A[r] > A[largest]
        if A[r] > A[largest]:
            largest = r; steps += 1

    steps += 1  # compare largest != i
    if largest != i:
        A[i], A[largest] = A[largest], A[i]
        steps += 3  # swap counts as a few basic operations
        more_steps = heapify_steps(A, n, largest)
        steps += more_steps

    return steps

def heap_sort_steps(A):
    A = A[:]
    n = len(A)
    steps = 0

    # build max heap
    for i in range(n//2 - 1, -1, -1):
        steps += 1  # loop step
        steps += heapify_steps(A, n, i)

    # extract elements
    for i in range(n-1, 0, -1):
        steps += 1
        A[0], A[i] = A[i], A[0]
        steps += 3  # swap
        steps += heapify_steps(A, i, 0)

    return A, steps


def partition_steps(A, low, high):
    pivot = A[high]
    steps = 1
    i = low - 1
    steps += 1

    for j in range(low, high):
        steps += 1  # loop
        steps += 1  # compare A[j] <= pivot
        if A[j] <= pivot:
            i += 1; steps += 1
            A[i], A[j] = A[j], A[i]
            steps += 3  # swap

    A[i+1], A[high] = A[high], A[i+1]
    steps += 3
    return i+1, steps


def quicksort_steps_iterative(A):
    A = A[:]  # work on a copy
    steps = 0

    # stack holds subproblems we still need to sort: (low, high)
    stack = [(0, len(A) - 1)]
    steps += 1  # initial stack push

    while stack:
        steps += 1  # while-check / loop step
        low, high = stack.pop()
        steps += 1  # pop operation

        steps += 1  # compare low < high
        if low < high:
            p, part_steps = partition_steps(A, low, high)
            steps += part_steps

            # Push left and right subranges to the stack
            # (These are the recursive calls, but done manually)
            left = (low, p - 1)
            right = (p + 1, high)
            steps += 2  # creating tuples

            # Optional small trick: push larger segment first to keep stack smaller
            # (doesn't change worst-case n^2 comparisons for bad pivots)
            steps += 1  # compare segment sizes
            if (left[1] - left[0]) > (right[1] - right[0]):
                stack.append(left); steps += 1
                stack.append(right); steps += 1
            else:
                stack.append(right); steps += 1
                stack.append(left); steps += 1

    return A, steps



def run_task1(ns):
    results = {
        "Insertion": [],
        "Merge": [],
        "Heap": [],
        "Quick": []
    }

    for n in ns:
        arr = worst_case_array(n)

        _, s1 = insertion_sort_steps(arr)
        _, s2 = merge_sort_steps(arr)
        _, s3 = heap_sort_steps(arr)
        _, s4 = quicksort_steps_iterative(arr)

        results["Insertion"].append(s1)
        results["Merge"].append(s2)
        results["Heap"].append(s3)
        results["Quick"].append(s4)

    return results

ns = [50, 100, 200, 400, 800, 1600]
results = run_task1(ns)

for name, ys in results.items():
    plt.plot(ns, ys, marker="o", label=name)

plt.xlabel("Input size n")
plt.ylabel("Counted steps")
plt.title("Task 1: Step counts vs n (worst-case)")
plt.legend()
plt.grid(True)
plt.savefig("Assignment1\Plots\my_sorting_plot.png")
#plt.show()

