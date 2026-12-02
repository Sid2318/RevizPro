from math import ceil
from dsa1_lib import *
S = 'Searching'
topics = []
def D(idxs): return {i: 'done' for i in idxs}

# ---- Linear + Binary ----
ll = ['def linear_search(a, target):', '    for i in range(len(a)):', '        if a[i] == target:', '            return i', '    return -1']
lv = V('Linear search for 9 in [8, 3, 5, 9, 2, 7]', 'array', ll)
a = [8, 3, 5, 9, 2, 7]; t = 9
lv.f('Look for 9 by checking items one by one from the left.', 1, cells=a, vars={'target': t}, dry=True)
for i in range(len(a)):
    hit = a[i] == t
    lv.f(f'Is a[{i}] = {a[i]} equal to {t}? {"Yes, found it!" if hit else "No, move on."}', [2, 3, 4] if hit else 3, states={i: 'found' if hit else 'compare'} | D(range(i)), pointers={'i': i}, vars={'i': i, 'target': t}, dry=True)
    if hit: break
lb = ['def binary_search(a, target):', '    lo, hi = 0, len(a) - 1', '    while lo <= hi:', '        mid = (lo + hi) // 2', '        if a[mid] == target:', '            return mid', '        elif a[mid] < target:', '            lo = mid + 1', '        else:', '            hi = mid - 1', '    return -1']
def bs_visual(a, t, title):
    v = V(title, 'array', lb)
    lo, hi = 0, len(a) - 1
    def dimst(lo, hi): return {i: 'dim' for i in range(len(a)) if i < lo or i > hi}
    v.f(f'Sorted array, target {t}. Search window is the whole array.', 2, cells=a, pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi, 'target': t}, dry=True)
    while lo <= hi:
        mid = (lo + hi) // 2
        v.f(f'mid = ({lo} + {hi}) // 2 = {mid}. Look at a[{mid}] = {a[mid]}.', [3, 4], states=dimst(lo, hi) | {mid: 'compare'}, pointers={'lo': lo, 'mid': mid, 'hi': hi}, vars={'lo': lo, 'mid': mid, 'hi': hi}, dry=True)
        if a[mid] == t:
            v.f(f'a[{mid}] == {t}. Found at index {mid}.', [5, 6], states=dimst(lo, hi) | {mid: 'found'}, pointers={'mid': mid}, vars={'mid': mid}, out=f'index {mid}', dry=True); return v
        elif a[mid] < t:
            lo = mid + 1
            v.f(f'{a[mid]} < {t}: the target must be on the right. Discard the left half: lo = {lo}.', [7, 8], states=dimst(lo, hi), pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi}, dry=True)
        else:
            hi = mid - 1
            v.f(f'{a[mid]} > {t}: the target must be on the left. Discard the right half: hi = {hi}.', [9, 10], states=dimst(lo, hi), pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi}, dry=True)
    v.f('lo > hi: window empty, target is not in the array. Return -1.', 11, states={i: 'dim' for i in range(len(a))}, out='-1', dry=True)
    return v
bv = bs_visual([2, 5, 8, 12, 16, 23, 38, 56, 72, 91], 23, 'Binary search for 23')
bv2 = bs_visual([1, 3, 5, 7, 9, 11], 6, 'Binary search for a missing value (6)')
topics.append(topic('linear-binary-search', S, '🔍', 'Linear & Binary Search',
    'Linear search checks everything; binary search halves a sorted array each step.',
    [('Linear search', 'Check each item from left to right until you find the target. Works on any array, sorted or not. Worst case you check all n items: O(n).', 'Looking for a book on an unsorted pile.'),
     ('Binary search needs sorted data', 'Compare the target with the middle item. If the middle is too small, the target can only be on the right; if too big, only on the left. Throw away half each time.', 'Guessing a number from 1 to 100 with "higher / lower" hints.'),
     ('Three pointers', 'lo and hi bound the window that could still contain the answer. mid = (lo + hi) // 2. Loop while lo <= hi. After a miss, move lo = mid + 1 or hi = mid - 1 (skip mid itself, it was checked).'),
     ('Complexity', 'The window halves each step, so at most log2(n) + 1 steps: a million items need about 20 comparisons. O(log n) time, O(1) space for the loop version.'),
     ('Overflow tip', 'In Java/C++ write mid = lo + (hi - lo) / 2 to avoid integer overflow when lo + hi is huge.')],
    [lv, bv, bv2],
    [ex('Binary search (iterative)', 'def binary_search(a, target):\n    lo, hi = 0, len(a) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if a[mid] == target:\n            return mid\n        elif a[mid] < target:\n            lo = mid + 1\n        else:\n            hi = mid - 1\n    return -1\n\nprint(binary_search([2, 5, 8, 12, 16, 23, 38, 56, 72, 91], 23))   # 5',
        'static int binarySearch(int[] a, int target) {\n    int lo = 0, hi = a.length - 1;\n    while (lo <= hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] == target) return mid;\n        else if (a[mid] < target) lo = mid + 1;\n        else hi = mid - 1;\n    }\n    return -1;\n}',
        'int binarySearch(vector<int>& a, int target) {\n    int lo = 0, hi = (int)a.size() - 1;\n    while (lo <= hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] == target) return mid;\n        else if (a[mid] < target) lo = mid + 1;\n        else hi = mid - 1;\n    }\n    return -1;\n}', dry=bv.dry)],
    ['Binary search requires sorted data.', 'O(log n) vs O(n) for linear.', 'Loop while lo <= hi and always move past mid.'],
    ['Infinite loop from lo = mid instead of mid + 1.', 'Using it on unsorted data.', 'Overflow in (lo + hi) in Java/C++.'],
    {'time': 'linear O(n), binary O(log n)', 'space': 'O(1)', 'notes': 'binary search needs sorted input'}))

# ---- Variants ----
lf = ['def first_occurrence(a, t):', '    lo, hi, ans = 0, len(a) - 1, -1', '    while lo <= hi:', '        mid = (lo + hi) // 2', '        if a[mid] == t:', '            ans = mid', '            hi = mid - 1', '        elif a[mid] < t:', '            lo = mid + 1', '        else:', '            hi = mid - 1', '    return ans']
fv = V('First occurrence of 2 in [1, 2, 2, 2, 3, 5, 8]', 'array', lf)
a = [1, 2, 2, 2, 3, 5, 8]; t = 2; lo, hi, ans = 0, 6, -1
fv.f('We want the leftmost 2. When we find a 2 we remember it but keep searching left.', 2, cells=a, pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi, 'ans': ans}, dry=True)
while lo <= hi:
    mid = (lo + hi) // 2
    dim = lambda: {i: 'dim' for i in range(7) if i < lo or i > hi}
    fv.f(f'mid = {mid}, a[mid] = {a[mid]}.', 4, states=dim() | {mid: 'compare'}, pointers={'lo': lo, 'mid': mid, 'hi': hi}, vars={'lo': lo, 'mid': mid, 'hi': hi, 'ans': ans})
    if a[mid] == t:
        ans = mid; hi = mid - 1
        fv.f(f'Match! Save ans = {mid}, then look further left: hi = {hi}.', [5, 6, 7], states=dim() | {mid: 'found'}, pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi, 'ans': ans}, dry=True)
    elif a[mid] < t:
        lo = mid + 1; fv.f(f'Too small. lo = {lo}.', [8, 9], states=dim(), pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi, 'ans': ans})
    else:
        hi = mid - 1; fv.f(f'Too big. hi = {hi}.', [10, 11], states=dim(), pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi, 'ans': ans})
fv.f(f'Window empty. First occurrence of 2 is index {ans}.', 12, states={ans: 'found'}, vars={'ans': ans}, out=str(ans), dry=True)

lr = ['def search_rotated(a, t):', '    lo, hi = 0, len(a) - 1', '    while lo <= hi:', '        mid = (lo + hi) // 2', '        if a[mid] == t: return mid', '        if a[lo] <= a[mid]:            # left half sorted', '            if a[lo] <= t < a[mid]: hi = mid - 1', '            else: lo = mid + 1', '        else:                          # right half sorted', '            if a[mid] < t <= a[hi]: lo = mid + 1', '            else: hi = mid - 1', '    return -1']
rv = V('Rotated sorted array [4, 5, 6, 7, 0, 1, 2], target 0', 'array', lr)
a = [4, 5, 6, 7, 0, 1, 2]; t = 0; lo, hi = 0, 6
rv.f('The sorted array was rotated. At least one half around mid is always sorted.', 2, cells=a, pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi, 'target': t}, dry=True)
while lo <= hi:
    mid = (lo + hi) // 2
    dim = lambda: {i: 'dim' for i in range(7) if i < lo or i > hi}
    rv.f(f'mid = {mid}, a[mid] = {a[mid]}.', [4, 5], states=dim() | {mid: 'compare'}, pointers={'lo': lo, 'mid': mid, 'hi': hi}, vars={'lo': lo, 'mid': mid, 'hi': hi})
    if a[mid] == t:
        rv.f(f'Found {t} at index {mid}.', 5, states=dim() | {mid: 'found'}, out=str(mid), dry=True); break
    if a[lo] <= a[mid]:
        if a[lo] <= t < a[mid]:
            hi = mid - 1; msg = f'Left half [{a[lo]}..{a[mid]}] is sorted and contains {t}: hi = {hi}.'; ln_ = [6, 7]
        else:
            lo = mid + 1; msg = f'Left half is sorted but does not contain {t}: go right, lo = {lo}.'; ln_ = [6, 8]
    else:
        if a[mid] < t <= a[hi]:
            lo = mid + 1; msg = f'Right half is sorted and contains {t}: lo = {lo}.'; ln_ = [9, 10]
        else:
            hi = mid - 1; msg = f'Right half is sorted but does not contain {t}: go left, hi = {hi}.'; ln_ = [9, 11]
    rv.f(msg, ln_, states=dim(), pointers={'lo': lo, 'hi': hi}, vars={'lo': lo, 'hi': hi}, dry=True)

topics.append(topic('binary-search-variants', S, '🎯', 'Binary Search Variants',
    'First/last occurrence, lower/upper bound and searching a rotated array.',
    [('Do not stop at the first match', 'To find the first occurrence, when a[mid] == t save the index and keep searching left (hi = mid - 1). For the last occurrence keep searching right (lo = mid + 1).'),
     ('Lower and upper bound', 'lower_bound(t) = first index with a[i] >= t. upper_bound(t) = first index with a[i] > t. Count of t = upper_bound - lower_bound. Python: bisect_left and bisect_right. C++: lower_bound and upper_bound.'),
     ('Insertion position', 'lower_bound also tells you where to insert a missing value to keep the array sorted. If every item is smaller it returns n.'),
     ('Rotated sorted array', 'In [4,5,6,7,0,1,2] one half around mid is always sorted. Check which half is sorted, test whether the target lies inside it, and keep that half or discard it. Still O(log n) (distinct values).'),
     ('Template thinking', 'Many problems are "find the first index where condition becomes true". Keep the invariant: answer is always inside [lo, hi], and shrink toward the boundary.')],
    [fv, rv],
    [ex('Lower bound, upper bound, count', 'def lower_bound(a, t):\n    lo, hi = 0, len(a)\n    while lo < hi:\n        mid = (lo + hi) // 2\n        if a[mid] < t:\n            lo = mid + 1\n        else:\n            hi = mid\n    return lo          # first index with a[i] >= t\n\ndef upper_bound(a, t):\n    lo, hi = 0, len(a)\n    while lo < hi:\n        mid = (lo + hi) // 2\n        if a[mid] <= t:\n            lo = mid + 1\n        else:\n            hi = mid\n    return lo          # first index with a[i] > t\n\na = [1, 2, 2, 2, 3, 5, 8]\nprint(lower_bound(a, 2), upper_bound(a, 2))   # 1 4  -> count 3',
        'static int lowerBound(int[] a, int t) {\n    int lo = 0, hi = a.length;\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] < t) lo = mid + 1; else hi = mid;\n    }\n    return lo;\n}\nstatic int upperBound(int[] a, int t) {\n    int lo = 0, hi = a.length;\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] <= t) lo = mid + 1; else hi = mid;\n    }\n    return lo;\n}',
        '// built in\nint lo = lower_bound(a.begin(), a.end(), 2) - a.begin();   // 1\nint hi = upper_bound(a.begin(), a.end(), 2) - a.begin();   // 4\nint count = hi - lo;                                        // 3',
        dry=[{'step': 'lower_bound(2)', 'state': 'first index with a[i] >= 2 -> 1'}, {'step': 'upper_bound(2)', 'state': 'first index with a[i] > 2 -> 4'}, {'step': 'count', 'state': '4 - 1 = 3 copies of 2'}]),
     ex('Rotated array search', 'def search_rotated(a, t):\n    lo, hi = 0, len(a) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if a[mid] == t: return mid\n        if a[lo] <= a[mid]:\n            if a[lo] <= t < a[mid]: hi = mid - 1\n            else: lo = mid + 1\n        else:\n            if a[mid] < t <= a[hi]: lo = mid + 1\n            else: hi = mid - 1\n    return -1',
        'static int searchRotated(int[] a, int t) {\n    int lo = 0, hi = a.length - 1;\n    while (lo <= hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] == t) return mid;\n        if (a[lo] <= a[mid]) {\n            if (a[lo] <= t && t < a[mid]) hi = mid - 1; else lo = mid + 1;\n        } else {\n            if (a[mid] < t && t <= a[hi]) lo = mid + 1; else hi = mid - 1;\n        }\n    }\n    return -1;\n}',
        'int searchRotated(vector<int>& a, int t) {\n    int lo = 0, hi = a.size() - 1;\n    while (lo <= hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] == t) return mid;\n        if (a[lo] <= a[mid]) {\n            if (a[lo] <= t && t < a[mid]) hi = mid - 1; else lo = mid + 1;\n        } else {\n            if (a[mid] < t && t <= a[hi]) lo = mid + 1; else hi = mid - 1;\n        }\n    }\n    return -1;\n}', dry=rv.dry)],
    ['Save the candidate and keep shrinking to find boundaries.', 'lower_bound is the workhorse: first index with a[i] >= t.', 'In a rotated array, decide which half is sorted first.'],
    ['Mixing the hi = n and hi = n - 1 conventions.', 'Using the rotated template with duplicates (worst case becomes O(n)).'],
    {'time': 'O(log n)', 'space': 'O(1)', 'notes': 'same halving idea, different update rules'}))

# ---- Answer ----
la = ['def min_speed(piles, h):', '    lo, hi = 1, max(piles)', '    while lo < hi:', '        mid = (lo + hi) // 2', '        hours = sum(ceil(p / mid) for p in piles)', '        if hours <= h:', '            hi = mid', '        else:', '            lo = mid + 1', '    return lo']
av = V("Koko eats bananas: piles [3, 6, 7, 11], h = 8 hours", 'array', la)
piles = [3, 6, 7, 11]; H = 8
cells = list(range(1, 12)); lo, hi = 1, 11
dimf = lambda: {i: 'dim' for i in range(11) if i + 1 < lo or i + 1 > hi}
av.f('Search over the ANSWER (eating speed 1..11), not over the piles. Slow speed = too many hours, fast speed = enough time.', 2, cells=cells, pointers={'lo': lo - 1, 'hi': hi - 1}, vars={'lo': lo, 'hi': hi, 'h': H}, dry=True)
while lo < hi:
    mid = (lo + hi) // 2
    hours = sum(ceil(p / mid) for p in piles)
    av.f(f'Try speed {mid}: hours = ' + ' + '.join(str(ceil(p / mid)) for p in piles) + f' = {hours}.', [4, 5], states=dimf() | {mid - 1: 'compare'}, pointers={'lo': lo - 1, 'mid': mid - 1, 'hi': hi - 1}, vars={'lo': lo, 'mid': mid, 'hi': hi, 'hours': hours}, dry=True)
    if hours <= H:
        hi = mid
        av.f(f'{hours} <= {H}: speed {mid} works. Maybe a smaller speed works too, so hi = {mid}.', [6, 7], states=dimf(), pointers={'lo': lo - 1, 'hi': hi - 1}, vars={'lo': lo, 'hi': hi, 'hours': hours})
    else:
        lo = mid + 1
        av.f(f'{hours} > {H}: speed {mid} is too slow. lo = {lo}.', [8, 9], states=dimf(), pointers={'lo': lo - 1, 'hi': hi - 1}, vars={'lo': lo, 'hi': hi, 'hours': hours})
av.f(f'lo == hi == {lo}: the minimum speed is {lo} bananas/hour.', 10, states={lo - 1: 'found'}, pointers={'ans': lo - 1}, vars={'answer': lo}, out=str(lo), dry=True)
topics.append(topic('binary-search-on-answer', S, '🍌', 'Binary Search on Answer',
    'When "is X enough?" flips from false to true as X grows, binary search over X itself.',
    [('The idea', 'Sometimes the array is not sorted, but the answer lives in a range and feasibility is monotonic: if speed 5 works, speed 6 also works. Then binary search the range for the smallest value that works.', 'Finding the lowest oven temperature that cooks the cake in time.'),
     ('Recipe', '1) Define the range [lo, hi] of possible answers. 2) Write feasible(x) as a fast check, usually O(n). 3) If feasible(mid): hi = mid (try smaller). Else lo = mid + 1. 4) Return lo.'),
     ('Typical problems', 'Koko eating bananas, minimum ship capacity to deliver in D days, split array largest sum, smallest divisor, integer square root, aggressive cows.'),
     ('Complexity', 'O(n log R) where R is the size of the answer range: log R binary search steps, each running an O(n) feasibility check.')],
    [av],
    [ex('Koko eating bananas', 'from math import ceil\n\ndef min_speed(piles, h):\n    lo, hi = 1, max(piles)\n    while lo < hi:\n        mid = (lo + hi) // 2\n        hours = sum(ceil(p / mid) for p in piles)\n        if hours <= h:\n            hi = mid\n        else:\n            lo = mid + 1\n    return lo\n\nprint(min_speed([3, 6, 7, 11], 8))   # 4',
        'static int minSpeed(int[] piles, int h) {\n    int lo = 1, hi = 0;\n    for (int p : piles) hi = Math.max(hi, p);\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;\n        long hours = 0;\n        for (int p : piles) hours += (p + mid - 1) / mid;\n        if (hours <= h) hi = mid; else lo = mid + 1;\n    }\n    return lo;\n}',
        'int minSpeed(vector<int>& piles, int h) {\n    int lo = 1, hi = *max_element(piles.begin(), piles.end());\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;\n        long long hours = 0;\n        for (int p : piles) hours += (p + mid - 1) / mid;\n        if (hours <= h) hi = mid; else lo = mid + 1;\n    }\n    return lo;\n}', dry=av.dry)],
    ['Look for "minimum X such that ..." or "maximum X such that ...".', 'Feasibility must be monotonic.', 'Cost is O(n log range).'],
    ['Wrong range (lo too high or hi too low).', 'Using hi = mid - 1 when the answer itself might be mid.'],
    {'time': 'O(n log R)', 'space': 'O(1)', 'notes': 'R = size of the answer range'}))
write('topics/12-searching.json', topics)
