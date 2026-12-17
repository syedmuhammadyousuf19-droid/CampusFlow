import ast
import operator
from data_structures.sequences import Ring


class Tree:
    def __init__(self, key, *children):
        self.key = key
        self.children = list(children)

    def tour(self, depth=0):
        yield "enter", self.key, depth
        for child in self.children:
            yield from child.tour(depth + 1)
        yield "exit", self.key, depth

    def height(self):
        return max(d for _, _, d in self.tour())

    def depth(self, key):
        return next(d for _, k, d in self.tour() if k == key)

    def breadth(self):
        q = Ring([self])
        while q:
            node = q.dequeue()
            yield node.key
            for c in node.children:
                q.enqueue(c)

    def traverse(self, order="pre"):
        if order == "pre":
            yield self.key
        for i, c in enumerate(self.children):
            yield from c.traverse(order)
            if order == "in" and i == 0:
                yield self.key
        if order == "post" or (order == "in" and not self.children):
            yield self.key


OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def expression(text):
    def build(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return Tree(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return Tree(type(node.op).__name__, build(node.left), build(node.right))
        raise ValueError("Use numbers and + - * /")

    return build(ast.parse(text, mode="eval").body)


def evaluate(tree):
    if not tree.children:
        return tree.key
    op = next(fn for k, fn in OPS.items() if k.__name__ == tree.key)
    return op(*(evaluate(c) for c in tree.children))


def array_tree(a, i=0):
    if i >= len(a):
        return None
    return Tree(a[i], *(array_tree(a, j) for j in (2 * i + 1, 2 * i + 2) if j < len(a)))


class Node:
    def __init__(self, key):
        self.key = key
        self.left = self.right = None
        self.height = 1
        self.red = True

    @property
    def children(self):
        return [x for x in (self.left, self.right) if x]


def height(t):
    return t.height if t else 0


def fix(t):
    t.height = 1 + max(height(t.left), height(t.right))
    return t


def red(t):
    return t and t.red


class Search:
    """BST with selectable AVL, bottom-up splay or left-leaning red-black repair."""

    def __init__(self, kind="BST"):
        self.kind = kind
        self.root = None
        self.events = []

    def rotate(self, t, left):
        self.events.append(("left" if left else "right", t.key))
        if left:
            p = t.right
            t.right, p.left = p.left, t
        else:
            p = t.left
            t.left, p.right = p.right, t
        if self.kind == "RB":
            p.red, t.red = t.red, True
        fix(t)
        return fix(p)

    def flip(self, t):
        self.events.append(("recolor", t.key))
        for p in (t, t.left, t.right):
            p.red = not p.red

    def repair(self, t):
        if self.kind == "AVL":
            diff = height(t.left) - height(t.right)
            if diff > 1:
                if height(t.left.right) > height(t.left.left):
                    t.left = self.rotate(t.left, True)
                return self.rotate(t, False)
            if diff < -1:
                if height(t.right.left) > height(t.right.right):
                    t.right = self.rotate(t.right, False)
                return self.rotate(t, True)
        if self.kind == "RB":
            if red(t.right):
                t = self.rotate(t, True)
            if red(t.left) and red(t.left.left):
                t = self.rotate(t, False)
            if red(t.left) and red(t.right):
                self.flip(t)
        return fix(t)

    def splay(self, t, k):
        if not t or k == t.key:
            return t
        left = k < t.key
        side, other = ("left", "right") if left else ("right", "left")
        p = getattr(t, side)
        if not p:
            return t
        if k != p.key:
            if (k < p.key) == left:
                setattr(p, side, self.splay(getattr(p, side), k))
                t = self.rotate(t, not left)
            else:
                setattr(p, other, self.splay(getattr(p, other), k))
                if getattr(p, other):
                    setattr(t, side, self.rotate(p, left))
        return self.rotate(t, not left) if getattr(t, side) else fix(t)

    def find(self, k):
        if self.kind == "Splay":
            self.root = self.splay(self.root, k)
        t = self.root
        while t and k != t.key:
            t = t.left if k < t.key else t.right
        return bool(t)

    def insert(self, k):
        def put(t):
            if not t:
                return Node(k)
            if k < t.key:
                t.left = put(t.left)
            elif k > t.key:
                t.right = put(t.right)
            return self.repair(t)

        self.root = put(self.root)
        self.root.red = False
        if self.kind == "Splay":
            self.find(k)

    def delete(self, k):
        if not self.find(k):
            return False
        if self.kind == "Splay":
            a, b = self.root.left, self.root.right
            self.root = self.splay(a, k) if a else b
            if a:
                self.root.right = b
                fix(self.root)
            return True
        rb = self.kind == "RB"

        def drop(t, key):
            if key < t.key:
                # Move a red link down before descending into a 2-node.
                if rb and not red(t.left) and not red(t.left.left):
                    self.flip(t)
                    if red(t.right.left):
                        t.right = self.rotate(t.right, False)
                        t = self.rotate(t, True)
                        self.flip(t)
                t.left = drop(t.left, key)
            else:
                if rb and red(t.left):
                    t = self.rotate(t, False)
                if key == t.key and not t.right:
                    return t.left
                if rb and not red(t.right) and not red(t.right.left):
                    self.flip(t)
                    if red(t.left.left):
                        t = self.rotate(t, False)
                        self.flip(t)
                if key == t.key:
                    s = t.right
                    while s.left:
                        s = s.left
                    t.key = key = s.key
                t.right = drop(t.right, key)
            return self.repair(t)

        if rb and not red(self.root.left) and not red(self.root.right):
            self.root.red = True
        self.root = drop(self.root, k)
        if self.root:
            self.root.red = False
        return True

    def __iter__(self):
        def walk(t):
            if t:
                yield from walk(t.left)
                yield t.key
                yield from walk(t.right)

        return walk(self.root)


class Page:
    def __init__(self):
        self.keys, self.children = [], []

    @property
    def key(self):
        return " | ".join(map(str, self.keys))

    def slot(self, k):
        i = 0
        while i < len(self.keys) and self.keys[i] < k:
            i += 1
        return i


class BTree:
    """An (a,b) tree. Choose (2,4) for a 2-3-4 tree."""

    def __init__(self, a=2, b=4):
        if a < 2 or b < 2 * a - 1:
            raise ValueError("Require a ≥ 2 and b ≥ 2a−1")
        self.a, self.b = a, b
        self.root = Page()
        self.events = []

    def find(self, k):
        p = self.root
        while p:
            i = p.slot(k)
            if i < len(p.keys) and p.keys[i] == k:
                return True
            p = p.children[i] if p.children else None
        return False

    def insert(self, k):
        def put(p):
            i = p.slot(k)
            if i < len(p.keys) and p.keys[i] == k:
                return
            if p.children:
                split = put(p.children[i])
                if not split:
                    return
                key, right = split
                p.children.insert(i + 1, right)
                p.keys.insert(i, key)
            else:
                p.keys.insert(i, k)
            if len(p.keys) == self.b:
                m = self.b // 2
                right = Page()
                right.keys, p.keys = p.keys[m + 1 :], p.keys[: m + 1]
                right.children, p.children = p.children[m + 1 :], p.children[: m + 1]
                self.events.append(("split", p.keys[-1]))
                return p.keys.pop(), right

        split = put(self.root)
        if split:
            key, right = split
            old, self.root = self.root, Page()
            self.root.keys = [key]
            self.root.children = [old, right]

    def delete(self, k):
        if not self.find(k):
            return False

        def drop(p, k):
            i = p.slot(k)
            if not p.children:
                p.keys.pop(i)
                return
            if i < len(p.keys) and p.keys[i] == k:
                q = p.children[i]
                while q.children:
                    q = q.children[-1]
                p.keys[i] = k = q.keys[-1]
            child = p.children[i]
            drop(child, k)
            if len(child.keys) >= self.a - 1:
                return
            j = i - 1 if i else 0
            l, r = p.children[j : j + 2]
            if len(l.keys) >= self.a:
                r.keys.insert(0, p.keys[j])
                p.keys[j] = l.keys.pop()
                if l.children:
                    r.children.insert(0, l.children.pop())
            elif len(r.keys) >= self.a:
                l.keys.append(p.keys[j])
                p.keys[j] = r.keys.pop(0)
                if r.children:
                    l.children.append(r.children.pop(0))
            else:
                l.keys += [p.keys.pop(j)] + r.keys
                l.children += r.children
                p.children.pop(j + 1)
                self.events.append(("merge", l.key))
                return
            self.events.append(("borrow", p.keys[j]))

        drop(self.root, k)
        if not self.root.keys and self.root.children:
            self.root = self.root.children[0]
        return True

    def __iter__(self):
        def walk(p):
            for i, k in enumerate(p.keys):
                if p.children:
                    yield from walk(p.children[i])
                yield k
            if p.children:
                yield from walk(p.children[-1])

        return walk(self.root)
