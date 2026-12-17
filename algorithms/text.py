import re
from data_structures.priority import Heap
from data_structures.maps import Collection


def brute(s, p):
    for i in range(len(s) - len(p) + 1):
        j = 0
        while j < len(p) and s[i + j] == p[j]:
            j += 1
        if j == len(p):
            return i
    return -1


def boyer(s, p):
    last = {c: i for i, c in enumerate(p)}
    i = 0
    while i <= len(s) - len(p):
        j = len(p) - 1
        while j >= 0 and s[i + j] == p[j]:
            j -= 1
        if j < 0:
            return i
        i += max(1, j - last.get(s[i + j], -1))
    return -1


def kmp(s, p):
    if not p:
        return 0
    fail = [0] * len(p)
    j = 0
    for i in range(1, len(p)):
        while j and p[i] != p[j]:
            j = fail[j - 1]
        j += p[i] == p[j]
        fail[i] = j
    j = 0
    for i, c in enumerate(s):
        while j and c != p[j]:
            j = fail[j - 1]
        j += c == p[j]
        if j == len(p):
            return i - j + 1
    return -1


def chain(d):
    if len(d) < 2 or any(x <= 0 for x in d):
        raise ValueError("Positive dimensions required")
    n = len(d) - 1
    cost = [[0] * n for _ in range(n)]
    for gap in range(1, n):
        for i in range(n - gap):
            j = i + gap
            cost[i][j] = min(
                cost[i][k] + cost[k + 1][j] + d[i] * d[k + 1] * d[j + 1]
                for k in range(i, j)
            )
    return cost[0][-1]


def align(a, b):
    i, j = len(a), len(b)
    mat = [[x + y for y in range(j + 1)] for x in range(i + 1)]
    for x in range(1, i + 1):
        for y in range(1, j + 1):
            mat[x][y] = min(
                mat[x - 1][y] + 1,
                mat[x][y - 1] + 1,
                mat[x - 1][y - 1] + (a[x - 1] != b[y - 1]),
            )
    l, r = "", ""
    while i or j:
        if i and j and mat[i][j] == mat[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            i, j = i - 1, j - 1
            l, r = a[i] + l, b[j] + r
        elif i and mat[i][j] == mat[i - 1][j] + 1:
            i -= 1
            l, r = a[i] + l, "-" + r
        else:
            j -= 1
            l, r = "-" + l, b[j] + r
    return mat[-1][-1], l, r


def encode(s):
    counts = Collection("bag")
    for c in s:
        counts.add(c)
    h = Heap((n, i, c) for i, (c, n) in enumerate(counts.map.items()))
    serial = len(h)
    while len(h) > 1:
        x, _, a = h.pop()
        y, _, b = h.pop()
        h.add((x + y, serial, (a, b)))
        serial += 1
    codes = {}

    def walk(t, prefix):
        if isinstance(t, str):
            codes[t] = prefix or "0"
        else:
            walk(t[0], prefix + "0")
            walk(t[1], prefix + "1")

    if h:
        walk(h.pop()[2], "")
    return "".join(codes[c] for c in s), codes


def decode(bits, codes):
    lookup = {v: k for k, v in codes.items()}
    word = ""
    out = []
    for bit in bits:
        word += bit
        if word in lookup:
            out.append(lookup[word])
            word = ""
    if word:
        raise ValueError("Incomplete code")
    return "".join(out)


class Trie:
    def __init__(self):
        self.edges = {}
        self.end = False

    def add(self, s):
        p = self
        for c in s:
            p = p.edges.setdefault(c, Trie())
        p.end = True

    def compress(self):
        result = Trie()
        result.end = self.end
        for label, p in self.edges.items():
            while not p.end and len(p.edges) == 1:
                c, p = next(iter(p.edges.items()))
                label += c
            result.edges[label] = p.compress()
        return result

    def complete(self, s):
        if not s and self.end:
            yield ""
        for label, p in self.edges.items():
            if label.startswith(s) or s.startswith(label):
                for tail in p.complete(s[len(label) :]):
                    yield label + tail


def suffix(s):
    t = Trie()
    for i in range(len(s)):
        t.add(s[i:])
    return t


def index(docs):
    postings, frequency, trie = Collection("multimap"), Collection("bag"), Trie()
    for title, text in docs.items():
        for word in re.findall(r"\w+", text.lower()):
            postings.add(word, title)
            frequency.add(word)
            trie.add(word)
    return postings.map, frequency.map, trie
