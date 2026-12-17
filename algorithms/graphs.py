from math import inf
from data_structures.priority import Heap
from data_structures.sequences import Ring


class UnionFind:
    def __init__(self, vertices):
        self.parent = {v: v for v in vertices}
        self.size = {v: 1 for v in vertices}

    def find(self, v):
        while v != self.parent[v]:
            self.parent[v] = self.parent[self.parent[v]]
            v = self.parent[v]
        return v

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        return True


class Graph:
    def __init__(self, vertices, edges=(), directed=False):
        self.adj = {v: {} for v in vertices}
        self.directed = directed
        for e in edges:
            self.add(*e)

    def add(self, u, v, w=1):
        if u not in self.adj or v not in self.adj:
            raise ValueError("Unknown vertex")
        self.adj[u][v] = w
        if not self.directed:
            self.adj[v][u] = w

    def remove(self, u, v):
        del self.adj[u][v]
        if not self.directed and u != v:
            del self.adj[v][u]

    def edges(self):
        seen = set()
        for u, row in self.adj.items():
            for v, w in row.items():
                if self.directed or v not in seen:
                    yield u, v, w
            seen.add(u)

    def lists(self):
        return {v: list(row.items()) for v, row in self.adj.items()}

    def matrix(self):
        return [[row.get(v) for v in self.adj] for row in self.adj.values()]

    def bfs(self, s):
        seen, queue = {s}, Ring([s])
        while queue:
            u = queue.dequeue()
            yield u
            for v in self.adj[u]:
                if v not in seen:
                    seen.add(v)
                    queue.enqueue(v)

    def dfs(self, s):
        seen = set()

        def visit(u):
            seen.add(u)
            yield u
            for v in self.adj[u]:
                if v not in seen:
                    yield from visit(v)

        yield from visit(s)

    def closure(self):
        return {s: list(self.dfs(s)) for s in self.adj}

    def topo(self):
        if not self.directed:
            raise ValueError("Directed graph required")
        degree = dict.fromkeys(self.adj, 0)
        for u, v, w in self.edges():
            degree[v] += 1
        q = Ring(v for v in degree if degree[v] == 0)
        order = []
        while q:
            u = q.dequeue()
            order.append(u)
            for v in self.adj[u]:
                degree[v] -= 1
                if not degree[v]:
                    q.enqueue(v)
        if len(order) != len(degree):
            raise ValueError("Cycle detected")
        return order

    def cycle(self):
        if self.directed:
            try:
                self.topo()
                return False
            except ValueError:
                return True
        sets = UnionFind(self.adj)
        return any(not sets.union(u, v) for u, v, _ in self.edges())

    def shortest(self, s, t):
        if any(w < 0 for _, _, w in self.edges()):
            raise ValueError("Dijkstra requires nonnegative weights")
        d = dict.fromkeys(self.adj, inf)
        d[s] = 0
        prev = {}
        q = Heap([(0, s)])
        while q:
            cost, u = q.pop()
            if cost != d[u]:
                continue
            for v, w in self.adj[u].items():
                if cost + w < d[v]:
                    d[v], prev[v] = cost + w, u
                    q.add((d[v], v))
        path = []
        if d[t] < inf:
            x = t
            while x != s:
                path.append(x)
                x = prev[x]
            path.append(s)
        return d[t], path[::-1]

    def forest(self, method="Prim"):
        if self.directed:
            raise ValueError("Undirected graph required")
        out = []
        if method == "Kruskal":
            sets = UnionFind(self.adj)
            q = Heap((w, u, v) for u, v, w in self.edges())
            while q:
                w, u, v = q.pop()
                if sets.union(u, v):
                    out.append((u, v, w))
        else:
            seen = set()
            for start in self.adj:
                if start in seen:
                    continue
                q = Heap([(0, start, start)])
                while q:
                    w, u, v = q.pop()
                    if v in seen:
                        continue
                    seen.add(v)
                    if u != v:
                        out.append((u, v, w))
                    for x, c in self.adj[v].items():
                        if x not in seen:
                            q.add((c, v, x))
        return out
