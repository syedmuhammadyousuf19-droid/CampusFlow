from pathlib import Path
from math import log2
from random import Random
from time import perf_counter_ns


def factorial(n):
    if n < 0:
        raise ValueError("Negative factorial")
    return 1 if n < 2 else n * factorial(n - 1)


def iterative(n):
    if n < 0:
        raise ValueError("Negative factorial")
    result = 1
    while n:
        result *= n
        n -= 1
    return result


def binary(a, x, lo=0, hi=None):
    if hi is None:
        hi = len(a)
    if lo >= hi:
        return -1
    mid = (lo + hi) // 2
    if a[mid] == x:
        return mid
    if a[mid] < x:
        return binary(a, x, mid + 1, hi)
    return binary(a, x, lo, mid)


def split_sum(a):
    if len(a) < 2:
        return a[0] if a else 0
    i = len(a) // 2
    return split_sum(a[:i]) + split_sum(a[i:])


def directories(folder):
    for p in Path(folder).iterdir():
        if p.is_symlink():
            continue
        if p.is_dir():
            yield from directories(p)
        else:
            yield str(p)


def permutations(s):
    if not s:
        return [""]
    return [c + t for i, c in enumerate(s) for t in permutations(s[:i] + s[i + 1 :])]


def linear(a, x):
    # At loop entry, no earlier position contains x.
    for i, v in enumerate(a):
        if v == x:
            return i, i + 1
    return -1, len(a)


def benchmark(n):
    a = list(range(n))
    rng = Random(11)
    for case, targets in [
        ("Best", [0] * 100),
        ("Average", [rng.randrange(n) for _ in range(100)]),
        ("Worst", [-1] * 100),
    ]:
        start = perf_counter_ns()
        results = [linear(a, t) for t in targets]
        ns = (perf_counter_ns() - start) / 100
        assert all(i == x for (i, _), x in zip(results, targets))
        yield dict(case=case, comparisons=sum(c for _, c in results) / 100, mean_ns=ns)


def growth(n):
    return dict(
        constant=1,
        log=log2(n),
        linear=n,
        linearithmic=n * log2(n),
        quadratic=n * n,
        cubic=n**3,
        exponential=2**n,
    )
