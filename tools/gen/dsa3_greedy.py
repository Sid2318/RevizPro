from dsa3_lib import *
import heapq
SEC = 'Greedy & Divide-and-Conquer'

def coin_greedy_visual():
    coins = [4, 3, 1]; A = 6
    lines = ['coins.sort(reverse=True)', 'picked = []', 'for c in coins:', '    while amount >= c:', '        amount -= c; picked.append(c)']
    frames = []; amt = A; picked = []
    frames.append({'cells': [], 'note': 'Greedy rule: always take the largest coin that fits. Coins 4,3,1 and amount 6.', 'line': 1, 'vars': {'amount': amt}, 'lists': [{'name': 'picked', 'items': [], 'kind': 'list'}]})
    for c in coins:
        while amt >= c:
            amt -= c; picked.append(c)
            frames.append({'cells': list(coins), 'states': istates({coins.index(c): 'active'}), 'note': f'Take coin {c}. Remaining amount = {amt}.', 'line': 5, 'vars': {'amount': amt, 'coins used': len(picked)}, 'lists': [{'name': 'picked', 'items': list(picked), 'kind': 'list'}]})
    # optimal
    INF = 99; dp = [0]+[INF]*A
    for a in range(1, A+1):
        for c in coins:
            if c <= a: dp[a] = min(dp[a], dp[a-c]+1)
    frames.append({'cells': list(coins), 'states': {}, 'note': f'Greedy used {len(picked)} coins {picked}. But 3+3 uses only {dp[A]} coins, so greedy is NOT optimal for this coin system. Greedy needs a proof; here DP is required.', 'vars': {'greedy': len(picked), 'optimal': dp[A]}, 'lists': [{'name': 'picked', 'items': list(picked), 'kind': 'list'}]})
    return V('Greedy can fail: coins [4,3,1], amount 6', 'array', frames, code=code(lines))

def topic_intro():
    return T('greedy-intro', SEC, '🍬', 'Greedy Algorithms: The Big Idea',
      'Make the locally best choice at every step and never look back. Fast and simple, but only correct when the problem allows it.',
      [C('What greedy means', 'At each step pick the option that looks best right now and commit. There is no table and no backtracking, so it is usually O(n log n) (sorting) or O(n).', 'Always grabbing the biggest bill when giving change.'),
       C('When it works', 'Two properties: the greedy-choice property (a locally best first move can be part of some optimal solution) and optimal substructure (what remains is a smaller problem of the same kind).'),
       C('Exchange argument', 'Standard proof: take any optimal solution that differs from greedy at the first step, swap its first choice for the greedy one, and show it is no worse. Then repeat. This shows greedy is optimal.'),
       C('Typical shape', 'Sort by a key (end time, ratio, frequency), then sweep once or use a heap. Choosing the right sorting key is the whole problem.'),
       C('Greedy vs DP', 'DP tries all choices and keeps the best; greedy commits to one. If you can find a counter-example on a small input, switch to DP.')],
      [coin_greedy_visual()],
      [X('Greedy change for a canonical coin system', {'python': 'def greedy_change(amount, coins):\n    coins = sorted(coins, reverse=True)\n    picked = []\n    for c in coins:\n        while amount >= c:\n            amount -= c\n            picked.append(c)\n    return picked\n\n# works for [25,10,5,1]: 63 -> [25,25,10,1,1,1]\n# fails for [4,3,1]: 6 -> [4,1,1] but best is [3,3]',
         'java': 'static List<Integer> greedyChange(int amount, int[] coinsDesc) {\n    List<Integer> picked = new ArrayList<>();\n    for (int c : coinsDesc)\n        while (amount >= c) { amount -= c; picked.add(c); }\n    return picked;\n}',
         'cpp': 'vector<int> greedyChange(int amount, vector<int> coinsDesc) {\n    vector<int> picked;\n    for (int c : coinsDesc)\n        while (amount >= c) { amount -= c; picked.push_back(c); }\n    return picked;\n}'},
         dry=[('63, coins 25,10,5,1', '25,25 -> 13 left; 10 -> 3 left; 1,1,1 -> 6 coins (optimal)'), ('6, coins 4,3,1', '4 -> 2 left; 1,1 -> 3 coins; optimal is 3+3 = 2 coins')])],
      ['Greedy = best local choice, never revisited.', 'Correct only with the greedy-choice property; prove by exchange argument.', 'Test on tiny counter-examples before trusting a greedy.', 'Sorting key is usually the crux.'],
      ['Assuming "largest first" always works.', 'Greedy choice that looks right but ignores a constraint (ties, ordering).'],
      {'time': 'O(n log n) typical', 'space': 'O(1) to O(n)'})

# ---------- activity selection ----------
def activity_visual():
    acts = [('A', 1, 4), ('B', 3, 5), ('C', 0, 6), ('D', 5, 7), ('E', 3, 9), ('F', 5, 9), ('G', 8, 11), ('H', 12, 16)]
    rows = [a[0] for a in acts] + ['Picked']
    bars = [{'row': n, 'start': s, 'end': e, 'label': n, 'color': 0} for n, s, e in acts]
    lines = ['acts.sort(key=lambda a: a.end)', 'last_end = -inf; picked = []', 'for a in acts:', '    if a.start >= last_end:', '        picked.append(a); last_end = a.end']
    last = -1; picked = []; frames = []
    frames.append({'time': 0, 'note': 'Eight activities, one room. Sort by END time (earliest finish first). Picking the one that frees the room soonest leaves most room for the rest.', 'line': 1, 'vars': {'last_end': '-inf'}})
    pb = []
    for n, s, e in sorted(acts, key=lambda a: a[2]):
        if s >= last:
            picked.append(n); last = e
            pb.append({'row': 'Picked', 'start': s, 'end': e, 'label': n, 'color': 3})
            note = f'{n} ({s}-{e}) starts at {s} >= last_end, so pick it. last_end becomes {e}.'; ln = 5
        else:
            note = f'{n} ({s}-{e}) starts at {s} < last_end {last}: it overlaps the picked one. Skip it.'; ln = 4
        frames.append({'time': e, 'note': note, 'line': ln, 'vars': {'activity': n, 'last_end': last, 'picked': ''.join(picked)}})
    bars += pb
    return V('Activity selection: sort by end time', 'timeline', frames, code=code(lines), rows=rows, bars=bars, maxTime=17), ''.join(picked)

def topic_activity():
    v, p = activity_visual()
    return T('activity-selection', SEC, '📅', 'Activity Selection / Interval Scheduling',
      'Fit the maximum number of non-overlapping activities in one room: sort by finish time, then sweep.',
      [C('Problem', 'You have intervals [start, end). Choose as many as possible so that no two overlap.'),
       C('Greedy rule', 'Sort by end time. Always pick the compatible activity that finishes first. Then skip everything that starts before it ends.'),
       C('Why not by start or length?', 'Earliest start can pick a huge activity that blocks everything. Shortest can block two others. Only earliest finish is provably safe.'),
       C('Proof sketch', 'Take an optimal schedule. Its first activity ends no earlier than greedy first one, so swapping it for greedy first keeps it valid. Repeat for the rest.'),
       C('Relatives', 'Minimum number of rooms (sort starts and ends, or min-heap of ends), minimum arrows to burst balloons, non-overlapping intervals (remove the fewest).')],
      [v],
      [X('Activity selection', {'python': 'def max_activities(acts):          # acts = [(start, end), ...]\n    acts.sort(key=lambda a: a[1])\n    last_end = float("-inf")\n    count = 0\n    for s, e in acts:\n        if s >= last_end:\n            count += 1\n            last_end = e\n    return count',
         'java': 'static int maxActivities(int[][] acts) {\n    java.util.Arrays.sort(acts, (a, b) -> a[1] - b[1]);\n    int lastEnd = Integer.MIN_VALUE, count = 0;\n    for (int[] a : acts)\n        if (a[0] >= lastEnd) { count++; lastEnd = a[1]; }\n    return count;\n}',
         'cpp': 'int maxActivities(vector<pair<int,int>> acts) {\n    sort(acts.begin(), acts.end(), [](auto& a, auto& b){ return a.second < b.second; });\n    int lastEnd = INT_MIN, count = 0;\n    for (auto& [s, e] : acts)\n        if (s >= lastEnd) { count++; lastEnd = e; }\n    return count;\n}'},
         dry=[('A(1,4)', 'pick, last_end=4'), ('B(3,5)', 'skip, 3<4'), ('C(0,6)', 'skip'), ('D(5,7)', 'pick, last_end=7'), ('E,F', 'skip (start 3 and 5 < 7)'), ('G(8,11)', 'pick, last_end=11'), ('H(12,16)', f'pick -> picked {p}')])],
      ['Sort by end time, take every compatible interval.', 'O(n log n) from sorting; the sweep is O(n).', 'Prove with an exchange argument.'],
      ['Sorting by start time or by duration.', 'Using > instead of >= when touching intervals are allowed.'],
      {'time': 'O(n log n)', 'space': 'O(1) extra'})

# ---------- fractional knapsack ----------
def frac_visual():
    items = [('A', 10, 60), ('B', 20, 100), ('C', 30, 120)]; W = 50
    its = sorted(items, key=lambda x: -x[2]/x[1])
    cols = ['item', 'weight', 'value', 'value/weight', 'taken', 'gain']
    rows = [[n, w, v, round(v/w, 2), '', ''] for n, w, v in its]
    lines = ['items.sort(key=lambda x: x.v / x.w, reverse=True)', 'total = 0', 'for w, v in items:', '    if W >= w:', '        W -= w; total += v', '    else:', '        total += v * W / w; break', 'return total']
    frames = [{'tables': [{'name': 'Capacity 50', 'columns': cols, 'rows': copy.deepcopy(rows)}], 'note': 'Items may be split. Sort by value per kg, best first: A (6.0), B (5.0), C (4.0).', 'line': 1, 'vars': {'W': W, 'total': 0}}]
    total = 0; cap = W
    for k, (n, w, v) in enumerate(its):
        if cap >= w:
            cap -= w; total += v; rows[k][4] = 'all'; rows[k][5] = v
            note = f'Take all of {n}: weight {w} fits. Capacity left {cap}, total {total}.'; ln = 5
        else:
            g = v*cap/w; total += g; rows[k][4] = f'{cap}/{w}'; rows[k][5] = round(g, 1)
            note = f'Only {cap} kg of room left, so take {cap}/{w} of {n}: gain {v} x {cap}/{w} = {g:.1f}. Total {total:.1f}. Bag is full.'; ln = 7; cap = 0
        frames.append({'tables': [{'name': 'Capacity 50', 'columns': cols, 'rows': copy.deepcopy(rows), 'rowStates': {str(k): 'match'}}], 'note': note, 'line': ln, 'vars': {'W left': cap, 'total': round(total, 1)}})
        if cap == 0: break
    return V('Fractional knapsack, capacity 50', 'table', frames, code=code(lines)), total

def topic_frac():
    v, tot = frac_visual()
    return T('fractional-knapsack', SEC, '⚖️', 'Fractional Knapsack',
      'When items can be split, greedy by value-per-weight is optimal; contrast with 0/1 knapsack where it fails.',
      [C('Difference from 0/1', 'You may take any fraction of an item (gold dust, not gold bars). That removes the all-or-nothing trap.'),
       C('Greedy rule', 'Sort items by value/weight, highest first. Take whole items while they fit, then a fraction of the next item to fill the bag.'),
       C('Why it is correct', 'Any weight in the bag could be swapped for an equal weight of a higher-ratio item and the total value would not drop. So best-ratio-first is optimal.'),
       C('Counter-example for 0/1', 'Items (10kg,$60), (20kg,$100), (30kg,$120), W=50: ratio greedy picks the first two ($160) but the best 0/1 is 20+30 = $220. That is why 0/1 needs DP.')],
      [v],
      [X('Fractional knapsack', {'python': 'def fractional_knapsack(items, W):   # items = [(weight, value)]\n    items.sort(key=lambda x: x[1] / x[0], reverse=True)\n    total = 0.0\n    for w, v in items:\n        if W >= w:\n            W -= w\n            total += v\n        else:\n            total += v * W / w\n            break\n    return total',
         'java': 'static double fractional(int[][] items, int W) {   // {weight, value}\n    java.util.Arrays.sort(items, (a, b) -> Double.compare((double) b[1] / b[0], (double) a[1] / a[0]));\n    double total = 0;\n    for (int[] it : items) {\n        if (W >= it[0]) { W -= it[0]; total += it[1]; }\n        else { total += (double) it[1] * W / it[0]; break; }\n    }\n    return total;\n}',
         'cpp': 'double fractional(vector<pair<int,int>> items, int W) {   // {weight, value}\n    sort(items.begin(), items.end(), [](auto& a, auto& b){ return (double)a.second/a.first > (double)b.second/b.first; });\n    double total = 0;\n    for (auto& [w, v] : items) {\n        if (W >= w) { W -= w; total += v; }\n        else { total += (double)v * W / w; break; }\n    }\n    return total;\n}'},
         dry=[('A (10,60)', 'take all, W=40, total=60'), ('B (20,100)', 'take all, W=20, total=160'), ('C (30,120)', f'take 20/30 -> +80, total={tot:.0f}')])],
      ['Sort by value/weight descending.', 'Take whole items, then a fraction of the last.', 'Optimal for fractional, WRONG for 0/1.'],
      ['Using the greedy ratio on a 0/1 problem.', 'Integer division when computing the fraction.'],
      {'time': 'O(n log n)', 'space': 'O(1)'})

# ---------- Huffman ----------
def huffman_visual():
    freq = [('a', 5), ('b', 9), ('c', 12), ('d', 13), ('e', 16), ('f', 45)]
    cnt = [0]
    heap = []
    nodes = {}  # id -> dict
    for ch, f in freq:
        nodes[ch] = {'id': ch, 'w': f, 'kids': [], 'label': f'{ch}:{f}'}
        heapq.heappush(heap, (f, ch, ch))
    merges = []
    uid = 0
    while len(heap) > 1:
        w1, t1, a = heapq.heappop(heap); w2, t2, b = heapq.heappop(heap)
        uid += 1; nid = f'N{uid}'
        nodes[nid] = {'id': nid, 'w': w1+w2, 'kids': [a, b], 'label': str(w1+w2)}
        heapq.heappush(heap, (w1+w2, nid, nid))
        merges.append((a, b, nid, w1, w2))
    root = nid
    leafx = [0]
    def lay(i, d):
        n = nodes[i]
        if not n['kids']:
            n['x'] = 40 + leafx[0]*68; leafx[0] += 1
        else:
            for k in n['kids']: lay(k, d+1)
            n['x'] = sum(nodes[k]['x'] for k in n['kids'])/2
        n['y'] = 0; n['d'] = d
    lay(root, 0)
    # y by height (so leaves share a level feel): use depth
    maxd = max(n['d'] for n in nodes.values())
    for n in nodes.values(): n['y'] = 40 + n['d']*58
    dn = [{'id': i, 'x': int(n['x']), 'y': n['y'], 'label': n['label'], 'shape': 'circle'} for i, n in nodes.items()]
    de = []
    for i, n in nodes.items():
        for bit, k in enumerate(n['kids']):
            de.append({'from': i, 'to': k, 'label': str(bit)})
    W = max(d['x'] for d in dn)+50
    lines = ['heap = [(f, ch) for ch, f in freq]; heapify(heap)', 'while len(heap) > 1:', '    f1, a = heappop(heap)', '    f2, b = heappop(heap)', '    heappush(heap, (f1 + f2, Node(a, b)))', 'return heap[0]  # root']
    created = set(c for c, _ in freq)
    def snapstate(newid=None, popped=()):
        s = {}
        for i in nodes:
            if i in created: s[i] = 'done'
            else: s[i] = 'dim'
        for p in popped: s[p] = 'remove'
        if newid: s[newid] = 'new'
        es = {}
        for e in de:
            if e['from'] in created: es[f"{e['from']}-{e['to']}"] = 'active'
        return s, es
    def qlist(h):
        return [{'name': 'Min-heap (priority queue)', 'items': [f"{nodes[i]['label']}" for _, _, i in sorted(h)], 'kind': 'list'}]
    h = [(f, ch, ch) for ch, f in freq]; heapq.heapify(h)
    s, es = snapstate()
    frames = [{'states': s, 'edgeStates': {}, 'note': 'Start: each symbol is a leaf with its frequency, all sitting in a min-heap. Unbuilt tree parts are dimmed.', 'line': 1, 'lists': qlist(h)}]
    for a, b, nid, w1, w2 in merges:
        heap_items = sorted(h)
        h = [x for x in h if x[2] not in (a, b)]
        s, es = snapstate(None, (a, b))
        frames.append({'states': s, 'edgeStates': {}, 'note': f'Pop the two smallest: {nodes[a]["label"]} and {nodes[b]["label"]}.', 'line': [3, 4], 'vars': {'f1': w1, 'f2': w2}, 'lists': qlist(h)})
        created.add(nid); h.append((w1+w2, nid, nid)); heapq.heapify(h)
        s, es = snapstate(nid)
        frames.append({'states': s, 'edgeStates': es, 'note': f'Merge them into a new node with weight {w1}+{w2} = {w1+w2} and push it back. Left edge = bit 0, right edge = bit 1.', 'line': 5, 'vars': {'new weight': w1+w2}, 'lists': qlist(h)})
    # codes
    codes_ = {}
    def walk(i, pre):
        n = nodes[i]
        if not n['kids']: codes_[i] = pre
        else:
            walk(n['kids'][0], pre+'0'); walk(n['kids'][1], pre+'1')
    walk(root, '')
    s, es = snapstate(); s = {i: 'done' for i in nodes}
    frames.append({'states': s, 'edgeStates': {f"{e['from']}-{e['to']}": 'active' for e in de}, 'note': 'Tree complete. Codes read along edges from the root: ' + ', '.join(f'{k}={v}' for k, v in sorted(codes_.items())) + '. Frequent symbols (f) get the shortest codes.', 'line': 6, 'out': ', '.join(f'{k}={v}' for k, v in sorted(codes_.items())), 'lists': [{'name': 'Heap', 'items': [nodes[root]['label']], 'kind': 'list'}]})
    return V('Huffman tree build for a:5 b:9 c:12 d:13 e:16 f:45', 'diagram', frames, code=code(lines), diagram={'viewBox': [W, 40+maxd*58+40], 'nodes': dn, 'edges': de}), codes_

def topic_huffman():
    v, codes_ = huffman_visual()
    return T('huffman', SEC, '🗜️', 'Huffman Coding',
      'Build the optimal prefix code for compression by repeatedly merging the two rarest symbols.',
      [C('Goal', 'Give each symbol a bit string so that the encoded message is as short as possible. Frequent symbols get short codes, rare ones get long codes.'),
       C('Prefix-free', 'No code is the beginning of another code, so the bit stream decodes without separators. Leaves of a binary tree give exactly such codes.'),
       C('Greedy algorithm', 'Put all symbols in a min-heap by frequency. Repeat: pop the two smallest, merge into a node whose weight is their sum, push it back. The last node is the root.'),
       C('Reading codes', 'Go from the root to a leaf: left = 0, right = 1. The weighted code length is minimised (exchange argument: the two rarest symbols can be siblings at the deepest level).'),
       C('Where it is used', 'ZIP/DEFLATE, JPEG, MP3 and many other compressors use Huffman coding as a step.')],
      [v],
      [X('Huffman codes with heapq', {'python': 'import heapq\n\ndef huffman(freq):                     # freq = {"a": 5, ...}\n    heap = [(f, i, ch) for i, (ch, f) in enumerate(freq.items())]\n    heapq.heapify(heap)\n    uid = len(heap)\n    while len(heap) > 1:\n        f1, _, a = heapq.heappop(heap)\n        f2, _, b = heapq.heappop(heap)\n        heapq.heappush(heap, (f1 + f2, uid, (a, b)))\n        uid += 1\n    codes = {}\n    def walk(node, prefix):\n        if isinstance(node, tuple):\n            walk(node[0], prefix + "0")\n            walk(node[1], prefix + "1")\n        else:\n            codes[node] = prefix or "0"\n    walk(heap[0][2], "")\n    return codes',
         'java': 'static class Node { int f; char ch; Node l, r; Node(int f, char c, Node l, Node r) { this.f = f; ch = c; this.l = l; this.r = r; } }\nstatic Node build(char[] chars, int[] freq) {\n    PriorityQueue<Node> pq = new PriorityQueue<>((x, y) -> x.f - y.f);\n    for (int i = 0; i < chars.length; i++) pq.add(new Node(freq[i], chars[i], null, null));\n    while (pq.size() > 1) {\n        Node a = pq.poll(), b = pq.poll();\n        pq.add(new Node(a.f + b.f, (char) 0, a, b));\n    }\n    return pq.poll();\n}',
         'cpp': 'struct Node { int f; char ch; Node *l, *r; };\nstruct Cmp { bool operator()(Node* a, Node* b) { return a->f > b->f; } };\nNode* build(string chars, vector<int> freq) {\n    priority_queue<Node*, vector<Node*>, Cmp> pq;\n    for (int i = 0; i < (int)chars.size(); i++) pq.push(new Node{freq[i], chars[i], nullptr, nullptr});\n    while (pq.size() > 1) {\n        Node* a = pq.top(); pq.pop();\n        Node* b = pq.top(); pq.pop();\n        pq.push(new Node{a->f + b->f, 0, a, b});\n    }\n    return pq.top();\n}'},
         dry=[('merge 1', 'a:5 + b:9 = 14'), ('merge 2', 'c:12 + d:13 = 25'), ('merge 3', '14 + e:16 = 30'), ('merge 4', '25 + 30 = 55'), ('merge 5', 'f:45 + 55 = 100'), ('codes', ', '.join(f'{k}={v}' for k, v in sorted(codes_.items())))])],
      ['Min-heap, merge two smallest, repeat n-1 times.', 'Result is an optimal prefix-free code.', 'Time O(n log n) with a heap.'],
      ['Forgetting tie-breaking makes code assignment differ (still optimal).', 'One-symbol input needs a special code of length 1.'],
      {'time': 'O(n log n)', 'space': 'O(n)'})

# ---------- jump game / gas station ----------
def jump_visual():
    frames = []
    nums = [2, 3, 1, 1, 4]
    lines = ['far = 0', 'for i, x in enumerate(nums):', '    if i > far: return False', '    far = max(far, i + x)', 'return True']
    far = 0
    frames.append({'cells': nums, 'states': {}, 'note': 'Each value is the maximum jump length. Track far = the furthest index reachable so far. Can we reach the last index?', 'line': 1, 'vars': {'far': 0}})
    for i, x in enumerate(nums):
        if i > far:
            frames.append({'cells': nums, 'states': istates({i: 'error'}), 'pointers': {'i': i}, 'note': f'Index {i} is beyond far={far}: unreachable, answer False.', 'line': 3, 'vars': {'i': i, 'far': far}}); break
        far = max(far, i+x)
        s = {k: 'visited' for k in range(i+1)}
        s.update({k: 'window' for k in range(i+1, min(far, len(nums)-1)+1)})
        s[i] = 'active'
        frames.append({'cells': nums, 'states': istates(s), 'pointers': {'i': i, 'far': min(far, len(nums))}, 'note': f'At i={i} (jump {x}): far = max(old far, {i}+{x}) = {far}. Cells up to far are reachable (shaded).', 'line': 4, 'vars': {'i': i, 'far': far}})
    frames.append({'cells': nums, 'states': istates({len(nums)-1: 'found'}), 'note': 'far >= last index: reachable. True.', 'line': 5, 'vars': {'far': far}})
    return V('Jump game [2,3,1,1,4]: track the furthest reach', 'array', frames, code=code(lines))

def jump_fail_visual():
    nums = [3, 2, 1, 0, 4]
    lines = ['far = 0', 'for i, x in enumerate(nums):', '    if i > far: return False', '    far = max(far, i + x)', 'return True']
    far = 0; frames = []
    for i, x in enumerate(nums):
        if i > far:
            frames.append({'cells': nums, 'states': istates({i: 'error'}), 'pointers': {'i': i}, 'note': f'Index {i} is beyond far={far}: we are stuck behind the 0. Return False.', 'line': 3, 'vars': {'i': i, 'far': far}}); break
        far = max(far, i+x)
        s = {k: 'visited' for k in range(i+1)}
        s.update({k: 'window' for k in range(i+1, min(far, len(nums)-1)+1)})
        s[i] = 'active'
        frames.append({'cells': nums, 'states': istates(s), 'pointers': {'i': i}, 'note': f'At i={i} (jump {x}): far = {far}.', 'line': 4, 'vars': {'i': i, 'far': far}})
    return V('Jump game [3,2,1,0,4]: stuck at the zero', 'array', frames, code=code(lines))

def topic_jump():
    return T('greedy-jump-gas', SEC, '🦘', 'Greedy Scans: Jump Game & Gas Station',
      'One-pass greedy problems: carry a single running value (furthest reach, fuel balance) and decide as you go.',
      [C('Jump game', 'nums[i] is the max jump from i. Keep far = furthest reachable index. If you ever stand on i > far, you are stuck. If far >= last index, you win.'),
       C('Jump game II (min jumps)', 'BFS in disguise: keep the end of the current jump range and the farthest reach; when you hit the range end, count a jump and extend to farthest.'),
       C('Gas station', 'Stations in a circle, gas[i] given, cost[i] to travel on. If total gas < total cost it is impossible. Otherwise scan: when the running tank goes negative at i, no start in the failed segment works, so restart from i+1.'),
       C('Why greedy works', 'For jump game, reachable indexes always form a prefix, so one number summarises everything. For gas station, a failed segment can be skipped as a whole.'),
       C('Same family', 'Best time to buy and sell stock (track min so far), partition labels, assign cookies, maximum subarray (Kadane).')],
      [jump_visual(), jump_fail_visual()],
      [X('Jump game and gas station', {'python': 'def can_jump(nums):\n    far = 0\n    for i, x in enumerate(nums):\n        if i > far: return False\n        far = max(far, i + x)\n    return True\n\ndef can_complete_circuit(gas, cost):\n    if sum(gas) < sum(cost): return -1\n    tank = start = 0\n    for i in range(len(gas)):\n        tank += gas[i] - cost[i]\n        if tank < 0:\n            start = i + 1\n            tank = 0\n    return start',
         'java': 'static boolean canJump(int[] nums) {\n    int far = 0;\n    for (int i = 0; i < nums.length; i++) {\n        if (i > far) return false;\n        far = Math.max(far, i + nums[i]);\n    }\n    return true;\n}\nstatic int canCompleteCircuit(int[] gas, int[] cost) {\n    int total = 0, tank = 0, start = 0;\n    for (int i = 0; i < gas.length; i++) {\n        int d = gas[i] - cost[i];\n        total += d; tank += d;\n        if (tank < 0) { start = i + 1; tank = 0; }\n    }\n    return total < 0 ? -1 : start;\n}',
         'cpp': 'bool canJump(vector<int>& nums) {\n    int far = 0;\n    for (int i = 0; i < (int)nums.size(); i++) {\n        if (i > far) return false;\n        far = max(far, i + nums[i]);\n    }\n    return true;\n}\nint canCompleteCircuit(vector<int>& gas, vector<int>& cost) {\n    int total = 0, tank = 0, start = 0;\n    for (int i = 0; i < (int)gas.size(); i++) {\n        int d = gas[i] - cost[i];\n        total += d; tank += d;\n        if (tank < 0) { start = i + 1; tank = 0; }\n    }\n    return total < 0 ? -1 : start;\n}'},
         dry=[('gas=[1,2,3,4,5] cost=[3,4,5,1,2]', 'sum gas 15 >= sum cost 15, ok'), ('i=0', 'tank=-2 <0 -> start=1, tank=0'), ('i=1', 'tank=-2 -> start=2'), ('i=2', 'tank=-2 -> start=3'), ('i=3', 'tank=3'), ('i=4', 'tank=6 -> answer start = 3')])],
      ['Greedy scans carry one running value.', 'Jump game: furthest reach; stuck if i > far.', 'Gas station: total check, then restart after a negative tank.'],
      ['Forgetting the total-gas check in gas station.', 'Updating far before checking i > far.'],
      {'time': 'O(n)', 'space': 'O(1)'})

# ---------- Divide & conquer / master theorem ----------
def dc_visual():
    n = 8
    nodes = []; edges = []
    def build(l, size, depth, idx):
        nid = f'd{depth}_{idx}'
        nodes.append({'id': nid, 'depth': depth, 'size': size, 'idx': idx})
        if size > 1:
            build(l, size//2, depth+1, idx*2); build(l+size//2, size//2, depth+1, idx*2+1)
            edges.append((nid, f'd{depth+1}_{idx*2}')); edges.append((nid, f'd{depth+1}_{idx*2+1}'))
    build(0, n, 0, 0)
    W = 680
    dn = []
    for nd in nodes:
        k = 2**nd['depth']; x = int((nd['idx']+0.5)*W/k); y = 36 + nd['depth']*70
        dn.append({'id': nd['id'], 'x': x, 'y': y, 'label': str(nd['size']), 'shape': 'circle'})
    de = [{'from': a, 'to': b, 'directed': True} for a, b in edges]
    frames = [{'states': {nd['id']: 'dim' for nd in nodes}, 'note': 'Merge sort on n=8. T(n) = 2 T(n/2) + O(n). Each node shows the size of its subproblem.', 'vars': {'a (subproblems)': 2, 'b (shrink)': 2}}]
    for depth in range(4):
        s = {nd['id']: ('done' if nd['depth'] < depth else ('active' if nd['depth'] == depth else 'dim')) for nd in nodes}
        cnt = 2**depth; sz = n//cnt
        work = 'leaves: 1 element each, O(1) work' if sz == 1 else f'merge work at this level = {cnt} x {sz} = {n}'
        frames.append({'states': s, 'note': f'Level {depth}: {cnt} subproblem(s) of size {sz}. Total {work}.', 'vars': {'level': depth, 'nodes': cnt, 'size': sz, 'work this level': n}})
    frames.append({'states': {nd['id']: 'done' for nd in nodes}, 'note': 'There are log2(8)+1 = 4 levels and each does about n work, so T(n) = O(n log n).', 'vars': {'levels': 4, 'total': 'n log n'}})
    return V('Recurrence tree of merge sort (n=8)', 'diagram', frames, diagram={'viewBox': [W, 270], 'nodes': dn, 'edges': de})

def master_visual():
    cols = ['Case', 'Condition', 'Result', 'Example']
    rows = [['1: leaves dominate', 'f(n) = O(n^(log_b a - e))', 'T = O(n^(log_b a))', 'T(n)=8T(n/2)+n^2 -> n^3'],
            ['2: balanced', 'f(n) = O(n^(log_b a))', 'T = O(n^(log_b a) log n)', 'T(n)=2T(n/2)+n -> n log n'],
            ['3: root dominates', 'f(n) = Omega(n^(log_b a + e))', 'T = O(f(n))', 'T(n)=T(n/2)+n -> n'],
            ['Binary search', 'a=1, b=2, f=1', 'n^0 log n', 'O(log n)'],
            ['Karatsuba', 'a=3, b=2, f=n', 'n^1.58', 'O(n^1.585)']]
    notes = ['Compare f(n) with n^(log_b a). Case 1: the many leaves cost more than the root.', 'Case 2: every level costs about the same, and there are log n levels.', 'Case 3: the top-level combine step dominates everything below.', 'Binary search: 1 subproblem of half size, constant work: log n.', 'Karatsuba multiplication: 3 half-size products instead of 4.']
    frames = [{'tables': [{'name': 'Master theorem for T(n) = a T(n/b) + f(n)', 'columns': cols, 'rows': rows, 'rowStates': {str(k): 'match'}}], 'note': notes[k]} for k in range(len(rows))]
    return V('Master theorem cases', 'table', frames)

def topic_dc():
    return T('divide-conquer', SEC, '✂️', 'Divide & Conquer and the Master Theorem',
      'Split into smaller copies of the problem, solve each, combine. The Master theorem turns the recurrence into a Big-O.',
      [C('Three steps', 'Divide the input, conquer each part recursively, combine the answers. Merge sort, quick sort, binary search, and closest pair all follow this.'),
       C('Recurrence', 'T(n) = a T(n/b) + f(n): a subproblems, each of size n/b, plus f(n) to split and combine. Merge sort: a=2, b=2, f=n.'),
       C('Recurrence tree', 'Draw the tree: level k has a^k nodes, each of size n/b^k. Add the work per level, then sum over about log_b n levels.'),
       C('Master theorem', 'Compare f(n) to n^(log_b a). If the leaves win: Theta(n^(log_b a)). If equal: multiply by log n. If f(n) wins (and is regular): Theta(f(n)).'),
       C('D&C vs DP', 'Divide and conquer subproblems are independent; DP subproblems overlap. If you see the same subproblem twice, memoise.')],
      [dc_visual(), master_visual()],
      [X('Merge sort and its recurrence', {'python': 'def merge_sort(a):                 # T(n) = 2T(n/2) + O(n)\n    if len(a) <= 1:\n        return a\n    mid = len(a) // 2\n    left = merge_sort(a[:mid])\n    right = merge_sort(a[mid:])\n    out, i, j = [], 0, 0\n    while i < len(left) and j < len(right):\n        if left[i] <= right[j]:\n            out.append(left[i]); i += 1\n        else:\n            out.append(right[j]); j += 1\n    return out + left[i:] + right[j:]',
         'java': 'static int[] mergeSort(int[] a) {\n    if (a.length <= 1) return a;\n    int mid = a.length / 2;\n    int[] l = mergeSort(java.util.Arrays.copyOfRange(a, 0, mid));\n    int[] r = mergeSort(java.util.Arrays.copyOfRange(a, mid, a.length));\n    int[] out = new int[a.length];\n    int i = 0, j = 0, k = 0;\n    while (i < l.length && j < r.length) out[k++] = l[i] <= r[j] ? l[i++] : r[j++];\n    while (i < l.length) out[k++] = l[i++];\n    while (j < r.length) out[k++] = r[j++];\n    return out;\n}',
         'cpp': 'vector<int> mergeSort(vector<int> a) {\n    if (a.size() <= 1) return a;\n    int mid = a.size() / 2;\n    vector<int> l = mergeSort(vector<int>(a.begin(), a.begin() + mid));\n    vector<int> r = mergeSort(vector<int>(a.begin() + mid, a.end()));\n    vector<int> out;\n    merge(l.begin(), l.end(), r.begin(), r.end(), back_inserter(out));\n    return out;\n}'},
         dry=[('merge sort', 'a=2, b=2, f=n: n^(log2 2) = n equals f(n) -> case 2 -> O(n log n)'), ('binary search', 'a=1, b=2, f=1: n^0 = 1 equals f -> O(log n)'), ('T(n)=4T(n/2)+n', 'n^2 beats n -> case 1 -> O(n^2)'), ('T(n)=2T(n/2)+n^2', 'f=n^2 beats n -> case 3 -> O(n^2)')])],
      ['D&C: divide, conquer, combine.', 'Master theorem: compare f(n) with n^(log_b a).', 'Recurrence tree: work per level x number of levels.', 'Independent subproblems -> D&C, overlapping -> DP.'],
      ['Applying the Master theorem when subproblems have unequal sizes.', 'Forgetting copying cost (slicing) in the combine step.'],
      {'time': 'from the recurrence (often O(n log n))', 'space': 'O(log n) stack plus buffers'})

# ---------- fast exponentiation ----------
def pow_visual():
    base, e, mod = 3, 13, 1000
    lines = ['result = 1', 'while exp > 0:', '    if exp & 1:', '        result = result * base', '    base = base * base', '    exp >>= 1', 'return result']
    result = 1; b = base; ex = e; frames = []
    frames.append({'cells': list(format(e, 'b')), 'states': {}, 'note': '3^13: 13 in binary is 1101. We square the base each step and multiply into result when the lowest bit is 1. Only 4 steps instead of 13 multiplications.', 'line': 1, 'vars': {'base': b, 'exp': ex, 'result': result}})
    bits = list(format(e, 'b'))[::-1]
    for k in range(len(bits)):
        cells = bits
        if ex & 1:
            result *= b
            note = f'Bit {k} of the exponent is 1 (exp={ex}): result = result x base = {result}.'; ln = 4
        else:
            note = f'Bit {k} of the exponent is 0 (exp={ex}): do not multiply.'; ln = 3
        frames.append({'cells': cells, 'states': istates({k: 'active'}), 'pointers': {'bit': k}, 'note': note, 'line': ln, 'vars': {'base': b, 'exp': ex, 'result': result}})
        b = b*b; ex >>= 1
        frames.append({'cells': cells, 'states': istates({k: 'done'}), 'pointers': {'bit': min(k+1, len(bits))}, 'note': f'Square the base: base = {b}. Shift the exponent right: exp = {ex}.', 'line': [5, 6], 'vars': {'base': b, 'exp': ex, 'result': result}})
    frames.append({'cells': bits, 'states': istates({i: 'found' for i in range(len(bits))}), 'note': f'3^13 = {result}. Check: {3**13}.', 'line': 7, 'vars': {'result': result}})
    return V('Fast exponentiation 3^13 by squaring (bits shown low to high)', 'array', frames, code=code(lines)), result

def topic_pow():
    v, r = pow_visual()
    return T('fast-exponentiation', SEC, '⚡', 'Fast Exponentiation (and Closest Pair)',
      'Compute x^n in O(log n) multiplications by halving the exponent. A tiny but classic divide and conquer.',
      [C('The idea', 'x^n = (x^(n/2))^2 if n is even, and x * x^(n-1) if n is odd. Each step halves n, so there are only about log2 n steps.'),
       C('Iterative bit version', 'Look at the exponent in binary. Keep squaring the base; whenever the current bit is 1, multiply the base into the result.'),
       C('Modular version', 'Take % mod after every multiplication so numbers stay small. This is how RSA and hashing compute huge powers.'),
       C('Same trick elsewhere', 'Matrix exponentiation computes Fibonacci(n) in O(log n); Python pow(x, n, mod) uses it.'),
       C('Closest pair of points', 'Another D&C: sort by x, split in half, solve each half to get best distance d, then check only points within d of the middle line, sorted by y, each against about 7 neighbours. Total O(n log n) instead of O(n^2).')],
      [v],
      [X('Power and modular power', {'python': 'def power(x, n, mod=None):\n    result = 1\n    while n > 0:\n        if n & 1:\n            result = result * x if mod is None else result * x % mod\n        x = x * x if mod is None else x * x % mod\n        n >>= 1\n    return result\n\nprint(power(3, 13))          # 1594323\nprint(power(3, 13, 1000))    # 323',
         'java': 'static long power(long x, long n, long mod) {\n    long result = 1;\n    x %= mod;\n    while (n > 0) {\n        if ((n & 1) == 1) result = result * x % mod;\n        x = x * x % mod;\n        n >>= 1;\n    }\n    return result;\n}',
         'cpp': 'long long power(long long x, long long n, long long mod) {\n    long long result = 1;\n    x %= mod;\n    while (n > 0) {\n        if (n & 1) result = result * x % mod;\n        x = x * x % mod;\n        n >>= 1;\n    }\n    return result;\n}'},
         dry=[('bit0 =1', 'result=3, base=9'), ('bit1 =0', 'result=3, base=81'), ('bit2 =1', 'result=243, base=6561'), ('bit3 =1', f'result={r}')],
         problem='Compute 3^13.')],
      ['Halve the exponent each step: O(log n) multiplications.', 'Multiply into result when the bit is 1, always square the base.', 'Apply % mod at every multiplication.'],
      ['Overflow when not reducing mod after each multiply (use long).', 'Negative exponents need an inverse first.'],
      {'time': 'O(log n)', 'space': 'O(1)'})

if __name__ == '__main__':
    write_topics('33-greedy-dc.json', [topic_intro(), topic_activity(), topic_frac(), topic_huffman(), topic_jump(), topic_dc(), topic_pow()])
