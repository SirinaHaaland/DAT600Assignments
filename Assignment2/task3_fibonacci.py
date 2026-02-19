"""
DAT600 Assignment 2 - Task 3 
Dynamic and Greedy Algorithms (using Fibonacci)

Requirements: Choose one dynamic programming (DP) problem and do:

1) Write the recurrence relation (the mathematical definition using smaller cases).
2) Implement it naively (direct recursion).
3) Implement it using the two DP techniques from lecture:
   - Top-down with memoization
   - Bottom-up tabulation
4) Try a greedy approach, and explain why it does or does not apply.
5) Record execution time for each approach.

Fibonacci definition (recurrence relation):
- Base cases: F(0) = 0, F(1) = 1
- For n >= 2: F(n) = F(n-1) + F(n-2)
To get the nth Fibonacci number, you add the previous two Fibonacci numbers.

This file contains four parts: 
naive recursion, top-down memoization, bottom-up tabulation, and then a greedy “attempt” 
section that explains in code comments why greedy does not apply, plus a timing driver 
to record execution times.
"""

from __future__ import annotations  # O(1): allows forward references in type hints

from time import perf_counter        # O(1): used for timing
from typing import Dict              # O(1): type hints only


# 1) Naive recursion (directly follows the recurrence)

def fib_naive(n: int) -> int:
    """
    Naive recursive Fibonacci.
    What it does:
    - If n is 0 or 1, return the base case value.
    - Otherwise return fib_naive(n-1) + fib_naive(n-2)

    Why it is slow in practice:
    It recomputes the same Fibonacci values many times.

    Example of recomputation for n = 5:
    fib(5)
      -> fib(4) + fib(3)
         fib(4)
           -> fib(3) + fib(2)   <-- fib(3) appears again here
         fib(3)
           -> fib(2) + fib(1)

    So fib(3) is computed twice, fib(2) is computed even more times, etc.
    The cost is exponential O(2^n) because every single call to the function 
    branches into two more calls, creating a massive tree of redundant 
    calculations that doubles in size with each increase in n.
    """

    # Input validation (not required, but helps avoid errors)
    if n < 0:                           # O(1)
        raise ValueError("n must be >= 0")  # O(1)

    # Base cases: constant-time returns
    if n == 0:                          # O(1)
        return 0                        # O(1)
    if n == 1:                          # O(1)
        return 1                        # O(1)

    # Recursive case:
    # This line is where the explosion of repeated work happens.
    # It makes TWO recursive calls, which create a large call tree.
    return fib_naive(n - 1) + fib_naive(n - 2)  # cost grows very fast with n -> O(2^n)


# 2) Top-down DP with memoization (recursion + saving results)

def fib_memo(n: int, memo: Dict[int, int] | None = None) -> int:
    """
    Top-down dynamic programming with memoization.
    Memoization:
    - When we compute fib(k) once, we store it in a table (memo[k] = answer).
    - If we later need fib(k) again, we do NOT recompute it.
      We just return memo[k] immediately.

    Effect: Every fib(k) for k = 0..n is computed at most once.
    So the total work grows roughly proportional to n, not explosively -> O(n)
    """

    if n < 0:                               # O(1)
        raise ValueError("n must be >= 0")  # O(1)

    # Initialize memo table on first call
    if memo is None:                         # O(1)
        memo = {0: 0, 1: 1}                  # O(1): store base cases

    # If already computed, return instantly (this is the "no recomputation" rule)
    if n in memo:                            # O(1) average-case dictionary lookup
        return memo[n]                       # O(1)

    # Otherwise compute and store
    # The recursive calls still happen, but now each distinct n is solved once.
    memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)  # amortized overall ~ O(n)
    return memo[n]                                            # O(1)


# 3) Bottom-up DP (tabulation)

def fib_bottom_up(n: int) -> int:
    """
    Bottom-up dynamic programming:
    - We compute answers for small n first.
    - We store them in a table.
    - We build up until we reach n.
    This avoids recursion entirely.
    You compute the smallest values first (F(0), F(1)), 
    then use them to compute F(2), then use those to compute F(3), 
    and so on until you reach F(n). This ensures each Fibonacci 
    number is computed exactly once. The runtime is O(n) (linear time) 
    because it uses a simple loop to calculate each number exactly once, 
    moving from 0 up to n. 
    Table meaning: table[i] will store F(i).
    """

    if n < 0:                               # O(1)
        raise ValueError("n must be >= 0")  # O(1)

    # Handle base cases immediately
    if n == 0:                              # O(1)
        return 0                            # O(1)
    if n == 1:                              # O(1)
        return 1                            # O(1)

    # Create table of size n+1
    table = [0] * (n + 1)                   # O(n): allocate and fill list
    table[0] = 0                            # O(1)
    table[1] = 1                            # O(1)

    # Fill table from 2 to n
    # Loop runs (n-1) times, each iteration does O(1) work.
    for i in range(2, n + 1):               # O(n) iterations
        table[i] = table[i - 1] + table[i - 2]  # O(1) arithmetic and indexing

    return table[n]                         # O(1)

# 4) Greedy attempt (and why it does not apply)

    """
    Greedy algorithms require a CHOICE at each step.
    A typical greedy problem looks like:
    "You have multiple possible actions; pick the locally best action and continue."
    Fibonacci does NOT have that structure.
    There is no decision like "choose left or right" or "choose the best next element".
    The recurrence is FIXED: F(n) must equal F(n-1) + F(n-2).
    So greedy is not a meaningful approach here.
    """

# Timing helper for the assignment: "record execution time"

def time_function(fn, n: int) -> tuple[int, float]:
    """
    Measure runtime of fn(n) using perf_counter (high-resolution timer).

    Returns:
    (result, elapsed_seconds)

    Note:
    Timing in Python is noisy. To reduce noise you could repeat and take min/avg,
    but this simple measurement is usually acceptable for a course assignment
    as long as you test multiple n values and explain what you did.
    """
    start = perf_counter()          # O(1)
    result = fn(n)                  # depends on fn
    end = perf_counter()            # O(1)
    return result, (end - start)    # O(1)


if __name__ == "__main__":
    # Choose some n values.
    # IMPORTANT:
    # - Naive recursion becomes extremely slow as n increases.
    # - Memo and bottom-up can handle much larger n.
    test_ns_naive = [5, 10, 20, 30, 35]      # keep these moderate so it finishes
    test_ns_fast = [5, 10, 20, 30, 35, 40, 45, 50]  # DP methods can go higher

    print("=== Naive recursion timings ===")
    for n in test_ns_naive:
        value, t = time_function(fib_naive, n)
        print(f"n={n:2d}  F(n)={value:<10d}  time={t:.6f}s")

    print("\n=== Top-down memoization timings ===")
    for n in test_ns_fast:
        value, t = time_function(fib_memo, n)
        print(f"n={n:2d}  F(n)={value:<10d}  time={t:.6f}s")

    print("\n=== Bottom-up tabulation timings ===")
    for n in test_ns_fast:
        value, t = time_function(fib_bottom_up, n)
        print(f"n={n:2d}  F(n)={value:<10d}  time={t:.6f}s")
