from collections.abc import MutableMapping
from random import Random


class Pairs(MutableMapping):
    def __init__(self, ordered=False):
        self.a, self.ordered = [], ordered

    def slot(self, k):
        if not self.ordered:
            return next((i for i, p in enumerate(self.a) if p[0] == k), len(self.a))
        l, r = 0, len(self.a)
        while l < r:
            m = (l + r) // 2
            if self.a[m][0] < k:
                l = m + 1
            else:
                r = m
        return l

    def __getitem__(self, k):
        i = self.slot(k)
        if i == len(self.a) or self.a[i][0] != k:
            raise KeyError(k)
        return self.a[i][1]

    def __delitem__(self, k):
        self[k]
        self.a.pop(self.slot(k))

    def __setitem__(self, k, v):
        i = self.slot(k)
        if i < len(self.a) and self.a[i][0] == k:
            self.a[i] = k, v
        else:
            self.a.insert(i, (k, v))

    def __len__(self):
        return len(self.a)

    def __iter__(self):
        return (k for k, v in self.a)


def polynomial(k):
    h = 0
    for c in str(k):
        h = (31 * h + ord(c)) % 2147483647
    return h


class Hash(MutableMapping):
    """String keys. Probing repairs a cluster after deletion."""

    def __init__(self, probe=False):
        self.probe = probe
        self.a = [Pairs() for _ in range(8)]
        self.n = 0

    def slot(self, k):
        i = polynomial(k) % len(self.a)
        while self.probe and self.a[i] and k not in self.a[i]:
            i = (i + 1) % len(self.a)
        return i

    @property
    def load(self):
        return self.n / len(self.a)

    def __getitem__(self, k):
        return self.a[self.slot(k)][k]

    def __setitem__(self, k, v):
        bucket = self.a[self.slot(k)]
        self.n += k not in bucket
        bucket[k] = v
        if self.load > 0.6:
            old = list(self.items())
            self.a += [Pairs() for _ in self.a]
            for i in range(len(self.a) // 2):
                self.a[i] = Pairs()
            self.n = 0
            for key, value in old:
                self[key] = value

    def __delitem__(self, k):
        i = self.slot(k)
        del self.a[i][k]
        self.n -= 1
        if self.probe:
            i = (i + 1) % len(self.a)
            while self.a[i]:
                key, value = self.a[i].a.pop()
                self.n -= 1
                self[key] = value
                i = (i + 1) % len(self.a)

    def __len__(self):
        return self.n

    def __iter__(self):
        return (k for bucket in self.a for k in bucket)


class Tower:
    def __init__(self, key, value, h):
        self.key, self.value, self.next = key, value, [None] * h


class Skip(MutableMapping):
    def __init__(self):
        self.head, self.n, self.rng = Tower(None, None, 16), 0, Random(7)

    def path(self, k):
        p = self.head
        path = [None] * 16
        for i in range(15, -1, -1):
            while p.next[i] and p.next[i].key < k:
                p = p.next[i]
            path[i] = p
        return path

    def __getitem__(self, k):
        node = self.path(k)[0].next[0]
        if not node or node.key != k:
            raise KeyError(k)
        return node.value

    def __setitem__(self, k, v):
        path = self.path(k)
        node = path[0].next[0]
        if node and node.key == k:
            node.value = v
            return
        h = 1
        while h < 16 and self.rng.random() < 0.5:
            h += 1
        node = Tower(k, v, h)
        for i in range(h):
            node.next[i], path[i].next[i] = path[i].next[i], node
        self.n += 1

    def __delitem__(self, k):
        self[k]
        path = self.path(k)
        for i, p in enumerate(path):
            if p.next[i] and p.next[i].key == k:
                p.next[i] = p.next[i].next[i]
        self.n -= 1

    def __len__(self):
        return self.n

    def __iter__(self):
        p = self.head.next[0]
        while p:
            yield p.key
            p = p.next[0]


class Collection:
    def __init__(self, mode="set"):
        self.mode, self.map = mode, Hash()

    def add(self, k, v=None):
        if self.mode == "multimap":
            self.map.setdefault(k, []).append(v)
        elif self.mode == "bag":
            self.map[k] = self.map.get(k, 0) + 1
        else:
            self.map[k] = True

    def remove(self, k):
        if self.mode == "bag" and self.map[k] > 1:
            self.map[k] -= 1
        elif self.mode == "multimap" and len(self.map[k]) > 1:
            self.map[k].pop()
        else:
            del self.map[k]
