from dsa2_common import *
SEC = 'Trees'

# ---------- traversals ----------
T_ARR = ['A', 'B', 'C', 'D', 'E', None, 'F']
def kids(arr, i):
    r = []
    for c in (2 * i + 1, 2 * i + 2):
        if c < len(arr) and arr[c] is not None: r.append(c)
    return r

CODES = {
 'inorder': ('def inorder(node):\n    if node is None: return\n    inorder(node.left)\n    visit(node)\n    inorder(node.right)', 4),
 'preorder': ('def preorder(node):\n    if node is None: return\n    visit(node)\n    preorder(node.left)\n    preorder(node.right)', 3),
 'postorder': ('def postorder(node):\n    if node is None: return\n    postorder(node.left)\n    postorder(node.right)\n    visit(node)', 5),
}
DESC = {'inorder': 'Left, Node, Right', 'preorder': 'Node, Left, Right', 'postorder': 'Left, Right, Node'}

def traversal_visual(mode):
    nodes, edges, ids = tree_layout(T_ARR, top=45, dy=95)
    code, vline = CODES[mode]
    frames = []; stack = []; out = []; visited = set(); cur = [None]
    def snap(note, line, cur_i=None, edge=None):
        st = {ids[i]: 'visited' for i in visited}
        for i in stack: st[ids[i]] = 'active'
        if cur_i is not None: st[ids[cur_i]] = 'current'
        es = {edge: 'active'} if edge else None
        frames.append(fr(note, line, vars={'node': ids[cur_i] if cur_i is not None else '-'}, states=st, edgeStates=es, out=' '.join(out) if out else None,
                         lists=[L('Call stack', [ids[i] for i in stack], 'stack'), L('Output', [ids[i] for i in out_idx])]))
    out_idx = []
    class _O(list): pass
    def rec(i, parent=None):
        stack.append(i)
        snap(f'Call {mode}({ids[i]})' + (f' from {ids[parent]}.' if parent is not None else ' on the root.'), [1, 2], i, f'{ids[parent]}-{ids[i]}' if parent is not None else None)
        ks = kids(T_ARR, i)
        left = 2 * i + 1 if 2 * i + 1 in ks else None
        right = 2 * i + 2 if 2 * i + 2 in ks else None
        def go(c, line, side):
            if c is not None: rec(c, i)
        def do_visit():
            out.append(ids[i]); out_idx.append(i); visited.add(i)
            snap(f'Visit {ids[i]}: append it to the output.', vline, i)
        order = {'inorder': ['L', 'V', 'R'], 'preorder': ['V', 'L', 'R'], 'postorder': ['L', 'R', 'V']}[mode]
        for step in order:
            if step == 'V': do_visit()
            elif step == 'L': go(left, 0, 'left')
            else: go(right, 0, 'right')
        stack.pop()
        if stack:
            snap(f'{ids[i]} is finished. Return to {ids[stack[-1]]}.', 5, stack[-1])
        else:
            snap('Root finished. Traversal complete.', 5, None)
    rec(0)
    frames[-1]['out'] = ' '.join(out)
    return vis(f'{mode.capitalize()} traversal ({DESC[mode]})', 'diagram', frames, code, diagram=diagram(nodes, edges))

def level_visual():
    nodes, edges, ids = tree_layout(T_ARR, top=45, dy=95)
    code = '''def level_order(root):
    q = deque([root]); out = []
    while q:
        node = q.popleft()
        out.append(node.val)
        if node.left: q.append(node.left)
        if node.right: q.append(node.right)
    return out'''
    q = [0]; out = []; seen = {}
    frames = []
    def snap(note, line, cur=None):
        st = {ids[i]: 'visited' for i in out}
        for i in q: st[ids[i]] = 'active'
        if cur is not None: st[ids[cur]] = 'current'
        frames.append(fr(note, line, vars={'node': ids[cur] if cur is not None else '-'}, states=st, lists=[L('Queue', [ids[i] for i in q], 'queue'), L('Output', [ids[i] for i in out])]))
    snap('Put the root in the queue. The queue makes us finish one level before the next.', 2)
    while q:
        u = q.pop(0)
        snap(f'Dequeue {ids[u]} and process it.', [3, 4], u)
        out.append(u)
        snap(f'Add {ids[u]} to the output.', 5, u)
        for c in kids(T_ARR, u):
            q.append(c)
            snap(f'Enqueue child {ids[c]}.', 6 if c == 2 * u + 1 else 7, u)
    snap('Queue empty. Output is level by level: A | B C | D E F.', 8)
    frames[-1]['out'] = ' '.join(ids[i] for i in out)
    return vis('Level-order (BFS) traversal with a queue', 'diagram', frames, code, diagram=diagram(nodes, edges))

def binary_tree():
    cs = [
        C('Nodes, parents and children', 'A binary tree node has a value and up to two children: left and right. The top node is the root, nodes with no children are leaves. Height is the number of edges on the longest root-to-leaf path.', 'A family tree where everyone has at most two children.'),
        C('Depth-first traversals', 'Inorder (L,N,R), preorder (N,L,R) and postorder (L,R,N) go all the way down before backing up. They are recursion: the call stack remembers where to return. Preorder copies a tree, inorder gives sorted order for a BST, postorder is for deleting or computing from the bottom up.'),
        C('Level-order traversal', 'A queue visits nodes level by level (breadth-first). Dequeue a node, record it, enqueue its children.'),
        C('Cost', 'Every traversal touches each node once: O(n) time. Recursive DFS uses O(h) stack space where h is the height (O(log n) balanced, O(n) skewed). BFS uses O(w) space where w is the widest level.'),
    ]
    inord = 'D B E A C F'
    exs = [ex('All four traversals of the example tree', py='''def inorder(n):
    return inorder(n.left) + [n.val] + inorder(n.right) if n else []
def preorder(n):
    return [n.val] + preorder(n.left) + preorder(n.right) if n else []
def postorder(n):
    return postorder(n.left) + postorder(n.right) + [n.val] if n else []
def level_order(root):
    q, out = deque([root]), []
    while q:
        n = q.popleft(); out.append(n.val)
        for c in (n.left, n.right):
            if c: q.append(c)
    return out''', java='''static void inorder(TreeNode n, List<Integer> out) {
    if (n == null) return;
    inorder(n.left, out);
    out.add(n.val);
    inorder(n.right, out);
}
static List<Integer> levelOrder(TreeNode root) {
    List<Integer> out = new ArrayList<>();
    Queue<TreeNode> q = new ArrayDeque<>();
    if (root != null) q.add(root);
    while (!q.isEmpty()) {
        TreeNode n = q.poll(); out.add(n.val);
        if (n.left != null) q.add(n.left);
        if (n.right != null) q.add(n.right);
    }
    return out;
}''', cpp='''void inorder(TreeNode* n, vector<int>& out) {
    if (!n) return;
    inorder(n->left, out);
    out.push_back(n->val);
    inorder(n->right, out);
}
vector<int> levelOrder(TreeNode* root) {
    vector<int> out; queue<TreeNode*> q;
    if (root) q.push(root);
    while (!q.empty()) {
        TreeNode* n = q.front(); q.pop(); out.push_back(n->val);
        if (n->left) q.push(n->left);
        if (n->right) q.push(n->right);
    }
    return out;
}''', dry=[('Tree', 'A(B(D,E), C(-,F))'), ('Inorder', 'D B E A C F'), ('Preorder', 'A B D E C F'), ('Postorder', 'D E B F C A'), ('Level-order', 'A B C D E F')])]
    return topic('binary-tree', SEC, '🌳', 'Binary Tree & Traversals', 'Trees store hierarchy. Inorder, preorder, postorder and level-order are the four ways to visit every node.', cs,
                 [traversal_visual('inorder'), traversal_visual('preorder'), traversal_visual('postorder'), level_visual()], exs,
                 ['Inorder L-N-R, preorder N-L-R, postorder L-R-N.', 'Level-order uses a queue; the DFS orders use a stack (recursion).', 'All traversals are O(n) time.', 'Recursion depth equals tree height.'],
                 {'time': 'O(n) traversal', 'space': 'O(h) for DFS, O(w) for BFS', 'notes': 'h = height, w = max width of a level'},
                 ['Forgetting the base case for None.', 'Confusing preorder and postorder.'])

# ---------- BST ----------
BST = [8, 3, 10, 1, 6, None, 14, None, None, 4, 7, None, None, 13, None]
BST5 = BST + [None] * 5 + [5]  # index 20 = 5 (right child of 4)

def bst_search():
    nodes, edges, ids = tree_layout(BST, top=40, dy=85)
    code = '''def search(node, key):
    while node:
        if key == node.val: return node
        node = node.left if key < node.val else node.right
    return None'''
    frames = [fr('Search for 7. At each node, smaller keys are on the left and bigger keys on the right, so we can ignore half the tree.', 1, states={}, vars={'key': 7})]
    path = [8, 3, 6, 7]; vis_ = []
    for k, v in enumerate(path):
        st = {str(p): 'visited' for p in vis_}; st[str(v)] = 'current'
        es = {f'{vis_[-1]}-{v}': 'active'} if vis_ else None
        if v == 7:
            st[str(v)] = 'found'
            frames.append(fr('7 == 7: found after 4 comparisons.', 3, vars={'node': v, 'key': 7}, states=st, edgeStates=es, out='found'))
        else:
            d = 'left' if 7 < v else 'right'
            frames.append(fr(f'Compare 7 with {v}: 7 is {"smaller" if 7 < v else "bigger"}, so go {d}.', [3, 4], vars={'node': v, 'key': 7}, states=st, edgeStates=es))
        vis_.append(v)
    return vis('BST search for 7', 'diagram', frames, code, diagram=diagram(nodes, edges))

def bst_insert():
    nodes, edges, ids = tree_layout(BST5, top=35, dy=70)
    code = '''def insert(node, key):
    if node is None: return Node(key)
    if key < node.val: node.left = insert(node.left, key)
    elif key > node.val: node.right = insert(node.right, key)
    return node'''
    base_st = {'5': 'dim'}
    frames = [fr('Insert 5. Follow the same path as a search. The new node goes where the search falls off the tree.', 1, states=dict(base_st), edgeStates={'4-5': 'dim'}, vars={'key': 5})]
    path = [8, 3, 6, 4]; seen = []
    for v in path:
        st = {'5': 'dim'}
        for p in seen: st[str(p)] = 'visited'
        st[str(v)] = 'current'
        es = {'4-5': 'dim'}
        if seen: es[f'{seen[-1]}-{v}'] = 'active'
        d = 'left' if 5 < v else 'right'
        frames.append(fr(f'5 {"<" if 5 < v else ">"} {v}: go {d}.', [3, 4] if 5 < v else 4, vars={'key': 5, 'node': v}, states=st, edgeStates=es))
        seen.append(v)
    frames.append(fr('4 has no right child (None). Recursion returns a new Node(5) at this spot.', 2, vars={'key': 5, 'node': 'None'}, states={'4': 'current', '5': 'new'}, edgeStates={'4-5': 'new'}))
    frames.append(fr('Inserted. The BST property still holds: 5 is greater than 4, smaller than 6, 8, and bigger than 3.', 5, states={'5': 'done'}, out='inorder: 1 3 4 5 6 7 8 10 13 14'))
    return vis('BST insert 5', 'diagram', frames, code, diagram=diagram(nodes, edges))

class N:
    def __init__(s, v): s.v = v; s.l = s.r = None
def build(arr):
    ns = [N(v) if v is not None else None for v in arr]
    for i, n in enumerate(ns):
        if n:
            if 2 * i + 1 < len(ns): n.l = ns[2 * i + 1]
            if 2 * i + 2 < len(ns): n.r = ns[2 * i + 2]
    return ns[0]
def inorder(n): return inorder(n.l) + [n.v] + inorder(n.r) if n else []
def delete(n, k):
    if not n: return None
    if k < n.v: n.l = delete(n.l, k)
    elif k > n.v: n.r = delete(n.r, k)
    else:
        if not n.l: return n.r
        if not n.r: return n.l
        s = n.r
        while s.l: s = s.l
        n.v = s.v; n.r = delete(n.r, s.v)
    return n

def bst_delete():
    root = build(BST)
    assert inorder(root) == [1, 3, 4, 6, 7, 8, 10, 13, 14]
    for k in (7, 14, 3): root = delete(root, k)
    assert inorder(root) == [1, 4, 6, 8, 10, 13], inorder(root)
    nodes, edges, ids = tree_layout(BST, top=40, dy=85)
    edges.append({'from': '10', 'to': '13', 'dashed': True})
    code = '''def delete(node, key):
    if not node: return None
    if key < node.val: node.left = delete(node.left, key)
    elif key > node.val: node.right = delete(node.right, key)
    else:
        if not node.left: return node.right
        if not node.right: return node.left
        succ = node.right
        while succ.left: succ = succ.left
        node.val = succ.val
        node.right = delete(node.right, succ.val)
    return node'''
    gone = set(); frames = []
    def base(extra=None, dimmed=()):
        st = {g: 'dim' for g in gone}
        for d in dimmed: st[d] = 'dim'
        if extra: st.update(extra)
        return st
    def es_base(extra=None):
        es = {'10-13': 'dim'}
        for g in gone: 
            for e in edges:
                if g in (e['from'], e['to']): es[f"{e['from']}-{e['to']}"] = 'dim'
        if extra: es.update(extra)
        return es
    frames.append(fr('Three delete cases: (1) leaf, (2) one child, (3) two children. We will delete 7, then 14, then 3.', 1, states={}, edgeStates=es_base()))
    # case 1
    frames.append(fr('Case 1, delete 7. Search: 8 -> 3 -> 6 -> 7.', [3, 4], vars={'key': 7}, states={'8': 'visited', '3': 'visited', '6': 'visited', '7': 'current'}, edgeStates=es_base({'8-3': 'active', '3-6': 'active', '6-7': 'active'})))
    frames.append(fr('7 is a leaf (no children). Just remove it: return None to the parent.', [6, 7], vars={'key': 7}, states={'7': 'remove'}, edgeStates=es_base({'6-7': 'remove'})))
    gone.add('7')
    frames.append(fr('Leaf removed. Easiest case.', 12, states=base(), edgeStates=es_base()))
    # case 2
    frames.append(fr('Case 2, delete 14. Search: 8 -> 10 -> 14.', [3, 4], vars={'key': 14}, states=base({'8': 'visited', '10': 'visited', '14': 'current'}), edgeStates=es_base({'8-10': 'active', '10-14': 'active'})))
    frames.append(fr('14 has only a left child (13). Replace 14 by its child: the parent 10 now points straight to 13.', [6, 7], vars={'key': 14}, states=base({'14': 'remove', '13': 'new'}), edgeStates=es_base({'10-14': 'remove', '10-13': 'new'})))
    gone.add('14')
    es = es_base(); es['10-13'] = 'done'
    frames.append(fr('14 is gone, 13 took its place. Case 2 is "skip over the node".', 12, states=base({'13': 'done'}), edgeStates=es))
    # case 3
    frames.append(fr('Case 3, delete 3 (two children: 1 and 6). Search: 8 -> 3.', [3, 4], vars={'key': 3}, states=base({'8': 'visited', '3': 'current'}), edgeStates=es_base({'8-3': 'active', '10-13': 'done'})))
    frames.append(fr('Both children exist, so we cannot just skip 3. Find the inorder successor: the smallest node in the right subtree. Go right to 6.', [8], states=base({'3': 'current', '6': 'compare'}), edgeStates=es_base({'3-6': 'active', '10-13': 'done'})))
    frames.append(fr('Keep going left while possible: 6 -> 4. 4 has no left child, so the successor is 4.', 9, states=base({'3': 'current', '6': 'visited', '4': 'found'}), edgeStates=es_base({'3-6': 'active', '6-4': 'active', '10-13': 'done'})))
    frames.append(fr('Copy the successor value into the node: the node that held 3 now holds 4.', 10, states=base({'3': 'new', '4': 'found'}), labels={'3': 'now 4'}, edgeStates=es_base({'10-13': 'done'})))
    frames.append(fr('Delete the old successor 4 from the right subtree. It is a leaf, so this is case 1.', 11, states=base({'3': 'new', '4': 'remove'}), labels={'3': 'now 4'}, edgeStates=es_base({'6-4': 'remove', '10-13': 'done'})))
    gone.add('4')
    frames.append(fr('Done. Inorder is still sorted: 1 4 6 8 10 13.', 12, states=base({'3': 'done'}), labels={'3': 'now 4'}, edgeStates=es_base({'10-13': 'done'}), out='inorder: 1 4 6 8 10 13'))
    return vis('BST delete: leaf, one child, two children', 'diagram', frames, code, diagram=diagram(nodes, edges))

def bst():
    cs = [
        C('The BST rule', 'For every node, all values in the left subtree are smaller and all values in the right subtree are bigger. This makes search like binary search on a tree.'),
        C('Search and insert', 'Compare with the current node and go left or right. Insert ends at the first empty spot. Cost is O(h): O(log n) for a balanced tree, O(n) if the tree is a stick.'),
        C('Delete: three cases', 'Leaf: just remove it. One child: connect the parent to that child. Two children: copy the inorder successor (smallest value in the right subtree) into the node, then delete the successor from the right subtree.'),
        C('Inorder gives sorted order', 'An inorder walk of a BST prints values in increasing order. This is also the easiest way to check a tree is a valid BST.'),
    ]
    exs = [ex('BST insert, search and delete', py='''def insert(node, key):
    if not node: return Node(key)
    if key < node.val: node.left = insert(node.left, key)
    elif key > node.val: node.right = insert(node.right, key)
    return node

def search(node, key):
    while node and node.val != key:
        node = node.left if key < node.val else node.right
    return node

def delete(node, key):
    if not node: return None
    if key < node.val: node.left = delete(node.left, key)
    elif key > node.val: node.right = delete(node.right, key)
    else:
        if not node.left: return node.right
        if not node.right: return node.left
        s = node.right
        while s.left: s = s.left
        node.val = s.val
        node.right = delete(node.right, s.val)
    return node''', java='''static TreeNode insert(TreeNode n, int key) {
    if (n == null) return new TreeNode(key);
    if (key < n.val) n.left = insert(n.left, key);
    else if (key > n.val) n.right = insert(n.right, key);
    return n;
}
static TreeNode delete(TreeNode n, int key) {
    if (n == null) return null;
    if (key < n.val) n.left = delete(n.left, key);
    else if (key > n.val) n.right = delete(n.right, key);
    else {
        if (n.left == null) return n.right;
        if (n.right == null) return n.left;
        TreeNode s = n.right;
        while (s.left != null) s = s.left;
        n.val = s.val;
        n.right = delete(n.right, s.val);
    }
    return n;
}''', cpp='''TreeNode* insert(TreeNode* n, int key) {
    if (!n) return new TreeNode(key);
    if (key < n->val) n->left = insert(n->left, key);
    else if (key > n->val) n->right = insert(n->right, key);
    return n;
}
TreeNode* del(TreeNode* n, int key) {
    if (!n) return nullptr;
    if (key < n->val) n->left = del(n->left, key);
    else if (key > n->val) n->right = del(n->right, key);
    else {
        if (!n->left) return n->right;
        if (!n->right) return n->left;
        TreeNode* s = n->right;
        while (s->left) s = s->left;
        n->val = s->val;
        n->right = del(n->right, s->val);
    }
    return n;
}''', dry=[('Insert 8,3,10,1,6,14,4,7,13', 'builds the tree in the diagram'), ('delete 7', 'leaf -> removed'), ('delete 14', 'one child -> 13 moves up'), ('delete 3', 'two children -> successor 4 copied up, old 4 removed'), ('inorder', '1 4 6 8 10 13')])]
    return topic('bst', SEC, '🔎', 'Binary Search Tree', 'A tree that keeps smaller values left and bigger values right, so search, insert and delete take O(height).', cs,
                 [bst_search(), bst_insert(), bst_delete()], exs,
                 ['Left < node < right at every node.', 'Search/insert/delete are O(h).', 'Delete with two children: use the inorder successor.', 'Inorder traversal is sorted.'],
                 {'time': 'O(log n) average, O(n) worst', 'space': 'O(h) recursion', 'notes': 'Inserting sorted data makes a skewed tree: use AVL or red-black trees to stay balanced.'},
                 ['Inserting sorted keys into a plain BST gives O(n) operations.', 'Forgetting to reconnect the parent after deleting.'])

# ---------- Tree problems ----------
P_ARR = [1, 2, 3, 4, 5, None, None, 6, None, None, 7]
def diameter_visual():
    nodes, edges, ids = tree_layout(P_ARR, top=45, dy=85)
    code = '''def diameter(root):
    best = 0
    def height(node):
        nonlocal best
        if not node: return 0
        lh = height(node.left)
        rh = height(node.right)
        best = max(best, lh + rh)
        return 1 + max(lh, rh)
    height(root)
    return best'''
    frames = []; hs = {}; best = [0]; done = set(); stack = []
    def snap(note, line, cur, extra=None, vars_=None):
        st = {ids[i]: 'done' for i in done}
        for i in stack: st[ids[i]] = 'active'
        st[ids[cur]] = 'current'
        labels = {ids[i]: f'h={h}' for i, h in hs.items()}
        v = {'best': best[0]}
        if vars_: v.update(vars_)
        frames.append(fr(note, line, vars=v, states=st, labels=labels, lists=[L('Call stack', [ids[i] for i in stack], 'stack')]))
    def h(i):
        stack.append(i)
        snap(f'height({ids[i]}) called. First compute the heights of both children.', [5, 6, 7], i)
        ks = kids(P_ARR, i)
        lh = h(2 * i + 1) if 2 * i + 1 in ks else 0
        rh = h(2 * i + 2) if 2 * i + 2 in ks else 0
        best[0] = max(best[0], lh + rh)
        hv = 1 + max(lh, rh)
        hs[i] = hv
        snap(f'Node {ids[i]}: left height {lh}, right height {rh}. Longest path through it = {lh}+{rh} = {lh + rh}; best = {best[0]}. Its own height = {hv}.', [8, 9], i, vars_={'lh': lh, 'rh': rh})
        stack.pop(); done.add(i)
        return hv
    h(0)
    frames.append(fr('Diameter = 4 edges: 6 - 4 - 2 - 5 - 7. It does not pass through the root here, which is why we check every node.', 11, states={ids[i]: 'done' for i in range(len(P_ARR)) if P_ARR[i] is not None}, labels={ids[i]: f'h={v}' for i, v in hs.items()}, vars={'best': best[0]}, out=str(best[0])))
    return vis('Height and diameter in one postorder pass', 'diagram', frames, code, diagram=diagram(nodes, edges))

def lca_visual():
    nodes, edges, ids = tree_layout(P_ARR, top=45, dy=85)
    code = '''def lca(node, p, q):
    if not node or node is p or node is q: return node
    left = lca(node.left, p, q)
    right = lca(node.right, p, q)
    if left and right: return node
    return left or right'''
    P, Q = 6, 7
    frames = []; rets = {}; stack = []
    def snap(note, line, cur):
        st = {}
        for i in stack: st[ids[i]] = 'active'
        st[ids[cur]] = 'current'
        st[str(P)] = 'match' if str(P) not in st or st[str(P)] != 'current' else 'current'
        st[str(Q)] = 'match' if st.get(str(Q)) != 'current' else 'current'
        frames.append(fr(note, line, states=st, labels=dict(rets), vars={'p': P, 'q': Q}, lists=[L('Call stack', [ids[i] for i in stack], 'stack')]))
    def rec(i):
        stack.append(i)
        v = P_ARR[i]
        if v in (P, Q):
            rets[ids[i]] = f'ret {v}'
            snap(f'Node {v} is one of the targets: return it immediately.', 2, i)
            stack.pop(); return v
        snap(f'Visit {v}. Search both subtrees for p=6 and q=7.', [3, 4], i)
        ks = kids(P_ARR, i)
        l = rec(2 * i + 1) if 2 * i + 1 in ks else None
        r = rec(2 * i + 2) if 2 * i + 2 in ks else None
        if l is not None and r is not None:
            res = v; why = f'Both sides returned a target ({l} and {r}), so {v} is the lowest common ancestor.'
        else:
            res = l if l is not None else r; why = f'Only one side found something, pass up {res}.' if res is not None else 'Neither side found a target, return None.'
        rets[ids[i]] = f'ret {res}'
        stack.pop()
        stack.append(i)
        snap(f'Node {v}: left={l}, right={r}. {why}', [5, 6], i)
        stack.pop()
        return res
    ans = rec(0)
    frames.append(fr(f'LCA of 6 and 7 is {ans}.', 6, states={ids[i]: 'visited' for i in range(len(P_ARR)) if P_ARR[i] is not None} | {str(ans): 'found'}, labels=dict(rets), out=str(ans)))
    return vis('Lowest common ancestor of 6 and 7', 'diagram', frames, code, diagram=diagram(nodes, edges))

def validate_dry():
    arr = [5, 3, 8, 2, 6]  # 6 is right child of 3 -> invalid
    root = build(arr)
    rows = []
    def v(n, lo, hi):
        if not n: return True
        ok = lo < n.v < hi
        rows.append((f'check {n.v} in ({lo}, {hi})', 'ok' if ok else f'FAIL: {n.v} is not between {lo} and {hi}'))
        if not ok: return False
        return v(n.l, lo, n.v) and v(n.r, n.v, hi)
    res = v(root, '-inf', 'inf') if False else None
    def v2(n, lo, hi):
        if not n: return True
        a = float('-inf') if lo == '-inf' else lo
        b = float('inf') if hi == 'inf' else hi
        ok = a < n.v < b
        rows.append((f'check {n.v} in ({lo}, {hi})', 'ok' if ok else f'FAIL: {n.v} is not between {lo} and {hi}'))
        if not ok: return False
        return v2(n.l, lo, n.v) and v2(n.r, n.v, hi)
    r = v2(root, '-inf', 'inf')
    rows.append(('result', str(r)))
    return rows

def tree_problems():
    cs = [
        C('Height', 'height(node) = 1 + max(height(left), height(right)), with height(None) = 0. One postorder pass, O(n).'),
        C('Diameter', 'The diameter is the longest path between any two nodes. At each node the longest path through it is leftHeight + rightHeight. While computing heights, track the maximum of that sum. The best path may not touch the root.'),
        C('Lowest common ancestor', 'Recurse into both subtrees. If a node is p or q, return it. If both sides return something, the current node is the LCA. If only one side does, pass that result up. In a BST you can instead walk down: go left if both are smaller, right if both are bigger, else stop.'),
        C('Validate a BST', 'Checking only parent vs child is wrong: a deep node may break the rule of an ancestor. Pass an allowed range (lo, hi) down; each node must satisfy lo < val < hi, and the range narrows as you go.'),
    ]
    exs = [ex('Height, diameter, LCA', py='''def diameter(root):
    best = 0
    def h(n):
        nonlocal best
        if not n: return 0
        l, r = h(n.left), h(n.right)
        best = max(best, l + r)
        return 1 + max(l, r)
    h(root)
    return best

def lca(n, p, q):
    if not n or n is p or n is q: return n
    l, r = lca(n.left, p, q), lca(n.right, p, q)
    return n if l and r else (l or r)''', java='''static int best;
static int h(TreeNode n) {
    if (n == null) return 0;
    int l = h(n.left), r = h(n.right);
    best = Math.max(best, l + r);
    return 1 + Math.max(l, r);
}
static TreeNode lca(TreeNode n, TreeNode p, TreeNode q) {
    if (n == null || n == p || n == q) return n;
    TreeNode l = lca(n.left, p, q), r = lca(n.right, p, q);
    return (l != null && r != null) ? n : (l != null ? l : r);
}''', cpp='''int best = 0;
int h(TreeNode* n) {
    if (!n) return 0;
    int l = h(n->left), r = h(n->right);
    best = max(best, l + r);
    return 1 + max(l, r);
}
TreeNode* lca(TreeNode* n, TreeNode* p, TreeNode* q) {
    if (!n || n == p || n == q) return n;
    TreeNode *l = lca(n->left, p, q), *r = lca(n->right, p, q);
    return (l && r) ? n : (l ? l : r);
}''', dry=[('h(6)', '1'), ('h(4)', 'l=1, r=0, best=1, returns 2'), ('h(7)', '1'), ('h(5)', 'l=0, r=1, best=1, returns 2'), ('h(2)', 'l=2, r=2, best=4, returns 3'), ('h(3)', '1'), ('h(1)', 'l=3, r=1, best stays 4, returns 4')]),
        ex('Validate BST (range check) on [5, 3, 8, 2, 6]', py='''def is_bst(n, lo=float('-inf'), hi=float('inf')):
    if not n: return True
    if not (lo < n.val < hi): return False
    return is_bst(n.left, lo, n.val) and is_bst(n.right, n.val, hi)''', java='''static boolean isBst(TreeNode n, long lo, long hi) {
    if (n == null) return true;
    if (n.val <= lo || n.val >= hi) return false;
    return isBst(n.left, lo, n.val) && isBst(n.right, n.val, hi);
}''', cpp='''bool isBst(TreeNode* n, long long lo, long long hi) {
    if (!n) return true;
    if (n->val <= lo || n->val >= hi) return false;
    return isBst(n->left, lo, n->val) && isBst(n->right, n->val, hi);
}''', dry=validate_dry(), explanation='Node 6 is the right child of 3, which looks fine locally, but 6 > 5 and it sits in the left subtree of 5, so the tree is not a BST.')]
    return topic('tree-problems', SEC, '🧩', 'Tree Problems: Height, Diameter, LCA, Validate BST', 'Four classic recursive patterns: combine answers from left and right subtrees.', cs,
                 [diameter_visual(), lca_visual()], exs,
                 ['Most tree problems: recurse, combine left and right results.', 'Diameter = max(leftHeight + rightHeight) over all nodes.', 'LCA: both sides found something means this node is the answer.', 'Validate a BST with ranges, not just parent-child checks.'],
                 {'time': 'O(n)', 'space': 'O(h)', 'notes': 'All four visit each node once.'},
                 ['Counting nodes instead of edges for height/diameter (decide one convention).', 'Validating only local parent/child order.'])

if __name__ == '__main__':
    write('21-trees.json', [binary_tree(), bst(), tree_problems()])
