import gc
import sys
from array import array
from contextlib import ExitStack
from tempfile import TemporaryDirectory
from pathlib import Path
from data_structures.priority import Heap
from algorithms.sorting import run


def measure(n):
    a = list(range(n))
    b = array("i", a)
    cycle = []
    cycle.append(cycle)
    del cycle
    return {
        "list shallow bytes": sys.getsizeof(a),
        "compact bytes": sys.getsizeof(b),
        "unreachable objects in generation 0 collection (process-wide)": gc.collect(0),
    }


def cache(requests, capacity, policy):
    if capacity < 1:
        raise ValueError("Capacity must be positive")
    entries = {}
    for time, key in enumerate(requests):
        hit = key in entries
        victim = None
        if not hit:
            if len(entries) == capacity:

                def rank(k):
                    first, last, count = entries[k]
                    return {"FIFO": first, "LRU": last, "LFU": (count, first)}[policy]

                victim = min(entries, key=rank)
                del entries[victim]
            entries[key] = [time, time, 0]
        entries[key][1] = time
        entries[key][2] += 1
        yield dict(
            request=key, hit=hit, evicted=victim, contents=" ".join(map(str, entries))
        )


def merge_files(files):
    heap = Heap()
    for i, f in enumerate(files):
        line = f.readline()
        if line:
            heap.add((int(line), i))
    while heap:
        x, i = heap.pop()
        yield x
        line = files[i].readline()
        if line:
            heap.add((int(line), i))


def external(values, size=5):
    if size < 1:
        raise ValueError("Positive run size required")
    with TemporaryDirectory() as directory, ExitStack() as stack:
        files = []
        for i in range(0, len(values), size):
            block = run(values[i : i + size], "merge")[0]
            path = Path(directory) / str(i)
            path.write_text("".join(f"{x}\n" for x in block))
            files.append(stack.enter_context(path.open()))
        yield from merge_files(files)
