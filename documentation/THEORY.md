# Theory guide

Read each row with the corresponding implementation and tests in COVERAGE.md. Times count operations in the algorithms, excluding UI rendering and trace storage. Unless stated otherwise, one key comparison, arithmetic operation or reference access costs one unit. Python's large integers and long strings can cost more.

## Records and linear structures

| Concept | Principle and use | Time | Space |
|---|---|---|---|
| Python sequences and generators | Iteration requests the next value. Slicing copies a range. Directory traversal yields one path at a time. | O(n) scan, O(k) slice | O(k) slice, O(depth) recursive frames |
| Records and composition | Each record has an ID and name. The campus delegates storage to separate containers. Dynamic dispatch chooses a label implementation. | O(1) method dispatch, O(label length) formatting | O(records + marks) |
| Snapshots | Undo transfers the current state between stacks before restoring a prior snapshot. New edits clear redo. Marks are deeply copied. | O(total data) per snapshot | O(total data) per edit |
| Fixed, compact and dynamic arrays | A fixed buffer has an index per slot. Compact integer storage avoids one reference per value. Dynamic growth reserves twice the previous logical capacity. | O(1) access, O(n) middle edit/search | O(n) |
| Marks and cipher | A row-column pair addresses a mark. A Caesar shift adds a constant modulo 26 to ASCII letters. | O(1) access, n character shifts | O(rows × columns), O(n) cipher output |
| Stack | Last-in first-out order reverses text and pairs closing tokens with the current opener. | Amortized O(1) push, O(1) pop, O(n) scan | O(n) |
| Queue and deque | Ring indices wrap. FIFO serves the oldest ticket. Either endpoint can be changed independently. | Amortized O(1) ends | O(capacity) |
| Linked variants | A singly linked head supports stack operations. A tail allows enqueue. A ring advances one staff member per turn. A doubly linked sentinel simplifies endpoints. | O(1) endpoint operations and rotation, O(n) circular removal here | O(n) |
| Positional access | A node identifies a location. A live owner validates deletion. Access scans for a record, promotes it and increments its count. | O(1) identified edit, O(n) access, O(n²) adjacent insertion sort | O(n) |

**Amortized argument.** To reach n elements, doubling copies 1 + 2 + 4 + … references, fewer than 2n. Across n appends the total work is linear. A single resize can still cost linear time. The copy counter models logical capacity changes, while Python controls physical allocation.

## Growth and recursion

An upper bound O(g) means work eventually stays below some constant times g. A lower bound Ω(g) means it stays above a positive multiple. Both together give Θ(g). Bounds apply to a chosen case. They do not themselves specify which case.

For a successful linear search with a uniform target position, expected comparisons equal (n+1)/2. The first element takes one comparison and a miss takes n. Before iteration i, all earlier positions have failed. The empty prefix establishes the invariant. A failed comparison preserves it. A match is therefore first, and exhaustion proves absence. The number of unexamined positions decreases to zero.

| Model | Example and stopping rule | Extra space |
|---|---|---|
| Constant | Read one array cell | O(1) |
| Logarithmic | Binary search halves a sorted interval until empty or matched | O(log n) frames |
| Linear | Factorial reduces the argument to one. The iterative version carries the product. | O(n) frames or O(1) iterative variables |
| Linearithmic | Split sum recursively halves slices. Slicing costs linear work per level. | O(n) peak |
| Quadratic | Selection scans each remaining suffix | O(1) excluding input copy |
| Cubic | Matrix chain considers every split of every interval | O(n²) |
| Exponential | The growth graph models two choices at each of n levels | Formula only |
| Factorial | Permutations branch once per remaining letter and return all arrangements | Θ(n · n!) output |

## Trees, priority and indexing

| Concept | How it maintains its invariant | Time and storage |
|---|---|---|
| Hierarchy | Depth counts edges from the root. Height is maximum depth. Breadth uses a frontier. Preorder enters first, postorder exits last, binary inorder visits between children. | O(n) traversal, O(height) recursive frames or O(width) frontier |
| Expression | Operators are parents of two operands. Postorder combines child values. Parsing permits only numeric constants and four binary operators. | O(n) nodes and visits |
| List priority queues | Sorted insertion makes extraction cheap. Unsorted insertion defers work until extraction. | O(n)/O(1) or O(1) amortized/O(n), O(n) storage |
| Binary heaps | A parent dominates its children. Sifting repairs a path. Updating each locator during exchange keeps handles valid. | O(n) bottom-up build, O(log n) edits, O(n) storage |
| Pair maps | Unique keys replace prior values. Sorted keys permit binary search but require shifts. | O(n) unsorted lookup, O(log n) sorted lookup, O(n) edit |
| Hash maps and collections | Hash modulo capacity chooses the initial slot. Rebuild above 60% utilization. Probing reinserts the cluster after deletion. | Expected amortized O(1) basic operations for short, dispersed keys. Collision-heavy rebuilds can cost O(n²). O(n) slots plus postings |
| Skip lists | Random promotions create shortcuts over sorted nodes. Search descends where the next node would overshoot. | Expected O(log n) within 16-level range, worst O(n), O(n) space |
| BST | Smaller keys go left. Deleting an internal key can substitute the smallest key in its right subtree. | O(h) operation and recursive space, h up to n |
| AVL | A single or double rotation repairs the first unbalanced direction while unwinding. | O(log n) operations and frames |
| Splay | Zig, zig-zig and zig-zag rotations move a recently accessed key toward the root. | O(log n) amortized, O(n) individual operation and stack |
| Red-black | Red links lean left, never occur consecutively, and all root-to-null paths have equal black height. Flips redistribute red links. | O(log n) operations and frames |
| Multiway | An internal page with k keys has k+1 branches. Except at the root, internal degrees stay in [a,b]. Overflow promotes a median. Underflow borrows or merges. | O(logₐ n) page visits, O(b) work per page, O(n) total keys |

## Sorting and selection

| Method | Best / typical / worst time | Extra space | Equal keys |
|---|---|---|---|
| Bubble with full passes | n² / n² / n² | constant | stable |
| Selection by minimum | n² / n² / n² | constant | unstable |
| Adjacent insertion | n / n² / n² | constant | stable |
| Merge sorted halves | n log n in all cases | n | stable |
| Last-pivot and randomized quicksort | n log n / n log n / n² | log n stack by recursing on smaller side | unstable |
| Heap extraction | n for all equal keys / n log n / n log n | n | unstable |
| Range buckets with ordered insertion | n / n for well-dispersed inputs / n² | n | stable |
| Least-significant-digit radix | n for zero range, otherwise d(n+10) for d decimal passes | n+10 | stable |
| Randomized selection | n / n expected / n² | n | returns one key |

Stability preserves the input order of equal keys. Merit records use negative averages and row numbers for deterministic ties. Quickselect compares the desired zero-based position with the partition sizes. The omitted middle region contains only pivot equals, so pruning never loses the desired value. Reported timings include instrumentation and are sensitive to host load.

## Documents, networks and memory

| Concept | Principle and use | Time and space |
|---|---|---|
| Pattern search | Try every alignment, jump past a mismatching character, or carry forward a valid prefix using failure links. | Brute and bad-character Boyer–Moore O(nm) worst, KMP O(n+m). O(1), O(alphabet used), O(m) extra respectively |
| Alignment | Prefix cells choose insertion, deletion or substitution. Traceback reconstructs both strings. | O(nm) table time and space plus up to O((n+m)²) string prepends |
| Matrix chain | Test all final splits and reuse optimal subchains. Dimensions determine scalar cost. | O(n³) time, O(n²) space |
| Huffman | Replacing two least frequent symbols by their combined subtree builds a prefix-free code. Decode when a complete code is reached. | Expected O(n + σ log σ + code construction + output bits) encoding, O(bits × maximum code length) decoding |
| Tries and postings | Character edges share paths. Compress unary runs and index each suffix for substring prefixes. A word maps to document occurrences. | Expected O(m) standard insertion, O(n²) suffix construction, completion also visits returned subtrees. Storage includes postings and edge labels |
| Graph layouts | Adjacency maps allow expected constant edge lookup. Lists enumerate neighbors. A matrix allocates every pair. | O(V+E) sparse storage, O(V²) matrix |
| Exploration | BFS layers use a queue. DFS explores one branch at a time. Repeated DFS finds reflexive reachability. Zero indegrees select eligible courses. | O(V+E) traversal or ordering, O(V(V+E)) closure with O(V²) output |
| Paths and forests | Dijkstra finalizes the least tentative cost. Prim chooses a light crossing edge. Kruskal skips edges within a connected component. Union by size and path halving reduce future searches. | Lazy heaps O((V+E) log(V+E)) time and O(V+E) storage. Union-find amortized O(α(V)) |
| Allocation and collection | Shallow size measures the container. A discarded self-cycle demonstrates unreachable references. Generation-zero collection also sees unrelated process objects. | O(n) construction. Collection depends on the objects traversed |
| Cache simulation | A hit reuses a resident page. A full miss evicts the earliest insertion, oldest access or lowest count with FIFO ties. | O(nf) including snapshots of f frames, O(f) live state |
| External sort | Merge-sort chunks of size b and merge r sorted files through a min-heap. | O(n log b + n log r), O(b+r) working state plus file buffers, original list and displayed output |
