from dbms_lib import *
import inspect, itertools, bisect, math, sqlite3, copy

topics = []
S = "Storage & Indexing"
SQ = "Query Processing"

def src(*fns):
    return "\n\n".join(inspect.getsource(f).rstrip() for f in fns)

# ------------------------------------------------------------ 1 disk & pages
class SlottedPage:
    SIZE, HDR, SLOT = 100, 8, 4
    def __init__(self):
        self.slots = []                  # (offset, length) or None if deleted
        self.data = {}                   # slot -> record
        self.free_end = self.SIZE        # records grow down from the end
    def free_space(self):
        return self.free_end - (self.HDR + self.SLOT * len(self.slots))
    def insert(self, rec):
        need = len(rec) + self.SLOT
        if self.free_space() < need: return None
        self.free_end -= len(rec)
        self.slots.append((self.free_end, len(rec))); self.data[len(self.slots) - 1] = rec
        return len(self.slots) - 1
    def delete(self, slot):
        self.slots[slot] = None; self.data.pop(slot)

pg = SlottedPage()
def pg_frame(note, hl=None):
    rows = [[i, "-" if s is None else s[0], "-" if s is None else s[1], pg.data.get(i, "(deleted)")] for i, s in enumerate(pg.slots)] or [["-", "-", "-", "-"]]
    return tf(note, tb("slot directory", ["slot", "offset", "length", "record"], rows, rs=hl or {}), vars={"free bytes": pg.free_space(), "free_end": pg.free_end, "record id": "(page, slot)"})
pf = [pg_frame("An empty 100-byte page: 8-byte header, slot array grows from the front, records grow from the back. Free space is in the middle.")]
for r in ["Ann,CS,21", "Bob,EE,22,Pune", "Cy,ME,20"]:
    s = pg.insert(r); pf.append(pg_frame(f"Insert '{r}' ({len(r)} bytes): stored at offset {pg.slots[s][0]}, slot {s}. Record id = (page, {s}).", {s: "new"}))
pg.delete(1); pf.append(pg_frame("Delete slot 1: the slot is marked empty but other slots keep their numbers, so record ids (and index pointers) of other rows stay valid. Space can be reclaimed by compaction.", {1: "remove"}))
s = pg.insert("Di,CS,23"); pf.append(pg_frame(f"Insert 'Di,CS,23': free bytes are enough; a new slot {s} is added (a smarter page would reuse slot 1).", {s: "new"}))
big = pg.insert("X" * 60); pf.append(pg_frame("Try to insert a 60-byte record: " + ("fits." if big is not None else "not enough free space; the record goes to another page."), {}))
def disk_time(seek_ms, rpm, kb, mb_per_s):
    rot = 60000 / rpm / 2
    xfer = kb / 1024 / mb_per_s * 1000
    return round(seek_ms + rot + xfer, 2), round(rot, 2), round(xfer, 3)
dt = disk_time(9, 7200, 4, 100)
topics.append(T("disk-storage", S, "💽", "Disk, Blocks & Slotted Pages",
 "Databases live on disk; the unit of I/O is a page, so everything is designed to minimise page reads.",
 [C("Memory hierarchy", "Registers, cache, RAM (fast, small, volatile), SSD and magnetic disk (slow, large, non-volatile), tape. A disk access is roughly 100,000 times slower than a RAM access, so the DBMS counts page I/Os, not CPU steps.", None),
  C("Disk access time", "Access time = seek time (move the arm) + rotational latency (average half a rotation) + transfer time. For a 7200 RPM disk the average rotational latency is 4.17 ms. Sequential reads avoid repeated seeks and are far cheaper than random ones.", "Finding a book: walking to the shelf (seek), waiting for the right page to turn (rotation), then reading."),
  C("Pages and the buffer pool", "Data is stored in fixed-size pages (4 to 16 KB). The buffer manager keeps recently used pages in RAM and evicts others with a replacement policy such as LRU or clock. Dirty pages are written back later.", None),
  C("Slotted page", "A page has a header, a slot directory growing forward and records growing backward. A record id is (page number, slot number). Deleting just clears a slot, so other record ids stay stable; variable-length records are easy.", None),
  C("RAID", "Combine disks for speed and safety: RAID 0 striping (fast, no redundancy), RAID 1 mirroring, RAID 5 striping with distributed parity (survives one disk loss), RAID 10 mirrored stripes.", None)],
 [V("table", "Slotted page: insert and delete", pf)],
 [EX("Average random read time", src(disk_time) + "\n\nprint(disk_time(9, 7200, 4, 100))", [("seek", "9 ms"), ("rotational latency", f"{dt[1]} ms"), ("transfer of 4 KB at 100 MB/s", f"{dt[2]} ms"), ("total", f"{dt[0]} ms")], "Seek and rotation dominate; transfer is almost free. That is why we read whole pages and prefer sequential access.", lang="python"),
  EX("Slotted page insert", src(SlottedPage.free_space, SlottedPage.insert), None, "A record needs len(record) bytes plus one slot entry.", lang="python")],
 ["I/O cost is counted in pages", "Access time = seek + rotational latency + transfer", "Record id = (page, slot) stays stable inside a slotted page", "Buffer pool caches pages in RAM"],
 ["Forgetting the slot-entry overhead when computing how many records fit"]))

# ------------------------------------------------------------ 2 file organisation
def binary_search_pages(page_max, key):
    lo, hi, reads, trace = 0, len(page_max) - 1, 0, []
    while lo <= hi:
        mid = (lo + hi) // 2; reads += 1; trace.append((lo, mid, hi, page_max[mid]))
        if page_max[mid] < key: lo = mid + 1
        else:
            if mid == 0 or page_max[mid - 1] < key: return mid, reads, trace
            hi = mid - 1
    return None, reads, trace
PMAX = [12 * (i + 1) + (i % 3) for i in range(16)]
KEY = 77
pidx, reads, trace = binary_search_pages(PMAX, KEY)
ff = [{"note": f"A sorted file of 16 pages; the array shows the LARGEST key on each page. Find key {KEY} by binary search on pages (a heap file would scan up to 16 pages).", "cells": PMAX, "pointers": {"lo": 0, "hi": 15}, "states": {}}]
for k, (lo, mid, hi, v) in enumerate(trace, 1):
    ff.append({"note": f"I/O #{k}: read page {mid} (max key {v}). " + (f"{v} < {KEY}: go right." if v < KEY else f"{v} >= {KEY}: key is on this page or to the left."), "pointers": {"lo": lo, "mid": mid, "hi": hi}, "states": {str(mid): "compare"}})
ff.append({"note": f"Page {pidx} is the first page whose max key is >= {KEY}: the key lives there. Total {reads} page reads instead of up to 16.", "pointers": {"page": pidx}, "states": {str(pidx): "found"}})
def file_costs(b):
    """page I/Os for b pages; hash assumes no overflow"""
    return {"heap": {"equality search": f"b/2 = {b/2:g} (avg), b = {b} (worst)", "insert": "2 (read last page, write it)", "delete": f"search + 1 write"},
            "sorted": {"equality search": f"ceil(log2 b) = {math.ceil(math.log2(b))}", "insert": f"search + shift ~ b = {b}", "delete": f"search + shift ~ b = {b}"},
            "hashed": {"equality search": "about 1", "insert": "about 2", "delete": "about 2 (range search impossible)"}}
fc = file_costs(1000)
ft = lambda n: tb("page I/Os for a file of b = 1000 pages", ["operation", "heap", "sorted", "hashed"], [[op, fc["heap"][op], fc["sorted"][op], fc["hashed"][op]] for op in ["equality search", "insert", "delete"]][:n])
topics.append(T("file-organization", S, "🗃️", "File Organization: Heap, Sorted, Hashed, Clustered",
 "How records are placed inside the pages of a file decides which queries are cheap.",
 [C("Heap file", "Records go wherever there is space (usually the end). Insert is cheap. Search scans every page. Good for bulk load and for queries that read everything.", None),
  C("Sorted (sequential) file", "Records kept in order of a search key. Equality search is binary search over pages (log2 b). Range queries read consecutive pages. Insert is expensive because records must shift (or go to an overflow area).", "A dictionary."),
  C("Hashed file", "A hash function maps the key to a bucket page. Equality search costs about one I/O. Useless for ranges or order. Needs overflow handling, or dynamic schemes such as extendible hashing.", None),
  C("Clustered file and index-organised table", "Rows of related tables (or rows with the same key) are stored physically together so that a join or range scan touches few pages. In an index-organised table (InnoDB primary key) the data lives inside the B+ tree leaves.", None),
  C("Choosing", "Equality only: hash. Ranges and ordering: sorted or B+ tree. Mostly full scans or heavy inserts: heap.", None)],
 [V("array", f"Sorted file: binary search for key {KEY}", ff), V("table", "Costs in page I/Os (b = 1000)", [tf("Equality search cost.", ft(1)), tf("Insert cost: heap wins, sorted must keep order.", ft(2)), tf("Delete cost. Hashing is cheap for single keys but cannot answer ranges.", ft(3))])],
 [EX("Binary search over pages", src(binary_search_pages), [(f"I/O {i+1}", f"page {m}, max key {v}") for i, (lo, m, hi, v) in enumerate(trace)] + [("Result", f"page {pidx} after {reads} reads")], lang="python")],
 ["Heap: fast insert, slow search", "Sorted: log2(b) search, good for ranges, slow insert", "Hashed: ~1 I/O equality, no ranges", "Clustering puts related rows on the same pages"]))

# ------------------------------------------------------------ 3 indexing basics
def index_sizes(r, rec_size, blk, key_size, ptr_size):
    bf = blk // rec_size; b = math.ceil(r / bf)
    ibf = blk // (key_size + ptr_size)
    dense = math.ceil(r / ibf); sparse = math.ceil(b / ibf)
    levels, cur = [sparse], sparse
    while cur > 1:
        cur = math.ceil(cur / ibf); levels.append(cur)
    return {"records/block": bf, "data blocks": b, "index entries/block": ibf, "dense index blocks": dense, "sparse index blocks": sparse,
            "file binary search I/Os": math.ceil(math.log2(b)), "dense index search I/Os": math.ceil(math.log2(dense)) + 1, "sparse index search I/Os": math.ceil(math.log2(sparse)) + 1,
            "multilevel index blocks per level": levels, "multilevel search I/Os": len(levels) + 1}
isz = index_sizes(30000, 100, 1000, 10, 6)
BLOCKS = [[5, 8, 12], [15, 19, 23], [27, 31, 34], [40, 44, 48], [52, 57, 60], [65, 70, 75]]
SPARSE = [b[0] for b in BLOCKS]
def sparse_lookup(index, key):
    lo, hi, steps = 0, len(index) - 1, []
    ans = 0
    while lo <= hi:
        mid = (lo + hi) // 2; steps.append((lo, mid, hi))
        if index[mid] <= key: ans = mid; lo = mid + 1
        else: hi = mid - 1
    return ans, steps
KEYQ = 44
ans, steps = sparse_lookup(SPARSE, KEYQ)
xf = [{"note": f"Sparse index: one entry (first key) per data block. Look up key {KEYQ}: find the LAST index entry <= {KEYQ}.", "arrays": [{"name": "sparse index (first key of each block)", "cells": SPARSE, "pointers": {"lo": 0, "hi": 5}}, {"name": "data blocks (flattened)", "cells": [k for b in BLOCKS for k in b]}]}]
for lo, mid, hi in steps:
    xf.append({"note": f"Binary search the index: mid={mid}, entry {SPARSE[mid]} " + ("<=" if SPARSE[mid] <= KEYQ else ">") + f" {KEYQ}.", "arrays": [{"name": "sparse index (first key of each block)", "cells": SPARSE, "states": {str(mid): "compare"}, "pointers": {"lo": lo, "mid": mid, "hi": hi}}, {"name": "data blocks (flattened)", "cells": [k for b in BLOCKS for k in b]}]})
flat = [k for b in BLOCKS for k in b]
xf.append({"note": f"Anchor entry {SPARSE[ans]} points to block {ans}. Read that ONE block into memory.", "arrays": [{"name": "sparse index (first key of each block)", "cells": SPARSE, "states": {str(ans): "found"}}, {"name": "data blocks (flattened)", "cells": flat, "states": {str(ans * 3 + j): "window" for j in range(3)}}]})
pos = flat.index(KEYQ)
xf.append({"note": f"Scan inside the block in memory: {KEYQ} found. Cost = index I/Os + 1 data block I/O.", "arrays": [{"name": "sparse index (first key of each block)", "cells": SPARSE, "states": {str(ans): "done"}}, {"name": "data blocks (flattened)", "cells": flat, "states": {str(pos): "found"}}]})
topics.append(T("indexing-basics", S, "📇", "Indexing: Dense, Sparse, Primary, Secondary",
 "An index is a small sorted structure that points into the big data file, like a book's index.",
 [C("Search key and entries", "An index entry is (search key value, pointer to record or block). The index file is much smaller than the data file, so searching it is cheap.", "The index at the back of a textbook."),
  C("Dense vs sparse", "Dense: an entry for EVERY record (works on unsorted files). Sparse: an entry for each BLOCK (first key of the block); needs the data file sorted on the key. Sparse is smaller but you must scan one block.", None),
  C("Primary, clustering, secondary", "Primary index: on the sorted ordering key that is also unique (sparse). Clustering index: ordering field that is not unique. Secondary index: on a non-ordering field; must be dense because the file is not ordered by it. A file can have one clustered/primary ordering but many secondary indexes.", None),
  C("Multilevel index", "If the index itself is too big, build an index on the index (sparse, since the index is sorted). Repeat until one block remains. This is the idea behind the B+ tree.", None),
  C("Costs of indexing", "Every insert, delete and update must also change the indexes: reads get faster, writes get slower, and storage grows.", None)],
 [V("array", f"Sparse index lookup of key {KEYQ}", xf)],
 [EX("Index size arithmetic", src(index_sizes) + "\n\nprint(index_sizes(30000, 100, 1000, 10, 6))", [(k, str(v)) for k, v in isz.items()], "30000 records of 100 bytes, 1000-byte blocks, 16-byte index entries.", lang="python")],
 ["Dense = entry per record; sparse = entry per block", "Sparse needs a sorted data file", "Secondary indexes are dense", "Indexes trade write cost and space for read speed"],
 ["Believing a sparse secondary index is possible: the file is not ordered on that field"]))

# ------------------------------------------------------------ 4 B-tree / B+ tree machinery
UID = itertools.count(1)
class Node:
    def __init__(self, leaf=True):
        self.uid = next(UID); self.keys = []; self.kids = []; self.leaf = leaf; self.next = None

def btree_insert(root, k, maxk, ev):
    res = _bins(root, k, maxk, ev)
    if res:
        mid, right = res
        top = Node(False); top.keys = [mid]; top.kids = [root, right]
        ev.append(f"The root split, so a new root is created holding {mid}. The tree grows one level taller.")
        return top
    return root
def _bins(node, k, maxk, ev):
    if node.leaf:
        bisect.insort(node.keys, k)
    else:
        i = bisect.bisect(node.keys, k)
        r = _bins(node.kids[i], k, maxk, ev)
        if r:
            node.keys.insert(i, r[0]); node.kids.insert(i + 1, r[1])
    if len(node.keys) > maxk:
        m = len(node.keys) // 2
        right = Node(node.leaf)
        right.keys = node.keys[m + 1:]; mid = node.keys[m]
        if not node.leaf: right.kids = node.kids[m + 1:]; node.kids = node.kids[:m + 1]
        ev.append(f"Node {node.keys} overflows (max {maxk} keys): median {mid} moves up, left keeps {node.keys[:m]}, new right node gets {right.keys}.")
        node.keys = node.keys[:m]; touched.update([node.uid, right.uid]); newn.add(right.uid)
        return mid, right
    touched.add(node.uid)
    return None
touched, newn = set(), set()

def bplus_insert(root, k, maxk, ev):
    res = _pins(root, k, maxk, ev)
    if res:
        sep, right = res
        top = Node(False); top.keys = [sep]; top.kids = [root, right]
        ev.append(f"The root split: a new root holding {sep} is created. The tree grows one level.")
        return top
    return root
def _pins(node, k, maxk, ev):
    if node.leaf:
        bisect.insort(node.keys, k)
    else:
        i = bisect.bisect(node.keys, k)
        r = _pins(node.kids[i], k, maxk, ev)
        if r:
            node.keys.insert(i, r[0]); node.kids.insert(i + 1, r[1])
    if len(node.keys) > maxk:
        right = Node(node.leaf)
        if node.leaf:
            m = (len(node.keys) + 1) // 2
            right.keys = node.keys[m:]; sep = right.keys[0]
            right.next = node.next; node.next = right
            ev.append(f"Leaf {node.keys} overflows: split into {node.keys[:m]} and {right.keys}; the separator {sep} is COPIED up (it stays in the leaf).")
            node.keys = node.keys[:m]
        else:
            m = len(node.keys) // 2
            sep = node.keys[m]
            right.keys = node.keys[m + 1:]; right.kids = node.kids[m + 1:]
            ev.append(f"Internal node {node.keys} overflows: {sep} is MOVED up (not kept below); left {node.keys[:m]}, right {right.keys}.")
            node.keys = node.keys[:m]; node.kids = node.kids[:m + 1]
        touched.update([node.uid, right.uid]); newn.add(right.uid)
        return sep, right
    touched.add(node.uid)
    return None

def tstr(n):
    if n.leaf: return str(n.keys)
    return str(n.keys) + "{" + " ".join(tstr(c) for c in n.kids) + "}"
def levels(root):
    out, cur = [], [root]
    while cur:
        out.append(" ".join(str(n.keys) for n in cur)); cur = [c for n in cur for c in n.kids]
    return " / ".join(out)
def height(root):
    h = 1
    while not root.leaf: root = root.kids[0]; h += 1
    return h

def layout(root, vb=(640, 300), plus=False):
    leaves = []
    def walk(n, d):
        n.depth = d
        if n.leaf: leaves.append(n)
        for c in n.kids: walk(c, d + 1)
    walk(root, 0)
    step = vb[0] / (len(leaves) + 1)
    for i, l in enumerate(leaves): l.x = step * (i + 1)
    def fix(n):
        if not n.leaf:
            for c in n.kids: fix(c)
            n.x = sum(c.x for c in n.kids) / len(n.kids)
    fix(root)
    maxd = max(l.depth for l in leaves)
    nodes, edges = [], []
    def emit(n):
        y = 40 + n.depth * (vb[1] - 80) / max(maxd, 1) if maxd else 60
        nodes.append({"id": f"N{n.uid}", "x": round(n.x), "y": round(y), "label": " | ".join(map(str, n.keys)), "shape": "box", "w": 22 * max(len(n.keys), 1) + 18, "h": 30})
        for c in n.kids:
            emit(c); edges.append({"from": f"N{n.uid}", "to": f"N{c.uid}"})
    emit(root)
    if plus:
        for l in leaves:
            if l.next: edges.append({"from": f"N{l.uid}", "to": f"N{l.next.uid}", "directed": True, "dashed": True})
    return diagram(nodes, edges, vb), leaves

def run_inserts(keys, maxk, insert, plus):
    global touched, newn
    root = Node(True); hist = []
    for k in keys:
        touched, newn = set(), set()
        ev = []; before = levels(root); h0 = height(root)
        root = insert(root, k, maxk, ev)
        hist.append({"k": k, "ev": ev, "before": before, "after": levels(root), "touched": set(touched), "new": set(newn), "root": copy.deepcopy(root), "h": height(root), "h0": h0, "tree": tstr(root)})
    return root, hist

def insert_visual(h, plus, title):
    root = h["root"]
    dg, leaves = layout(root, plus=plus)
    st = {f"N{u}": ("new" if u in h["new"] else "active") for u in h["touched"]}
    for u in h["new"]: st[f"N{u}"] = "new"
    # root split => root is neither touched nor new in the sets; mark it
    st[f"N{root.uid}"] = "new" if h["h"] > h["h0"] else st.get(f"N{root.uid}", "dim")
    f = [{"note": f"BEFORE (level by level): {h['before'] or '(empty)'}. Insert {h['k']}: descend to the leaf where {h['k']} belongs and insert it in sorted order. The picture shows the tree AFTER the insert (scrub to the end).", "vars": {"insert": h["k"], "before": h["before"] or "(empty)"}, "states": {n["id"]: "dim" for n in dg["nodes"]}}]
    for e in h["ev"]:
        f.append({"note": e, "vars": {"insert": h["k"]}, "states": {n["id"]: "dim" for n in dg["nodes"]}})
    f.append({"note": f"AFTER: {h['after']}. Highlighted nodes were created ('new') or changed ('active') by this insert.", "vars": {"after": h["after"], "height": h["h"]}, "states": st})
    return V("diagram", title, f, diagram=dg)

def overview(hist, name):
    rows = [[h["k"], h["after"], h["h"], "yes" if h["ev"] else "no"] for h in hist]
    frames = [tf("Each row is the tree after one insert (levels separated by '/'). Rows with splits are highlighted.", tb(name, ["insert", "tree after insert (level order)", "height", "split?"], []))]
    for i, h in enumerate(hist):
        frames.append(tf(f"Insert {h['k']}: " + (h["ev"][0] if h["ev"] else "fits in its leaf, no split."), tb(name, ["insert", "tree after insert (level order)", "height", "split?"], rows[:i + 1], rs={j: ("error" if hist[j]["ev"] else "dim") for j in range(i + 1)})))
    return V("table", name, frames)

# B-tree order 3 (max 2 keys)
BK = [10, 20, 5, 6, 12, 30, 7, 17]
broot, bh = run_inserts(BK, 2, btree_insert, False)
bsplit = [h for h in bh if h["ev"]]
bsel = [bsplit[0], bsplit[len(bsplit) // 2], [h for h in bsplit if h["h"] > h["h0"]][-1]]
def bsearch(root, k):
    path = []
    n = root
    while True:
        path.append(n)
        if k in n.keys: return n, path
        if n.leaf: return None, path
        n = n.kids[bisect.bisect(n.keys, k)]
dgb, _ = layout(broot)
sk = 17
fnode, path = bsearch(broot, sk)
sf = [{"note": f"Final B-tree {tstr(broot)}. Search for key {sk}: start at the root.", "states": {f"N{broot.uid}": "current"}}]
for i, n in enumerate(path):
    sf.append({"note": f"Visit node {n.keys}: " + (f"{sk} is in this node: FOUND (a B-tree can stop at an internal node)." if sk in n.keys else f"{sk} is " + (f"greater than {n.keys[bisect.bisect(n.keys, sk) - 1]}" if bisect.bisect(n.keys, sk) else "smaller than all keys") + ", follow the child pointer in between."), "states": {**{f"N{p.uid}": "visited" for p in path[:i]}, f"N{n.uid}": "found" if sk in n.keys else "current"}})
btopic_visuals = [insert_visual(h, False, f"Insert {h['k']} into the B-tree" + (" (root split, height grows)" if h["h"] > h["h0"] else " (a split)")) for h in bsel] + [overview(bh, "B-tree order 3: all inserts"), V("diagram", f"Search {sk} in the final tree", sf, diagram=dgb)]
topics.append(T("btree", S, "🌳", "B-Tree Insertion",
 "A balanced multiway search tree where every node is a disk page. Dry run on real code.",
 [C("Properties", "A B-tree of order m: every node has at most m children and m-1 keys; every non-root node has at least ceil(m/2) children; the root has at least 2 children (unless it is a leaf); ALL leaves are at the same depth. Keys inside a node are sorted, and keys and data pointers live in internal nodes too.", None),
  C("Why it is shallow", "A node holds hundreds of keys (one disk page), so a tree with 3 or 4 levels indexes millions of rows: a search costs 3 or 4 page reads.", "A filing cabinet with many drawers per level instead of two."),
  C("Insertion", "Search down to the proper leaf and insert the key in sorted order. If the node now has too many keys (m), split it: the median key moves UP to the parent, smaller keys stay left, larger keys go to a new right node. If the parent overflows, split it too. If the root splits, a new root is created: the only way the tree grows taller (from the top, so it stays balanced).", None),
  C("Cost", "Search, insert and delete are O(log_m n) page I/Os. Splits are rare and amortised.", None),
  C("This dry run", "Order 3 (max 2 keys per node), inserting 10, 20, 5, 6, 12, 30, 7, 17. The visuals are produced by running the code below and recording the tree after each insert.", None)],
 btopic_visuals,
 [EX("B-tree insert (order 3)", src(Node, btree_insert, _bins).replace("touched.update([node.uid, right.uid]); newn.add(right.uid)", "").replace("    touched.add(node.uid)\n", "").replace("; \n", "\n"), [(f"insert {h['k']}", h["after"]) for h in bh], "The generator uses this exact algorithm (with extra bookkeeping for highlighting) to draw the frames.", lang="python")],
 ["Insert at the leaf, split on overflow, push the median up", "Only a root split increases height", "All leaves stay at the same depth", "Height is O(log n) with a huge base (the fan-out)"],
 ["Splitting downward instead of promoting the median", "Forgetting that a B-tree keeps data in internal nodes, unlike a B+ tree"]))
assert height(broot) == 3, tstr(broot)

# B+ tree order 4 (max 3 keys)
PK = [1, 4, 7, 10, 17, 21, 31, 25, 19, 20, 28, 42]
proot, ph = run_inserts(PK, 3, bplus_insert, True)
psplit = [h for h in ph if h["ev"]]
psel = [psplit[0], [h for h in psplit if h["h"] > h["h0"]][0], psplit[-1]]
psel = list(dict.fromkeys(id(x) for x in psel)) and psel
dgp, pleaves = layout(proot, plus=True)
LO, HI = 17, 31
def range_scan(root, lo, hi):
    n, path = root, []
    while not n.leaf:
        path.append(n); n = n.kids[bisect.bisect(n.keys, lo)]
    out, leaves_read = [], [n]
    while n:
        for k in n.keys:
            if k >= lo and k <= hi: out.append(k)
            if k > hi: return out, path, leaves_read
        n = n.next
        if n: leaves_read.append(n)
    return out, path, leaves_read
res, rpath, rleaves = range_scan(proot, LO, HI)
rf2 = [{"note": f"Final B+ tree. Query: keys BETWEEN {LO} AND {HI}. Step 1: descend from the root to the leaf that would contain {LO}.", "states": {f"N{proot.uid}": "current"}}]
for i, n in enumerate(rpath):
    rf2.append({"note": f"Internal node {n.keys}: pick the child for {LO}.", "states": {**{f"N{p.uid}": "visited" for p in rpath[:i]}, f"N{n.uid}": "current"}})
got = []
for i, l in enumerate(rleaves):
    got += [k for k in l.keys if LO <= k <= HI]
    rf2.append({"note": f"Leaf {l.keys}: collect keys in range. " + ("Follow the leaf link to the next leaf." if i < len(rleaves) - 1 else f"A key above {HI} was seen, so stop."), "states": {**{f"N{p.uid}": "visited" for p in rpath}, **{f"N{x.uid}": "done" for x in rleaves[:i]}, f"N{l.uid}": "found"}, "out": f"result so far: {got}", "vars": {"leaves read": i + 1}})
assert got == res
pvis = [insert_visual(h, True, f"Insert {h['k']} into the B+ tree" + (" (root split, height grows)" if h["h"] > h["h0"] else " (a split)")) for h in psel] + [overview(ph, "B+ tree order 4: all inserts"), V("diagram", f"Range scan {LO}..{HI} along the leaf chain", rf2, diagram=dgp)]
topics.append(T("bplus-tree", S, "🌲", "B+ Tree Insertion & Range Scan",
 "The index structure of nearly every relational database: data only in the leaves, leaves chained.",
 [C("B+ tree vs B-tree", "In a B+ tree all records (or record pointers) are in the LEAVES; internal nodes hold only separator keys to guide search. Leaves are linked in a sequential chain. Internal nodes are smaller, so the fan-out is higher and the tree is shallower.", None),
  C("Leaf split: copy up", "When a leaf overflows, split it in two halves. The first key of the right leaf is COPIED up into the parent as a separator (it stays in the leaf, because leaves must contain every key).", None),
  C("Internal split: move up", "When an internal node overflows, the middle key is MOVED up (it appears only in the parent), as in a B-tree.", None),
  C("Range queries", "Find the start leaf by descending the tree, then walk the leaf chain until the upper bound. No need to go back to the root. This is why B+ trees beat B-trees and hash indexes for ranges and ORDER BY.", None),
  C("Practical numbers", "With 8 KB pages and 16-byte entries the fan-out is about 500: 3 levels hold 125 million keys. The root and often the second level stay cached in memory. Order 4 (max 3 keys per node) is used here for drawing.", None)],
 pvis,
 [EX("B+ tree insert and range scan", src(bplus_insert, _pins, range_scan).replace("touched.update([node.uid, right.uid]); newn.add(right.uid)", "").replace("    touched.add(node.uid)\n", ""), [(f"insert {h['k']}", h["after"]) for h in ph] + [("range 17..31", str(res))], "Leaf split uses ceil half to the left; the generator records every frame from this code.", lang="python")],
 ["Data only in leaves; leaves are linked", "Leaf split COPIES the separator up, internal split MOVES it up", "Range scan = one descent + a walk along the leaves", "Fan-out in the hundreds keeps height at 3-4"],
 ["Mixing up copy-up (leaf) with move-up (internal)", "Deleting from a B+ tree may need borrowing or merging; separators in internal nodes need not be deleted"]))

# ------------------------------------------------------------ 5 hashing / extendible
class Bucket:
    def __init__(self, name, ld): self.name = name; self.ld = ld; self.keys = []
class Extendible:
    def __init__(self, cap):
        self.cap = cap; self.gd = 1; self.nb = 0
        self.dir = [self.new(1), self.new(1)]
    def new(self, ld):
        b = Bucket(chr(65 + self.nb), ld); self.nb += 1; return b
    def insert(self, k, ev):
        while True:
            b = self.dir[k & ((1 << self.gd) - 1)]
            if len(b.keys) < self.cap:
                b.keys.append(k); return
            if b.ld == self.gd:
                self.dir = self.dir + self.dir; self.gd += 1
                ev.append(f"Bucket {b.name} is full and its local depth equals the global depth: the DIRECTORY DOUBLES to global depth {self.gd}.")
            b.ld += 1; nb = self.new(b.ld)
            old = b.keys; b.keys = []
            for i in range(len(self.dir)):
                if self.dir[i] is b and (i >> (b.ld - 1)) & 1: self.dir[i] = nb
            for x in old: self.dir[x & ((1 << self.gd) - 1)].keys.append(x)
            ev.append(f"Bucket {b.name} splits on bit {b.ld}: keys {sorted(old)} are redistributed between {b.name} (local depth {b.ld}) and new bucket {nb.name}.")
def eh_tables(eh, hl=None):
    d = tb("directory (global depth %d)" % eh.gd, ["index", "points to"], [[format(i, f"0{eh.gd}b"), b.name] for i, b in enumerate(eh.dir)])
    bks = []
    for b in eh.dir:
        if b not in bks: bks.append(b)
    bks.sort(key=lambda b: b.name)
    bt = tb("buckets (capacity %d)" % eh.cap, ["bucket", "local depth", "keys (binary)"], [[b.name, b.ld, ", ".join(f"{k}={k:05b}" for k in b.keys) or "-"] for b in bks], rs={i: "new" for i, b in enumerate(bks) if hl and b.name in hl})
    return d, bt
EK = [16, 4, 6, 22, 24, 10, 31, 7, 9, 20, 26]
eh = Extendible(3)
ef = [tf("Extendible hashing: use the LOW gd bits of the key (here its binary form) to index a directory of bucket pointers. Capacity 3 keys per bucket. Start with gd=1 and two buckets.", *eh_tables(eh))]
for k in EK:
    ev = []; before = {b.name for b in eh.dir}; gd0 = eh.gd
    eh.insert(k, ev)
    after = {b.name for b in eh.dir}
    ef.append(tf(f"Insert {k} (binary {k:05b}): last {gd0} bit(s) -> directory slot {k & ((1 << gd0) - 1):0{gd0}b}. " + (" ".join(ev) if ev else "The bucket has room."), *eh_tables(eh, after - before)))
topics.append(T("extendible-hashing", S, "#️⃣", "Hash Indexes & Extendible Hashing",
 "Hashing gives about one I/O per equality lookup; extendible hashing lets it grow without rehashing everything.",
 [C("Static hashing", "h(key) mod N picks one of N bucket pages. Collisions fill the bucket, then overflow pages chain on. If the file grows, N is fixed, so chains lengthen: performance degrades. Rehashing everything is expensive.", None),
  C("Extendible hashing", "A directory of 2^gd pointers (gd = global depth) indexed by the first (here: last) gd bits of the hash. Several directory entries may share one bucket. Each bucket has a local depth ld <= gd saying how many bits really matter to it.", "A phone book whose index grows by one letter only for the crowded letters."),
  C("Insert and split", "Find the bucket. If full: if ld < gd, split the bucket only (increase ld, redistribute by the next bit, repoint half of its directory entries). If ld = gd, double the directory first (gd+1), then split. Only one bucket's keys move.", None),
  C("Linear hashing", "Another dynamic scheme: no directory; buckets are split in a fixed round-robin order using a split pointer, allowing overflow chains meanwhile.", None),
  C("Limits", "Hash indexes support only equality; no ranges, no ORDER BY, no prefix search. B+ trees are the general default.", None)],
 [V("table", "Extendible hashing: insert 16, 4, 6, 22, 24, 10, 31, 7, 9, 20, 26", ef)],
 [EX("Extendible hashing insert", src(Extendible.insert), [("final global depth", str(eh.gd)), ("directory", " ".join(f"{format(i, f'0{eh.gd}b')}->{b.name}" for i, b in enumerate(eh.dir)))], lang="python")],
 ["Directory size doubles only when ld = gd", "A bucket split moves keys of just one bucket", "Hash index: equality only", "Lookup = 1 directory access + 1 bucket access"],
 ["Doubling the directory whenever any bucket splits: only needed when ld = gd"]))

# ------------------------------------------------------------ query processing
db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE emp(id INTEGER PRIMARY KEY, name TEXT, dept TEXT, salary INT); CREATE TABLE dept(dname TEXT, city TEXT);")
db.executemany("INSERT INTO emp VALUES (?,?,?,?)", [(i, f"e{i}", ["Eng", "HR", "Ops"][i % 3], 30 + i) for i in range(1, 31)])
db.executemany("INSERT INTO dept VALUES (?,?)", [("Eng", "Pune"), ("HR", "Delhi"), ("Ops", "Goa")])
def plan(sql): return [r[3] for r in db.execute("EXPLAIN QUERY PLAN " + sql)]
Q1 = "SELECT name FROM emp WHERE dept = 'HR'"
p_before = plan(Q1); db.execute("CREATE INDEX ix_dept ON emp(dept)"); p_after = plan(Q1)
Q2 = "SELECT name FROM emp WHERE id = 7"; p_pk = plan(Q2)
PIPE = [{"id": "sql", "x": 70, "y": 60, "label": "SQL text", "shape": "box", "w": 100, "h": 36}, {"id": "parse", "x": 230, "y": 60, "label": "Parser", "shape": "box", "w": 90, "h": 36},
        {"id": "opt", "x": 390, "y": 60, "label": "Optimizer", "shape": "box", "w": 100, "h": 36}, {"id": "exec", "x": 550, "y": 60, "label": "Executor", "shape": "box", "w": 100, "h": 36},
        {"id": "cat", "x": 390, "y": 170, "label": "Catalog / statistics", "shape": "box", "w": 150, "h": 36}, {"id": "stor", "x": 550, "y": 170, "label": "Storage & buffer", "shape": "box", "w": 130, "h": 36}]
PEDGES = [{"from": "sql", "to": "parse", "directed": True}, {"from": "parse", "to": "opt", "directed": True, "label": "relational algebra"}, {"from": "opt", "to": "exec", "directed": True, "label": "plan"},
          {"from": "cat", "to": "opt", "directed": True, "dashed": True}, {"from": "exec", "to": "stor", "directed": True}]
pipef = [{"note": "A query passes through several stages before any row is read.", "states": {}},
 {"note": "Parser: checks syntax and that tables/columns exist (using the catalog); produces a parse tree, then a relational-algebra expression.", "states": {"parse": "active"}},
 {"note": "Optimizer: generates equivalent plans (access paths, join order, join algorithms), estimates the cost of each from catalog statistics (row counts, distinct values, histograms) and picks the cheapest.", "states": {"parse": "done", "opt": "active", "cat": "compare"}, "edgeStates": {"cat-opt": "active"}},
 {"note": "Executor: runs the chosen plan as a tree of operators, usually pipelined (each operator pulls rows from its children) and asks the storage layer and buffer pool for pages.", "states": {"parse": "done", "opt": "done", "exec": "active", "stor": "compare"}, "edgeStates": {"exec-stor": "active"}},
 {"note": "Result rows flow back to the client.", "states": {"parse": "done", "opt": "done", "exec": "done", "stor": "done"}}]
def sel_costs(b, r_per_page, matches):
    return {"linear scan": b, "binary search (sorted)": math.ceil(math.log2(b)) + math.ceil(matches / r_per_page) - 1,
            "B+ tree, key lookup (height h=3)": 3 + 1, "B+ tree range, secondary (h + one I/O per match)": 3 + matches}
sc = sel_costs(1000, 10, 50)
topics.append(T("query-processing", SQ, "⚙️", "Query Processing Pipeline & Selection",
 "From SQL text to result rows: parse, optimise, execute, and how a single selection is evaluated.",
 [C("Stages", "Parsing and translation (to relational algebra), optimization (choose an evaluation plan), evaluation (execute the plan). The plan is a tree of physical operators such as TableScan, IndexScan, NestedLoopJoin, HashJoin, Sort.", None),
  C("Selection algorithms", "A1 linear scan: read all b pages. A2 binary search on a file sorted on the attribute. A3 primary index equality: height + 1 I/Os. A4 secondary index: height + number of matching records (each may be on a different page). A5/A6 range via B+ tree: descend once then follow leaves. Conjunctions use one index and filter the rest, or intersect rid-lists.", None),
  C("Pipelining vs materialization", "Pipelined operators pass rows to the parent on demand without writing temp results (iterator model: open, next, close). Blocking operators such as sort or hash build materialise input first.", "An assembly line vs piling boxes in a warehouse between steps."),
  C("External sort", "When data does not fit in memory: create sorted runs of M pages, then merge M-1 runs at a time. Cost about 2b(1 + ceil(log_{M-1}(b/M))) page I/Os.", None),
  C("Seeing the plan", "EXPLAIN (or EXPLAIN ANALYZE) shows the chosen plan. Reading plans is the main way to debug slow queries.", None)],
 [V("diagram", "Query processing pipeline", pipef, diagram=diagram(PIPE, PEDGES, (640, 230)))],
 [EX("Same query, before and after an index (real SQLite plans)", f"-- {Q1}\n-- before CREATE INDEX ix_dept ON emp(dept):  {p_before[0]}\n-- after:                                     {p_after[0]}\n-- {Q2}\n-- primary key lookup:                        {p_pk[0]}", [("Selection cost, b=1000 pages, 50 matches", ""), *[(k, f"{v} I/Os") for k, v in sc.items()]], "SCAN reads every row; SEARCH ... USING INDEX jumps via the B+ tree.", lang="sql")],
 ["Parse -> optimize -> execute", "Plans are trees of physical operators", "Index lookup beats scan when few rows match", "Use EXPLAIN to see the plan"],
 ["Assuming an index is always used: the optimizer may prefer a scan when most rows match"]))

# optimization
def join_size(sizes, dist, a, b):
    """a, b: frozenset of relations; sizes: dict set->size. dist: {(rel,rel): V}"""
    v = None
    for (x, y), d in dist.items():
        if (x in a and y in b) or (y in a and x in b): v = max(v or 1, d)
    return sizes[a] * sizes[b] // v if v else sizes[a] * sizes[b]
CARD = {"Emp": 10000, "Dept": 100, "Loc": 10}
DIST = {("Emp", "Dept"): 100, ("Dept", "Loc"): 10}
def best_order(card, dist):
    results = []
    for order in itertools.permutations(card):
        cur = frozenset([order[0]]); size = card[order[0]]; inter = []
        sizes = {frozenset([r]): card[r] for r in card}
        for r in order[1:]:
            sizes[cur] = size
            size = join_size(sizes, dist, cur, frozenset([r])); cur = cur | {r}; inter.append(size)
        results.append((order, inter, sum(inter[:-1])))
    return sorted(results, key=lambda x: x[2])
bo = best_order(CARD, DIST)
of = [tf("Join Emp(10000) , Dept(100), Loc(10) with predicates Emp.dept=Dept.id (100 distinct) and Dept.loc=Loc.id (10 distinct). Cost model: sum of intermediate result sizes (the final result is the same for all orders).", tb("left-deep join orders", ["order", "intermediate sizes", "cost"], []))]
for i, (o, inter, c) in enumerate(bo):
    of.append(tf(f"Order {' , '.join(o)}: first join gives {inter[0]:,} rows, then {inter[1]:,}. Cost = {c:,}." + (" Cheapest so far." if i == 0 else ""), tb("left-deep join orders", ["order", "intermediate sizes", "cost"], [[" , ".join(x[0]), " then ".join(f"{s:,}" for s in x[1]), f"{x[2]:,}"] for x in bo[:i + 1]], rs={j: ("found" if j == 0 else "dim") for j in range(i + 1)})))
push = [tf("Query: SELECT name FROM Emp JOIN Dept ON Emp.dept=Dept.id WHERE Dept.city='Pune'. Naive plan: join everything first, then filter.", tb("naive plan row counts", ["step", "rows"], [["Emp x Dept (join)", "10,000"], ["filter city='Pune'", "~3,333"], ["project name", "~3,333"]])),
        tf("Heuristic 1: push the selection down. Filter Dept first (1 of 3 cities): 33 rows, then join with Emp. The join processes far fewer rows.", tb("pushed-down plan row counts", ["step", "rows"], [["filter Dept city='Pune'", "33"], ["join with Emp", "~3,333"], ["project name", "~3,333"]], rs={0: "new"})),
        tf("Heuristic 2: project early too. Keep only the columns needed (Emp.name, Emp.dept) before joining: narrower rows, fewer pages, and more rows per page.", tb("pushed-down plan row counts", ["step", "rows"], [["filter Dept city='Pune'", "33"], ["project Emp(name,dept) early", "10,000 (narrow)"], ["join", "~3,333"]], rs={1: "new"}))]
topics.append(T("query-optimization", SQ, "🧮", "Query Optimization: Heuristics & Join Order",
 "The optimizer rewrites the query into cheaper equivalent forms and picks the best join order from cost estimates.",
 [C("Equivalence rules", "Selections can be split and reordered: sigma(c1 and c2) = sigma(c1)(sigma(c2)). A selection can be pushed through a join when it only mentions one side. Joins are commutative and associative. Projections can be pushed down if needed columns are kept. Cross product followed by a selection on join condition equals a join.", None),
  C("Heuristic optimization", "Rules of thumb: do selections as early as possible, do projections early, combine cross product + selection into a join, perform the most restrictive selections and joins first. No statistics needed, but not always optimal.", None),
  C("Cost-based optimization", "Enumerate plans, estimate each one's cost from statistics (table size, distinct values V(A), index heights, histograms) and choose the cheapest. Join size estimate: |R join S| = |R||S| / max(V(R,A), V(S,A)). With n relations there are n! orders, so systems use dynamic programming over subsets (System R) and consider only left-deep trees; large queries use heuristics or genetic search.", None),
  C("Statistics and selectivity", "Selectivity is the fraction of rows passing a predicate. Wrong estimates (stale statistics, correlated columns) are the main cause of bad plans. Run ANALYZE after bulk loads.", None)],
 [V("table", "Pushing selections and projections down", push), V("table", "Choosing a left-deep join order by cost", of)],
 [EX("Enumerate join orders", src(join_size, best_order) + f"\n\nprint(best_order({CARD}, {DIST})[0])", [(" , ".join(o), f"intermediates {inter}, cost {c:,}") for o, inter, c in bo], "Joining Dept and Loc first keeps the intermediate result at 100 rows; starting with Emp and Loc forms a 100,000-row cross product.", lang="python")],
 ["Push selections and projections down", "Join size = |R||S| / max V", "Cost-based optimizers use statistics, not just rules", "Cross products explode: avoid joining unrelated relations early"],
 ["Stale statistics lead to terrible plans"]))

# ------------------------------------------------------------ joins
R = [(1, "a"), (2, "b"), (3, "c"), (4, "d")]; Sx = [(2, "x"), (3, "y"), (3, "z"), (5, "w")]
def nested_loop_join(R, S):
    out, comps = [], 0
    for r in R:
        for s in S:
            comps += 1
            if r[0] == s[0]: out.append(r + s[1:])
    return out, comps
def hash_join(R, S):
    table = {}
    for r in R: table.setdefault(r[0] % 3, []).append(r)         # build on smaller input
    out, comps = [], 0
    for s in S:                                                   # probe
        for r in table.get(s[0] % 3, []):
            comps += 1
            if r[0] == s[0]: out.append(r + s[1:])
    return out, comps
def sort_merge_join(R, S):
    R, S = sorted(R), sorted(S); i = j = 0; out, comps = [], 0
    while i < len(R) and j < len(S):
        comps += 1
        if R[i][0] < S[j][0]: i += 1
        elif R[i][0] > S[j][0]: j += 1
        else:
            k = j
            while k < len(S) and S[k][0] == R[i][0]:
                out.append(R[i] + S[k][1:]); k += 1
            i += 1
    return out, comps
o1, c1 = nested_loop_join(R, Sx); o2, c2 = hash_join(R, Sx); o3, c3 = sort_merge_join(R, Sx)
assert sorted(o1) == sorted(o2) == sorted(o3)
def jt(name, rs_r=None, rs_s=None, res=None):
    return [tb("R(k, a)", ["k", "a"], R, rs=rs_r), tb("S(k, b)", ["k", "b"], Sx, rs=rs_s), tb("result", ["k", "a", "b"], res or [["-", "-", "-"]])]
nf = [tf("Nested loop join: for every row of R (outer), scan all of S (inner). 4 x 4 = 16 comparisons regardless of data.", *jt("n"))]
res, cmp_ = [], 0
for i, r in enumerate(R):
    m = [j for j, s in enumerate(Sx) if s[0] == r[0]]
    cmp_ += len(Sx); res += [list(r + Sx[j][1:]) for j in m]
    nf.append(tf(f"Outer row {r}: compare with all {len(Sx)} rows of S ({cmp_} comparisons so far). " + (f"{len(m)} match(es)." if m else "no match."), *jt("n", {i: "active"}, {j: "match" for j in m}, list(res)), vars={"comparisons": cmp_}))
assert cmp_ == c1
hf = [tf("Hash join: BUILD a hash table on R (hash = k mod 3), then PROBE it with each row of S. Each row is touched once; only rows in the same bucket are compared.", *jt("h"))]
ht = {}
for i, r in enumerate(R):
    ht.setdefault(r[0] % 3, []).append(r[0])
    hf.append(tf(f"Build: row {r} goes to bucket {r[0] % 3}.", *jt("h", {i: "active"}), lists=[{"name": f"bucket {b}", "items": v, "kind": "list"} for b, v in sorted(ht.items())]))
res, cmp_ = [], 0
for j, s in enumerate(Sx):
    cands = [i for i, r in enumerate(R) if r[0] % 3 == s[0] % 3]
    cmp_ += len(cands); mm = [i for i in cands if R[i][0] == s[0]]
    res += [list(R[i] + s[1:]) for i in mm]
    hf.append(tf(f"Probe with {s}: bucket {s[0] % 3} holds {len(cands)} candidate(s); {len(mm)} match.", *jt("h", {i: "match" for i in mm}, {j: "active"}, list(res)), vars={"comparisons": cmp_}, lists=[{"name": f"bucket {b}", "items": v, "kind": "list"} for b, v in sorted(ht.items())]))
assert cmp_ == c2
mf2 = [tf("Sort-merge join: sort both inputs on the join key (already sorted here), then advance two pointers like merging.", *jt("m"))]
i = j = 0; res, cmp_ = [], 0
while i < len(R) and j < len(Sx):
    cmp_ += 1
    if R[i][0] < Sx[j][0]:
        mf2.append(tf(f"R.k={R[i][0]} < S.k={Sx[j][0]}: advance R.", *jt("m", {i: "dim"}, {j: "active"}, list(res)), vars={"comparisons": cmp_})); i += 1
    elif R[i][0] > Sx[j][0]:
        mf2.append(tf(f"R.k={R[i][0]} > S.k={Sx[j][0]}: advance S.", *jt("m", {i: "active"}, {j: "dim"}, list(res)), vars={"comparisons": cmp_})); j += 1
    else:
        k = j; ms = []
        while k < len(Sx) and Sx[k][0] == R[i][0]: res.append(list(R[i] + Sx[k][1:])); ms.append(k); k += 1
        mf2.append(tf(f"Keys equal ({R[i][0]}): output R row with all {len(ms)} S row(s) of the same key (duplicates need a short inner loop).", *jt("m", {i: "match"}, {x: "match" for x in ms}, list(res)), vars={"comparisons": cmp_})); i += 1
assert cmp_ == c3 and len(res) == len(o3)
def join_costs(bR, bS, M):
    return {"block nested loop (R outer)": bR + math.ceil(bR / (M - 2)) * bS, "hash join (no recursive partitioning)": 3 * (bR + bS),
            "sort-merge (inputs unsorted)": sum(2 * b * (1 + math.ceil(math.log(max(b / M, 1), M - 1))) for b in (bR, bS)) + bR + bS}
jc = join_costs(100, 1000, 12)
topics.append(T("join-algorithms", SQ, "🤝", "Join Algorithms: Nested Loop, Hash, Sort-Merge",
 "Three ways to execute a join, with very different costs depending on sizes, memory and ordering.",
 [C("Nested loop join", "For each outer row, scan the inner table. Simple, works for any condition (not just equality), but O(|R||S|) comparisons. Block nested loop reads the outer a block at a time: cost b_R + ceil(b_R/(M-2)) * b_S page I/Os with M buffer pages. With an index on the inner join column (index nested loop) each outer row costs only one index lookup.", None),
  C("Hash join", "Build an in-memory hash table on the smaller input, probe with the larger. About b_R + b_S I/Os if the build side fits in memory; otherwise partition both inputs first (grace hash join, about 3(b_R + b_S)). Equality joins only.", None),
  C("Sort-merge join", "Sort both inputs on the join key and merge. Cost = sorting cost + b_R + b_S. Wins when inputs are already sorted (index order, ORDER BY needed anyway) and handles equality and range-ish (band) conditions. Output is sorted.", None),
  C("Choosing", "Tiny or indexed inner: index nested loop. Large unsorted equality join: hash join. Sorted inputs or sorted output wanted: sort-merge. Non-equality (theta) join: nested loop.", None)],
 [V("table", "Nested loop join", nf), V("table", "Hash join: build then probe", hf), V("table", "Sort-merge join", mf2)],
 [EX("Three joins in Python", src(nested_loop_join, hash_join, sort_merge_join), [("nested loop comparisons", str(c1)), ("hash join comparisons", str(c2)), ("sort-merge comparisons", str(c3)), ("result rows (same for all)", str(len(o1)))], lang="python"),
  EX("Page I/O cost: bR=100, bS=1000, M=12", src(join_costs), [(k, f"{v:,}") for k, v in jc.items()], "Block nested loop with a small outer is competitive; hash join is linear in the input size.", lang="python")],
 ["NLJ: any condition, O(|R||S|)", "Hash join: equality only, about linear", "Sort-merge: great when sorted; output sorted", "Put the smaller relation as outer or build side"],
 ["Forgetting duplicates in sort-merge: equal keys need a mini cross product"]))

save("50-storage-indexing.json", topics)
