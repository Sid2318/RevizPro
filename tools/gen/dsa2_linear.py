from dsa2_common import *
SEC = 'Linear Structures'

# ---------------- Linked list ----------------
def ll_reverse_visual():
    n = 5
    ids = [str(i + 1) for i in range(n)]
    nodes = [{'id': ids[i], 'x': 70 + 125 * i, 'y': 170, 'label': ids[i]} for i in range(n)]
    edges = [{'from': ids[i], 'to': ids[i + 1]} for i in range(n - 1)]
    edges += [{'from': ids[i + 1], 'to': ids[i], 'dashed': True} for i in range(n - 1)]
    code = '''def reverse(head):
    prev = None
    curr = head
    while curr:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt
    return prev'''
    flipped = set()
    frames = []
    ptr = {'prev': None, 'curr': 0, 'nxt': None}

    def snap(note, line, active_edge=None):
        labels = {}
        for k, v in ptr.items():
            if v is not None:
                labels[ids[v]] = (labels[ids[v]] + ',' if ids[v] in labels else '') + k
        es = {}
        for i in range(n - 1):
            if i in flipped:
                es[f'{ids[i+1]}-{ids[i]}'] = 'done'
                es[f'{ids[i]}-{ids[i+1]}'] = 'dim'
            else:
                es[f'{ids[i+1]}-{ids[i]}'] = 'dim'
        if active_edge is not None:
            i = active_edge
            es[f'{ids[i+1]}-{ids[i]}'] = 'active'
        st = {}
        if ptr['curr'] is not None: st[ids[ptr['curr']]] = 'current'
        if ptr['prev'] is not None: st[ids[ptr['prev']]] = 'done'
        if ptr['nxt'] is not None: st[ids[ptr['nxt']]] = 'active'
        fmt = lambda v: 'None' if v is None else ids[v]
        frames.append(fr(note, line, vars={k: fmt(v) for k, v in ptr.items()}, states=st, edgeStates=es, labels=labels,
                         lists=[L('Reversed part', [ids[i + 1] for i in sorted(flipped)][::-1] + ([ids[ptr['prev']]] if False else []))] if False else None))
    snap('Start. prev is None (nothing reversed yet). curr points to the head, node 1. Solid arrows are the original next pointers; faint dashed arrows are the reversed ones (not used yet).', 2)
    curr, prev = 0, None
    snap('curr = head.', 3)
    while curr is not None:
        snap('curr is not None, so there is still a node to process.', 4)
        nxt = curr + 1 if curr + 1 < n else None
        ptr['nxt'] = nxt
        snap('Save curr.next in nxt first. Otherwise we lose the rest of the list when we change the pointer.', 5)
        if curr > 0 or True:
            pass
        # flip edge curr -> nxt  into  nxt -> curr?  actually flip curr.next to prev: edge (prev->curr reversed)
        if prev is not None:
            flipped.add(prev)
        snap('curr.next = prev. The link between prev and curr now points backwards.' if prev is not None else 'curr.next = prev (None). The old head now becomes the tail of the reversed list.', 6, active_edge=prev)
        prev = curr; ptr['prev'] = prev
        snap('prev = curr. The reversed part now starts at this node.', 7)
        curr = nxt; ptr['curr'] = curr; ptr['nxt'] = None
        snap('curr = nxt. Move forward along the original list.', 8)
    snap('curr is None, loop ends. prev (node 5) is the new head: 5 -> 4 -> 3 -> 2 -> 1.', 9)
    return vis('Reverse 1->2->3->4->5 with prev / curr / nxt', 'diagram', frames, code, diagram=diagram(nodes, edges))

def ll_cycle_visual():
    pos = {'1': (60, 250), '2': (160, 250), '3': (260, 250), '4': (360, 120), '5': (500, 120), '6': (500, 270)}
    nodes = [{'id': k, 'x': v[0], 'y': v[1], 'label': k} for k, v in pos.items()]
    nxt = {'1': '2', '2': '3', '3': '4', '4': '5', '5': '6', '6': '3'}
    edges = [{'from': a, 'to': b} for a, b in nxt.items()]
    code = '''def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False'''
    frames = []
    def snap(note, line, slow, fast, out=None):
        lab = {slow: 'slow'}
        lab[fast] = 'slow,fast' if fast == slow else 'fast'
        st = {slow: 'active', fast: 'compare'}
        if fast == slow: st[slow] = 'found'
        frames.append(fr(note, line, vars={'slow': slow, 'fast': fast}, states=st, labels=lab, out=out))
    slow = fast = '1'
    snap('Both pointers start at the head. The list has a loop: 6 points back to 3.', 2, slow, fast)
    step = 0
    while fast and nxt.get(fast) and True:
        slow = nxt[slow]
        snap('slow moves 1 step.', 4, slow, fast)
        fast = nxt[nxt[fast]]
        step += 1
        snap(f'fast moves 2 steps. After round {step}: slow={slow}, fast={fast}.', 5, slow, fast)
        if slow == fast:
            snap('slow is fast: they met inside the loop, so a cycle exists.', [6, 7], slow, fast, out='True')
            break
        snap('Different nodes, keep going. The gap between them shrinks by 1 each round, so they must meet.', 6, slow, fast)
    return vis('Floyd cycle detection (tortoise and hare)', 'diagram', frames, code, diagram=diagram(nodes, edges))

def merge_trace(a, b):
    rows = []; out = []; i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            rows.append((f'compare {a[i]} vs {b[j]}', f'take {a[i]} from list 1 -> merged {out + [a[i]]}')); out.append(a[i]); i += 1
        else:
            rows.append((f'compare {a[i]} vs {b[j]}', f'take {b[j]} from list 2 -> merged {out + [b[j]]}')); out.append(b[j]); j += 1
    rest = a[i:] + b[j:]
    rows.append(('one list is empty', f'attach the rest {rest} -> merged {out + rest}'))
    return rows

def linked_list():
    cs = [
        C('Nodes and pointers', 'A linked list is a chain of nodes. Each node holds a value and a pointer to the next node. You only keep the head pointer. There is no index, so reaching the k-th item means walking k steps.', 'A treasure hunt: each clue tells you where the next clue is.'),
        C('Insert, delete, traverse', 'Insert at head is O(1): new.next = head, head = new. Insert or delete after a known node is O(1) by rewiring one or two pointers. Finding a value is O(n) because you must walk. Deleting a node needs the node BEFORE it.'),
        C('Reverse with three pointers', 'To reverse in place, walk with prev, curr and nxt. Save nxt, point curr back to prev, then slide all three forward. One pass, O(n) time, O(1) space.'),
        C('Fast and slow pointers', 'If one pointer moves 1 step and another moves 2 steps, they meet only when the list has a cycle. The same trick finds the middle: when fast reaches the end, slow is at the middle.'),
        C('Merge two sorted lists', 'Keep a pointer in each list and always take the smaller node. A dummy head node makes the code simple. This is also the merge step of merge sort.'),
    ]
    exs = [
        ex('Insert, delete and traverse', py='''class Node:
    def __init__(self, val, nxt=None):
        self.val, self.next = val, nxt

def insert_head(head, val):
    return Node(val, head)

def delete(head, val):
    dummy = Node(0, head)
    cur = dummy
    while cur.next and cur.next.val != val:
        cur = cur.next
    if cur.next:
        cur.next = cur.next.next
    return dummy.next

def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out''', java='''class Node { int val; Node next; Node(int v, Node n){ val=v; next=n; } }

static Node insertHead(Node head, int val) { return new Node(val, head); }

static Node delete(Node head, int val) {
    Node dummy = new Node(0, head), cur = dummy;
    while (cur.next != null && cur.next.val != val) cur = cur.next;
    if (cur.next != null) cur.next = cur.next.next;
    return dummy.next;
}''', cpp='''struct Node { int val; Node* next; Node(int v, Node* n=nullptr): val(v), next(n) {} };

Node* insertHead(Node* head, int val) { return new Node(val, head); }

Node* del(Node* head, int val) {
    Node dummy(0, head);
    Node* cur = &dummy;
    while (cur->next && cur->next->val != val) cur = cur->next;
    if (cur->next) { Node* t = cur->next; cur->next = t->next; delete t; }
    return dummy.next;
}''', dry=[('list = 1->2->3', 'delete(2)'), ('cur=dummy', 'dummy.next.val=1 != 2, move'), ('cur=1', 'cur.next.val=2 == 2, stop'), ('cur.next = cur.next.next', '1->3 (node 2 is unlinked)')]),
        ex('Reverse a list', py='''def reverse(head):
    prev, curr = None, head
    while curr:
        nxt = curr.next
        curr.next = prev
        prev, curr = curr, nxt
    return prev''', java='''static Node reverse(Node head) {
    Node prev = null, curr = head;
    while (curr != null) {
        Node nxt = curr.next;
        curr.next = prev;
        prev = curr;
        curr = nxt;
    }
    return prev;
}''', cpp='''Node* reverse(Node* head) {
    Node *prev = nullptr, *curr = head;
    while (curr) {
        Node* nxt = curr->next;
        curr->next = prev;
        prev = curr;
        curr = nxt;
    }
    return prev;
}''', dry=[('start', 'prev=None curr=1'), ('iter 1', '1.next=None, prev=1, curr=2'), ('iter 2', '2.next=1, prev=2, curr=3'), ('iter 3', '3.next=2, prev=3, curr=4'), ('iter 4', '4.next=3, prev=4, curr=5'), ('iter 5', '5.next=4, prev=5, curr=None -> return 5')]),
        ex('Merge two sorted lists: [1,4,7] and [2,3,9]', py='''def merge(a, b):
    dummy = tail = Node(0)
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next''', java='''static Node merge(Node a, Node b) {
    Node dummy = new Node(0, null), tail = dummy;
    while (a != null && b != null) {
        if (a.val <= b.val) { tail.next = a; a = a.next; }
        else { tail.next = b; b = b.next; }
        tail = tail.next;
    }
    tail.next = (a != null) ? a : b;
    return dummy.next;
}''', cpp='''Node* merge(Node* a, Node* b) {
    Node dummy(0); Node* tail = &dummy;
    while (a && b) {
        if (a->val <= b->val) { tail->next = a; a = a->next; }
        else { tail->next = b; b = b->next; }
        tail = tail->next;
    }
    tail->next = a ? a : b;
    return dummy.next;
}''', dry=merge_trace([1, 4, 7], [2, 3, 9])),
    ]
    return topic('linked-list', SEC, '🔗', 'Linked List', 'Nodes chained by pointers: cheap inserts and deletes, slow search. Reverse, cycle check and merge are classic interview patterns.',
                 cs, [ll_reverse_visual(), ll_cycle_visual()], exs,
                 ['Keep the head; losing it loses the list.', 'Insert/delete is O(1) once you hold the right node; search is O(n).', 'Always save next before you overwrite a pointer.', 'Fast/slow pointers solve cycle detection and middle-finding in O(1) space.'],
                 {'time': 'access O(n), insert/delete at known node O(1), search O(n)', 'space': 'O(1) extra for reverse/cycle', 'notes': 'Doubly linked lists add a prev pointer for O(1) delete of a known node.'},
                 ['Forgetting to handle an empty list or a single node.', 'Deleting the head without a dummy node.', 'Moving fast.next.next without checking fast and fast.next for None.'])

# ---------------- Stack ----------------
def stack_paren(s, title):
    code = '''def valid(s):
    stack = []
    pair = {')': '(', ']': '[', '}': '{'}
    for ch in s:
        if ch in '([{':
            stack.append(ch)
        else:
            if not stack or stack.pop() != pair[ch]:
                return False
    return not stack'''
    cells = list(s)
    stack = []
    frames = [fr('Start with an empty stack. Openers are pushed; a closer must match the top of the stack.', 2, vars={'i': '-'}, cells=cells, states={}, pointers={}, lists=[L('Stack', [], 'stack')])]
    pair = {')': '(', ']': '[', '}': '{'}
    for i, ch in enumerate(s):
        if ch in '([{':
            stack.append(ch)
            frames.append(fr(f'"{ch}" is an opener, push it.', [5, 6], vars={'i': i, 'ch': ch}, states={str(i): 'active'}, pointers={'i': i}, lists=[L('Stack', stack, 'stack')]))
        else:
            if not stack:
                frames.append(fr(f'"{ch}" is a closer but the stack is empty: nothing to match. Invalid.', [8, 9], vars={'i': i, 'ch': ch}, states={str(i): 'error'}, pointers={'i': i}, lists=[L('Stack', [], 'stack')], out='False'))
                return vis(title, 'array', frames, code)
            top = stack.pop()
            if top != pair[ch]:
                frames.append(fr(f'"{ch}" needs "{pair[ch]}" but the top was "{top}". Mismatch, invalid.', [8, 9], vars={'i': i, 'ch': ch, 'popped': top}, states={str(i): 'error'}, pointers={'i': i}, lists=[L('Stack', stack, 'stack')], out='False'))
                return vis(title, 'array', frames, code)
            frames.append(fr(f'"{ch}" is a closer. Pop "{top}": it matches.', [8], vars={'i': i, 'ch': ch, 'popped': top}, states={str(i): 'match'}, pointers={'i': i}, lists=[L('Stack', stack, 'stack')]))
    frames.append(fr('String finished and the stack is empty: every opener was closed. Valid.' if not stack else 'String ended but openers remain. Invalid.', 10, states={str(k): 'done' for k in range(len(s))}, pointers={}, lists=[L('Stack', stack, 'stack')], out=str(not stack)))
    return vis(title, 'array', frames, code)

def stack_nge():
    a = [4, 5, 2, 10, 8]
    code = '''def next_greater(a):
    res = [-1] * len(a)
    st = []              # indices, values decreasing
    for i, x in enumerate(a):
        while st and a[st[-1]] < x:
            res[st.pop()] = x
        st.append(i)
    return res'''
    res = [-1] * len(a); st = []
    def arrs(states=None, ptr=None, rs=None):
        return [{'name': 'a', 'cells': a, 'states': states or {}, 'pointers': ptr or {}}, {'name': 'res', 'cells': list(res), 'states': rs or {}, 'pointers': {}}]
    frames = [fr('res starts as all -1 (no greater element found yet). The stack will hold indices whose answer is still unknown.', [2, 3], arrays=arrs(), lists=[L('Stack (indices)', [], 'stack')])]
    for i, x in enumerate(a):
        frames.append(fr(f'Look at a[{i}] = {x}.', 4, vars={'i': i, 'x': x}, arrays=arrs({str(i): 'active'}, {'i': i}), lists=[L('Stack (indices)', list(st), 'stack')]))
        while st and a[st[-1]] < x:
            j = st.pop(); res[j] = x
            frames.append(fr(f'a[{j}] = {a[j]} is smaller than {x}, so {x} is the next greater element of index {j}. Pop it.', [5, 6], vars={'i': i, 'x': x, 'popped': j}, arrays=arrs({str(i): 'active', str(j): 'found'}, {'i': i}, {str(j): 'found'}), lists=[L('Stack (indices)', list(st), 'stack')]))
        st.append(i)
        frames.append(fr(f'Push index {i}. The stack stays decreasing from bottom to top.', 7, vars={'i': i, 'x': x}, arrays=arrs({str(i): 'active'}, {'i': i}), lists=[L('Stack (indices)', list(st), 'stack')]))
    frames.append(fr('Indices left on the stack never found a bigger element, so their answer stays -1.', 8, arrays=arrs({str(k): 'done' for k in range(len(a))}), lists=[L('Stack (indices)', list(st), 'stack')], out=str(res)))
    return vis('Monotonic stack: next greater element of [4,5,2,10,8]', 'array', frames, code)

def stack():
    cs = [
        C('LIFO', 'A stack follows Last In, First Out. push adds on top, pop removes the top, peek reads it. All three are O(1).', 'A stack of plates: you take the one you put on last.'),
        C('Where stacks hide', 'Function calls (the call stack), undo/redo, browser back button, expression evaluation and DFS all use a stack.'),
        C('Balanced brackets', 'Push every opener. For a closer, the top of the stack must be its matching opener. At the end the stack must be empty.'),
        C('Monotonic stack', 'Keep the stack in sorted order (for example decreasing). When a new element breaks the order, pop. Each popped element has just found its next greater (or smaller) element. Every index is pushed and popped once, so O(n).'),
    ]
    exs = [
        ex('Valid parentheses', py='''def valid(s):
    stack = []
    pair = {')': '(', ']': '[', '}': '{'}
    for ch in s:
        if ch in '([{':
            stack.append(ch)
        elif not stack or stack.pop() != pair[ch]:
            return False
    return not stack''', java='''static boolean valid(String s) {
    Deque<Character> st = new ArrayDeque<>();
    for (char ch : s.toCharArray()) {
        if (ch == '(' || ch == '[' || ch == '{') st.push(ch);
        else {
            if (st.isEmpty()) return false;
            char t = st.pop();
            if ((ch == ')' && t != '(') || (ch == ']' && t != '[') || (ch == '}' && t != '{')) return false;
        }
    }
    return st.isEmpty();
}''', cpp='''bool valid(const string& s) {
    stack<char> st;
    for (char ch : s) {
        if (ch == '(' || ch == '[' || ch == '{') st.push(ch);
        else {
            if (st.empty()) return false;
            char t = st.top(); st.pop();
            if ((ch == ')' && t != '(') || (ch == ']' && t != '[') || (ch == '}' && t != '{')) return false;
        }
    }
    return st.empty();
}''', dry=[('"([)]" i=0 "("', 'push -> ['+'"("'+']'), ('i=1 "["', 'push -> ["(", "["]'), ('i=2 ")"', 'pop "[" but need "(" -> mismatch'), ('result', 'False')]),
        ex('Next greater element', py='''def next_greater(a):
    res, st = [-1] * len(a), []
    for i, x in enumerate(a):
        while st and a[st[-1]] < x:
            res[st.pop()] = x
        st.append(i)
    return res''', java='''static int[] nextGreater(int[] a) {
    int[] res = new int[a.length];
    Arrays.fill(res, -1);
    Deque<Integer> st = new ArrayDeque<>();
    for (int i = 0; i < a.length; i++) {
        while (!st.isEmpty() && a[st.peek()] < a[i]) res[st.pop()] = a[i];
        st.push(i);
    }
    return res;
}''', cpp='''vector<int> nextGreater(const vector<int>& a) {
    vector<int> res(a.size(), -1);
    stack<int> st;
    for (int i = 0; i < (int)a.size(); i++) {
        while (!st.empty() && a[st.top()] < a[i]) { res[st.top()] = a[i]; st.pop(); }
        st.push(i);
    }
    return res;
}''', dry=[('i=0 x=4', 'push 0 -> stack [0]'), ('i=1 x=5', 'a[0]=4<5 -> res[0]=5; push 1 -> [1]'), ('i=2 x=2', 'push 2 -> [1,2]'), ('i=3 x=10', 'pop 2 (res=10), pop 1 (res=10); push 3 -> [3]'), ('i=4 x=8', 'push 4 -> [3,4]'), ('result', '[5, 10, 10, -1, -1]')]),
    ]
    return topic('stack', SEC, '🥞', 'Stack', 'Last-in first-out. Powers undo, recursion, bracket matching and the monotonic stack trick.', cs,
                 [stack_paren('{[()]}', 'Valid parentheses: {[()]}'), stack_paren('([)]', 'Invalid parentheses: ([)]'), stack_nge()], exs,
                 ['push, pop and peek are all O(1).', 'Bracket matching: openers go in, closers must match the top.', 'Monotonic stack finds next greater/smaller in O(n) total.', 'Recursion is an implicit stack; DFS can use an explicit one.'],
                 {'time': 'push/pop/peek O(1)', 'space': 'O(n)', 'notes': 'Monotonic stack: each element is pushed and popped at most once.'},
                 ['Popping from an empty stack.', 'Forgetting to check that the stack is empty at the end.'])

# ---------------- Queue / Deque ----------------
def circ_queue():
    cap = 5
    buf = ['-'] * cap; st = {'head': 0, 'tail': 0, 'size': 0}
    code = '''def enqueue(x):
    if size == cap: return "full"
    buf[tail] = x
    tail = (tail + 1) % cap
    size += 1
def dequeue():
    if size == 0: return "empty"
    x = buf[head]
    head = (head + 1) % cap
    size -= 1
    return x'''
    frames = []
    def snap(note, line, hl=None, state='active', out=None):
        s = {}
        if hl is not None: s[str(hl)] = state
        ptr = {'head': st['head'], 'tail': st['tail']}
        frames.append(fr(note, line, vars=dict(st), cells=list(buf), states=s, pointers=ptr, out=out,
                         lists=[L('Queue (front to back)', [buf[(st['head'] + k) % cap] for k in range(st['size'])], 'queue')]))
    snap('Empty circular queue with capacity 5. head = where we dequeue, tail = where the next item goes.', None) if False else None
    frames.append(fr('Empty circular queue with capacity 5. head is where we dequeue, tail is where the next item goes. Both start at 0.', 1, vars=dict(st), cells=list(buf), states={}, pointers={'head': 0, 'tail': 0}, lists=[L('Queue (front to back)', [], 'queue')]))
    def enq(x):
        if st['size'] == cap:
            snap(f'enqueue({x}): size == cap, the queue is full. Reject.', 2, None, out='full'); return
        buf[st['tail']] = x
        snap(f'enqueue({x}): store at buf[tail] = buf[{st["tail"]}].', 3, st['tail'], 'new')
        st['tail'] = (st['tail'] + 1) % cap; st['size'] += 1
        snap(f'tail = (tail + 1) % cap = {st["tail"]}. size = {st["size"]}.' + (' tail wrapped around to 0!' if st['tail'] == 0 else ''), [4, 5])
    def deq():
        if st['size'] == 0:
            snap('dequeue on an empty queue.', 7, None, out='empty'); return
        x = buf[st['head']]
        snap(f'dequeue: read buf[head] = {x} at index {st["head"]}.', 8, st['head'], 'remove')
        buf[st['head']] = '-'
        st['head'] = (st['head'] + 1) % cap; st['size'] -= 1
        snap(f'head = (head + 1) % cap = {st["head"]}. Returned {x}. The slot is free for reuse.', [9, 10, 11], out=str(x))
    for x in [10, 20, 30, 40]: enq(x)
    deq(); deq()
    enq(50); enq(60); enq(70)
    return vis('Circular queue (capacity 5) with wrap-around', 'array', frames, code)

def sliding_max():
    a = [1, 3, -1, -3, 5, 3, 6, 7]; k = 3
    code = '''def max_window(a, k):
    dq = deque()   # indices, values decreasing
    res = []
    for i, x in enumerate(a):
        while dq and a[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            res.append(a[dq[0]])
    return res'''
    dq = []; res = []
    frames = []
    def snap(note, line, i, extra=None):
        s = {}
        if i >= k - 1 or True:
            for j in range(max(0, i - k + 1), i + 1): s[str(j)] = 'window'
        if dq: s[str(dq[0])] = 'found'
        if extra: s.update(extra)
        frames.append(fr(note, line, vars={'i': i, 'dq': [a[j] for j in dq], 'res': list(res)}, cells=a, states=s, pointers={'i': i},
                         lists=[L('Deque of indices (front = max)', list(dq), 'queue'), L('Result', list(res))]))
    frames.append(fr('Window size k=3. The deque holds indices whose values decrease from front to back, so the front is always the window maximum.', [2, 3], cells=a, states={}, pointers={}, lists=[L('Deque of indices (front = max)', [], 'queue'), L('Result', [])]))
    for i, x in enumerate(a):
        while dq and a[dq[-1]] <= x:
            j = dq.pop()
            snap(f'a[{j}] = {a[j]} <= {x}: it can never be a maximum while {x} is in the window. Pop it from the back.', [5, 6], i, {str(j): 'remove'})
        dq.append(i)
        snap(f'Push index {i} (value {x}) at the back.', 7, i)
        if dq[0] <= i - k:
            j = dq.popleft()
            snap(f'Front index {j} has left the window. Pop it from the front.', [8, 9], i, {str(j): 'remove'})
        if i >= k - 1:
            res.append(a[dq[0]])
            snap(f'Window is full. The maximum is a[{dq[0]}] = {a[dq[0]]}. Add to the result.', [10, 11], i)
    frames.append(fr('Done. Each index entered and left the deque once, so the whole run is O(n).', 12, cells=a, states={}, pointers={}, out=str(res), lists=[L('Result', res)]))
    return vis('Sliding window maximum, k=3', 'array', frames, code)

def queue_deque():
    cs = [
        C('FIFO', 'A queue is First In, First Out. enqueue at the back, dequeue from the front, both O(1) with a linked list or circular buffer. BFS and task scheduling use it.', 'A ticket line: first person in line is served first.'),
        C('Circular queue', 'In an array, dequeuing leaves free slots at the front. Instead of shifting, let head and tail wrap around with % capacity. Keep a size counter so full and empty are easy to tell apart.'),
        C('Deque', 'A double-ended queue lets you add and remove at both ends in O(1). Python deque, Java ArrayDeque and C++ std::deque are built for this.'),
        C('Sliding window maximum', 'Store candidate indices in a deque in decreasing value order. Drop smaller values from the back when a bigger one arrives, drop the front when it leaves the window. The front is the answer: O(n) overall.'),
    ]
    exs = [ex('Sliding window maximum', problem='Return the maximum of every window of size k.', py='''from collections import deque
def max_window(a, k):
    dq, res = deque(), []
    for i, x in enumerate(a):
        while dq and a[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            res.append(a[dq[0]])
    return res''', java='''static int[] maxWindow(int[] a, int k) {
    Deque<Integer> dq = new ArrayDeque<>();
    int[] res = new int[a.length - k + 1];
    for (int i = 0; i < a.length; i++) {
        while (!dq.isEmpty() && a[dq.peekLast()] <= a[i]) dq.pollLast();
        dq.addLast(i);
        if (dq.peekFirst() <= i - k) dq.pollFirst();
        if (i >= k - 1) res[i - k + 1] = a[dq.peekFirst()];
    }
    return res;
}''', cpp='''vector<int> maxWindow(const vector<int>& a, int k) {
    deque<int> dq; vector<int> res;
    for (int i = 0; i < (int)a.size(); i++) {
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);
        if (dq.front() <= i - k) dq.pop_front();
        if (i >= k - 1) res.push_back(a[dq.front()]);
    }
    return res;
}''', dry=[('i=0 x=1', 'dq=[1]'), ('i=1 x=3', 'pop 1, dq=[3]'), ('i=2 x=-1', 'dq=[3,-1] -> window max 3'), ('i=3 x=-3', 'dq=[3,-1,-3] -> max 3'), ('i=4 x=5', 'front left window; pop all smaller; dq=[5] -> max 5'), ('i=5 x=3', 'dq=[5,3] -> max 5'), ('i=6 x=6', 'dq=[6] -> max 6'), ('i=7 x=7', 'dq=[7] -> max 7'), ('result', '[3, 3, 5, 5, 6, 7]')]),
        ex('Circular queue', py='''class CircularQueue:
    def __init__(self, cap):
        self.buf, self.cap = [None] * cap, cap
        self.head = self.tail = self.size = 0
    def enqueue(self, x):
        if self.size == self.cap: return False
        self.buf[self.tail] = x
        self.tail = (self.tail + 1) % self.cap
        self.size += 1
        return True
    def dequeue(self):
        if self.size == 0: return None
        x = self.buf[self.head]
        self.head = (self.head + 1) % self.cap
        self.size -= 1
        return x''', explanation='Java and C++ versions are the same with an int[] / vector<int> buffer; or just use ArrayDeque / std::queue.')]
    return topic('queue-deque', SEC, '🚶', 'Queue & Deque', 'First-in first-out lines, circular buffers and the deque trick for sliding window maximum.', cs,
                 [circ_queue(), sliding_max()], exs,
                 ['Queue = FIFO, everything O(1).', 'Circular buffers reuse space with % capacity.', 'A deque works at both ends.', 'Monotonic deque gives sliding window max in O(n).'],
                 {'time': 'enqueue/dequeue O(1)', 'space': 'O(n)', 'notes': 'Sliding window maximum with a deque: O(n) time, O(k) space.'},
                 ['Using list.pop(0) in Python for a queue (it is O(n)); use deque.', 'Mixing up full and empty when head == tail; keep a size counter.'])

# ---------------- Hashing ----------------
def tbl(rows_by_bucket, hl=None, state='active', cellst=None):
    t = {'name': 'Hash table', 'columns': ['bucket', 'chain'], 'rows': [[i, ' -> '.join(map(str, r)) if r else '(empty)'] for i, r in enumerate(rows_by_bucket)]}
    if hl is not None: t['rowStates'] = {str(hl): state}
    return t

def hash_chain():
    keys = [15, 22, 9, 36, 5, 12]; m = 7
    code = '''def put(table, key):
    b = key % 7
    chain = table[b]
    if key not in chain:
        chain.append(key)'''
    table = [[] for _ in range(m)]
    frames = [fr('7 buckets, hash(key) = key % 7. Each bucket holds a chain (list) of keys.', None, tables=[tbl(table)])]
    for k in keys:
        b = k % m
        frames.append(fr(f'put({k}): {k} % 7 = {b}. Go to bucket {b}.', [2, 3], vars={'key': k, 'bucket': b}, tables=[tbl(table, b, 'active')]))
        collide = bool(table[b])
        table[b].append(k)
        frames.append(fr(f'Append {k} to the chain of bucket {b}.' + (' Collision: the bucket already had keys, so the chain grows.' if collide else ' The bucket was empty, no collision.'), [4, 5], vars={'key': k, 'bucket': b}, tables=[tbl(table, b, 'mismatch' if collide else 'new')]))
    frames.append(fr('Lookup of 36: compute 36 % 7 = 1, then scan only that chain: 15, 22, 36 found after 3 checks.', None, vars={'key': 36}, tables=[tbl(table, 1, 'found')]))
    return vis('Separate chaining with 7 buckets', 'table', frames, code)

def hash_probe():
    keys = [15, 22, 9, 36, 5, 12]; m = 7
    code = '''def put(table, key):
    i = key % 7
    while table[i] is not None:
        i = (i + 1) % 7
    table[i] = key'''
    tab = ['-'] * m
    frames = [fr('Open addressing: one key per slot. If the slot is taken, probe the next slot (linear probing).', 1, cells=list(tab), states={}, pointers={})]
    for k in keys:
        i = k % m
        frames.append(fr(f'put({k}): start at slot {k} % 7 = {i}.', 2, vars={'key': k, 'i': i}, cells=list(tab), states={str(i): 'active'}, pointers={'i': i}))
        while tab[i] != '-':
            frames.append(fr(f'Slot {i} holds {tab[i]}: collision. Try the next slot.', [3, 4], vars={'key': k, 'i': i}, cells=list(tab), states={str(i): 'mismatch'}, pointers={'i': i}))
            i = (i + 1) % m
            frames.append(fr(f'Probe slot {i}.', 3, vars={'key': k, 'i': i}, cells=list(tab), states={str(i): 'compare'}, pointers={'i': i}))
        tab[i] = k
        frames.append(fr(f'Slot {i} is free. Store {k} there.', 5, vars={'key': k, 'i': i}, cells=list(tab), states={str(i): 'new'}, pointers={'i': i}))
    frames.append(fr('Keys that collide cluster together, so probes get longer as the table fills. Keep the load factor below about 0.7 and resize.', None, cells=list(tab), states={}, pointers={}))
    return vis('Open addressing with linear probing', 'array', frames, code)

def two_sum_visual():
    a = [2, 11, 5, 7, 3]; target = 9
    code = '''def two_sum(nums, target):
    seen = {}                 # value -> index
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:
            return [seen[need], i]
        seen[x] = i'''
    seen = {}
    def mt(hl=None):
        t = {'name': 'seen (hash map)', 'columns': ['value', 'index'], 'rows': [[k, v] for k, v in seen.items()] or [['(empty)', '']]}
        if hl is not None: t['rowStates'] = {str(hl): 'found'}
        return t
    frames = [fr('Find two numbers that add to 9. The map remembers every value we passed and its index.', 2, tables=[mt()], arr=None)]
    # array visual cannot mix with tables; use table kind with the array as a table
    def at(i=None, st=None):
        t = {'name': 'nums', 'columns': [str(k) for k in range(len(a))], 'rows': [a]}
        if i is not None: t['cellStates'] = {f'0,{i}': st or 'active'}
        return t
    frames = [fr('Find two numbers that add to 9. The map remembers every value we passed and its index.', 2, tables=[at(), mt()])]
    for i, x in enumerate(a):
        need = target - x
        frames.append(fr(f'x = {x}, so we need {target} - {x} = {need}.', [3, 4], vars={'i': i, 'x': x, 'need': need}, tables=[at(i), mt()]))
        if need in seen:
            frames.append(fr(f'{need} is in the map at index {seen[need]}. Answer: indices [{seen[need]}, {i}].', [5, 6], vars={'i': i, 'x': x, 'need': need}, tables=[at(i, 'found'), mt(list(seen).index(need))], out=str([seen[need], i])))
            break
        seen[x] = i
        frames.append(fr(f'{need} not seen yet. Store {x} -> {i} and move on.', 7, vars={'i': i, 'x': x, 'need': need}, tables=[at(i, 'done'), mt(len(seen) - 1) if False else mt()]))
    return vis('Two-sum with a hash map: [2, 11, 5, 7, 3], target 9', 'table', frames, code)

def hashing():
    cs = [
        C('Hash function', 'A hash function turns a key into a bucket index, for example key % table_size. A good one spreads keys evenly and is fast. Equal keys must always give the same hash.', 'A library index card that tells you which shelf a book lives on.'),
        C('Collisions', 'Two keys can land in the same bucket. Chaining keeps a list per bucket. Open addressing keeps one key per slot and probes other slots (linear, quadratic or double hashing) when the slot is taken.'),
        C('Load factor and resizing', 'Load factor = items / buckets. When it grows too large, lookups slow down. Real tables double their size and rehash all keys, which keeps the average cost O(1).'),
        C('Hash map patterns', 'Frequency counting, two-sum, grouping anagrams, and finding duplicates all trade O(n) extra memory for O(1) lookups, turning O(n^2) loops into O(n).'),
    ]
    exs = [ex('Two-sum', problem='Return indices of two numbers that add to target.', py='''def two_sum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i''', java='''static int[] twoSum(int[] nums, int target) {
    Map<Integer, Integer> seen = new HashMap<>();
    for (int i = 0; i < nums.length; i++) {
        Integer j = seen.get(target - nums[i]);
        if (j != null) return new int[]{j, i};
        seen.put(nums[i], i);
    }
    return null;
}''', cpp='''vector<int> twoSum(const vector<int>& nums, int target) {
    unordered_map<int,int> seen;
    for (int i = 0; i < (int)nums.size(); i++) {
        auto it = seen.find(target - nums[i]);
        if (it != seen.end()) return {it->second, i};
        seen[nums[i]] = i;
    }
    return {};
}''', dry=[('i=0 x=2', 'need 7, not in map; map={2:0}'), ('i=1 x=11', 'need -2; map={2:0, 11:1}'), ('i=2 x=5', 'need 4; map adds 5:2'), ('i=3 x=7', 'need 2 -> found at 0 -> [0, 3]')]),
        ex('Frequency counting', py='''def freq(words):
    count = {}
    for w in words:
        count[w] = count.get(w, 0) + 1
    return count''', java='''static Map<String,Integer> freq(String[] words) {
    Map<String,Integer> count = new HashMap<>();
    for (String w : words) count.merge(w, 1, Integer::sum);
    return count;
}''', cpp='''unordered_map<string,int> freq(const vector<string>& words) {
    unordered_map<string,int> count;
    for (auto& w : words) count[w]++;
    return count;
}''', dry=[('["a","b","a"]', 'a:1'), ('"b"', 'a:1, b:1'), ('"a"', 'a:2, b:1')])]
    return topic('hashing', SEC, '#️⃣', 'Hashing', 'Hash tables give average O(1) insert, lookup and delete by turning a key into an array index.', cs,
                 [hash_chain(), hash_probe(), two_sum_visual()], exs,
                 ['hash(key) % size picks the bucket.', 'Collisions are normal: chaining or probing resolves them.', 'Keep load factor low and resize to stay O(1).', 'A hash map turns many O(n^2) searches into O(n).'],
                 {'time': 'average O(1) insert/search/delete; worst O(n)', 'space': 'O(n)', 'notes': 'Worst case happens when many keys collide (bad hash or very high load).'},
                 ['Using mutable objects as keys.', 'Assuming hash maps keep insertion order in every language.', 'Forgetting that iteration order of a set/map may be arbitrary.'])

if __name__ == '__main__':
    write('20-linear.json', [linked_list(), stack(), queue_deque(), hashing()])
