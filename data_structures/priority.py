class ListPQ:
    def __init__(self, ordered=False):
        self.a, self.ordered = [], ordered

    def add(self, k):
        i = len(self.a)
        while self.ordered and i and self.a[i - 1] < k:
            i -= 1
        self.a.insert(i, k)

    def pop(self):
        i = -1
        if not self.ordered:
            for j in range(len(self.a)):
                if self.a[j] < self.a[i]:
                    i = j
        return self.a.pop(i)


class Locator:
    def __init__(self, key, i):
        self.key, self.i = key, i


class Heap:
    def __init__(self, values=(), maximum=False):
        self.a = [Locator(k, i) for i, k in enumerate(values)]
        self.maximum = maximum
        self.swaps = self.comparisons = 0
        for i in range(len(self.a) // 2 - 1, -1, -1):
            self.down(i)

    def __len__(self):
        return len(self.a)

    def better(self, i, j):
        self.comparisons += 1
        a, b = self.a[i].key, self.a[j].key
        return a > b if self.maximum else a < b

    def swap(self, i, j):
        self.swaps += 1
        self.a[i], self.a[j] = self.a[j], self.a[i]
        self.a[i].i, self.a[j].i = i, j

    def down(self, i):
        while 2 * i + 1 < len(self):
            j = 2 * i + 1
            if j + 1 < len(self) and self.better(j + 1, j):
                j += 1
            if not self.better(j, i):
                break
            self.swap(i, j)
            i = j

    def update(self, loc, key):
        i = loc.i
        if i < 0 or i >= len(self) or self.a[i] is not loc:
            raise ValueError("Expired locator")
        loc.key = key
        while i and self.better(i, (i - 1) // 2):
            self.swap(i, (i - 1) // 2)
            i = (i - 1) // 2
        self.down(i)

    def add(self, key):
        loc = Locator(key, len(self))
        self.a.append(loc)
        self.update(loc, key)
        return loc

    def pop(self):
        self.swap(0, len(self) - 1)
        loc = self.a.pop()
        loc.i = -1
        self.down(0)
        return loc.key
