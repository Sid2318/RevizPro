import math
from dsa1_lib import *
S = 'Foundations'
topics = []

# ---------------- Complexity ----------------
ns = [1, 4, 8, 16, 32]
cols = ['n', 'O(1)', 'O(log n)', 'O(n)', 'O(n log n)', 'O(n^2)', 'O(2^n)']
def row(n):
    lg = int(math.log2(n))
    return [str(n), '1', str(lg), str(n), str(n * lg), str(n * n), str(2 ** n)]
rows = [row(n) for n in ns]
tv = V('How fast each growth rate explodes', 'table')
tv.f('Operation counts for input sizes n = 1 to 32. Watch each column grow.', tables=[{'name': 'Operations', 'columns': cols, 'rows': rows}])
notes = {1: 'O(1): constant. Always 1 step, no matter how big n is.',
         2: 'O(log n): halving each step. Doubling n adds only 1 step. Binary search.',
         3: 'O(n): linear. Double the input, double the work. One loop.',
         4: 'O(n log n): a bit more than linear. Good sorting (merge, heap).',
         5: 'O(n^2): quadratic. Double the input, 4x the work. Nested loops.',
         6: 'O(2^n): exponential. 32 items already means 4 billion steps. Brute-force subsets.'}
for c in range(1, 7):
    tv.f(notes[c], tables=[{'name': 'Operations', 'columns': cols, 'rows': rows,
                            'cellStates': {f'{r},{c}': ('active' if r < 4 else 'error' if c >= 5 and r == 4 else 'active') for r in range(5)}}])

l1 = ['count = 0', 'for i in range(3):', '    for j in range(3):', '        count += 1', 'print(count)']
nv = V('Nested loops: counting operations (n = 3)', 'code', l1)
cnt = 0
nv.f('Start with count = 0. The inner statement is our unit of work.', 1, vars={'count': 0})
for i in range(3):
    nv.f(f'Outer loop starts round i={i}.', 2, vars={'i': i, 'count': cnt})
    for j in range(3):
        cnt += 1
        nv.f(f'Inner loop j={j}: do one unit of work. count is now {cnt}.', [3, 4], vars={'i': i, 'j': j, 'count': cnt})
nv.f('Total = 3 x 3 = 9 = n^2 operations. Nested loops multiply: O(n^2).', 5, vars={'count': cnt}, out=str(cnt))

l2 = ['n = 16', 'steps = 0', 'while n > 1:', '    n = n // 2', '    steps += 1']
hv = V('Halving loop: why it is O(log n)', 'code', l2)
n, steps = 16, 0
hv.f('Start with n = 16.', 1, vars={'n': n, 'steps': 0})
hv.f('steps starts at 0.', 2, vars={'n': n, 'steps': 0})
while n > 1:
    hv.f(f'n={n} > 1, so loop again.', 3, vars={'n': n, 'steps': steps})
    n //= 2; steps += 1
    hv.f(f'Halve n to {n}. steps = {steps}.', [4, 5], vars={'n': n, 'steps': steps})
hv.f('n reached 1 after 4 halvings: log2(16) = 4. Halving means O(log n).', 3, vars={'n': n, 'steps': steps}, out='4')

topics.append(topic('time-space-complexity', S, '⏱️', 'Time & Space Complexity',
    'Big-O describes how the work (or memory) of an algorithm grows as the input grows.',
    [('What is Big-O?', 'Big-O counts how many basic steps an algorithm needs as input size n grows. We ignore constants and small terms, so 3n + 10 becomes O(n). It describes the worst-case growth, not exact seconds.', 'Like asking how a road trip grows with distance, not the exact minutes.'),
     ('Common growth rates', 'From fastest to slowest: O(1), O(log n), O(n), O(n log n), O(n^2), O(2^n), O(n!). Anything up to O(n log n) is comfortable for n around 10^5 to 10^6. O(n^2) is fine to about 10^4. Exponential only works for n under about 25.'),
     ('Analyzing loops', 'One loop over n items is O(n). Nested loops multiply: two loops of n give O(n^2). A loop that halves or doubles its variable each time is O(log n). Sequential blocks add, then keep the biggest: O(n) + O(n^2) = O(n^2).'),
     ('Analyzing recursion', 'Count the number of calls times the work per call. fact(n) makes n calls with O(1) work: O(n). Binary recursion that calls itself twice, like naive fibonacci, makes about 2^n calls. Divide and conquer that halves and does O(n) work per level gives O(n log n).'),
     ('Space complexity', 'Space counts extra memory beyond the input: variables, new arrays, and the recursion stack. A loop with a few variables is O(1). Copying an array is O(n). Recursion depth n uses O(n) stack space.')],
    [tv, nv, hv],
    [ex('Estimate the complexity of three snippets',
        'def a(arr):            # O(n)\n    total = 0\n    for x in arr:\n        total += x\n    return total\n\ndef b(arr):            # O(n^2)\n    c = 0\n    for x in arr:\n        for y in arr:\n            c += 1\n    return c\n\ndef c(n):              # O(log n)\n    steps = 0\n    while n > 1:\n        n //= 2\n        steps += 1\n    return steps',
        'static int a(int[] arr) {      // O(n)\n    int total = 0;\n    for (int x : arr) total += x;\n    return total;\n}\nstatic int c(int n) {          // O(log n)\n    int steps = 0;\n    while (n > 1) { n /= 2; steps++; }\n    return steps;\n}',
        'int a(vector<int>& arr) {     // O(n)\n    int total = 0;\n    for (int x : arr) total += x;\n    return total;\n}\nint c(int n) {                 // O(log n)\n    int steps = 0;\n    while (n > 1) { n /= 2; steps++; }\n    return steps;\n}',
        dry=[{'step': 'a([1,2,3])', 'state': '3 loop rounds -> O(n)'}, {'step': 'b([1,2,3])', 'state': '3 x 3 = 9 rounds -> O(n^2)'}, {'step': 'c(16)', 'state': '16 -> 8 -> 4 -> 2 -> 1 = 4 rounds -> O(log n)'}])],
    ['Big-O drops constants and lower-order terms.', 'Nested loops multiply, sequential loops add.', 'Halving or doubling per step means O(log n).', 'Recursion depth counts as space.'],
    ['Saying O(2n) is different from O(n): it is not.', 'Forgetting that string slicing or list copying inside a loop costs O(n) each time.', 'Ignoring the recursion stack when counting space.'],
    {'time': 'O(1) < O(log n) < O(n) < O(n log n) < O(n^2) < O(2^n)', 'space': 'Counts extra memory only', 'notes': 'Big-O is an upper bound on growth, usually quoted for the worst case.'}))

# ---------------- Arrays & Strings ----------------
la = ['def insert(a, n, idx, val):', '    i = n', '    while i > idx:', '        a[i] = a[i - 1]', '        i -= 1', '    a[idx] = val']
iv = V('Insert 25 at index 2: shifting elements right', 'array', la)
a = [10, 20, 30, 40, 50, '_']; n = 5; idx = 2; val = 25
iv.f('Array holds 5 items [10,20,30,40,50] with one free slot "_" at the end. Insert 25 at index 2.', 1, cells=a, vars={'n': n, 'idx': idx, 'val': val}, dry=True, pointers={'idx': idx})
i = n
iv.f('Start i at the first free slot (index 5).', 2, states={5: 'active'}, pointers={'i': i, 'idx': idx}, vars={'i': i})
while i > idx:
    a[i] = a[i - 1]
    iv.f(f'Copy a[{i-1}] into a[{i}]. This makes room by shifting right.', 4, states={i: 'swap', i - 1: 'compare'}, cells=a, pointers={'i': i, 'idx': idx}, vars={'i': i}, dry=True)
    i -= 1
    iv.f(f'Move i left to {i}.', 5, pointers={'i': i, 'idx': idx}, vars={'i': i}, states={i: 'active'})
a[idx] = val
iv.f('The gap is at index 2. Write 25 there. Cost: up to n shifts, so insert is O(n).', 6, cells=a, states={idx: 'new'}, pointers={'idx': idx}, vars={'i': i}, dry=True)

lr = ['def reverse(a):', '    l, r = 0, len(a) - 1', '    while l < r:', '        a[l], a[r] = a[r], a[l]', '        l += 1', '        r -= 1']
rv = V('Reverse in place with two indices (O(1) extra space)', 'array', lr)
a = [1, 2, 3, 4, 5, 6]; l, r = 0, 5
rv.f('Start: l at the left end, r at the right end.', 2, cells=a, pointers={'l': l, 'r': r}, vars={'l': l, 'r': r}, dry=True)
while l < r:
    a[l], a[r] = a[r], a[l]
    rv.f(f'Swap a[{l}] and a[{r}].', 4, cells=a, states={l: 'swap', r: 'swap'}, pointers={'l': l, 'r': r}, vars={'l': l, 'r': r}, dry=True)
    l += 1; r -= 1
    rv.f(f'Move l to {l} and r to {r}.', [5, 6], pointers={'l': l, 'r': r}, vars={'l': l, 'r': r}, states={k: 'done' for k in range(l)} | {k: 'done' for k in range(r + 1, 6)})
rv.f('l >= r, so every pair was swapped. Array reversed with no extra array.', 3, states={k: 'done' for k in range(6)}, pointers={'l': l, 'r': r}, vars={'l': l, 'r': r})

topics.append(topic('arrays-strings', S, '📦', 'Arrays & Strings Basics',
    'Arrays store items in consecutive memory, giving instant access by index but costly insertions.',
    [('Indexing is O(1)', 'An array stores items side by side in memory. Because every slot has the same size, the computer jumps straight to a[i] using address = start + i * size. Reading or writing by index is O(1).', 'Like numbered lockers in a row: you walk directly to locker 7.'),
     ('Insert and delete cost O(n)', 'Inserting in the middle forces all later items to shift right. Deleting shifts them left to close the gap. At the end (append/pop) it is O(1) on average. At the front it is O(n).'),
     ('Searching and traversing', 'Finding a value in an unsorted array needs a scan: O(n). Visiting all items is O(n). If the array is sorted you can do binary search in O(log n).'),
     ('In-place operations', 'An in-place algorithm changes the array itself using O(1) extra memory, for example reversing with two indices or swapping items. In-place saves memory but destroys the original order.'),
     ('Strings are immutable (Python/Java)', 'You cannot change a character of a Python or Java string. s = s + "x" creates a brand new string and copies everything: O(n). Building a string in a loop can become O(n^2). Use a list of chars and join, or StringBuilder. C++ std::string is mutable.')],
    [iv, rv],
    [ex('Reverse an array in place and build a string safely',
        'def reverse(a):\n    l, r = 0, len(a) - 1\n    while l < r:\n        a[l], a[r] = a[r], a[l]\n        l += 1\n        r -= 1\n\na = [1, 2, 3, 4, 5, 6]\nreverse(a)\nprint(a)              # [6, 5, 4, 3, 2, 1]\n\nparts = []\nfor ch in "abc":\n    parts.append(ch.upper())\nprint("".join(parts))  # ABC  (O(n) total)',
        'static void reverse(int[] a) {\n    int l = 0, r = a.length - 1;\n    while (l < r) {\n        int t = a[l]; a[l] = a[r]; a[r] = t;\n        l++; r--;\n    }\n}\n// StringBuilder sb = new StringBuilder();\n// for (char c : "abc".toCharArray()) sb.append(Character.toUpperCase(c));',
        'void reverse(vector<int>& a) {\n    int l = 0, r = a.size() - 1;\n    while (l < r) {\n        swap(a[l], a[r]);\n        l++; r--;\n    }\n}',
        dry=pick(rv.dry, 5))],
    ['Index access is O(1); insert/delete in the middle is O(n).', 'In-place means O(1) extra space.', 'Strings in Python/Java are immutable: concatenating in a loop is O(n^2).'],
    ['Off-by-one errors: valid indices are 0 to n-1.', 'Using s += c inside a long loop.', 'Modifying a list while looping over it.'],
    {'time': 'access O(1), search O(n), insert/delete O(n)', 'space': 'O(n) to store', 'notes': 'append at end is amortized O(1)'}))

# ---------------- Recursion ----------------
lf = ['def fact(n):', '    if n == 0:', '        return 1', '    return n * fact(n - 1)']
fv = V('Call stack for fact(3)', 'code', lf)
stack = []
def fact(n):
    stack.append(f'fact({n})')
    fv.f(f'Call fact({n}). A new frame is pushed on the stack.', 1, vars={'n': n}, lists=[{'name': 'Call stack', 'items': list(stack), 'kind': 'stack'}])
    fv.f(f'Check base case: is n == 0? {n == 0}.', 2, vars={'n': n}, lists=[{'name': 'Call stack', 'items': list(stack), 'kind': 'stack'}])
    if n == 0:
        r = 1
        fv.f('Base case reached: return 1. Recursion stops going deeper.', 3, vars={'n': n}, lists=[{'name': 'Call stack', 'items': list(stack), 'kind': 'stack'}])
    else:
        fv.f(f'Not the base case. Need fact({n-1}) first, so pause here and call it.', 4, vars={'n': n}, lists=[{'name': 'Call stack', 'items': list(stack), 'kind': 'stack'}])
        sub = fact(n - 1)
        r = n * sub
        fv.f(f'Back in fact({n}): {n} * {sub} = {r}. Return {r}.', 4, vars={'n': n, 'result': r}, lists=[{'name': 'Call stack', 'items': list(stack), 'kind': 'stack'}])
    stack.pop()
    return r
res = fact(3)
fv.f(f'Stack is empty. fact(3) = {res}.', 4, vars={'result': res}, out=str(res), lists=[{'name': 'Call stack', 'items': [], 'kind': 'stack'}])

# fib call tree
nodes, edges, order = [], [], []
leaf = [0]
def build(n, path, depth, parent):
    nid = path
    node = {'id': nid, 'n': n, 'depth': depth, 'kids': []}
    nodes.append(node)
    if parent is not None: edges.append((parent, nid))
    order.append(('call', nid))
    if n >= 2:
        a = build(n - 1, path + 'L', depth + 1, nid)
        b = build(n - 2, path + 'R', depth + 1, nid)
        node['kids'] = [a, b]; node['val'] = a['val'] + b['val']
    else:
        node['val'] = n
        node['x'] = leaf[0] * 80 + 60; leaf[0] += 1
    if n >= 2: node['x'] = (node['kids'][0]['x'] + node['kids'][1]['x']) / 2
    order.append(('ret', nid))
    return node
build(4, 'r', 0, None)
dn = [{'id': x['id'], 'x': int(x['x']), 'y': 40 + x['depth'] * 70, 'label': f"f({x['n']})"} for x in nodes]
de = [{'from': a, 'to': b, 'directed': True} for a, b in edges]
byid = {x['id']: x for x in nodes}
dv = V('Recursion tree of fib(4): 9 calls for a tiny input', 'diagram', diagram={'viewBox': [640, 260], 'nodes': dn, 'edges': de})
st = {}; labels = {}; active = []
for kind, nid in order:
    if kind == 'call':
        st[nid] = 'active'; active.append(nid)
        dv.f(f"Call fib({byid[nid]['n']}).", states=st, labels=labels, vars={'calls so far': sum(1 for k, _ in order[:order.index((kind, nid)) + 1] if k == 'call')})
    else:
        st[nid] = 'done'; labels[nid] = '=' + str(byid[nid]['val'])
        dv.f(f"fib({byid[nid]['n']}) returns {byid[nid]['val']}.", states=st, labels=labels)
dv.f('fib(4) = 3. Notice fib(2) was computed twice: repeated work makes naive fib O(2^n). Memoization fixes this.', states=st, labels=labels, vars={'total calls': 9})

topics.append(topic('recursion', S, '🔁', 'Recursion',
    'A function that calls itself on a smaller problem until a base case stops it.',
    [('Two parts of every recursion', 'The base case is the smallest problem you can answer directly. The recursive case reduces the problem and calls the function again. Without a base case you get infinite recursion and a stack overflow.', 'Russian dolls: open each doll until the smallest one.'),
     ('The call stack', 'Each call gets its own frame holding its variables. Frames are stacked: the newest call is on top. When a call returns, its frame is popped and the caller continues exactly where it paused.'),
     ('Thinking recursively', 'Trust the function: assume it already works for a smaller input, then use that answer to solve the current one. fact(n) = n * fact(n-1). Define what one step does and let recursion handle the rest.'),
     ('Cost of recursion', 'Time = number of calls times work per call. Space = maximum depth of the stack. fact(n) is O(n) time and O(n) space. Naive fib is O(2^n) time because calls overlap.'),
     ('Recursion vs iteration', 'Anything recursive can be written with a loop and an explicit stack. Recursion is clearer for trees, backtracking, and divide and conquer. Loops are safer for very deep inputs because Python limits depth to about 1000.')],
    [fv, dv],
    [ex('Factorial and Fibonacci',
        'def fact(n):\n    if n == 0:\n        return 1\n    return n * fact(n - 1)\n\ndef fib(n):\n    if n < 2:\n        return n\n    return fib(n - 1) + fib(n - 2)\n\nprint(fact(3), fib(4))   # 6 3',
        'static int fact(int n) {\n    if (n == 0) return 1;\n    return n * fact(n - 1);\n}\nstatic int fib(int n) {\n    if (n < 2) return n;\n    return fib(n - 1) + fib(n - 2);\n}',
        'int fact(int n) {\n    if (n == 0) return 1;\n    return n * fact(n - 1);\n}\nint fib(int n) {\n    if (n < 2) return n;\n    return fib(n - 1) + fib(n - 2);\n}',
        dry=[{'step': 'fact(3) call', 'state': 'stack: fact(3)'}, {'step': 'call fact(2), fact(1), fact(0)', 'state': 'stack: fact(3), fact(2), fact(1), fact(0)'}, {'step': 'fact(0) returns 1', 'state': 'stack: fact(3), fact(2), fact(1)'}, {'step': 'fact(1) = 1*1', 'state': 'returns 1, stack: fact(3), fact(2)'}, {'step': 'fact(2) = 2*1', 'state': 'returns 2, stack: fact(3)'}, {'step': 'fact(3) = 3*2', 'state': 'returns 6, stack empty'}])],
    ['Always write the base case first.', 'Each call must move toward the base case.', 'Stack depth is the space cost.', 'Overlapping calls (fib) can be cached with memoization.'],
    ['Missing or unreachable base case: RecursionError / StackOverflowError.', 'Forgetting to return the recursive result.', 'Recomputing the same subproblems exponentially.'],
    {'time': 'fact O(n), fib naive O(2^n)', 'space': 'O(depth) stack', 'notes': 'Python default recursion limit is about 1000'}))

write('topics/10-foundations.json', topics)
