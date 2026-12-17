from random import Random
from data_structures.priority import Heap

# Worst time, extra space, stability for these implementations
METHODS = {
    "bubble": ("n²", "1", True),
    "selection": ("n²", "1", False),
    "insertion": ("n²", "1", True),
    "merge": ("n log n", "n", True),
    "quick": ("n²", "log n", False),
    "random quick": ("n²", "log n", False),
    "heap": ("n log n", "n", False),
    "bucket": ("n²", "n", True),
    "radix": ("d(n+10)", "n+10", True),
}


def run(values, method, seed=None):
    randrange = Random(seed).randrange if method == "random quick" else None
    a = list(values)
    comparisons = swaps = 0

    def less(x, y):
        nonlocal comparisons
        comparisons += 1
        return x < y

    def exchange(i, j):
        nonlocal swaps
        if i != j:
            swaps += 1
            a[i], a[j] = a[j], a[i]

    def merge(b):
        if len(b) < 2:
            return b
        m = len(b) // 2
        l, r = merge(b[:m]), merge(b[m:])
        out = []
        i = j = 0
        while i < len(l) and j < len(r):
            if less(r[j], l[i]):
                out.append(r[j])
                j += 1
            else:
                out.append(l[i])
                i += 1
        return out + l[i:] + r[j:]

    def quick(lo, hi):
        # Recurse only on the smaller partition to bound stack space.
        while lo < hi:
            if method == "random quick":
                exchange(randrange(lo, hi + 1), hi)
            i = lo
            for j in range(lo, hi):
                if less(a[j], a[hi]):
                    exchange(i, j)
                    i += 1
            exchange(i, hi)
            if i - lo < hi - i:
                quick(lo, i - 1)
                lo = i + 1
            else:
                quick(i + 1, hi)
                hi = i - 1

    n = len(a)
    if method == "bubble":
        for end in range(n - 1, 0, -1):
            for j in range(end):
                if less(a[j + 1], a[j]):
                    exchange(j, j + 1)
    elif method == "selection":
        for i in range(n):
            m = i
            for j in range(i + 1, n):
                if less(a[j], a[m]):
                    m = j
            exchange(i, m)
    elif method == "insertion":
        for i in range(1, n):
            while i and less(a[i], a[i - 1]):
                exchange(i, i - 1)
                i -= 1
    elif method == "merge":
        a = merge(a)
    elif method in ("quick", "random quick"):
        quick(0, n - 1)
    elif method == "heap":
        h = Heap(a)
        a = [h.pop() for _ in range(n)]
        comparisons, swaps = h.comparisons, h.swaps
    elif method in ("bucket", "radix"):
        if not n:
            return [], 0, 0
        low = high = a[0]
        for x in a[1:]:
            if less(x, low):
                low = x
            if less(high, x):
                high = x
        if method == "bucket":
            buckets = [[] for _ in a]
            for x in a:
                b = buckets[(x - low) * n // (high - low + 1)]
                i = len(b)
                while i and less(x, b[i - 1]):
                    i -= 1
                b.insert(i, x)
            a = [x for b in buckets for x in b]
        else:
            place = 1
            while place <= high - low:
                bins = [[] for _ in range(10)]
                for x in a:
                    bins[(x - low) // place % 10].append(x)
                a = [x for b in bins for x in b]
                place *= 10
    else:
        raise ValueError(method)
    return a, comparisons, swaps


def select(values, k, seed=None):
    """Zero-based randomized selection. Discard irrelevant partitions."""
    randrange = Random(seed).randrange
    a = list(values)
    if not 0 <= k < len(a):
        raise IndexError(k)
    while True:
        pivot = a[randrange(len(a))]
        left = [x for x in a if x < pivot]
        right = [x for x in a if x > pivot]
        if k < len(left):
            a = left
        elif k >= len(a) - len(right):
            k -= len(a) - len(right)
            a = right
        else:
            return pivot
