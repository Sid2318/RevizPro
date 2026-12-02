from dsa1_lib import *
S = 'Core Patterns'
topics = []
def D(idxs): return {i: 'done' for i in idxs}

# ---------- Two pointers ----------
l1 = ['def two_sum_sorted(a, target):', '    l, r = 0, len(a) - 1', '    while l < r:', '        s = a[l] + a[r]', '        if s == target:', '            return [l, r]', '        elif s < target:', '            l += 1', '        else:', '            r -= 1', '    return []']
tv = V('Two-sum on sorted [1, 3, 4, 6, 8, 11], target 10', 'array', l1)
a = [1, 3, 4, 6, 8, 11]; t = 10; l, r = 0, 5
tv.f('Sorted array: put one pointer at each end. The sum tells us which pointer to move.', 2, cells=a, pointers={'l': l, 'r': r}, vars={'l': l, 'r': r, 'target': t}, dry=True)
while l < r:
    s = a[l] + a[r]
    tv.f(f'sum = {a[l]} + {a[r]} = {s}.', 4, states={l: 'compare', r: 'compare'}, pointers={'l': l, 'r': r}, vars={'l': l, 'r': r, 'sum': s}, dry=True)
    if s == t:
        tv.f(f'{s} == {t}: found the pair at indices {l} and {r}.', [5, 6], states={l: 'found', r: 'found'}, pointers={'l': l, 'r': r}, out=f'[{l}, {r}]', dry=True); break
    elif s < t:
        l += 1; tv.f(f'{s} < {t}: need a bigger sum, so move l right to {l}.', [7, 8], states={}, pointers={'l': l, 'r': r}, vars={'l': l, 'r': r, 'sum': s})
    else:
        r -= 1; tv.f(f'{s} > {t}: need a smaller sum, so move r left to {r}.', [9, 10], states={}, pointers={'l': l, 'r': r}, vars={'l': l, 'r': r, 'sum': s})
l2 = ['def remove_duplicates(a):', '    slow = 1', '    for fast in range(1, len(a)):', '        if a[fast] != a[fast - 1]:', '            a[slow] = a[fast]', '            slow += 1', '    return slow']
dv = V('Remove duplicates in sorted [1, 1, 2, 2, 3, 4] (slow / fast)', 'array', l2)
a = [1, 1, 2, 2, 3, 4]; slow = 1
dv.f('slow = where the next unique value goes. fast scans every item.', 2, cells=a, states={0: 'done'}, pointers={'slow': 1}, vars={'slow': 1}, dry=True)
for fast in range(1, len(a)):
    new = a[fast] != a[fast - 1]
    dv.f(f'a[{fast}]={a[fast]} vs previous {a[fast-1]}: ' + ('different, it is new.' if new else 'same, skip it.'), 4, states=D(range(slow)) | {fast: 'compare'}, pointers={'slow': slow, 'fast': fast}, vars={'slow': slow, 'fast': fast})
    if new:
        a[slow] = a[fast]; slow += 1
        dv.f(f'Copy {a[slow-1]} to a[{slow-1}], slow becomes {slow}.', [5, 6], cells=a, states=D(range(slow)), pointers={'slow': slow, 'fast': fast}, vars={'slow': slow, 'fast': fast}, dry=True)
dv.f(f'Unique prefix has length {slow}: {a[:slow]}.', 7, states=D(range(slow)), pointers={'slow': slow}, vars={'slow': slow}, out=str(slow), dry=True)
topics.append(topic('two-pointers', S, '👉👈', 'Two Pointers',
    'Use two indices that move through the data to avoid a nested loop.',
    [('Idea', 'Instead of checking every pair with two nested loops (O(n^2)), keep two pointers and move them based on a rule. Each pointer only moves one way, so total work is O(n).', 'Two people walking toward each other along a corridor.'),
     ('Opposite ends', 'Sorted array + pair target: start l = 0 and r = n - 1. If the sum is too small move l right, if too big move r left. Also used for palindromes, container with most water, and reversing.'),
     ('Slow and fast', 'Both start at the left. fast reads every item; slow marks where to write the next kept item. Used for removing duplicates, moving zeros, and partitioning in place.'),
     ('When to think of it', 'Sorted input, pair/triple sums, in-place rewriting, or comparing from both ends. If the array is not sorted you may need to sort first (O(n log n)).')],
    [tv, dv],
    [ex('Sorted two-sum and remove duplicates', 'def two_sum_sorted(a, target):\n    l, r = 0, len(a) - 1\n    while l < r:\n        s = a[l] + a[r]\n        if s == target:\n            return [l, r]\n        elif s < target:\n            l += 1\n        else:\n            r -= 1\n    return []\n\ndef remove_duplicates(a):\n    slow = 1\n    for fast in range(1, len(a)):\n        if a[fast] != a[fast - 1]:\n            a[slow] = a[fast]\n            slow += 1\n    return slow\n\nprint(two_sum_sorted([1, 3, 4, 6, 8, 11], 10))   # [2, 3]',
        'static int[] twoSumSorted(int[] a, int target) {\n    int l = 0, r = a.length - 1;\n    while (l < r) {\n        int s = a[l] + a[r];\n        if (s == target) return new int[]{l, r};\n        else if (s < target) l++;\n        else r--;\n    }\n    return new int[]{};\n}\nstatic int removeDuplicates(int[] a) {\n    int slow = 1;\n    for (int fast = 1; fast < a.length; fast++)\n        if (a[fast] != a[fast - 1]) a[slow++] = a[fast];\n    return slow;\n}',
        'vector<int> twoSumSorted(vector<int>& a, int target) {\n    int l = 0, r = a.size() - 1;\n    while (l < r) {\n        int s = a[l] + a[r];\n        if (s == target) return {l, r};\n        else if (s < target) l++;\n        else r--;\n    }\n    return {};\n}\nint removeDuplicates(vector<int>& a) {\n    int slow = 1;\n    for (int fast = 1; fast < (int)a.size(); fast++)\n        if (a[fast] != a[fast - 1]) a[slow++] = a[fast];\n    return slow;\n}', dry=tv.dry)],
    ['Two pointers turns O(n^2) pair search into O(n) on sorted data.', 'Opposite-end and slow/fast are the two main shapes.', 'Each pointer moves in one direction only.'],
    ['Using it on unsorted data without sorting.', 'Moving the wrong pointer after comparing the sum.'],
    {'time': 'O(n)', 'space': 'O(1)', 'notes': 'plus O(n log n) if sorting is needed first'}))

# ---------- Sliding window ----------
w1 = ['def max_sum(a, k):', '    window = sum(a[:k])', '    best = window', '    for i in range(k, len(a)):', '        window += a[i] - a[i - k]', '        best = max(best, window)', '    return best']
fv = V('Fixed window: max sum of 3 consecutive in [2, 1, 5, 1, 3, 2]', 'array', w1)
a = [2, 1, 5, 1, 3, 2]; k = 3
window = sum(a[:k]); best = window
fv.f(f'Sum the first 3 items: {window}. This is our first window and best so far.', [2, 3], cells=a, states={0: 'window', 1: 'window', 2: 'window'}, vars={'window': window, 'best': best}, dry=True)
for i in range(k, len(a)):
    window += a[i] - a[i - k]; best = max(best, window)
    fv.f(f'Slide right: add a[{i}]={a[i]}, remove a[{i-k}]={a[i-k]}. window = {window}. best = {best}.', [5, 6], states={q: 'window' for q in range(i - k + 1, i + 1)} | {i: 'new', i - k: 'remove'}, pointers={'start': i - k + 1, 'end': i}, vars={'i': i, 'window': window, 'best': best}, dry=True)
fv.f(f'Done. Maximum sum of any 3 consecutive items is {best} (window [5,1,3]).', 7, vars={'best': best}, out=str(best))
w2 = ['def longest_unique(s):', '    seen = set()', '    l = best = 0', '    for r in range(len(s)):', '        while s[r] in seen:', '            seen.remove(s[l])', '            l += 1', '        seen.add(s[r])', '        best = max(best, r - l + 1)', '    return best']
vv = V('Variable window: longest substring without repeats in "abcabcbb"', 'array', w2)
s = 'abcabcbb'; cells = list(s); seen = set(); l = best = 0
def sl(): return [{'name': 'seen', 'items': sorted(seen), 'kind': 'list'}]
vv.f('Window [l..r] must contain unique characters. Grow r; shrink l when a repeat appears.', [2, 3], cells=cells, vars={'l': 0, 'best': 0}, lists=sl(), dry=True)
for r in range(len(s)):
    while s[r] in seen:
        vv.f(f"'{s[r]}' is already in the window. Remove '{s[l]}' from the left (l = {l + 1}).", [5, 6, 7], states={q: 'window' for q in range(l, r)} | {r: 'mismatch'}, pointers={'l': l, 'r': r}, vars={'l': l + 1, 'r': r, 'best': best}, lists=[{'name': 'seen', 'items': sorted(seen - {s[l]}), 'kind': 'list'}])
        seen.remove(s[l]); l += 1
    seen.add(s[r]); best = max(best, r - l + 1)
    vv.f(f"Add '{s[r]}'. Window is \"{s[l:r+1]}\" (length {r-l+1}). best = {best}.", [8, 9], states={q: 'window' for q in range(l, r + 1)}, pointers={'l': l, 'r': r}, vars={'l': l, 'r': r, 'best': best}, lists=sl(), dry=True)
vv.f(f'Done: the longest unique substring has length {best} ("abc").', 10, vars={'best': best}, out=str(best))
topics.append(topic('sliding-window', S, '🪟', 'Sliding Window',
    'Reuse work from the previous window while sliding over a contiguous range.',
    [('Idea', 'For problems about contiguous subarrays or substrings, keep a window [l..r]. When the window moves, add the new item and remove the old one instead of recomputing everything. O(n) instead of O(n*k).', 'A magnifying glass sliding along a line of text.'),
     ('Fixed size window', 'Window length k never changes. Compute the first window, then for each step: window += a[i] - a[i - k]. Used for max/avg sum of size k, anagram checks.'),
     ('Variable size window', 'Expand r every step. While the window breaks a rule (like a duplicate), shrink l. Track the best length. Each pointer moves at most n times, so O(n) total.'),
     ('Choosing it', 'Keywords: longest / shortest / maximum sum / at most k distinct, over a contiguous subarray or substring. Use a set, counter or running sum to know if the window is valid.')],
    [fv, vv],
    [ex('Max sum of k and longest unique substring', 'def max_sum(a, k):\n    window = sum(a[:k])\n    best = window\n    for i in range(k, len(a)):\n        window += a[i] - a[i - k]\n        best = max(best, window)\n    return best\n\ndef longest_unique(s):\n    seen = set()\n    l = best = 0\n    for r in range(len(s)):\n        while s[r] in seen:\n            seen.remove(s[l])\n            l += 1\n        seen.add(s[r])\n        best = max(best, r - l + 1)\n    return best\n\nprint(max_sum([2, 1, 5, 1, 3, 2], 3), longest_unique("abcabcbb"))   # 9 3',
        'static int maxSum(int[] a, int k) {\n    int window = 0;\n    for (int i = 0; i < k; i++) window += a[i];\n    int best = window;\n    for (int i = k; i < a.length; i++) {\n        window += a[i] - a[i - k];\n        best = Math.max(best, window);\n    }\n    return best;\n}\nstatic int longestUnique(String s) {\n    Set<Character> seen = new HashSet<>();\n    int l = 0, best = 0;\n    for (int r = 0; r < s.length(); r++) {\n        while (seen.contains(s.charAt(r))) seen.remove(s.charAt(l++));\n        seen.add(s.charAt(r));\n        best = Math.max(best, r - l + 1);\n    }\n    return best;\n}',
        'int maxSum(vector<int>& a, int k) {\n    int window = 0;\n    for (int i = 0; i < k; i++) window += a[i];\n    int best = window;\n    for (int i = k; i < (int)a.size(); i++) {\n        window += a[i] - a[i - k];\n        best = max(best, window);\n    }\n    return best;\n}\nint longestUnique(string s) {\n    unordered_set<char> seen;\n    int l = 0, best = 0;\n    for (int r = 0; r < (int)s.size(); r++) {\n        while (seen.count(s[r])) seen.erase(s[l++]);\n        seen.insert(s[r]);\n        best = max(best, r - l + 1);\n    }\n    return best;\n}', dry=pick(vv.dry, 8))],
    ['Contiguous range + best length/sum -> sliding window.', 'Fixed: add new, drop old. Variable: grow right, shrink left on violation.', 'O(n) because each pointer only moves forward.'],
    ['Shrinking with if instead of while.', 'Forgetting to update state (set/count) when l moves.', 'Negative numbers break "shrink when sum too large" logic.'],
    {'time': 'O(n)', 'space': 'O(1) fixed, O(k) set for variable', 'notes': 'each index enters and leaves the window once'}))

# ---------- Prefix sum ----------
p1 = ['prefix = [0]', 'for x in a:', '    prefix.append(prefix[-1] + x)', 'def range_sum(l, r):', '    return prefix[r + 1] - prefix[l]']
pv = V('Prefix sums of [3, 1, 4, 2, 5] and the query sum(1..3)', 'array', p1)
a = [3, 1, 4, 2, 5]; pre = [0]
def A(ast=None, pst=None, ap=None, pp=None):
    return [{'name': 'a', 'cells': a, 'states': ast or {}, 'pointers': ap or {}}, {'name': 'prefix', 'cells': pre + ['?'] * (6 - len(pre)), 'states': pst or {}, 'pointers': pp or {}}]
pv.f('prefix[i] = sum of the first i items. prefix[0] = 0 (empty sum).', 1, arrays=A(pst={0: 'done'}))
for i, x in enumerate(a):
    pre.append(pre[-1] + x)
    pv.f(f'prefix[{i+1}] = prefix[{i}] + a[{i}] = {pre[i]} + {x} = {pre[-1]}.', 3, arrays=A({i: 'active'}, {i + 1: 'new', i: 'compare'}), vars={'x': x})
pv.f('Query sum of a[1..3] = 1 + 4 + 2. Use prefix[r+1] - prefix[l] = prefix[4] - prefix[1].', [4, 5], arrays=A({1: 'window', 2: 'window', 3: 'window'}, {4: 'found', 1: 'compare'}), vars={'l': 1, 'r': 3})
pv.f(f'{pre[4]} - {pre[1]} = {pre[4]-pre[1]}. Each query now costs O(1) after O(n) preprocessing.', 5, arrays=A({1: 'found', 2: 'found', 3: 'found'}, {4: 'found', 1: 'compare'}), out=str(pre[4] - pre[1]))

p2 = ['def subarray_sum(a, k):', '    count, total = 0, 0', '    seen = {0: 1}', '    for x in a:', '        total += x', '        count += seen.get(total - k, 0)', '        seen[total] = seen.get(total, 0) + 1', '    return count']
sv = V('Subarrays with sum k=3 in [1, 2, 1, 2, 1] using a hashmap', 'array', p2)
a = [1, 2, 1, 2, 1]; k = 3; count = total = 0; seen = {0: 1}
def mp(): return [{'name': 'seen (sum:count)', 'items': [f'{x}:{y}' for x, y in sorted(seen.items())], 'kind': 'list'}]
sv.f('Idea: if prefix sum now is total and (total - k) was seen before, the items between sum to k.', [2, 3], cells=a, vars={'count': 0, 'total': 0}, lists=mp(), dry=True)
for i, x in enumerate(a):
    total += x
    add = seen.get(total - k, 0); count += add
    sv.f(f'total = {total}. Need earlier prefix {total - k}: seen {add} time(s). count = {count}.', [5, 6], states=D(range(i)) | {i: 'active'}, pointers={'i': i}, vars={'x': x, 'total': total, 'total-k': total - k, 'count': count}, lists=mp(), dry=True)
    seen[total] = seen.get(total, 0) + 1
    sv.f(f'Record prefix sum {total} in the map.', 7, states=D(range(i)) | {i: 'active'}, pointers={'i': i}, vars={'total': total, 'count': count}, lists=mp())
sv.f(f'Answer: {count} subarrays sum to 3 ([1,2], [2,1], [1,2], [2,1]).', 8, vars={'count': count}, out=str(count), dry=True)
topics.append(topic('prefix-sum', S, '➕', 'Prefix Sum',
    'Precompute running totals so any range sum is one subtraction.',
    [('Idea', 'Build prefix[i] = a[0] + ... + a[i-1]. Then sum(l..r) = prefix[r+1] - prefix[l]. Preprocessing is O(n); every query is O(1).', 'A running odometer: distance between two points is the difference of two readings.'),
     ('Why the extra 0', 'Starting prefix with 0 makes ranges that start at index 0 work without special cases: sum(0..r) = prefix[r+1] - prefix[0].'),
     ('Prefix sum + hashmap', 'Subarray sum equals k: a subarray (j..i] sums to k when prefix[i] - prefix[j] = k. While scanning, store how often each prefix sum occurred, and look up total - k. This handles negative numbers too and is O(n).'),
     ('Variations', '2D prefix sums for rectangle sums, difference arrays for range updates, prefix XOR, prefix counts of a character.')],
    [pv, sv],
    [ex('Range sum queries and subarray sum equals k', 'def build(a):\n    prefix = [0]\n    for x in a:\n        prefix.append(prefix[-1] + x)\n    return prefix\n\ndef range_sum(prefix, l, r):\n    return prefix[r + 1] - prefix[l]\n\ndef subarray_sum(a, k):\n    count, total = 0, 0\n    seen = {0: 1}\n    for x in a:\n        total += x\n        count += seen.get(total - k, 0)\n        seen[total] = seen.get(total, 0) + 1\n    return count\n\np = build([3, 1, 4, 2, 5])\nprint(range_sum(p, 1, 3))                 # 7\nprint(subarray_sum([1, 2, 1, 2, 1], 3))   # 4',
        'static int subarraySum(int[] a, int k) {\n    Map<Integer, Integer> seen = new HashMap<>();\n    seen.put(0, 1);\n    int count = 0, total = 0;\n    for (int x : a) {\n        total += x;\n        count += seen.getOrDefault(total - k, 0);\n        seen.merge(total, 1, Integer::sum);\n    }\n    return count;\n}\n// prefix: long[] p = new long[n + 1]; p[i+1] = p[i] + a[i]; sum(l..r) = p[r+1] - p[l]',
        'int subarraySum(vector<int>& a, int k) {\n    unordered_map<int, int> seen;\n    seen[0] = 1;\n    int count = 0, total = 0;\n    for (int x : a) {\n        total += x;\n        if (seen.count(total - k)) count += seen[total - k];\n        seen[total]++;\n    }\n    return count;\n}\n// prefix: vector<long long> p(n + 1); p[i+1] = p[i] + a[i];', dry=sv.dry)],
    ['sum(l..r) = prefix[r+1] - prefix[l].', 'Prefix sums + hashmap count subarrays with a given sum, even with negatives.', 'O(n) build, O(1) per query.'],
    ['Forgetting to seed the map with {0: 1}.', 'Off-by-one between prefix index and array index.', 'Updating the map before looking up total - k (matters when k = 0).'],
    {'time': 'O(n) build, O(1) query', 'space': 'O(n)', 'notes': 'hashmap version O(n) time, O(n) space'}))

# ---------- Kadane ----------
k1 = ['def max_subarray(a):', '    cur = best = a[0]', '    for i in range(1, len(a)):', '        cur = max(a[i], cur + a[i])', '        best = max(best, cur)', '    return best']
kv = V("Kadane on [-2, 1, -3, 4, -1, 2, 1, -5, 4]", 'array', k1)
a = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
cur = best = a[0]; s = 0; bs, be = 0, 0
kv.f('cur = best sum of a subarray ENDING here. Start with the first item.', 2, cells=a, states={0: 'window'}, pointers={'i': 0}, vars={'cur': cur, 'best': best}, dry=True)
for i in range(1, len(a)):
    if a[i] > cur + a[i]: s = i; cur = a[i]; msg = f'cur + a[i] = {cur_prev_msg if False else ""}'
    else: cur += a[i]
    pass
# redo cleanly with message building
kv.frames = kv.frames[:1]; kv.dry = kv.dry[:1]
cur = best = a[0]; s = 0; bs, be = 0, 0
for i in range(1, len(a)):
    ext = cur + a[i]
    if a[i] > ext:
        cur = a[i]; s = i; msg = f'Extending ({ext}) is worse than starting fresh ({a[i]}). Restart the window at {i}. cur = {cur}.'
    else:
        cur = ext; msg = f'Extend: cur = {cur - a[i]} + {a[i]} = {cur}.'
    if cur > best: best = cur; bs, be = s, i; msg += f' New best = {best}.'
    kv.f(msg, [4, 5], states={q: 'window' for q in range(s, i + 1)} | {q: 'found' for q in range(bs, be + 1) if q <= i and not (s <= q <= i)}, pointers={'i': i}, vars={'i': i, 'cur': cur, 'best': best}, dry=True)
kv.f(f'Maximum subarray sum = {best}, from index {bs} to {be}: {a[bs:be+1]}.', 6, states={q: 'found' for q in range(bs, be + 1)}, vars={'best': best}, out=str(best), dry=True)
topics.append(topic('kadane', S, '📈', "Kadane's Algorithm",
    'Find the maximum sum contiguous subarray in one pass.',
    [('The question', 'Given numbers (some negative), find the contiguous block with the largest sum. Brute force checks all O(n^2) blocks; Kadane does it in O(n).'),
     ('Key decision', 'At each item decide: extend the previous subarray, or start fresh here. cur = max(a[i], cur + a[i]). If the running sum became negative it can only hurt, so drop it.', 'Dropping a debt-ridden partner and starting a new business.'),
     ('Track the best', 'best = max(best, cur) after each item. To also return the indices, remember where the current run started and update the best range when best improves.'),
     ('All-negative arrays', 'Initialize cur = best = a[0] (not 0) so an all-negative array returns its largest (least negative) element. This is the classic bug.')],
    [kv],
    [ex("Kadane's algorithm", 'def max_subarray(a):\n    cur = best = a[0]\n    for i in range(1, len(a)):\n        cur = max(a[i], cur + a[i])\n        best = max(best, cur)\n    return best\n\nprint(max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]))   # 6',
        'static int maxSubarray(int[] a) {\n    int cur = a[0], best = a[0];\n    for (int i = 1; i < a.length; i++) {\n        cur = Math.max(a[i], cur + a[i]);\n        best = Math.max(best, cur);\n    }\n    return best;\n}',
        'int maxSubarray(vector<int>& a) {\n    int cur = a[0], best = a[0];\n    for (int i = 1; i < (int)a.size(); i++) {\n        cur = max(a[i], cur + a[i]);\n        best = max(best, cur);\n    }\n    return best;\n}', dry=pick(kv.dry, 8))],
    ['cur = best sum ending at i; best = overall.', 'Extend or restart: cur = max(a[i], cur + a[i]).', 'O(n) time, O(1) space.'],
    ['Initializing best = 0 fails on all-negative input.', 'Confusing subarray (contiguous) with subsequence.'],
    {'time': 'O(n)', 'space': 'O(1)', 'notes': 'a simple dynamic programming idea'}))

# ---------- Backtracking ----------
b1 = ['def subsets(nums):', '    res, path = [], []', '    def dfs(start):', '        res.append(path[:])', '        for i in range(start, len(nums)):', '            path.append(nums[i])', '            dfs(i + 1)', '            path.pop()', '    dfs(0)', '    return res']
bv = V('Subsets of [1, 2, 3]: choose, explore, un-choose', 'array', b1)
nums = [1, 2, 3]; res = []; path = []; idxs = []
def L(): return [{'name': 'path', 'items': list(path), 'kind': 'list'}, {'name': 'result', 'items': [str(x) for x in res], 'kind': 'list'}]
def dfs(start):
    res.append(list(path))
    bv.f(f'Record the current path {path} as a subset. Total subsets so far: {len(res)}.', 4, cells=nums, states={q: 'active' for q in idxs}, vars={'start': start}, lists=L())
    for i in range(start, 3):
        path.append(nums[i]); idxs.append(i)
        dfs(i + 1)
        path.pop(); idxs.pop()
        bv.f(f'Backtrack: remove {nums[i]} so the path is {path}, then try the next choice.', 8, cells=nums, states={q: 'active' for q in idxs}, vars={'i': i}, lists=L())
bv.f('Start with an empty path. Every node of the decision tree is one subset.', 2, cells=nums, lists=L(), dry=False)
dfs(0)
bv.f('All 2^3 = 8 subsets found.', 10, lists=L(), out=str(len(res)))
b2 = ['def permute(nums):', '    res, path, used = [], [], [False] * len(nums)', '    def dfs():', '        if len(path) == len(nums):', '            res.append(path[:])', '            return', '        for i in range(len(nums)):', '            if used[i]: continue', '            used[i] = True', '            path.append(nums[i])', '            dfs()', '            path.pop()', '            used[i] = False', '    dfs()', '    return res']
pv = V('Permutations of [1, 2, 3]', 'array', b2)
res = []; path = []; used = [False] * 3
def L2(): return [{'name': 'path', 'items': list(path), 'kind': 'list'}, {'name': 'result', 'items': [''.join(map(str, x)) for x in res], 'kind': 'list'}]
def dfs2():
    if len(path) == 3:
        res.append(list(path))
        pv.f(f'Path is full: save permutation {path}.', [4, 5], cells=nums, states={q: 'found' for q in range(3) if used[q]}, lists=L2())
        return
    for i in range(3):
        if used[i]: continue
        used[i] = True; path.append(nums[i])
        pv.f(f'Choose {nums[i]}. Path = {path}.', [9, 10], cells=nums, states={q: 'active' for q in range(3) if used[q]}, vars={'i': i}, lists=L2())
        dfs2()
        path.pop(); used[i] = False
pv.f('Each position picks any unused number. used[] marks numbers already in the path.', 2, cells=nums, lists=L2())
dfs2()
pv.f('All 3! = 6 permutations generated. Backtracking undid each choice to try the next.', 15, lists=L2(), out=str(len(res)))
b3 = ['def solve(row):', '    if row == n:', '        return True', '    for col in range(n):', '        if safe(row, col):', '            board[row] = col', '            if solve(row + 1): return True', '            board[row] = -1', '    return False']
qv = V('4-Queens: place one queen per row, backtrack on dead ends', 'grid', b3, rowLabels=['r0', 'r1', 'r2', 'r3'], colLabels=['c0', 'c1', 'c2', 'c3'])
n = 4; board = [-1] * 4
def grid(): return [['Q' if board[r] == c else '' for c in range(n)] for r in range(n)]
def qst(extra=None):
    st = {f'{r},{board[r]}': 'active' for r in range(n) if board[r] >= 0}
    if extra: st.update(extra)
    return st
def safe(r, c): return all(board[q] != c and abs(board[q] - c) != r - q for q in range(r))
done = [False]
def solve(row):
    if row == n:
        qv.f('All 4 queens placed with no attacks. Solution found!', 3, grid=grid(), states={f'{r},{board[r]}': 'found' for r in range(n)}, vars={'board': list(board)})
        return True
    for col in range(n):
        if safe(row, col):
            board[row] = col
            qv.f(f'Row {row}, col {col} is safe (no queen in same column or diagonal). Place a queen.', [5, 6], grid=grid(), states=qst({f'{row},{col}': 'new'}), vars={'row': row, 'col': col})
            if solve(row + 1): return True
            board[row] = -1
            qv.f(f'Dead end below. Remove the queen from row {row}, col {col} and try the next column.', 8, grid=grid(), states=qst({f'{row},{col}': 'remove'}), vars={'row': row, 'col': col})
        elif col == n - 1 and not any(safe(row, q) for q in range(col + 1)) or False:
            pass
    if not any(safe(row, c) for c in range(n)):
        qv.f(f'Row {row}: every column is attacked. Return False and backtrack to the previous row.', [4, 5, 9], grid=grid(), states=qst({f'{row},{c}': 'error' for c in range(n)}), vars={'row': row})
    return False
qv.f('Empty 4x4 board. Place queens row by row; no two may share a column or diagonal.', 1, grid=grid(), vars={'n': 4})
solve(0)
topics.append(topic('backtracking', S, '🧩', 'Backtracking',
    'Build a solution step by step; undo a choice when it leads nowhere.',
    [('Choose, explore, un-choose', 'Backtracking explores a tree of decisions with recursion. Make a choice (append), recurse on the rest, then undo the choice (pop) so the next option starts clean. It is brute force with pruning.', 'Walking a maze and retreating from dead ends.'),
     ('Subsets and permutations', 'Subsets: at each step decide which later item to add; record the path at every node (2^n results). Permutations: each position may use any unused item (n! results), tracked with a used[] array.'),
     ('Pruning', 'Stop exploring a branch as soon as it cannot work. N-Queens checks column and diagonal conflicts before placing, so most of the board is never explored.'),
     ('Cost', 'Subsets O(n * 2^n), permutations O(n * n!), N-Queens roughly O(n!) but much less with pruning. Space is the recursion depth O(n) plus the output.'),
     ('Template', 'def dfs(state): if complete: save; for choice in options: if valid: apply; dfs(next); undo.')],
    [bv, pv, qv],
    [ex('Subsets and N-Queens', 'def subsets(nums):\n    res, path = [], []\n    def dfs(start):\n        res.append(path[:])\n        for i in range(start, len(nums)):\n            path.append(nums[i])\n            dfs(i + 1)\n            path.pop()\n    dfs(0)\n    return res\n\ndef n_queens(n):\n    board = [-1] * n          # board[row] = column of the queen\n    def safe(r, c):\n        return all(board[q] != c and abs(board[q] - c) != r - q for q in range(r))\n    def solve(row):\n        if row == n: return True\n        for col in range(n):\n            if safe(row, col):\n                board[row] = col\n                if solve(row + 1): return True\n                board[row] = -1\n        return False\n    return board if solve(0) else None\n\nprint(subsets([1, 2, 3]))\nprint(n_queens(4))   # [1, 3, 0, 2]',
        'static void dfs(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {\n    res.add(new ArrayList<>(path));\n    for (int i = start; i < nums.length; i++) {\n        path.add(nums[i]);\n        dfs(nums, i + 1, path, res);\n        path.remove(path.size() - 1);\n    }\n}\nstatic boolean safe(int[] b, int r, int c) {\n    for (int q = 0; q < r; q++)\n        if (b[q] == c || Math.abs(b[q] - c) == r - q) return false;\n    return true;\n}\nstatic boolean solve(int[] b, int row) {\n    if (row == b.length) return true;\n    for (int col = 0; col < b.length; col++) {\n        if (safe(b, row, col)) {\n            b[row] = col;\n            if (solve(b, row + 1)) return true;\n            b[row] = -1;\n        }\n    }\n    return false;\n}',
        'void dfs(vector<int>& nums, int start, vector<int>& path, vector<vector<int>>& res) {\n    res.push_back(path);\n    for (int i = start; i < (int)nums.size(); i++) {\n        path.push_back(nums[i]);\n        dfs(nums, i + 1, path, res);\n        path.pop_back();\n    }\n}\nbool safe(vector<int>& b, int r, int c) {\n    for (int q = 0; q < r; q++)\n        if (b[q] == c || abs(b[q] - c) == r - q) return false;\n    return true;\n}\nbool solve(vector<int>& b, int row) {\n    if (row == (int)b.size()) return true;\n    for (int col = 0; col < (int)b.size(); col++) {\n        if (safe(b, row, col)) {\n            b[row] = col;\n            if (solve(b, row + 1)) return true;\n            b[row] = -1;\n        }\n    }\n    return false;\n}',
        dry=[{'step': 'subsets([1,2,3])', 'state': '[], [1], [1,2], [1,2,3], [1,3], [2], [2,3], [3]'}, {'step': 'n_queens(4) row 0', 'state': 'col 0 placed -> row 1 col 2 -> row 2 dead end -> backtrack'}, {'step': 'final board', 'state': '[1, 3, 0, 2]: queens at (0,1) (1,3) (2,0) (3,2)'}])],
    ['Choose, explore, un-choose.', 'Prune invalid branches early.', 'Subsets = 2^n, permutations = n!.'],
    ['Forgetting to undo (pop / used[i] = False).', 'Appending path without copying (use path[:]).', 'Duplicates in input need sorting and skipping equal siblings.'],
    {'time': 'subsets O(n*2^n), permutations O(n*n!)', 'space': 'O(n) recursion depth', 'notes': 'pruning cuts the search drastically'}))

# ---------- Bit manipulation ----------
def bits(x, w=4): return list(format(x, f'0{w}b'))
c1 = ['a, b = 5, 3', 'a & b   # AND: 1 only if both bits are 1', 'a | b   # OR: 1 if either bit is 1', 'a ^ b   # XOR: 1 if bits differ', '~a      # NOT (flip every bit)', 'a << 1  # shift left = multiply by 2']
ov = V('Bitwise operators on 5 (0101) and 3 (0011)', 'array', c1)
def ar(res=None, name='result', rst=None):
    arrs = [{'name': 'a=5', 'cells': bits(5)}, {'name': 'b=3', 'cells': bits(3)}]
    if res is not None: arrs.append({'name': name, 'cells': res, 'states': rst or {}})
    return arrs
ov.f('Write both numbers in binary, 4 bits each. Operators work on every bit position independently.', 1, arrays=ar())
for ln_, name, fn, msg in [(2, 'a & b', lambda x, y: x & y, 'AND keeps a 1 only where both have 1. 0101 & 0011 = 0001 = 1.'),
                           (3, 'a | b', lambda x, y: x | y, 'OR gives 1 where either has 1. 0101 | 0011 = 0111 = 7.'),
                           (4, 'a ^ b', lambda x, y: x ^ y, 'XOR gives 1 where the bits differ. 0101 ^ 0011 = 0110 = 6. Note x ^ x = 0.')]:
    r = fn(5, 3)
    ov.f(msg, ln_, arrays=ar(bits(r), name, {i: 'found' for i, ch in enumerate(bits(r)) if ch == '1'}), out=f'{name} = {r}')
ov.f('Shift left by 1 moves every bit left: 0101 -> 1010. That multiplies by 2 (5 -> 10). Shift right divides by 2.', 6, arrays=ar(bits(5 << 1), 'a << 1', {i: 'new' for i in range(4)}), out='10')
c2 = ['def count_bits(n):', '    count = 0', '    while n:', '        n &= n - 1', '        count += 1', '    return count']
kv2 = V('Count set bits of 13 (1101) with n & (n - 1)', 'array', c2)
n = 13; count = 0
def kar(n, nm1=None, res=None):
    arrs = [{'name': 'n', 'cells': bits(n), 'states': {i: 'active' for i, ch in enumerate(bits(n)) if ch == '1'}}]
    if nm1 is not None: arrs.append({'name': 'n-1', 'cells': bits(nm1)})
    if res is not None: arrs.append({'name': 'n & (n-1)', 'cells': bits(res), 'states': {i: 'new' for i, ch in enumerate(bits(res)) if ch == '1'}})
    return arrs
kv2.f('n = 13 = 1101. n & (n-1) clears the lowest set bit. Count how many times until n is 0.', 2, arrays=kar(n), vars={'n': n, 'count': 0})
while n:
    r = n & (n - 1)
    kv2.f(f'n-1 = {n-1} flips the lowest 1 and the zeros after it. n & (n-1) = {r} ({format(r, "04b")}).', 4, arrays=kar(n, n - 1, r), vars={'n': n, 'count': count})
    n = r; count += 1
    kv2.f(f'count = {count}. n is now {n}.', 5, arrays=kar(n), vars={'n': n, 'count': count})
kv2.f('n is 0: 13 has 3 set bits. The loop ran once per set bit, not once per bit.', 6, arrays=kar(0), vars={'count': count}, out=str(count))
c3 = ['def single_number(nums):', '    x = 0', '    for v in nums:', '        x ^= v', '    return x']
sn = V('Single number: XOR cancels pairs in [4, 1, 2, 1, 2]', 'array', c3)
nums = [4, 1, 2, 1, 2]; x = 0
def sar(i=None, x=0): return [{'name': 'nums', 'cells': nums, 'states': ({i: 'active'} if i is not None else {}), 'pointers': ({'v': i} if i is not None else {})}, {'name': f'x (={x})', 'cells': bits(x, 3), 'states': {j: 'found' for j, ch in enumerate(bits(x, 3)) if ch == '1'}}]
sn.f('x starts at 0 (000). XOR with a number twice gives back the original, so pairs cancel.', 2, arrays=sar(), vars={'x': 0})
for i, v in enumerate(nums):
    x ^= v
    sn.f(f'x ^= {v} ({format(v, "03b")}) gives {format(x, "03b")} = {x}.', 4, arrays=sar(i, x), vars={'v': v, 'x': x}, dry=True)
sn.f(f'Every paired number cancelled itself. The single number is {x}.', 5, arrays=sar(None, x), vars={'x': x}, out=str(x))
topics.append(topic('bit-manipulation', S, '🔣', 'Bit Manipulation',
    'Work directly on the binary digits of numbers for fast, memory-free tricks.',
    [('Operators', 'AND (&) is 1 only if both bits are 1. OR (|) is 1 if either is 1. XOR (^) is 1 if bits differ. NOT (~) flips all bits. << k multiplies by 2^k, >> k divides by 2^k.'),
     ('XOR facts', 'x ^ x = 0, x ^ 0 = x, and XOR is order-independent. So XOR of a list where every number appears twice except one leaves the single one. Also swaps two numbers without a temp.'),
     ('Handy tricks', 'Check bit i: (n >> i) & 1. Set bit i: n | (1 << i). Clear: n & ~(1 << i). Toggle: n ^ (1 << i). Odd test: n & 1. Power of two: n > 0 and n & (n - 1) == 0. Clear lowest set bit: n & (n - 1). Lowest set bit: n & -n.'),
     ('Count set bits', 'Kernighan: each n &= n - 1 removes exactly one 1-bit, so the loop runs once per set bit. Python also has bin(n).count("1") or n.bit_count().'),
     ('Bitmasks', 'An int can represent a set of up to 32 or 64 items (one bit per item). Loop mask from 0 to 2^n - 1 to enumerate all subsets in O(2^n).')],
    [ov, kv2, sn],
    [ex('Bit tricks', 'def is_power_of_two(n):\n    return n > 0 and (n & (n - 1)) == 0\n\ndef count_bits(n):\n    count = 0\n    while n:\n        n &= n - 1\n        count += 1\n    return count\n\ndef single_number(nums):\n    x = 0\n    for v in nums:\n        x ^= v\n    return x\n\nprint(is_power_of_two(16), is_power_of_two(18))   # True False\nprint(count_bits(13))                              # 3\nprint(single_number([4, 1, 2, 1, 2]))              # 4',
        'static boolean isPowerOfTwo(int n) { return n > 0 && (n & (n - 1)) == 0; }\nstatic int countBits(int n) {\n    int count = 0;\n    while (n != 0) { n &= n - 1; count++; }   // or Integer.bitCount(n)\n    return count;\n}\nstatic int singleNumber(int[] nums) {\n    int x = 0;\n    for (int v : nums) x ^= v;\n    return x;\n}',
        'bool isPowerOfTwo(int n) { return n > 0 && (n & (n - 1)) == 0; }\nint countBits(unsigned n) {\n    int count = 0;\n    while (n) { n &= n - 1; count++; }       // or __builtin_popcount(n)\n    return count;\n}\nint singleNumber(vector<int>& nums) {\n    int x = 0;\n    for (int v : nums) x ^= v;\n    return x;\n}',
        dry=sn.dry)],
    ['n & (n - 1) clears the lowest set bit: power of two test and bit counting.', 'XOR cancels equal pairs: single number in O(n) time and O(1) space.', 'Shifts multiply or divide by powers of two.'],
    ['Operator precedence: write (n & 1) == 0 with parentheses.', 'Right shift of negative numbers (arithmetic vs logical) differs by language.', 'Overflow when shifting 1 << 31 in int.'],
    {'time': 'O(1) per operation; O(bits) loops', 'space': 'O(1)', 'notes': 'Kernighan loop runs once per set bit'}))
write('topics/13-patterns.json', topics)
