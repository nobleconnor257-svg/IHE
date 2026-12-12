"""Independent exact check of identification bounds for changes in correctness.

Run with Python 3.8 or newer, using only the standard library. The default
checks all small table pairs, every compatible table at the published
margins, all exact pooled counts and all upper caps. Use --all-intervals
to also test every inclusive pooled interval at the published margins.

Data source: Küper et al. (2025), Table 1, https://doi.org/10.2196/58660
The eight aggregate counts refer to correctness, not raw slider movements.
No individual-level records are needed. The other tables are mathematical
possibilities under reduced reporting, not observations or imputations.
"""

import argparse
from collections import defaultdict
from itertools import product
from math import gcd


# Keys are (initial correctness, advice correctness, final correctness).
PUBLISHED = {
    (0, 0, 0): 543, (0, 0, 1): 3, (0, 1, 0): 1245, (0, 1, 1): 139,
    (1, 0, 0): 82, (1, 0, 1): 487, (1, 1, 0): 6, (1, 1, 1): 2847,
}


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def margins(cells):
    """Cell order is (wrong-wrong, wrong-right, right-wrong, right-right)."""
    ww, wr, rw, rr = cells
    return (sum(cells), rw + rr, wr + rr)


def coefficients(good, bad):
    """Compute constants from (total, initially correct, finally correct)."""
    n, m, f = good
    h, j, k = bad
    if not (0 <= m <= n and 0 <= f <= n and 0 <= j <= h and 0 <= k <= h):
        raise ValueError("Invalid accuracy margins")
    if m == n or j == 0:
        return None   # A conditional rate is undefined, never imputed as zero.
    a, b = f - m, j - k
    return (max(0, a), min(n - m, f), max(0, b), min(j, h - k),
            a + b, n - m, j)


def bounds(constants, low, high):
    """Return exact contrast numerator extrema or None if no contrast exists.

    The common positive denominator is (n - m) * j. If x is the repair
    count under correct advice and y the loss count under wrong advice,
    the numerator equals j*x - (n-m)*y. A pooled count interval constrains
    x+y, since total changes T = 2*(x+y) - (a+b). The endpoint choices
    follow by maximizing x and minimizing y, or the reverse.
    """
    if constants is None:
        return None
    xmin, xmax, ymin, ymax, offset, p, q = constants
    smin = max(xmin + ymin, (low + offset + 1) // 2)
    smax = min(xmax + ymax, (high + offset) // 2)
    if smin > smax:
        return None
    xlow = max(xmin, smin - ymax)
    yhigh = min(ymax, smax - xlow)
    xhigh = min(xmax, smax - ymin)
    ylow = max(ymin, smin - xhigh)
    return q * xlow - p * yhigh, q * xhigh - p * ylow


def small_checks(limit):
    # Independent oracle. Generate all cells directly, then group by margins.
    tables = [cells for cells in product(range(limit + 1), repeat=4)
              if sum(cells) <= limit]
    groups = defaultdict(list)
    for g, b in product(tables, repeat=2):
        good, bad = margins(g), margins(b)
        p, q = g[0] + g[1], b[2] + b[3]
        t = g[1] + g[2] + b[1] + b[2]
        score = g[1] * q - b[2] * p if p and q else None
        groups[good, bad].append((t, score))
    checks = invalid = undefined = 0
    for (good, bad), rows in groups.items():
        c = coefficients(good, bad)
        if c is None:
            undefined += 1
        n = good[0] + bad[0]
        for lo in range(n + 1):
            for hi in range(lo, n + 1):
                scores = [v for t, v in rows if lo <= t <= hi and v is not None]
                direct = (min(scores), max(scores)) if scores else None
                if direct is None and c is not None:
                    invalid += 1
                calc = bounds(c, lo, hi)
                require(calc == direct, (good, bad, lo, hi, calc, direct))
                checks += 1
    print(f"Small checks, 0 to {limit} trials per stratum")
    print(f"  {len(tables)**2:,} pairs of tables, {len(groups):,} margin pairs")
    print(f"  {undefined:,} margin pairs with at least one zero denominator")
    print(f"  {checks:,} interval checks, including {invalid:,} infeasible intervals")
    print("  Zero discrepancies")


def completions(m):
    # Direct oracle for each published stratum. Vary the right-right count,
    # reconstruct all other cells, then reject any table with a negative cell.
    n, initial, final = m
    for rr in range(n + 1):
        tab = (n - initial - final + rr, final - rr, initial - rr, rr)
        if min(tab) >= 0:
            yield tab


def integer_percentage_bin(display, step, n):
    """Exact count limits for a rounded percentage (nearest, half upward)."""
    # display - step/2 <= 100*T/n < display + step/2
    return (max(0, ((2 * display - step) * n + 199) // 200),
            min(n, ((2 * display + step) * n - 1) // 200))


def published_checks(all_intervals):
    g0, b0 = [tuple(PUBLISHED[i, a, f] for i, f in product((0, 1), repeat=2))
              for a in (1, 0)]
    good, bad = margins(g0), margins(b0)
    n = good[0] + bad[0]
    p, q = g0[0] + g0[1], b0[2] + b0[3]
    d = p * q
    c = coefficients(good, bad)
    t0 = g0[1] + g0[2] + b0[1] + b0[2]
    observed = g0[1] * q - b0[2] * p
    require((n, p, q, t0) == (5352, 1384, 569, 230), "Input check failed")
    counts = [0] * (n + 1)
    lows, highs = [d + 1] * (n + 1), [-d - 1] * (n + 1)
    ties = []
    for g, b in product(completions(good), completions(bad)):
        t = g[1] + g[2] + b[1] + b[2]
        num = q * g[1] - p * b[2]
        counts[t] += 1
        lows[t] = min(lows[t], num)
        highs[t] = max(highs[t], num)
        if num == 0:
            ties.append((t, g[1], b[2]))
    feasible = [t for t in range(n + 1) if counts[t]]
    positive = min(t for t in feasible if highs[t] > 0)
    require((sum(counts), counts[t0], positive) == (614732, 10, 332),
            "Count or sign threshold mismatch")
    require(gcd(p, q) == 1 and ties == [(3694, p, q)], ties)
    require(feasible == list(range(212, 3695, 2)), "Pooled count support")
    print("Published margins")
    print(f"  Correct advice {good}, wrong advice {bad}")
    print(f"  {sum(counts):,} compatible tables, {len(feasible):,} pooled counts")
    print(f"  Observed contrast {100 * observed / d:.6f} percentage points")
    print(f"  First positive at {positive}, exact ties (T, repair, loss) {ties}")
    low_num, high_num = d + 1, -d - 1
    for t in range(n + 1):
        direct = (lows[t], highs[t]) if counts[t] else None
        require(bounds(c, t, t) == direct, ("exact", t))
        low_num, high_num = min(low_num, lows[t]), max(high_num, highs[t])
        direct_cap = (low_num, high_num) if low_num <= high_num else None
        require(bounds(c, 0, t) == direct_cap, ("cap", t))
    print(f"  {n+1:,} exact counts and {n+1:,} upper caps checked")
    if all_intervals:
        tested = 0
        for lo in range(n + 1):
            low_num, high_num = d + 1, -d - 1
            for hi in range(lo, n + 1):
                low_num = min(low_num, lows[hi])
                high_num = max(high_num, highs[hi])
                direct = (low_num, high_num) if low_num <= high_num else None
                require(bounds(c, lo, hi) == direct, (lo, hi))
                tested += 1
        print(f"  {tested:,} inclusive intervals checked")
    print("  Zero discrepancies")
    print("Intervals and contrast extrema in percentage points")
    for lo, hi in [(0, n), (t0, t0), (330, 330), (332, 332), (0, 331),
                   integer_percentage_bin(4, 1, n), integer_percentage_bin(5, 5, n)]:
        low_num, high_num = bounds(c, lo, hi)
        print(f"  [{lo}, {hi}]  {sum(counts[lo:hi+1]):,} tables  "
              f"[{100 * low_num/d:.6f}, {100 * high_num/d:.6f}]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all-intervals", action="store_true")
    args = parser.parse_args()
    small_checks(5)
    published_checks(args.all_intervals)
