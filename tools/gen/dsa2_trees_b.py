import heapq
from dsa2_common import *
SEC = 'Trees'

# ---------------- Heap ----------------
def levels(h):
    out = []; i = 0; w = 1
    while i < len(h):
        out.append(h[i:i + w]); i += w; w *= 2
    return [L(f'Tree level {k}', lv) for k, lv in enumerate(out)]

def hv_push():
    code = '''def push(h, x):
    h.append(x)
    i = len(h) - 1
    while i > 0 and h[(i-1)//2] > h[i]:
        p = (i - 1) // 2
        h[i], h[p] = h[p], h[i]
        i = p'''
    h = []; frames = [fr('Min-heap: every parent is <= its children. The smallest value is always at index 0. Parent of i is (i-1)//2.', None, cells=[], states={}, pointers={}, lists=[L('Heap array', [])])]
    for x in [5, 3, 8, 1, 9, 2]:
        h.append(x); i = len(h) - 1
        frames.append(fr(f'push({x}): append at the end (index {i}) to keep the tree complete.', [2, 3], vars={'x': x, 'i': i}, cells=list(h), states={str(i): 'new'}, pointers={'i': i}, lists=[L('Heap array', h)] + levels(h)))
        while i > 0 and h[(i - 1) // 2] > h[i]:
            p = (i - 1) // 2
            frames.append(fr(f'Parent h[{p}] = {h[p]} is bigger than {h[i]}: swap (sift up).', [4, 5, 6], vars={'x': x, 'i': i, 'p': p}, cells=list(h), states={str(i): 'swap', str(p): 'swap'}, pointers={'i': i, 'p': p}, lists=[L('Heap array', h)] + levels(h)))
            h[i], h[p] = h[p], h[i]; i = p
            frames.append(fr(f'Swapped. {h[i]} is now at index {i}.', 7, vars={'x': x, 'i': i}, cells=list(h), states={str(i): 'active'}, pointers={'i': i}, lists=[L('Heap array', h)] + levels(h)))
        frames.append(fr(f'Heap order holds (parent <= child). Root is {h[0]}.', 4, vars={'x': x, 'i': i}, cells=list(h), states={str(i): 'done'}, pointers={'i': i}, lists=[L('Heap array', h)] + levels(h)))
    return vis('Min-heap: push 5, 3, 8, 1, 9, 2 (sift up)', 'array', frames, code), h

def hv_pop(h0):
    code = '''def pop(h):
    top = h[0]
    h[0] = h.pop()
    i = 0
    while True:
        l, r = 2*i+1, 2*i+2
        small = i
        if l < len(h) and h[l] < h[small]: small = l
        if r < len(h) and h[r] < h[small]: small = r
        if small == i: break
        h[i], h[small] = h[small], h[i]
        i = small
    return top'''
    h = list(h0); frames = [fr('Start from the heap built before. pop removes the minimum (the root).', None, cells=list(h), states={'0': 'found'}, pointers={}, lists=[L('Heap array', h)] + levels(h))]
    for _ in range(2):
        top = h[0]
        frames.append(fr(f'Remember top = {top}. This is the minimum we will return.', 2, vars={'top': top}, cells=list(h), states={'0': 'found'}, pointers={}, lists=[L('Heap array', h)] + levels(h)))
        last = h.pop()
        if h: h[0] = last
        frames.append(fr(f'Move the last element ({last}) to the root and shrink the array. The root is probably too big now.', 3, vars={'top': top}, cells=list(h), states={'0': 'active'} if h else {}, pointers={'i': 0}, lists=[L('Heap array', h)] + levels(h)))
        i = 0
        while h:
            l, r = 2 * i + 1, 2 * i + 2; s = i
            if l < len(h) and h[l] < h[s]: s = l
            if r < len(h) and h[r] < h[s]: s = r
            st = {str(i): 'active'}
            if l < len(h): st[str(l)] = 'compare'
            if r < len(h): st[str(r)] = 'compare'
            if s == i:
                frames.append(fr(f'h[{i}] = {h[i]} is not bigger than its children. Stop.', [7, 8, 9], vars={'i': i}, cells=list(h), states={str(i): 'done'}, pointers={'i': i}, lists=[L('Heap array', h)] + levels(h)))
                break
            st[str(s)] = 'swap'
            frames.append(fr(f'Smallest child is h[{s}] = {h[s]} < {h[i]}: swap (sift down).', [6, 7, 8, 10], vars={'i': i, 'small': s}, cells=list(h), states=st, pointers={'i': i, 'small': s}, lists=[L('Heap array', h)] + levels(h)))
            h[i], h[s] = h[s], h[i]; i = s
            frames.append(fr(f'Swapped. Continue from index {i}.', 11, vars={'i': i}, cells=list(h), states={str(i): 'active'}, pointers={'i': i}, lists=[L('Heap array', h)] + levels(h)))
        frames.append(fr(f'pop() returned {top}. Heap is valid again.', 12, vars={'returned': top}, cells=list(h), states={}, pointers={}, lists=[L('Heap array', h)] + levels(h), out=str(top)))
    return vis('Pop the minimum twice (sift down)', 'array', frames, code)

def hv_heapify():
    code = '''def heapify(a):
    n = len(a)
    for start in range(n // 2 - 1, -1, -1):
        i = start
        while True:
            small = i
            l, r = 2*i+1, 2*i+2
            if l < n and a[l] < a[small]: small = l
            if r < n and a[r] < a[small]: small = r
            if small == i: break
            a[i], a[small] = a[small], a[i]
            i = small'''
    a = [9, 5, 6, 2, 3, 7]; n = len(a)
    frames = [fr('Build a heap in place. Leaves are already heaps, so start at the last parent (index n//2-1 = 2) and sift each one down, going back to index 0.', [2, 3], cells=list(a), states={}, pointers={}, lists=levels(a))]
    for start in range(n // 2 - 1, -1, -1):
        i = start
        frames.append(fr(f'Sift down from index {start} (value {a[start]}).', [3, 4], vars={'start': start}, cells=list(a), states={str(i): 'active'}, pointers={'start': start}, lists=levels(a)))
        while True:
            l, r = 2 * i + 1, 2 * i + 2; s = i
            if l < n and a[l] < a[s]: s = l
            if r < n and a[r] < a[s]: s = r
            if s == i:
                frames.append(fr(f'{a[i]} is <= its children: this subtree is a heap.', [6, 7, 8, 9], vars={'i': i}, cells=list(a), states={str(i): 'done'}, pointers={'i': i}, lists=levels(a)))
                break
            frames.append(fr(f'Swap {a[i]} with smaller child {a[s]}.', [8, 9, 10], vars={'i': i, 'small': s}, cells=list(a), states={str(i): 'swap', str(s): 'swap'}, pointers={'i': i, 'small': s}, lists=levels(a)))
            a[i], a[s] = a[s], a[i]; i = s
            frames.append(fr(f'Now at index {i}. Keep sifting.', 11, vars={'i': i}, cells=list(a), states={str(i): 'active'}, pointers={'i': i}, lists=levels(a)))
    frames.append(fr('Heap built in O(n) total (most nodes are near the bottom and move very little).', None, cells=list(a), states={str(k): 'done' for k in range(n)}, pointers={}, lists=levels(a)))
    return vis('Heapify [9,5,6,2,3,7] bottom-up', 'array', frames, code)

def hv_tree():
    arr = [1, 3, 2, 7, 4, 5, 6]
    nodes, edges, ids = tree_layout(arr, top=45, dy=95)
    for i, nd in enumerate([n for n in nodes]):
        pass
    frames = [fr('A heap is a complete binary tree stored in an array. Node at index i has children 2i+1 and 2i+2, parent (i-1)//2. No pointers needed.', None, states={}, lists=[L('Array', arr)])]
    for i in (0, 1, 2, 4):
        st = {ids[i]: 'current'}
        c = [k for k in (2 * i + 1, 2 * i + 2) if k < len(arr)]
        for k in c: st[ids[k]] = 'active'
        txt = f'Index {i} (value {arr[i]}): children at {2*i+1} and {2*i+2}' + (f' = values {", ".join(str(arr[k]) for k in c)}.' if c else '.')
        if i: txt += f' Parent index is ({i}-1)//2 = {(i-1)//2}.'
        frames.append(fr(txt, None, states=st, labels={ids[i]: f'idx {i}'}, lists=[L('Array', arr)]))
    frames.append(fr('Min-heap rule: each parent is <= both children, so the minimum is at the root. Siblings have no order between them.', None, states={n['id']: 'done' for n in nodes}, lists=[L('Array', arr)]))
    return vis('A heap as an array and as a tree', 'diagram', frames, None, diagram=diagram(nodes, edges))

def hv_topk():
    nums = [4, 1, 7, 3, 8, 5]; k = 3
    code = '''def top_k(nums, k):
    heap = []
    for x in nums:
        if len(heap) < k:
            heappush(heap, x)
        elif x > heap[0]:
            heapreplace(heap, x)
    return sorted(heap, reverse=True)'''
    heap = []
    frames = [fr('Find the 3 largest. Keep a MIN-heap of size 3: its root is the smallest of the current top 3, so it is the one to kick out.', [1, 2], cells=nums, states={}, pointers={}, lists=[L('Min-heap (size <= 3)', [])])]
    for i, x in enumerate(nums):
        if len(heap) < k:
            heapq.heappush(heap, x)
            frames.append(fr(f'Heap has room: push {x}.', [4, 5], vars={'x': x}, cells=nums, states={str(i): 'new'}, pointers={'i': i}, lists=[L('Min-heap (size <= 3)', list(heap))]))
        elif x > heap[0]:
            old = heap[0]; heapq.heapreplace(heap, x)
            frames.append(fr(f'{x} > heap root {old}: replace the root with {x}.', [6, 7], vars={'x': x, 'removed': old}, cells=nums, states={str(i): 'new'}, pointers={'i': i}, lists=[L('Min-heap (size <= 3)', list(heap))]))
        else:
            frames.append(fr(f'{x} <= heap root {heap[0]}: not in the top 3, ignore it.', 6, vars={'x': x}, cells=nums, states={str(i): 'dim'}, pointers={'i': i}, lists=[L('Min-heap (size <= 3)', list(heap))]))
    frames.append(fr('Done. The heap holds the 3 largest values: 5, 7, 8. Cost O(n log k).', 8, cells=nums, states={}, pointers={}, lists=[L('Min-heap (size <= 3)', list(heap))], out=str(sorted(heap, reverse=True))))
    return vis('Top-3 largest of a stream with a min-heap', 'array', frames, code)

def heap():
    v1, h = hv_push()
    cs = [
        C('Complete tree in an array', 'A binary heap is a complete binary tree stored in an array. Parent of i is (i-1)//2, children are 2i+1 and 2i+2. In a min-heap every parent is <= its children, so the minimum is at index 0.', 'A tournament bracket where the winner (smallest) is always on top.'),
        C('Push and pop', 'push: add at the end and sift up while smaller than the parent. pop: take the root, move the last element to the root and sift down by swapping with the smaller child. Both are O(log n).'),
        C('Heapify', 'Turning an array into a heap by sifting down from the last parent to the root costs only O(n), not O(n log n).'),
        C('Priority queue and top-K', 'A priority queue always gives the best item next; a heap is the standard implementation. For the K largest items keep a min-heap of size K and replace the root when a bigger value arrives: O(n log k).'),
    ]
    exs = [ex('Top-K largest', py='''import heapq
def top_k(nums, k):
    heap = []
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)
    return sorted(heap, reverse=True)''', java='''static List<Integer> topK(int[] nums, int k) {
    PriorityQueue<Integer> heap = new PriorityQueue<>();   // min-heap
    for (int x : nums) {
        if (heap.size() < k) heap.add(x);
        else if (x > heap.peek()) { heap.poll(); heap.add(x); }
    }
    List<Integer> res = new ArrayList<>(heap);
    res.sort(Collections.reverseOrder());
    return res;
}''', cpp='''vector<int> topK(const vector<int>& nums, int k) {
    priority_queue<int, vector<int>, greater<int>> heap;   // min-heap
    for (int x : nums) {
        if ((int)heap.size() < k) heap.push(x);
        else if (x > heap.top()) { heap.pop(); heap.push(x); }
    }
    vector<int> res;
    while (!heap.empty()) { res.push_back(heap.top()); heap.pop(); }
    reverse(res.begin(), res.end());
    return res;
}''', dry=[('nums=[4,1,7,3,8,5], k=3', 'heap=[]'), ('4,1,7', 'push -> heap [1,4,7]'), ('3', '3 > 1 -> replace -> [3,4,7]'), ('8', '8 > 3 -> replace -> [4,8,7]'), ('5', '5 > 4 -> replace -> [5,8,7]'), ('answer', '[8,7,5]')]),
        ex('Push and pop on an array heap', py='''def push(h, x):
    h.append(x); i = len(h) - 1
    while i > 0 and h[(i-1)//2] > h[i]:
        p = (i - 1) // 2
        h[i], h[p] = h[p], h[i]; i = p

def pop(h):
    top, h[0] = h[0], h[-1]; h.pop()
    i = 0
    while True:
        s, l, r = i, 2*i+1, 2*i+2
        if l < len(h) and h[l] < h[s]: s = l
        if r < len(h) and h[r] < h[s]: s = r
        if s == i: return top
        h[i], h[s] = h[s], h[i]; i = s''', explanation='When the heap has one element, h[0] = h[-1] followed by pop() leaves an empty heap, which is correct.')]
    return topic('heap', SEC, '⛰️', 'Heap & Priority Queue', 'A tree in an array that keeps the smallest (or largest) item on top: O(log n) push and pop, perfect for top-K and scheduling.', cs,
                 [v1, hv_pop(h), hv_heapify(), hv_tree(), hv_topk()], exs,
                 ['Min-heap: parent <= children; min at index 0.', 'push sifts up, pop sifts down: O(log n).', 'Heapify an array in O(n).', 'Top-K: keep a heap of size K, O(n log k).'],
                 {'time': 'push/pop O(log n), peek O(1), heapify O(n)', 'space': 'O(n)', 'notes': 'Heaps do not support fast arbitrary search.'},
                 ['Using a max-heap when you need the K largest (use a min-heap of size K).', 'Python heapq is a min-heap only: negate values for a max-heap.'])

# ---------------- Trie ----------------
TNODES = {  # id: (x, y, char)
    'root': (320, 40, '*'), 'c': (170, 110, 'c'), 'ca': (170, 180, 'a'), 'cat': (100, 250, 't'), 'car': (240, 250, 'r'), 'cart': (240, 320, 't'),
    'd': (470, 110, 'd'), 'do': (470, 180, 'o'), 'dog': (470, 250, 'g')}
def trie_diagram():
    nodes = [{'id': k, 'x': v[0], 'y': v[1], 'label': v[2]} for k, v in TNODES.items()]
    edges = [{'from': k[:-1] if len(k) > 1 else 'root', 'to': k} for k in TNODES if k != 'root']
    return diagram(nodes, edges)

def trie_insert_visual():
    code = '''def insert(word):
    node = root
    for ch in word:
        if ch not in node.kids:
            node.kids[ch] = Node()
        node = node.kids[ch]
    node.end = True'''
    created = {'root'}; ends = set(); frames = []
    def snap(note, line, path=(), cur=None, new=None, vars_=None):
        st = {k: 'dim' for k in TNODES if k not in created}
        for p in path: st[p] = 'visited'
        if cur: st[cur] = 'current'
        if new: st[new] = 'new'
        es = {}
        for k in TNODES:
            if k != 'root':
                par = k[:-1] if len(k) > 1 else 'root'
                es[f'{par}-{k}'] = 'dim' if k not in created else 'done'
        labels = {e: 'end' for e in ends}
        frames.append(fr(note, line, states=st, edgeStates=es, labels=labels, vars=vars_, lists=[L('Words stored', sorted(ends))]))
    snap('An empty trie: only the root. Each edge is a character; a node can be marked as the end of a word.', 2)
    for w in ['cat', 'car', 'cart', 'dog', 'do']:
        path = ['root']; prefix = ''
        snap(f'insert("{w}"): start at the root.', 2, path, 'root', vars_={'word': w})
        for ch in w:
            prefix += ch
            if prefix not in created:
                created.add(prefix)
                snap(f'"{ch}" is not a child yet: create a new node for prefix "{prefix}".', [4, 5], path, None, prefix, {'word': w, 'ch': ch})
            else:
                snap(f'"{ch}" already exists (shared prefix "{prefix}"): reuse it.', [4, 6], path + [prefix], prefix, None, {'word': w, 'ch': ch})
            path.append(prefix)
        ends.add(prefix)
        snap(f'Mark "{prefix}" as the end of the word "{w}".', 7, path, prefix, None, {'word': w})
    return vis('Insert cat, car, cart, dog, do into a trie', 'diagram', frames, code, diagram=trie_diagram())

def trie_search_visual():
    code = '''def walk(s):
    node = root
    for ch in s:
        if ch not in node.kids:
            return None
        node = node.kids[ch]
    return node
def search(word):
    n = walk(word)
    return n is not None and n.end
def starts_with(prefix):
    return walk(prefix) is not None'''
    ends = {'cat', 'car', 'cart', 'dog', 'do'}
    frames = []
    labels = {e: 'end' for e in ends}
    def snap(note, line, path, cur=None, state='visited', out=None):
        st = {p: 'visited' for p in path}
        if cur: st[cur] = state
        frames.append(fr(note, line, states=st, labels=labels, out=out))
    snap('A trie with 5 words is built. Search follows characters from the root.', 1, [])
    for q, kind in [('car', 'search'), ('ca', 'search'), ('cow', 'search'), ('do', 'starts_with')]:
        path = ['root']; pre = ''
        snap(f'{kind}("{q}"): start at the root.', [7, 8] if kind == 'search' else 11, path, 'root', 'current')
        ok = True
        for ch in q:
            pre += ch
            if pre in TNODES:
                path.append(pre)
                snap(f'Follow "{ch}" to prefix "{pre}".', [2, 3, 5], path[:-1], pre, 'active')
            else:
                snap(f'No child "{ch}" under "{pre[:-1] or "root"}". The walk fails.', [3, 4], path, path[-1], 'error', out='False')
                ok = False; break
        if ok:
            isend = q in ends
            if kind == 'search':
                snap(f'Walk finished at "{q}". It {"is" if isend else "is NOT"} marked end-of-word, so search returns {isend}.' + ('' if isend else ' It is only a prefix of other words.'), 9, path[:-1], q, 'found' if isend else 'mismatch', out=str(isend))
            else:
                snap(f'The walk succeeded, so some word starts with "{q}". Returns True (no end flag needed).', 11, path[:-1], q, 'found', out='True')
    return vis('Search and prefix queries', 'diagram', frames, code, diagram=trie_diagram())

def trie():
    cs = [
        C('Characters on edges', 'A trie (prefix tree) stores words by sharing prefixes. Each edge is a character; each node may be marked as the end of a word. "cat", "car" and "cart" share the path c-a.', 'A phone keyboard autocomplete: typing prefixes narrows down the words.'),
        C('Insert and search', 'Insert walks the word, creating missing nodes, then marks the last node. Search walks the word and checks the end flag. Cost is O(L) for a word of length L, independent of how many words are stored.'),
        C('Prefix queries', 'startsWith just walks the prefix and does not need the end flag. That makes tries ideal for autocomplete, spell check and longest-common-prefix problems.'),
        C('Memory trade-off', 'Each node holds up to 26 child links (or a hash map), so a trie can use more memory than a hash set. In exchange you get fast prefix lookups that hash sets cannot do.'),
    ]
    exs = [ex('Trie class', py='''class Node:
    def __init__(self):
        self.kids, self.end = {}, False

class Trie:
    def __init__(self): self.root = Node()
    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.kids.setdefault(ch, Node())
        node.end = True
    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node.kids: return None
            node = node.kids[ch]
        return node
    def search(self, w):
        n = self._walk(w); return n is not None and n.end
    def starts_with(self, p):
        return self._walk(p) is not None''', java='''class Trie {
    private static class Node { Node[] kids = new Node[26]; boolean end; }
    private final Node root = new Node();
    void insert(String w) {
        Node n = root;
        for (char c : w.toCharArray()) {
            if (n.kids[c - 'a'] == null) n.kids[c - 'a'] = new Node();
            n = n.kids[c - 'a'];
        }
        n.end = true;
    }
    private Node walk(String s) {
        Node n = root;
        for (char c : s.toCharArray()) {
            n = n.kids[c - 'a'];
            if (n == null) return null;
        }
        return n;
    }
    boolean search(String w) { Node n = walk(w); return n != null && n.end; }
    boolean startsWith(String p) { return walk(p) != null; }
}''', cpp='''struct Trie {
    struct Node { Node* kids[26] = {}; bool end = false; };
    Node* root = new Node();
    void insert(const string& w) {
        Node* n = root;
        for (char c : w) {
            if (!n->kids[c - 'a']) n->kids[c - 'a'] = new Node();
            n = n->kids[c - 'a'];
        }
        n->end = true;
    }
    Node* walk(const string& s) {
        Node* n = root;
        for (char c : s) { n = n->kids[c - 'a']; if (!n) return nullptr; }
        return n;
    }
    bool search(const string& w) { Node* n = walk(w); return n && n->end; }
    bool startsWith(const string& p) { return walk(p) != nullptr; }
};''', dry=[('insert "cat"', 'create c, a, t; mark t'), ('insert "car"', 'reuse c, a; create r; mark r'), ('insert "cart"', 'reuse c, a, r; create t; mark'), ('search "ca"', 'walk ok, but end flag False -> False'), ('starts_with "ca"', 'True'), ('search "cow"', "no child 'o' under c -> False")])]
    return topic('trie', SEC, '🔤', 'Trie (Prefix Tree)', 'A tree where each edge is a letter: insert, search and prefix queries in O(word length).', cs,
                 [trie_insert_visual(), trie_search_visual()], exs,
                 ['Words that share a prefix share nodes.', 'All operations cost O(L), the word length.', 'search needs the end flag; startsWith does not.', 'Great for autocomplete; costs more memory than a hash set.'],
                 {'time': 'insert/search/prefix O(L)', 'space': 'O(total characters * alphabet) worst case', 'notes': 'Use a dict for children when the alphabet is large.'},
                 ['Forgetting the end-of-word flag so "ca" looks like a stored word.'])

# ---------------- AVL ----------------
def avl_check():
    class A:
        def __init__(s, v): s.v = v; s.l = s.r = None; s.h = 1
    H = lambda n: n.h if n else 0
    def upd(n): n.h = 1 + max(H(n.l), H(n.r))
    def rr(y): x = y.l; y.l = x.r; x.r = y; upd(y); upd(x); return x
    def rl(x): y = x.r; x.r = y.l; y.l = x; upd(x); upd(y); return y
    def ins(n, v):
        if not n: return A(v)
        if v < n.v: n.l = ins(n.l, v)
        else: n.r = ins(n.r, v)
        upd(n); b = H(n.l) - H(n.r)
        if b > 1:
            if v > n.l.v: n.l = rl(n.l)
            return rr(n)
        if b < -1:
            if v < n.r.v: n.r = rr(n.r)
            return rl(n)
        return n
    for seq in ([30, 20, 10], [10, 20, 30], [30, 10, 20], [10, 30, 20]):
        r = None
        for v in seq: r = ins(r, v)
        assert (r.v, r.l.v, r.r.v) == (20, 10, 30), seq

def avl_visual(name, seq, shapes, steps):
    """shapes: list of panels; each panel = dict val -> (x,y) and edges list [(p,c)]"""
    code = '''def rotate_right(y):      # fixes Left-Left
    x = y.left
    y.left = x.right
    x.right = y
    return x
def rotate_left(x):       # fixes Right-Right
    y = x.right
    x.right = y.left
    y.left = x
    return y'''
    nodes, edges = [], []
    for pi, (pos, eds) in enumerate(shapes):
        for v, (x, y) in pos.items():
            nodes.append({'id': f'p{pi}_{v}', 'x': x, 'y': y, 'label': str(v)})
        for a, b in eds: edges.append({'from': f'p{pi}_{a}', 'to': f'p{pi}_{b}'})
    P = len(shapes)
    def panel_states(active, st_for_active, extra=None):
        st = {}
        for pi, (pos, eds) in enumerate(shapes):
            for v in pos:
                st[f'p{pi}_{v}'] = st_for_active if pi == active else 'dim'
        if extra: st.update(extra)
        return st
    def panel_edges(active):
        es = {}
        for pi, (pos, eds) in enumerate(shapes):
            for a, b in eds: es[f'p{pi}_{a}-p{pi}_{b}'] = 'done' if pi == active else 'dim'
        return es
    frames = []
    # insertion frames
    present = []
    for v in seq:
        present.append(v)
        st = panel_states(-1, 'dim')
        for p in present: st[f'p0_{p}'] = 'visited'
        st[f'p0_{v}'] = 'new'
        frames.append(fr(f'Insert {v}. ' + ('Tree is balanced (balance factor of every node is -1, 0 or 1).' if len(present) < 3 else 'Now check balance factors on the way back up.'), None, states=st, edgeStates=panel_edges(0)))
    for note, active, extra_state, labels in steps:
        st = panel_states(active, 'done')
        for k, v in extra_state.items(): st[k] = v
        frames.append(fr(note, 1 if False else None, states=st, edgeStates=panel_edges(active), labels=labels))
    return vis(name, 'diagram', frames, code, diagram=diagram(nodes, edges))

def avl_visuals():
    Y = (60, 150, 240)
    def LLshape(cx): return ({30: (cx, Y[0]), 20: (cx - 50, Y[1]), 10: (cx - 100, Y[2])}, [(30, 20), (20, 10)])
    def RRshape(cx): return ({10: (cx, Y[0]), 20: (cx + 50, Y[1]), 30: (cx + 100, Y[2])}, [(10, 20), (20, 30)])
    def LRshape(cx): return ({30: (cx, Y[0]), 10: (cx - 50, Y[1]), 20: (cx, Y[2])}, [(30, 10), (10, 20)])
    def RLshape(cx): return ({10: (cx, Y[0]), 30: (cx + 50, Y[1]), 20: (cx, Y[2])}, [(10, 30), (30, 20)])
    def bal(cx): return ({20: (cx, Y[0]), 10: (cx - 50, Y[1]), 30: (cx + 50, Y[1])}, [(20, 10), (20, 30)])
    out = []
    # LL
    out.append(avl_visual('LL case: insert 30, 20, 10 (rotate right)', [30, 20, 10], [LLshape(190), bal(480)], [
        ('Node 30 has balance factor +2 (left height 2, right height 0). The imbalance is in the LEFT child, LEFT side: Left-Left case.', 0, {'p0_30': 'error', 'p0_20': 'compare', 'p0_10': 'compare'}, {'p0_30': 'bf=+2', 'p0_20': 'bf=+1', 'p0_10': 'bf=0'}),
        ('Fix with ONE right rotation at 30: its left child 20 moves up and becomes the root; 30 becomes the right child of 20.', 0, {'p0_30': 'swap', 'p0_20': 'new'}, {'p0_30': 'rotate right'}),
        ('Result: balanced tree 20 with children 10 and 30. All balance factors are 0.', 1, {}, {'p1_20': 'bf=0'})]))
    out.append(avl_visual('RR case: insert 10, 20, 30 (rotate left)', [10, 20, 30], [RRshape(90), bal(480)], [
        ('Node 10 has balance factor -2 (right side is 2 taller). The imbalance is Right-Right.', 0, {'p0_10': 'error', 'p0_20': 'compare', 'p0_30': 'compare'}, {'p0_10': 'bf=-2', 'p0_20': 'bf=-1', 'p0_30': 'bf=0'}),
        ('Fix with ONE left rotation at 10: its right child 20 moves up; 10 becomes the left child of 20.', 0, {'p0_10': 'swap', 'p0_20': 'new'}, {'p0_10': 'rotate left'}),
        ('Result: the same balanced tree 10 - 20 - 30 with 20 on top.', 1, {}, {'p1_20': 'bf=0'})]))
    out.append(avl_visual('LR case: insert 30, 10, 20 (rotate left then right)', [30, 10, 20], [LRshape(110), LLshape(380), bal(540)] , [
        ('Node 30 has bf=+2, but its left child 10 leans RIGHT (bf=-1). This is Left-Right: a single right rotation would not fix it.', 0, {'p0_30': 'error', 'p0_10': 'compare', 'p0_20': 'compare'}, {'p0_30': 'bf=+2', 'p0_10': 'bf=-1'}),
        ('Step 1: rotate LEFT at the child 10. 20 moves up, 10 becomes its left child. The tree is now the Left-Left shape.', 1, {'p1_30': 'compare', 'p1_20': 'new', 'p1_10': 'compare'}, {'p1_20': 'after step 1'}),
        ('Step 2: rotate RIGHT at 30. 20 becomes the root.', 1, {'p1_30': 'swap', 'p1_20': 'new'}, {'p1_30': 'rotate right'}),
        ('Result: balanced.', 2, {}, {'p2_20': 'bf=0'})]))
    out.append(avl_visual('RL case: insert 10, 30, 20 (rotate right then left)', [10, 30, 20], [RLshape(110), RRshape(300), bal(540)] , [
        ('Node 10 has bf=-2, but its right child 30 leans LEFT (bf=+1). This is Right-Left.', 0, {'p0_10': 'error', 'p0_30': 'compare', 'p0_20': 'compare'}, {'p0_10': 'bf=-2', 'p0_30': 'bf=+1'}),
        ('Step 1: rotate RIGHT at the child 30. 20 moves up, 30 becomes its right child. Now the Right-Right shape.', 1, {'p1_10': 'compare', 'p1_20': 'new', 'p1_30': 'compare'}, {'p1_20': 'after step 1'}),
        ('Step 2: rotate LEFT at 10. 20 becomes the root.', 1, {'p1_10': 'swap', 'p1_20': 'new'}, {'p1_10': 'rotate left'}),
        ('Result: balanced.', 2, {}, {'p2_20': 'bf=0'})]))
    return out

def avl():
    avl_check()
    cs = [
        C('Balance factor', 'AVL trees keep a BST balanced. The balance factor of a node is height(left) - height(right) and must be -1, 0 or 1. After each insert or delete, nodes on the path back to the root are re-checked.', 'Keeping a shelf level: if one side gets too heavy, you shift weight.'),
        C('Single rotations', 'Left-Left imbalance (new node in the left child left side): rotate right at the unbalanced node. Right-Right: rotate left. A rotation keeps the BST order and changes only a few pointers: O(1).'),
        C('Double rotations', 'Left-Right: first rotate left at the left child to turn it into Left-Left, then rotate right. Right-Left: rotate right at the right child, then rotate left.'),
        C('Why it matters', 'The height is always O(log n), so search, insert and delete are O(log n) even for sorted input. Red-black trees (used in Java TreeMap and C++ std::map) give a similar guarantee with fewer rotations.'),
    ]
    exs = [ex('Rotations and rebalancing', py='''def height(n): return n.h if n else 0
def update(n): n.h = 1 + max(height(n.left), height(n.right))

def rotate_right(y):
    x = y.left
    y.left, x.right = x.right, y
    update(y); update(x)
    return x

def rotate_left(x):
    y = x.right
    x.right, y.left = y.left, x
    update(x); update(y)
    return y

def rebalance(n):
    update(n)
    bf = height(n.left) - height(n.right)
    if bf > 1:
        if height(n.left.left) < height(n.left.right):
            n.left = rotate_left(n.left)       # LR
        return rotate_right(n)                 # LL
    if bf < -1:
        if height(n.right.right) < height(n.right.left):
            n.right = rotate_right(n.right)    # RL
        return rotate_left(n)                  # RR
    return n''', java='''static int h(Node n) { return n == null ? 0 : n.h; }
static void upd(Node n) { n.h = 1 + Math.max(h(n.left), h(n.right)); }
static Node rotR(Node y) { Node x = y.left; y.left = x.right; x.right = y; upd(y); upd(x); return x; }
static Node rotL(Node x) { Node y = x.right; x.right = y.left; y.left = x; upd(x); upd(y); return y; }
static Node rebalance(Node n) {
    upd(n);
    int bf = h(n.left) - h(n.right);
    if (bf > 1) { if (h(n.left.left) < h(n.left.right)) n.left = rotL(n.left); return rotR(n); }
    if (bf < -1) { if (h(n.right.right) < h(n.right.left)) n.right = rotR(n.right); return rotL(n); }
    return n;
}''', cpp='''int h(Node* n) { return n ? n->h : 0; }
void upd(Node* n) { n->h = 1 + max(h(n->left), h(n->right)); }
Node* rotR(Node* y) { Node* x = y->left; y->left = x->right; x->right = y; upd(y); upd(x); return x; }
Node* rotL(Node* x) { Node* y = x->right; x->right = y->left; y->left = x; upd(x); upd(y); return y; }
Node* rebalance(Node* n) {
    upd(n);
    int bf = h(n->left) - h(n->right);
    if (bf > 1) { if (h(n->left->left) < h(n->left->right)) n->left = rotL(n->left); return rotR(n); }
    if (bf < -1) { if (h(n->right->right) < h(n->right->left)) n->right = rotR(n->right); return rotL(n); }
    return n;
}''', dry=[('insert 30, 20, 10', 'bf(30)=+2, left child bf=+1 -> LL -> rotate right at 30'), ('insert 10, 20, 30', 'bf(10)=-2, right child bf=-1 -> RR -> rotate left at 10'), ('insert 30, 10, 20', 'bf(30)=+2, left child bf=-1 -> LR -> rotate left at 10, rotate right at 30'), ('insert 10, 30, 20', 'bf(10)=-2, right child bf=+1 -> RL -> rotate right at 30, rotate left at 10'), ('every case', 'ends as 20 with children 10 and 30')])]
    return topic('avl-tree', SEC, '⚖️', 'AVL / Balanced Trees', 'Self-balancing BSTs use rotations to keep height O(log n), so operations never degrade to O(n).', cs,
                 avl_visuals(), exs,
                 ['Balance factor must stay in -1..1.', 'LL: rotate right. RR: rotate left.', 'LR: rotate left child then right. RL: rotate right child then left.', 'Guaranteed O(log n) height and operations.'],
                 {'time': 'search/insert/delete O(log n)', 'space': 'O(n)', 'notes': 'Insert needs at most one (single or double) rotation; delete may need O(log n).'},
                 ['Applying a single rotation to a zig-zag (LR/RL) case.', 'Forgetting to update heights after a rotation.'])

# ---------------- Segment tree & Fenwick ----------------
def seg_visual():
    a = [2, 1, 5, 3, 4, 2, 6, 1]
    tree = {}
    def build(node, l, r):
        if l == r: tree[node] = (a[l], l, r); return a[l]
        m = (l + r) // 2
        s = build(2 * node, l, m) + build(2 * node + 1, m + 1, r)
        tree[node] = (s, l, r); return s
    build(1, 0, 7)
    nodes = []; edges = []
    ids = {}
    for node, (s, l, r) in sorted(tree.items()):
        d = node.bit_length() - 1; pos = node - (1 << d)
        x = int((pos + 0.5) * 640 / (1 << d)); y = 50 + d * 85
        ids[node] = f'{l}_{r}'
        nodes.append({'id': ids[node], 'x': x, 'y': y, 'label': str(s)})
        if node > 1: edges.append({'from': ids[node // 2], 'to': ids[node]})
    code = '''def query(node, l, r, ql, qr):
    if qr < l or r < ql: return 0
    if ql <= l and r <= qr: return tree[node]
    mid = (l + r) // 2
    return (query(2*node, l, mid, ql, qr) +
            query(2*node+1, mid+1, r, ql, qr))'''
    ql, qr = 2, 6
    frames = [fr(f'Array {a}. Each node stores the SUM of a range (its range is shown above it). Query sum of indices {ql}..{qr}.', None, states={}, lists=[L('Array', a)])]
    total = [0]; seen = {}; stack = []
    def q(node, l, r):
        s = tree[node][0]; nid = ids[node]
        if qr < l or r < ql:
            seen[nid] = 'dim'
            frames.append(fr(f'Range [{l},{r}] is completely outside {ql}..{qr}: contributes 0.', 2, vars={'range': f'[{l},{r}]', 'total': total[0]}, states=dict(seen) | {nid: 'error'}, labels={nid: f'[{l},{r}]'}, out=None))
            seen[nid] = 'dim'; return 0
        if ql <= l and r <= qr:
            total[0] += s; seen[nid] = 'found'
            frames.append(fr(f'Range [{l},{r}] is completely inside: take its stored sum {s} directly. total = {total[0]}.', 3, vars={'range': f'[{l},{r}]', 'total': total[0]}, states=dict(seen), labels={nid: f'[{l},{r}]'}))
            return s
        seen[nid] = 'active'
        frames.append(fr(f'Range [{l},{r}] only partly overlaps: split into two halves and ask both children.', [4, 5, 6], vars={'range': f'[{l},{r}]', 'total': total[0]}, states=dict(seen), labels={nid: f'[{l},{r}]'}))
        m = (l + r) // 2
        r1 = q(2 * node, l, m); r2 = q(2 * node + 1, m + 1, r)
        return r1 + r2
    res = q(1, 0, 7)
    assert res == sum(a[ql:qr + 1])
    frames.append(fr(f'Answer = {res} = 5 + 3 + 4 + 2 + 6. Only about 2 log n nodes were touched, not every element.', None, states=dict(seen), out=str(res), vars={'total': res}))
    return vis('Segment tree: range sum query [2, 6]', 'diagram', frames, code, diagram=diagram(nodes, edges))

def fenwick_visual():
    a = [0, 3, 2, -1, 6, 5, 4, -3, 3]  # 1-indexed, a[0] unused
    n = 8
    tree = [0] * (n + 1)
    for i in range(1, n + 1):
        j = i
        while j <= n:
            tree[j] += a[i]; j += j & -j
    code = '''def prefix_sum(i):           # sum of a[1..i]
    s = 0
    while i > 0:
        s += tree[i]
        i -= i & -i             # drop the lowest set bit
    return s
def update(i, delta):
    while i <= n:
        tree[i] += delta
        i += i & -i'''
    cell = lambda arr: ['-'] + arr[1:]
    def arrs(i=None, hit=()):
        st = {str(h): 'found' for h in hit}
        if i is not None: st[str(i)] = 'active'
        return [{'name': 'a (1-indexed)', 'cells': cell(a), 'states': {}, 'pointers': {}}, {'name': 'tree (tree[i] sums the last lowbit(i) items)', 'cells': cell(tree), 'states': st, 'pointers': {'i': i} if i else {}}]
    frames = [fr('Fenwick tree (BIT): tree[i] stores the sum of a block of a that ends at i and has length = lowest set bit of i. tree[4] = a1..a4, tree[6] = a5..a6, tree[7] = a7.', None, arrays=arrs(), vars={})]
    i = 7; s = 0; hit = []
    frames.append(fr('Query prefix_sum(7) = a1+...+a7.', 1, arrays=arrs(7), vars={'i': 7, 's': 0}))
    while i > 0:
        s += tree[i]; hit.append(i)
        frames.append(fr(f'Add tree[{i}] = {tree[i]}. total s = {s}.', 3, arrays=arrs(i, hit), vars={'i': i, 's': s}))
        low = i & -i
        frames.append(fr(f'i & -i = {low} (binary {i:03b} -> drop lowest 1 bit). i = {i} - {low} = {i - low}.', 4, arrays=arrs(i - low if i - low else None, hit), vars={'i': i - low, 's': s}))
        i -= low
    assert s == sum(a[1:8])
    frames.append(fr(f'i = 0: done. prefix_sum(7) = {s}. Range sum(l..r) = prefix(r) - prefix(l-1). Only 3 reads instead of 7.', 5, arrays=arrs(None, hit), vars={'s': s}, out=str(s)))
    return vis('Fenwick tree: prefix sum of the first 7 items', 'array', frames, code)

def segment():
    cs = [
        C('Range queries', 'Problem: array with point updates and many range-sum (or min/max) queries. A plain prefix array answers queries in O(1) but updates cost O(n). Segment trees and Fenwick trees make both O(log n).'),
        C('Segment tree', 'Each node stores the answer (sum, min, max) of a range; the root covers the whole array and children cover the two halves. A query takes fully covered nodes whole and splits partial ones. An update changes one leaf and recomputes its ancestors.'),
        C('Fenwick tree (BIT)', 'Fenwick stores partial sums in one array. tree[i] covers the last (i & -i) elements ending at i. Move down with i -= i & -i for queries and up with i += i & -i for updates. Shorter code and less memory than a segment tree, but only for invertible operations like sum.'),
        C('When to use which', 'Fenwick: sums/counts with updates, simplest. Segment tree: min/max, range updates (lazy propagation) and anything more complex.'),
    ]
    exs = [ex('Fenwick tree', py='''class Fenwick:
    def __init__(self, n):
        self.n, self.t = n, [0] * (n + 1)
    def update(self, i, delta):          # 1-indexed
        while i <= self.n:
            self.t[i] += delta
            i += i & -i
    def prefix(self, i):
        s = 0
        while i > 0:
            s += self.t[i]
            i -= i & -i
        return s
    def range_sum(self, l, r):
        return self.prefix(r) - self.prefix(l - 1)''', java='''class Fenwick {
    int n; long[] t;
    Fenwick(int n) { this.n = n; t = new long[n + 1]; }
    void update(int i, long d) { for (; i <= n; i += i & -i) t[i] += d; }
    long prefix(int i) { long s = 0; for (; i > 0; i -= i & -i) s += t[i]; return s; }
    long range(int l, int r) { return prefix(r) - prefix(l - 1); }
}''', cpp='''struct Fenwick {
    int n; vector<long long> t;
    Fenwick(int n) : n(n), t(n + 1, 0) {}
    void update(int i, long long d) { for (; i <= n; i += i & -i) t[i] += d; }
    long long prefix(int i) { long long s = 0; for (; i > 0; i -= i & -i) s += t[i]; return s; }
    long long range(int l, int r) { return prefix(r) - prefix(l - 1); }
};''', dry=[('prefix(7)', 'i=7: add t[7]; i=6: add t[6]; i=4: add t[4]; i=0 stop'), ('update(3, +5)', 't[3]+=5, i=4: t[4]+=5, i=8: t[8]+=5, i=16 > n stop')]),
        ex('Segment tree (sum)', py='''def build(a):
    n = len(a); tree = [0] * (2 * n)
    tree[n:] = a                        # iterative bottom-up version
    for i in range(n - 1, 0, -1):
        tree[i] = tree[2*i] + tree[2*i+1]
    return tree

def update(tree, n, i, val):
    i += n; tree[i] = val
    while i > 1:
        i //= 2
        tree[i] = tree[2*i] + tree[2*i+1]

def query(tree, n, l, r):               # sum of a[l..r]
    res, l, r = 0, l + n, r + n + 1
    while l < r:
        if l & 1: res += tree[l]; l += 1
        if r & 1: r -= 1; res += tree[r]
        l //= 2; r //= 2
    return res''', explanation='This compact iterative form works for any size n. The recursive version drawn in the animation is easier to understand and extends to lazy propagation.')]
    return topic('segment-fenwick', SEC, '📏', 'Segment Tree & Fenwick Tree', 'Answer range-sum queries and point updates in O(log n).', cs,
                 [seg_visual(), fenwick_visual()], exs,
                 ['Prefix sums: O(1) query but O(n) update.', 'Segment tree and Fenwick: O(log n) for both.', 'Fenwick uses i & -i to jump between blocks.', 'Use a segment tree for min/max or range updates.'],
                 {'time': 'build O(n), query O(log n), update O(log n)', 'space': 'O(n)', 'notes': 'Fenwick is 1-indexed.'},
                 ['Using index 0 in a Fenwick tree (infinite loop for i & -i = 0).', 'Off-by-one on inclusive ranges.'])

if __name__ == '__main__':
    write('22-trees2.json', [heap(), trie(), avl(), segment()])
