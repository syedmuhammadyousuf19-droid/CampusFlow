from array import array
from html.parser import HTMLParser


class Dynamic:
    def __init__(self, values=()):
        self.buffer = [None]
        self.n = self.copies = 0
        for x in values:
            self.append(x)

    def __len__(self):
        return self.n

    def __getitem__(self, i):
        if not 0 <= i < self.n:
            raise IndexError(i)
        return self.buffer[i]

    def insert(self, i, x):
        if not 0 <= i <= self.n:
            raise IndexError(i)
        if self.n == len(self.buffer):
            self.copies += self.n
            self.buffer += [None] * self.n
        for j in range(self.n, i, -1):
            self.buffer[j] = self.buffer[j - 1]
        self.buffer[i] = x
        self.n += 1

    def append(self, x):
        self.insert(self.n, x)

    def pop(self, i=None):
        if i is None:
            i = self.n - 1
        value = self[i]
        for j in range(i, self.n - 1):
            self.buffer[j] = self.buffer[j + 1]
        self.n -= 1
        self.buffer[self.n] = None
        return value

    def find(self, x):
        return next((i for i, v in enumerate(self) if v == x), -1)


class Stack(Dynamic):
    push = Dynamic.append

    def top(self):
        return self[self.n - 1]


class Ring:
    def __init__(self, values=()):
        self.a = [None] * 2
        self.front = self.n = 0
        for x in values:
            self.enqueue(x)

    def __len__(self):
        return self.n

    def __iter__(self):
        for i in range(self.n):
            yield self.a[(self.front + i) % len(self.a)]

    def enqueue(self, x, left=False):
        if self.n == len(self.a):
            self.a = list(self) + [None] * self.n
            self.front = 0
        if left:
            self.front = (self.front - 1) % len(self.a)
        self.a[(self.front + (0 if left else self.n)) % len(self.a)] = x
        self.n += 1

    def dequeue(self, right=False):
        if not self.n:
            raise IndexError("Empty queue")
        self.n -= 1
        i = (self.front + (self.n if right else 0)) % len(self.a)
        if not right:
            self.front = (i + 1) % len(self.a)
        value, self.a[i] = self.a[i], None
        return value


class Node:
    def __init__(self, value, link=None):
        self.value, self.next, self.prev = value, link, None


class Single:
    def __init__(self):
        self.head = self.tail = None

    def push(self, x):
        self.head = Node(x, self.head)
        if not self.tail:
            self.tail = self.head

    def enqueue(self, x):
        if not self.head:
            self.push(x)
        else:
            self.tail.next = Node(x)
            self.tail = self.tail.next

    def pop(self):
        if not self.head:
            raise IndexError("Empty")
        node = self.head
        self.head = node.next
        if not self.head:
            self.tail = None
        return node.value

    dequeue = pop

    def __iter__(self):
        p = self.head
        while p:
            yield p.value
            p = p.next


class Circle:
    def __init__(self):
        self.tail = None

    def add(self, x):
        node = Node(x)
        node.next = self.tail.next if self.tail else node
        if self.tail:
            self.tail.next = node
        self.tail = node

    def rotate(self):
        if not self.tail:
            raise IndexError("Empty")
        self.tail = self.tail.next
        return self.tail.value

    def remove(self):
        x = self.rotate()
        old = self.tail
        if old.next is old:
            self.tail = None
        else:
            while self.tail.next is not old:
                self.tail = self.tail.next
            self.tail.next = old.next
        return x


class Positions:
    """Circular sentinel. A live node is a position."""

    def __init__(self):
        self.root = Node(None)
        self.root.prev = self.root.next = self.root
        self.counts = {}

    def __iter__(self):
        p = self.root.next
        while p != self.root:
            yield p.value
            p = p.next

    def before(self, p, x):
        if p is not self.root and getattr(p, "owner", None) is not self:
            raise ValueError("Invalid position")
        node = Node(x, p)
        node.owner = self
        node.prev = p.prev
        p.prev.next = p.prev = node
        return node

    def append(self, x):
        return self.before(self.root, x)

    def prepend(self, x):
        return self.before(self.root.next, x)

    def delete(self, p):
        if getattr(p, "owner", None) is not self:
            raise ValueError("Invalid position")
        p.prev.next, p.next.prev = p.next, p.prev
        p.owner = None
        return p.value

    def pop(self, right=True):
        return self.delete(self.root.prev if right else self.root.next)

    def access(self, x):
        p = self.root.next
        while p != self.root and p.value != x:
            p = p.next
        if p != self.root:
            self.delete(p)
        self.prepend(x)
        self.counts[x] = self.counts.get(x, 0) + 1

    def sort(self):
        p = self.root.next
        while p != self.root:
            q = p
            while q.prev != self.root and q.prev.value > q.value:
                q.prev.value, q.value = q.value, q.prev.value
                q = q.prev
            p = p.next


def reverse(text):
    s = Stack(text)
    return "".join(s.pop() for _ in text)


def balanced(text):
    s = Stack()
    for c in text:
        if c in "([{":
            s.push(c)
        elif c in ")]}" and (not s or "([{".index(s.pop()) != ")]}".index(c)):
            return False
    return not s


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = Stack()
        self.ok = True

    def handle_starttag(self, tag, attrs):
        if (
            tag
            not in "area base br col embed hr img input link meta param source track wbr".split()
        ):
            self.stack.push(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            self.ok = False


def tags(text):
    parser = Tags()
    parser.feed(text)
    parser.close()
    return parser.ok and not parser.stack


def caesar(text, k):
    out = ""
    for c in text:
        a = 65 if c.isupper() else 97
        out += chr(a + (ord(c) - a + k) % 26) if c.isascii() and c.isalpha() else c
    return out


def compact(values):
    return array("i", values)


class Fixed:
    """Fixed number of object references with indexed replacement."""

    def __init__(self, size):
        if not 0 <= size <= 10000:
            raise ValueError("Size must be 0 to 10000")
        self.buffer = [None] * size

    def set(self, i, x):
        if not 0 <= i < len(self.buffer):
            raise IndexError(i)
        self.buffer[i] = x

    def get(self, i):
        if not 0 <= i < len(self.buffer):
            raise IndexError(i)
        return self.buffer[i]
