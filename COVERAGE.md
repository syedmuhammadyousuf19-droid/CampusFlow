# CampusFlow · textbook coverage

Goodrich, Tamassia and Goldwasser, *Data Structures and Algorithms in Python*, Wiley, 2013. Section ranges group related demonstrations. Status describes the listed examples, without claiming every exercise or subsection. Paths start at the repository root. Test names in the last column refer to files in `tests/`.

| Sections | Concept and working principle | Implementation | CampusFlow application | Status and test file |
|---|---|---|---|---|
| 1.1–1.6 | Names refer to typed objects. Conditions and loops control functions, comprehensions and slices. | modules/state.py, algorithms/basics.py | Student lists and validation | Implemented · test_first.py |
| 1.7–1.11 | File reads deserialize JSON. Exceptions reject inconsistent rows. Generators suspend between yielded results. | app.py, modules/state.py, algorithms/basics.py | Import, export and directory walk | Implemented · test_first.py |
| 2.1–2.4 | An abstract record specifies a label. Student and Course override it and inherit comparison. A campus owns its collections. | modules/state.py | Polymorphic lookup, encapsulated load/save | Implemented · test_first.py |
| 2.5–2.6 | A shallow copy shares nested rows. A deep copy recursively duplicates them. | modules/state.py | Copy semantics and marks snapshots | Implemented · test_first.py |
| 3.1–3.4 | Growth bounds describe scaling. Timed trials count inspected keys. A prefix invariant proves the first match. | algorithms/basics.py, components/performance.py | Analyzer, growth models and cases | Implemented · test_first.py, test_third.py |
| 4.1–4.3 | Base cases stop calls. Binary search discards half. Directory traversal descends into subdirectories. | algorithms/basics.py | Visualizer stack and line events | Implemented · test_first.py |
| 4.4–4.6 | Linear, binary and multiple recursion branch differently. A loop can carry the accumulator. | algorithms/basics.py | Factorial, split sum and permutations | Implemented · test_explorer.py |
| 5.1–5.3 | Fixed slots hold references. Compact arrays store typed values. Doubling spreads expansion cost over appends. | data_structures/sequences.py | Student buffer, capacity and copy count | Implemented · test_first.py, test_explorer.py |
| 5.4–5.6 | Insertions shift a suffix. Modular arithmetic rotates letters. Row and column identify a mark. | data_structures/sequences.py, modules/state.py | Caesar demo and marks matrix | Implemented · test_first.py |
| 6.1 | A stack returns the newest element. Matching closes the most recently opened delimiter. | data_structures/sequences.py, modules/state.py | Undo/redo, reversal, brackets and paired HTML tags | Implemented · test_first.py |
| 6.2–6.3 | A ring wraps indices modulo capacity. A deque permits either end. | data_structures/sequences.py | FIFO desk and BFS | Implemented · test_first.py |
| 7.1–7.3 | Links connect neighbors. Tail-to-head links support rotation. Back-links allow reverse edits. | data_structures/sequences.py | Linked stack, queue, deque and staff rotation | Implemented · test_first.py |
| 7.4–7.6 | Positions identify live nodes. Adjacent exchanges sort records. Recent accesses move to the front and increment a count. | data_structures/sequences.py | Registrations and lookup history | Implemented · test_first.py |
| 8.1–8.3 | A rooted hierarchy gives each nonroot node a parent. Binary children occupy links or slots 2i+1 and 2i+2. | data_structures/trees.py | Department tree, depth and height | Implemented · test_second.py |
| 8.4–8.5 | Visit before, between or after children, or process a FIFO frontier. An Euler tour records entry and exit. | data_structures/trees.py, modules/trees.py | Arithmetic evaluation and traversal | Implemented · test_second.py |
| 9.1–9.2 | A priority queue extracts an extreme key. Ordered lists pay at insertion, unordered lists at removal. | data_structures/priority.py | Queue comparison | Implemented · test_second.py |
| 9.3–9.5 | Heap order puts an extreme at the root. Bottom-up repair builds a heap. Locators track positions through swaps. | data_structures/priority.py, algorithms/sorting.py | Awards, urgent tickets and heap sort | Implemented · test_second.py, test_third.py |
| 10.1–10.2 | A map pairs keys with values. Polynomial hashes select buckets. Chaining stores collisions together, probing advances to the next slot. | data_structures/maps.py | Student and course indices, resizing and load | Implemented · test_second.py |
| 10.3–10.4 | Sorted pairs use binary search. Random-height skip towers bypass runs of keys. | data_structures/maps.py | Visualizer lookup and edits | Implemented · test_second.py |
| 10.5 | A set records membership, a bag records multiplicity and a multimap collects values. | data_structures/maps.py, algorithms/text.py | Word counts and postings | Implemented · test_second.py, test_third.py |
| 11.1–11.3 | BST branches partition keys. AVL rotations restore a height difference of at most one. | data_structures/trees.py | Student key comparison | Implemented · test_second.py |
| 11.4–11.6 | Splaying promotes an accessed key. Multiway pages split or merge. Red-black links encode balanced levels. | data_structures/trees.py, modules/trees.py | Live BST, AVL, splay, left-leaning RB, (2,4) and B-tree | Implemented · test_second.py |
| 12.1–12.3 | Merge combines sorted halves. Quicksort partitions on a fixed or random pivot. | algorithms/sorting.py | Merit and comparison including bubble, selection, insertion and heap | Implemented · test_third.py |
| 12.4–12.5 | Buckets group ranges. Radix passes preserve earlier digit order. Quickselect prunes partitions outside the desired rank. | algorithms/sorting.py | Integer trials and kth student | Implemented · test_third.py |
| 13.1–13.2 | Brute force tries offsets, Boyer–Moore uses the bad-character shift, KMP reuses matched prefixes. | algorithms/text.py | Notice search | Implemented · test_third.py |
| 13.3 | Dynamic programming stores optimal costs of overlapping intervals or prefixes. | algorithms/text.py | Matrix-chain cost and edit alignment | Implemented · test_third.py |
| 13.4 | Huffman coding greedily joins least frequent subtrees to produce prefix-free codes. | algorithms/text.py | Round-trip document compression | Implemented · test_third.py |
| 13.5–13.6 | Tries share prefixes, compression joins unary paths, suffix insertion indexes substrings. Postings link words to documents. | algorithms/text.py | Search and autocomplete | Implemented · test_third.py |
| 14.1–14.3 | Edges connect vertices with optional direction and cost. Adjacency maps produce edge, list and matrix views. FIFO and recursive exploration visit reachable nodes. | algorithms/graphs.py | Campus BFS, DFS and cycles | Implemented · test_fourth.py |
| 14.4–14.5 | Repeated DFS builds reflexive closure. Removing zero-indegree vertices orders a DAG. | algorithms/graphs.py | Prerequisites and cycle feedback | Implemented · test_fourth.py |
| 14.6–14.7 | Dijkstra relaxes nonnegative paths. Prim–Jarník expands a tree. Kruskal joins disjoint components by cost. | algorithms/graphs.py | Routes and minimum spanning forests | Implemented · test_fourth.py |
| 15.1–15.2 | Allocation reserves objects. Cyclic collection finds unreachable references. Cache policies evict by arrival, recency or frequency. | algorithms/memory.py | Python measurements and simulated page requests | Implemented · test_fourth.py |
| 15.3 | Bounded pages maintain uniform leaf depth by splitting, borrowing and merging. | data_structures/trees.py | In-memory (a,b) tree and academic B-tree index | Implemented · test_second.py |
| 15.4 | Sorted runs spill to temporary files. A heap merges one current item per run. | algorithms/memory.py | External sorting demonstration | Implemented · test_fourth.py |
| 5.3 | Dynamic storage for vouchers | modules/fees.py | Voucher register | Implemented · test_fees.py |
| 6.1–6.2 | A stack reverses changes and a circular queue serves requests in arrival order. | modules/state.py, modules/fees.py | Payment processing and undo | Implemented · test_fees.py |
| 7.4 | A positional list links payments grouped by voucher. | modules/fees.py | Payment history | Implemented · test_fees.py |
| 9.3 | The min-heap root gives the earliest unpaid due date. | modules/fees.py | Collection priority | Implemented · test_fees.py |
| 10.2 | A custom hash table maps voucher IDs to records. | modules/fees.py | Voucher selection | Implemented · test_fees.py |
| 11.3 | An AVL tree orders open balances by negative amount and voucher ID. | modules/fees.py | Highest balance first | Implemented · test_fees.py |
| 12.1 | Merge sort orders due dates. | modules/fees.py | Ledger ordering | Implemented · test_fees.py |
| 15.3 | A B-tree indexes semester and voucher pairs in memory. | modules/fees.py | Semester listing | Implemented · test_fees.py |

## Scope

The visualizer covers selected public operations. It shows real execution events and final structures. Rotations are logged, without a separate animation for every pointer mutation. HTML matching covers paired tags and common void tags. The memory exercise measures Python objects and uses an explicit cache simulation. Theory notes and bounds are in `documentation/THEORY.md`.
