from dsa3_lib import *
SEC = 'Advanced Patterns'

# ---------------- Intervals ----------------
def merge_visual():
    iv = [[1, 3], [2, 6], [8, 10], [15, 18], [17, 20]]
    lines = ['intervals.sort()', 'merged = [intervals[0]]', 'for s, e in intervals[1:]:', '    if s <= merged[-1][1]:', '        merged[-1][1] = max(merged[-1][1], e)', '    else:', '        merged.append([s, e])']
    rows = [f'I{i+1}' for i in range(len(iv))] + ['Merged']
    bars = [{'row': f'I{i+1}', 'start': s, 'end': e, 'label': f'[{s},{e}]', 'color': 0} for i, (s, e) in enumerate(iv)]
    merged = [list(iv[0])]; frames = [{'time': 0, 'note': 'Intervals are already sorted by start. The Merged row will grow as we sweep from left to right.', 'line': [1, 2], 'vars': {'merged': str(merged)}}]
    for k, (s, e) in enumerate(iv[1:], 1):
        if s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
            note = f'[{s},{e}] starts at {s} <= current end, so they overlap. Extend the end to {merged[-1][1]}.'; ln = 5
        else:
            merged.append([s, e]); note = f'[{s},{e}] starts after the previous end: a gap. Start a new merged interval.'; ln = 7
        frames.append({'time': e, 'note': note, 'line': ln, 'vars': {'s': s, 'e': e, 'merged': str(merged)}})
    for m, (s, e) in enumerate(merged):
        bars.append({'row': 'Merged', 'start': s, 'end': e, 'label': f'[{s},{e}]', 'color': 3+m})
    return V('Merge intervals [[1,3],[2,6],[8,10],[15,18],[17,20]]', 'timeline', frames, code=code(lines), rows=rows, bars=bars, maxTime=21), merged

def topic_intervals():
    v, m = merge_visual()
    return T('intervals', SEC, '🧱', 'Interval Problems (Merge, Insert)',
      'Sort by start, sweep once, and compare each interval with the last result. Covers merge, insert, and overlap counting.',
      [C('Overlap test', 'Two intervals [a,b] and [c,d] with a <= c overlap if c <= b. After sorting by start, you only need to compare each interval with the previous result.'),
       C('Merge intervals', 'Sort by start. Keep a result list. If the new start <= last end, extend last end to max(lastEnd, newEnd). Otherwise append a new interval.'),
       C('Insert interval', 'Intervals are already sorted. Add everything that ends before the new one, merge everything that overlaps, then add the rest. One pass, no sorting.'),
       C('Counting overlap', 'For the minimum meeting rooms, split into starts and ends, sort both, and sweep: a start is +1 room, an end is -1. The max running count is the answer.'),
       C('Pitfalls to remember', 'Decide if touching intervals ([1,2],[2,3]) count as overlapping (usually yes for merge, no for rooms). Never forget to sort first.')],
      [v],
      [X('Merge and insert intervals', {'python': 'def merge(intervals):\n    intervals.sort()\n    merged = [intervals[0]]\n    for s, e in intervals[1:]:\n        if s <= merged[-1][1]:\n            merged[-1][1] = max(merged[-1][1], e)\n        else:\n            merged.append([s, e])\n    return merged\n\ndef insert(intervals, new):\n    out, i, n = [], 0, len(intervals)\n    while i < n and intervals[i][1] < new[0]:\n        out.append(intervals[i]); i += 1\n    while i < n and intervals[i][0] <= new[1]:\n        new = [min(new[0], intervals[i][0]), max(new[1], intervals[i][1])]; i += 1\n    out.append(new)\n    out.extend(intervals[i:])\n    return out',
         'java': 'static int[][] merge(int[][] iv) {\n    java.util.Arrays.sort(iv, (a, b) -> a[0] - b[0]);\n    List<int[]> res = new ArrayList<>();\n    for (int[] cur : iv) {\n        if (res.isEmpty() || cur[0] > res.get(res.size() - 1)[1]) res.add(cur);\n        else res.get(res.size() - 1)[1] = Math.max(res.get(res.size() - 1)[1], cur[1]);\n    }\n    return res.toArray(new int[0][]);\n}',
         'cpp': 'vector<vector<int>> merge(vector<vector<int>>& iv) {\n    sort(iv.begin(), iv.end());\n    vector<vector<int>> res;\n    for (auto& cur : iv) {\n        if (res.empty() || cur[0] > res.back()[1]) res.push_back(cur);\n        else res.back()[1] = max(res.back()[1], cur[1]);\n    }\n    return res;\n}'},
         dry=[('[1,3]', 'merged=[[1,3]]'), ('[2,6]', '2<=3 -> [[1,6]]'), ('[8,10]', '8>6 -> [[1,6],[8,10]]'), ('[15,18]', 'new -> [[1,6],[8,10],[15,18]]'), ('[17,20]', f'17<=18 -> {m}')])],
      ['Sort by start, then compare with the last merged interval.', 'Overlap when next.start <= last.end.', 'Insert interval is a 3-phase single pass.', 'Rooms: sweep sorted starts and ends.'],
      ['Forgetting to sort or sorting by end.', 'Using max for the end: [1,10],[2,3] must stay [1,10].'],
      {'time': 'O(n log n) for sort', 'space': 'O(n)'})

# ---------------- Monotonic stack ----------------
def mono_visual():
    t = [73, 74, 75, 71, 69, 72, 76, 73]
    n = len(t)
    lines = ['res = [0] * n; stack = []   # indices, temps decreasing', 'for i, x in enumerate(t):', '    while stack and t[stack[-1]] < x:', '        j = stack.pop()', '        res[j] = i - j', '    stack.append(i)']
    res = [0]*n; stack = []; frames = []
    def f(note, line, i, stt, extra=None):
        d = {'arrays': [{'name': 'temps', 'cells': t, 'states': istates(stt), 'pointers': {'i': i}}, {'name': 'days to wait', 'cells': list(res), 'states': {}}], 'note': note, 'line': line, 'vars': {'i': i, 'stack (indices)': str(stack)}, 'lists': [{'name': 'Stack of indices', 'items': list(stack), 'kind': 'stack'}]}
        frames.append(d)
    for i, x in enumerate(t):
        f(f'Look at day {i} with temperature {x}.', 2, i, {i: 'current'})
        while stack and t[stack[-1]] < x:
            j = stack.pop(); res[j] = i-j
            f(f'{x} is warmer than {t[j]} (day {j}). Pop day {j}: it waited {i}-{j} = {i-j} days.', 5, i, {i: 'current', j: 'found'})
        stack.append(i)
        f(f'Push day {i}. The stack now holds days that are still waiting for a warmer day (temps decreasing).', 6, i, {i: 'active'})
    f('Days left on the stack never see a warmer day, so they keep 0.', 6, n-1, {})
    return V('Daily temperatures with a monotonic stack', 'array', frames, code=code(lines)), res

def topic_mono():
    v, res = mono_visual()
    return T('monotonic-stack', SEC, '📚', 'Monotonic Stack & Queue Problems',
      'Keep a stack (or deque) in sorted order to answer "next greater/smaller" questions in O(n).',
      [C('Idea', 'A monotonic stack keeps elements in increasing or decreasing order. When a new element breaks the order, pop until it fits. Each popped element has just found its answer.'),
       C('Next greater element', 'Keep a decreasing stack of indices. When x is bigger than the top, the top has found its next greater element: x. Daily temperatures, stock span and next greater are all this.'),
       C('Why O(n)', 'Every element is pushed once and popped at most once, so total work is 2n even though there is a loop inside the loop.'),
       C('Histogram / rectangles', 'Largest rectangle in a histogram uses an increasing stack: when a shorter bar arrives, pop taller bars and compute their rectangles. Trapping rain water also has a stack form.'),
       C('Monotonic queue', 'Sliding window maximum: keep a deque of indices with decreasing values. Pop from the back while smaller than the new value, pop from the front when it leaves the window. Front is always the max.')],
      [v],
      [X('Next greater and sliding window maximum', {'python': 'from collections import deque\n\ndef daily_temperatures(t):\n    res, stack = [0] * len(t), []\n    for i, x in enumerate(t):\n        while stack and t[stack[-1]] < x:\n            j = stack.pop()\n            res[j] = i - j\n        stack.append(i)\n    return res\n\ndef max_sliding_window(nums, k):\n    dq, out = deque(), []          # indices, values decreasing\n    for i, x in enumerate(nums):\n        while dq and nums[dq[-1]] <= x:\n            dq.pop()\n        dq.append(i)\n        if dq[0] <= i - k:\n            dq.popleft()\n        if i >= k - 1:\n            out.append(nums[dq[0]])\n    return out',
         'java': 'static int[] dailyTemperatures(int[] t) {\n    int[] res = new int[t.length];\n    Deque<Integer> st = new ArrayDeque<>();\n    for (int i = 0; i < t.length; i++) {\n        while (!st.isEmpty() && t[st.peek()] < t[i]) {\n            int j = st.pop();\n            res[j] = i - j;\n        }\n        st.push(i);\n    }\n    return res;\n}',
         'cpp': 'vector<int> dailyTemperatures(vector<int>& t) {\n    vector<int> res(t.size(), 0);\n    stack<int> st;\n    for (int i = 0; i < (int)t.size(); i++) {\n        while (!st.empty() && t[st.top()] < t[i]) {\n            res[st.top()] = i - st.top();\n            st.pop();\n        }\n        st.push(i);\n    }\n    return res;\n}'},
         dry=[('i=0..2', 'stack grows: [0],[0,1]->pop 0 (1 day),[1,2]->pop 1 (1 day)... ends [2]'), ('i=3,4', 'push 3, push 4 -> [2,3,4]'), ('i=5 (72)', 'pop 4 (1 day), pop 3 (2 days), push 5 -> [2,5]'), ('i=6 (76)', 'pop 5 (1), pop 2 (4), push 6'), ('result', str(res))])],
      ['Monotonic stack answers next greater/smaller for all elements in O(n).', 'Store indices, not values, so you can compute distances.', 'Decreasing stack -> next greater; increasing stack -> next smaller.', 'Deque version solves sliding window max.'],
      ['Using < vs <= incorrectly with duplicate values.', 'Forgetting to process the leftover stack at the end (histogram).'],
      {'time': 'O(n)', 'space': 'O(n)'})

# ---------------- Fast & slow beyond lists ----------------
def dup_visual():
    nums = [1, 3, 4, 2, 2]
    lines = ['slow = fast = nums[0]', 'while True:', '    slow = nums[slow]', '    fast = nums[nums[fast]]', '    if slow == fast: break', 'slow = nums[0]', 'while slow != fast:', '    slow = nums[slow]; fast = nums[fast]', 'return slow']
    slow = fast = nums[0]; frames = []
    def f(note, line, ss, ff, stt=None):
        frames.append({'cells': nums, 'states': istates(stt or {}), 'pointers': {'slow': ss, 'fast': ff}, 'note': note, 'line': line, 'vars': {'slow': ss, 'fast': ff}})
    f(f'Treat nums as a graph: index i points to nums[i]. A duplicate value means two indexes point to the same place, creating a cycle. Both pointers start at nums[0] = {slow}.', 1, slow, fast, {slow: 'active'})
    while True:
        slow = nums[slow]; fast = nums[nums[fast]]
        f(f'slow moves 1 step to {slow}, fast moves 2 steps to {fast}.', [3, 4], slow, fast, {slow: 'active', fast: 'compare'} if slow != fast else {slow: 'found'})
        if slow == fast:
            frames[-1]['note'] += ' They meet inside the cycle.'; frames[-1]['line'] = 5; break
    slow = nums[0]
    f('Phase 2: reset slow to the start, nums[0]. Now move both one step at a time; they meet at the cycle entrance, which is the duplicate.', 6, slow, fast, {slow: 'active', fast: 'compare'})
    while slow != fast:
        slow = nums[slow]; fast = nums[fast]
        f(f'Both step once: slow={slow}, fast={fast}.', 8, slow, fast, {slow: 'active', fast: 'compare'} if slow != fast else {slow: 'found'})
    frames[-1]['note'] += f' Duplicate = {slow}.'; frames[-1]['line'] = 9
    return V('Find the duplicate in [1,3,4,2,2] (Floyd on an array)', 'array', frames, code=code(lines)), slow

def happy_visual():
    n = 19
    lines = ['def step(n): return sum(int(d)**2 for d in str(n))', 'slow, fast = n, step(n)', 'while fast != 1 and slow != fast:', '    slow = step(slow)', '    fast = step(step(fast))', 'return fast == 1']
    def step(x): return sum(int(d)**2 for d in str(x))
    slow, fast = n, step(n); frames = []; seq = [n]
    x = n
    for _ in range(8):
        x = step(x); seq.append(x)
        if x == 1: break
    frames.append({'cells': seq, 'states': istates({0: 'active', 1: 'compare'}), 'pointers': {'slow': 0, 'fast': 1}, 'note': f'Happy number 19: repeat "sum of squares of digits". The chain is {seq}. It reaches 1, so 19 is happy. Slow and fast walk along this chain.', 'line': 2, 'vars': {'slow': slow, 'fast': fast}})
    si, fi = 0, 1
    while fast != 1 and slow != fast:
        slow = step(slow); fast = step(step(fast)); si += 1; fi += 2
        frames.append({'cells': seq, 'states': istates({min(si, len(seq)-1): 'active', min(fi, len(seq)-1): 'compare'}), 'pointers': {'slow': min(si, len(seq)-1), 'fast': min(fi, len(seq)-1)}, 'note': f'slow -> {slow}, fast -> {fast}.', 'line': [4, 5], 'vars': {'slow': slow, 'fast': fast}})
    frames.append({'cells': seq, 'states': istates({len(seq)-1: 'found'}), 'pointers': {'fast': len(seq)-1}, 'note': 'fast reached 1 (a fixed point), so the number is happy. If it never reaches 1, slow meets fast inside a cycle instead.', 'line': 6, 'vars': {'fast': fast}})
    return V('Happy number 19 with fast and slow pointers', 'array', frames, code=code(lines))

def topic_fastslow():
    v1, d = dup_visual()
    return T('fast-slow-advanced', SEC, '🐢', 'Fast & Slow Pointers Beyond Linked Lists',
      'Floyd cycle detection works on any sequence defined by a "next" function: arrays as graphs, digit sums, and more.',
      [C('Any function is a list', 'If each value x has a unique next value f(x), repeatedly applying f forms a path that may end in a cycle. Fast and slow pointers detect that cycle with O(1) memory.'),
       C('Find the duplicate number', 'Array of n+1 values in 1..n. Think of index i pointing to nums[i]. Two equal values mean two arrows into one node, so there is a cycle starting at the duplicate.'),
       C('Phase 1 and 2', 'Phase 1: slow moves 1, fast moves 2 until they meet inside the cycle. Phase 2: put slow back at the start; move both 1 step; where they meet is the cycle entrance.'),
       C('Happy number', 'f(n) = sum of squares of digits. The chain either hits 1 (happy) or loops forever. Use fast/slow instead of a set to avoid memory.'),
       C('Other uses', 'Middle of a list, palindrome list, circular array loop, detect cycle in a functional graph, find the start of a cycle.')],
      [v1, happy_visual()],
      [X('Find duplicate and happy number', {'python': 'def find_duplicate(nums):\n    slow = fast = nums[0]\n    while True:\n        slow = nums[slow]\n        fast = nums[nums[fast]]\n        if slow == fast:\n            break\n    slow = nums[0]\n    while slow != fast:\n        slow = nums[slow]\n        fast = nums[fast]\n    return slow\n\ndef is_happy(n):\n    step = lambda x: sum(int(d) ** 2 for d in str(x))\n    slow, fast = n, step(n)\n    while fast != 1 and slow != fast:\n        slow = step(slow)\n        fast = step(step(fast))\n    return fast == 1',
         'java': 'static int findDuplicate(int[] nums) {\n    int slow = nums[0], fast = nums[0];\n    do {\n        slow = nums[slow];\n        fast = nums[nums[fast]];\n    } while (slow != fast);\n    slow = nums[0];\n    while (slow != fast) { slow = nums[slow]; fast = nums[fast]; }\n    return slow;\n}',
         'cpp': 'int findDuplicate(vector<int>& nums) {\n    int slow = nums[0], fast = nums[0];\n    do {\n        slow = nums[slow];\n        fast = nums[nums[fast]];\n    } while (slow != fast);\n    slow = nums[0];\n    while (slow != fast) { slow = nums[slow]; fast = nums[fast]; }\n    return slow;\n}'},
         dry=[('start', 'slow=fast=nums[0]=1'), ('step 1', 'slow=3, fast=nums[nums[1]]=nums[3]=2'), ('step 2', 'slow=2, fast=nums[nums[2]]=nums[4]=2 -> meet'), ('phase 2', f'slow=0, fast=2 -> slow=1,fast=4 -> slow=3,fast=2 -> slow=2,fast=2: duplicate {d}')])],
      ['Any "next" function can be treated as a linked list.', 'Floyd phase 1 detects a cycle, phase 2 finds its entrance.', 'O(1) memory instead of a hash set.'],
      ['Starting fast and slow at different spots in phase 2 breaks the math.', 'Requires values in range 1..n (no pointer outside the array).'],
      {'time': 'O(n)', 'space': 'O(1)'})

# ---------------- Flood fill / islands ----------------
def island_visual():
    g = [[1, 1, 0, 0, 0, 1], [1, 0, 0, 1, 0, 1], [0, 0, 1, 1, 0, 0], [0, 0, 0, 0, 0, 0], [1, 1, 0, 0, 1, 1]]
    R, C = len(g), len(g[0])
    lines = ['def dfs(r, c):', '    if out of bounds or grid[r][c] != 1: return', '    grid[r][c] = 2          # mark visited', '    dfs(r+1,c); dfs(r-1,c); dfs(r,c+1); dfs(r,c-1)', 'islands = 0', 'for r in range(R):', '    for c in range(C):', '        if grid[r][c] == 1:', '            islands += 1; dfs(r, c)']
    work = copy.deepcopy(g); done = {}; frames = []; cnt = [0]
    def snap(note, line, cur, curset):
        s = dict(done)
        for p in curset: s[p] = 'visited'
        if cur: s[cur] = 'active'
        frames.append({'grid': copy.deepcopy(g), 'states': gstates(s), 'note': note, 'line': line, 'vars': {'islands': cnt[0]}})
    snap('Count islands: groups of 1s connected up/down/left/right. We scan every cell; on an unvisited 1 we start a flood fill (DFS) and count one island.', 5, None, [])
    def island(r0, c0):
        cnt[0] += 1; cur = []
        snap(f'Cell ({r0},{c0}) is an unvisited 1: new island #{cnt[0]}. Start DFS.', 9, (r0, c0), [])
        stack = [(r0, c0)]; seen = {(r0, c0)}
        while stack:
            r, c = stack.pop(); cur.append((r, c))
            snap(f'Visit ({r},{c}) and mark it visited.', 3, (r, c), cur)
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r+dr, c+dc
                if 0 <= nr < R and 0 <= nc < C and g[nr][nc] == 1 and (nr, nc) not in seen:
                    seen.add((nr, nc)); stack.append((nr, nc))
        for p in cur: done[p] = 'done'
        snap(f'Island #{cnt[0]} is fully explored ({len(cur)} cells). It will not be counted again.', 4, None, [])
    covered = set()
    for r in range(R):
        for c in range(C):
            if g[r][c] == 1 and (r, c) not in done:
                island(r, c)
    snap(f'Scan finished: {cnt[0]} islands.', 9, None, [])
    return V('Number of islands via flood fill', 'grid', frames, code=code(lines)), cnt[0]

def topic_grid_patterns():
    v, n = island_visual()
    return T('grid-patterns', SEC, '🏝️', 'Matrix & Grid Patterns: Flood Fill, Islands',
      'Treat a grid as a graph: each cell has up to four neighbours. DFS/BFS explores connected regions.',
      [C('Grid as a graph', 'Cell (r,c) connects to (r+1,c), (r-1,c), (r,c+1), (r,c-1). Use a directions list to avoid repeating code. Diagonals add 4 more.'),
       C('Flood fill', 'From a starting cell, recolour every connected cell of the same colour. DFS (recursion or stack) or BFS (queue) both work.'),
       C('Number of islands', 'Scan all cells. When you meet a 1 that is not visited, count an island and flood fill it so all its cells are visited.'),
       C('Mark visited', 'Either change the cell value in place (grid[r][c] = 2), or keep a visited set. In-place saves memory but modifies the input.'),
       C('BFS for shortest path', 'In an unweighted grid, BFS from the start gives the shortest number of steps to every cell. Multi-source BFS (rotting oranges, walls and gates) pushes all sources first.')],
      [v],
      [X('Number of islands (DFS)', {'python': 'def num_islands(grid):\n    R, C = len(grid), len(grid[0])\n    def dfs(r, c):\n        if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != 1:\n            return\n        grid[r][c] = 2\n        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n            dfs(r + dr, c + dc)\n    count = 0\n    for r in range(R):\n        for c in range(C):\n            if grid[r][c] == 1:\n                count += 1\n                dfs(r, c)\n    return count',
         'java': 'static int numIslands(int[][] g) {\n    int count = 0;\n    for (int r = 0; r < g.length; r++)\n        for (int c = 0; c < g[0].length; c++)\n            if (g[r][c] == 1) { count++; dfs(g, r, c); }\n    return count;\n}\nstatic void dfs(int[][] g, int r, int c) {\n    if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != 1) return;\n    g[r][c] = 2;\n    dfs(g, r + 1, c); dfs(g, r - 1, c); dfs(g, r, c + 1); dfs(g, r, c - 1);\n}',
         'cpp': 'void dfs(vector<vector<int>>& g, int r, int c) {\n    if (r < 0 || c < 0 || r >= (int)g.size() || c >= (int)g[0].size() || g[r][c] != 1) return;\n    g[r][c] = 2;\n    dfs(g, r + 1, c); dfs(g, r - 1, c); dfs(g, r, c + 1); dfs(g, r, c - 1);\n}\nint numIslands(vector<vector<int>>& g) {\n    int count = 0;\n    for (int r = 0; r < (int)g.size(); r++)\n        for (int c = 0; c < (int)g[0].size(); c++)\n            if (g[r][c] == 1) { count++; dfs(g, r, c); }\n    return count;\n}'},
         dry=[('(0,0)', 'island 1: cells (0,0),(0,1),(1,0)'), ('(0,5)', 'island 2: (0,5),(1,5)'), ('(1,3)', 'island 3: (1,3),(2,3),(2,2)'), ('(4,0)', 'island 4: (4,0),(4,1)'), ('(4,4)', f'island 5: (4,4),(4,5) -> total {n}')])],
      ['Grid = implicit graph; use a directions array.', 'Mark visited to avoid infinite loops.', 'Scan + flood fill counts connected components.', 'BFS gives shortest steps in an unweighted grid.'],
      ['Forgetting bounds checks.', 'Deep recursion on huge grids (use an explicit stack or BFS).'],
      {'time': 'O(R x C)', 'space': 'O(R x C) worst-case stack'})

# ---------------- KMP ----------------
def lps_of(p):
    lps = [0]*len(p); k = 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]: k = lps[k-1]
        if p[i] == p[k]: k += 1
        lps[i] = k
    return lps

def kmp_build_visual():
    p = 'ABABCABAB'
    lines = ['lps = [0] * len(p); k = 0', 'for i in range(1, len(p)):', '    while k and p[i] != p[k]:', '        k = lps[k-1]', '    if p[i] == p[k]:', '        k += 1', '    lps[i] = k']
    lps = [0]*len(p); k = 0; frames = []
    def f(note, line, i, stt):
        frames.append({'arrays': [{'name': 'pattern', 'cells': list(p), 'states': istates(stt), 'pointers': {'i': i, 'k': k}}, {'name': 'lps', 'cells': [x if idx < max(i, 0)+ (1 if frames and False else 0) else x for idx, x in enumerate(lps)], 'states': {}}], 'note': note, 'line': line, 'vars': {'i': i, 'k': k}})
    frames.append({'arrays': [{'name': 'pattern', 'cells': list(p), 'states': {}, 'pointers': {'i': 1, 'k': 0}}, {'name': 'lps', 'cells': list(lps), 'states': {}}], 'note': 'lps[i] = length of the longest proper prefix of the pattern that is also a suffix of p[0..i]. It tells us how far we can fall back after a mismatch. lps[0] = 0.', 'line': 1, 'vars': {'i': 1, 'k': 0}})
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            old = k; k = lps[k-1]
            frames.append({'arrays': [{'name': 'pattern', 'cells': list(p), 'states': istates({i: 'mismatch', old: 'compare'}), 'pointers': {'i': i, 'k': k}}, {'name': 'lps', 'cells': list(lps), 'states': {}}], 'note': f'p[{i}]={p[i]} != p[{old}]={p[old]}: fall back k = lps[{old-1}] = {k}.', 'line': 4, 'vars': {'i': i, 'k': k}})
        if p[i] == p[k]:
            k += 1; msg = f'p[{i}]={p[i]} matches p[{k-1}]: k becomes {k}.'; stt = {i: 'match', k-1: 'match'}
        else:
            msg = f'p[{i}]={p[i]} != p[0]={p[0]}: k stays 0.'; stt = {i: 'mismatch'}
        lps[i] = k
        frames.append({'arrays': [{'name': 'pattern', 'cells': list(p), 'states': istates(stt), 'pointers': {'i': i, 'k': k}}, {'name': 'lps', 'cells': list(lps), 'states': istates({i: 'new'})}], 'note': msg + f' lps[{i}] = {k}.', 'line': 7, 'vars': {'i': i, 'k': k}})
    return V('KMP: building the prefix table (lps) for ABABCABAB', 'array', frames, code=code(lines)), lps

def kmp_search_visual():
    t = 'ABABABCABABC'; p = 'ABABC'; lps = lps_of(p)
    lines = ['j = 0', 'for i, ch in enumerate(text):', '    while j and ch != p[j]:', '        j = lps[j-1]', '    if ch == p[j]: j += 1', '    if j == len(p):', '        report match at i - j + 1; j = lps[j-1]']
    j = 0; frames = []; found = []
    def f(note, line, i, stt, pst):
        frames.append({'arrays': [{'name': 'text', 'cells': list(t), 'states': istates(stt), 'pointers': {'i': i}}, {'name': f'pattern (shifted to start {i-j if j else i})', 'cells': list(p), 'states': istates(pst), 'pointers': {'j': j}}], 'note': note, 'line': line, 'vars': {'i': i, 'j': j, 'lps': str(lps)}})
    for i, ch in enumerate(t):
        while j and ch != p[j]:
            old = j; j = lps[j-1]
            f(f'text[{i}]={ch} != p[{old}]={p[old]}. Instead of restarting, fall back j = lps[{old-1}] = {j}: we already know the last {j} letters match.', 4, i, {i: 'mismatch'}, {old: 'mismatch'})
        if ch == p[j]:
            j += 1; f(f'text[{i}]={ch} matches p[{j-1}]. j = {j}.', 5, i, {i: 'match'}, {q: 'match' for q in range(j)})
        else:
            f(f'text[{i}]={ch} != p[0]={p[0]}; j stays 0.', 5, i, {i: 'mismatch'}, {0: 'mismatch'})
        if j == len(p):
            found.append(i-j+1)
            f(f'Whole pattern matched! It starts at index {i-j+1}.', 7, i, {q: 'found' for q in range(i-j+1, i+1)}, {q: 'found' for q in range(j)})
            j = lps[j-1]
    return V('KMP search: pattern ABABC in ABABABCABABC', 'array', frames, code=code(lines)), found

def topic_kmp():
    v1, lps = kmp_build_visual(); v2, found = kmp_search_visual()
    return T('kmp', SEC, '🔍', 'KMP String Matching',
      'Find a pattern in a text in O(n + m) by never moving the text pointer backwards.',
      [C('The problem with brute force', 'Comparing the pattern at every start position is O(n x m). After a mismatch it throws away everything it learned about the text.'),
       C('Prefix table (lps)', 'lps[i] = length of the longest proper prefix of the pattern that is also a suffix ending at i. Example ABABCABAB: lps = 0 0 1 2 0 1 2 3 4.'),
       C('Using it in the search', 'On a mismatch at pattern index j, set j = lps[j-1] instead of 0. The text index i never goes back, so the scan is linear.', 'Like not rereading the pages you already know when you lose your place.'),
       C('Why O(n + m)', 'Each step either advances i, or decreases j. j can decrease only as many times as it increased, so total work is at most 2n. Building the table is O(m) the same way.'),
       C('Related', 'The same table gives the shortest repeating unit of a string, and checks if one string is a rotation of another.')],
      [v1, v2],
      [X('KMP', {'python': 'def build_lps(p):\n    lps, k = [0] * len(p), 0\n    for i in range(1, len(p)):\n        while k and p[i] != p[k]:\n            k = lps[k - 1]\n        if p[i] == p[k]:\n            k += 1\n        lps[i] = k\n    return lps\n\ndef kmp_search(text, p):\n    lps, j, res = build_lps(p), 0, []\n    for i, ch in enumerate(text):\n        while j and ch != p[j]:\n            j = lps[j - 1]\n        if ch == p[j]:\n            j += 1\n        if j == len(p):\n            res.append(i - j + 1)\n            j = lps[j - 1]\n    return res',
         'java': 'static int[] buildLps(String p) {\n    int[] lps = new int[p.length()];\n    for (int i = 1, k = 0; i < p.length(); i++) {\n        while (k > 0 && p.charAt(i) != p.charAt(k)) k = lps[k - 1];\n        if (p.charAt(i) == p.charAt(k)) k++;\n        lps[i] = k;\n    }\n    return lps;\n}\nstatic List<Integer> search(String t, String p) {\n    int[] lps = buildLps(p);\n    List<Integer> res = new ArrayList<>();\n    for (int i = 0, j = 0; i < t.length(); i++) {\n        while (j > 0 && t.charAt(i) != p.charAt(j)) j = lps[j - 1];\n        if (t.charAt(i) == p.charAt(j)) j++;\n        if (j == p.length()) { res.add(i - j + 1); j = lps[j - 1]; }\n    }\n    return res;\n}',
         'cpp': 'vector<int> buildLps(const string& p) {\n    vector<int> lps(p.size(), 0);\n    for (int i = 1, k = 0; i < (int)p.size(); i++) {\n        while (k > 0 && p[i] != p[k]) k = lps[k - 1];\n        if (p[i] == p[k]) k++;\n        lps[i] = k;\n    }\n    return lps;\n}\nvector<int> kmpSearch(const string& t, const string& p) {\n    vector<int> lps = buildLps(p), res;\n    for (int i = 0, j = 0; i < (int)t.size(); i++) {\n        while (j > 0 && t[i] != p[j]) j = lps[j - 1];\n        if (t[i] == p[j]) j++;\n        if (j == (int)p.size()) { res.push_back(i - j + 1); j = lps[j - 1]; }\n    }\n    return res;\n}'},
         dry=[('lps of ABABC', str(lps_of('ABABC'))), ('lps of ABABCABAB', str(lps)), ('search ABABC in ABABABCABABC', f'matches start at {found}')])],
      ['KMP precomputes how far to fall back on a mismatch.', 'Text pointer never moves backward: O(n + m).', 'lps = longest proper prefix that is also a suffix.'],
      ['Falling back to lps[j] instead of lps[j-1].', 'Forgetting to reset j = lps[j-1] after a full match (misses overlapping matches).'],
      {'time': 'O(n + m)', 'space': 'O(m)'})

# ---------------- Rabin-Karp ----------------
def rk_visual():
    t = '31415926'; p = '159'; base, mod = 10, 13; m = len(p)
    lines = ['hp = hash(p); ht = hash(text[:m])', 'for i in range(n - m + 1):', '    if hp == ht and text[i:i+m] == p:', '        report match at i', '    ht = (ht - val(text[i]) * high) * base + val(text[i+m])   (mod)']
    hp = int(p) % mod
    high = pow(base, m-1, mod)
    ht = int(t[:m]) % mod; frames = []
    for i in range(len(t)-m+1):
        w = t[i:i+m]
        stt = {q: 'window' for q in range(i, i+m)}
        eq = hp == ht
        if eq and w == p:
            stt = {q: 'found' for q in range(i, i+m)}; note = f'Window "{w}": hash {ht} equals pattern hash {hp}, and the letters really match. Match at index {i}!'; ln = 4
        elif eq:
            stt = {q: 'mismatch' for q in range(i, i+m)}; note = f'Window "{w}": hash {ht} equals {hp} but letters differ. A spurious hit (collision). We must compare letters to be sure.'; ln = 3
        else:
            note = f'Window "{w}": hash {ht} != pattern hash {hp}. Skip without comparing letters.'; ln = 3
        frames.append({'cells': list(t), 'states': istates(stt), 'pointers': {'start': i}, 'note': note, 'line': ln, 'vars': {'window': w, 'window hash': ht, 'pattern hash': hp}})
        if i+m < len(t):
            ht = ((ht - int(t[i])*high) * base + int(t[i+m])) % mod
            frames.append({'cells': list(t), 'states': istates({i: 'remove', i+m: 'new'}), 'pointers': {'start': i+1}, 'note': f'Roll the hash: remove "{t[i]}" from the left, shift, add "{t[i+m]}" on the right in O(1). New hash {ht}.', 'line': 5, 'vars': {'window hash': ht, 'pattern hash': hp}})
    return V('Rabin-Karp: find 159 in 31415926 (base 10, mod 13)', 'array', frames, code=code(lines)), hp

def topic_rk():
    v, hp = rk_visual()
    return T('rabin-karp', SEC, '🎲', 'Rabin-Karp Rolling Hash',
      'Compare hashes of windows instead of letters; the hash updates in O(1) as the window slides.',
      [C('Idea', 'Turn each window of length m into a number (a hash). If two hashes differ, the strings differ. If they are equal, compare letters to be sure.'),
       C('Rolling update', 'Treat the window as digits in base b: hash = s0*b^(m-1) + ... + s(m-1). To slide: subtract s0*b^(m-1), multiply by b, add the new letter. Use % mod to keep numbers small.'),
       C('Collisions', 'Different strings may share a hash (a spurious hit). That is why equal hashes are verified by direct comparison. Large random mod makes this rare.'),
       C('Complexity', 'Expected O(n + m); worst case O(n x m) if many collisions. Its real power: matching many patterns at once, or finding repeated substrings with binary search plus hashing.'),
       C('Typical uses', 'Plagiarism detection, longest duplicate substring, find repeated DNA sequences.')],
      [v],
      [X('Rabin-Karp', {'python': 'def rabin_karp(text, p, base=256, mod=1_000_000_007):\n    n, m = len(text), len(p)\n    if m > n: return []\n    high = pow(base, m - 1, mod)\n    hp = ht = 0\n    for i in range(m):\n        hp = (hp * base + ord(p[i])) % mod\n        ht = (ht * base + ord(text[i])) % mod\n    res = []\n    for i in range(n - m + 1):\n        if hp == ht and text[i:i + m] == p:\n            res.append(i)\n        if i + m < n:\n            ht = ((ht - ord(text[i]) * high) * base + ord(text[i + m])) % mod\n    return res',
         'java': 'static List<Integer> rabinKarp(String t, String p) {\n    long base = 256, mod = 1_000_000_007L;\n    int n = t.length(), m = p.length();\n    List<Integer> res = new ArrayList<>();\n    if (m > n) return res;\n    long high = 1, hp = 0, ht = 0;\n    for (int i = 0; i < m - 1; i++) high = high * base % mod;\n    for (int i = 0; i < m; i++) {\n        hp = (hp * base + p.charAt(i)) % mod;\n        ht = (ht * base + t.charAt(i)) % mod;\n    }\n    for (int i = 0; i + m <= n; i++) {\n        if (hp == ht && t.substring(i, i + m).equals(p)) res.add(i);\n        if (i + m < n)\n            ht = ((ht - t.charAt(i) * high % mod + mod) * base + t.charAt(i + m)) % mod;\n    }\n    return res;\n}'},
         dry=[('pattern 159', f'hash = 159 mod 13 = {hp}'), ('window 314', f'314 mod 13 = {314 % 13}'), ('window 141', f'141 mod 13 = {141 % 13}'), ('window 415', f'415 mod 13 = {415 % 13}'), ('window 159', f'159 mod 13 = {159 % 13}, letters match -> index 3')])],
      ['Rolling hash updates in O(1).', 'Equal hash must be verified; collisions exist.', 'Expected O(n + m), good for multi-pattern search.'],
      ['Negative values after subtraction: add mod before taking %.', 'Using a tiny mod causes many collisions.'],
      {'time': 'O(n + m) expected, O(nm) worst', 'space': 'O(1)'})

# ---------------- Z algorithm ----------------
def z_visual():
    s = 'aabxaab'; n = len(s)
    lines = ['z = [0] * n; l = r = 0', 'for i in range(1, n):', '    if i < r: z[i] = min(r - i, z[i - l])', '    while i + z[i] < n and s[z[i]] == s[i + z[i]]:', '        z[i] += 1', '    if i + z[i] > r: l, r = i, i + z[i]']
    z = [0]*n; z[0] = n; l = r = 0; frames = []
    def f(note, line, i, stt):
        frames.append({'arrays': [{'name': 's', 'cells': list(s), 'states': istates(stt), 'pointers': {'i': i, 'l': l, 'r': min(r, n)}}, {'name': 'z', 'cells': list(z), 'states': istates({i: 'new'})}], 'note': note, 'line': line, 'vars': {'i': i, 'l': l, 'r': r}})
    frames.append({'arrays': [{'name': 's', 'cells': list(s), 'states': {}, 'pointers': {}}, {'name': 'z', 'cells': list(z), 'states': {0: 'done'}}], 'note': 'z[i] = length of the longest substring starting at i that equals a prefix of s. z[0] is the whole string by convention. [l, r) is the right-most prefix match box found so far.', 'line': 1})
    for i in range(1, n):
        if i < r: z[i] = min(r-i, z[i-l]); reuse = f'Inside the box [{l},{r}): start with z = min(r-i, z[i-l]) = {z[i]}. '
        else: reuse = 'Outside any box: start from 0. '
        k0 = z[i]
        while i+z[i] < n and s[z[i]] == s[i+z[i]]: z[i] += 1
        if i+z[i] > r: l, r = i, i+z[i]; box = f' New box [{l},{r}).'
        else: box = ''
        stt = {q: 'match' for q in range(i, i+z[i])}; stt.update({q: 'compare' for q in range(z[i])})
        f(reuse + f'Extend by comparing letters: z[{i}] = {z[i]}.' + box, 4 if z[i] > k0 else 3, i, stt)
    return V('Z-array of "aabxaab"', 'array', frames, code=code(lines)), z

def topic_z():
    v, z = z_visual()
    return T('z-algorithm', SEC, '🔤', 'Z-Algorithm (Brief)',
      'Z[i] = how long the match with the string prefix is at position i. Pattern search in O(n + m).',
      [C('Definition', 'For string s, z[i] is the length of the longest substring starting at i that is also a prefix of s. For "aabxaab": z = [7,1,0,0,3,1,0].'),
       C('The box trick', 'Keep [l, r), the right-most segment that matches a prefix. For i inside the box, the answer is copied from z[i-l] (capped by r-i); only positions beyond r need new comparisons.'),
       C('Pattern search', 'Build z for pattern + "#" + text. Any position with z == len(pattern) is a match. The separator "#" must not appear in the strings.'),
       C('Compared to KMP', 'Same O(n + m) power. Z is often easier to code and to reason about; KMP builds the table of the pattern only.')],
      [v],
      [X('Z-function and search', {'python': 'def z_function(s):\n    n = len(s)\n    z = [0] * n\n    l = r = 0\n    for i in range(1, n):\n        if i < r:\n            z[i] = min(r - i, z[i - l])\n        while i + z[i] < n and s[z[i]] == s[i + z[i]]:\n            z[i] += 1\n        if i + z[i] > r:\n            l, r = i, i + z[i]\n    return z\n\ndef find_all(text, p):\n    z = z_function(p + "#" + text)\n    return [i - len(p) - 1 for i in range(len(z)) if z[i] == len(p)]',
         'cpp': 'vector<int> zFunction(const string& s) {\n    int n = s.size();\n    vector<int> z(n, 0);\n    for (int i = 1, l = 0, r = 0; i < n; i++) {\n        if (i < r) z[i] = min(r - i, z[i - l]);\n        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;\n        if (i + z[i] > r) { l = i; r = i + z[i]; }\n    }\n    return z;\n}'},
         dry=[('z array', 'z[1..6] = ' + str(z[1:])), ('find "aab" in "aabxaab"', 'string "aab#aabxaab" has z == 3 at text positions 0 and 4')])],
      ['Z-array = prefix match length at each index.', 'The [l, r) box lets us reuse earlier work: linear time.', 'Pattern search by concatenating pattern + separator + text.'],
      ['Separator character that appears in the data.', 'Setting z[0] = n affects min() only if misused; the loop starts at 1.'],
      {'time': 'O(n + m)', 'space': 'O(n + m)'})

if __name__ == '__main__':
    write_topics('34-advanced.json', [topic_intervals(), topic_mono(), topic_fastslow(), topic_grid_patterns(), topic_kmp(), topic_rk(), topic_z()])
