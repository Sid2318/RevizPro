from dsa1_lib import *
S = 'Sorting'
topics = []
def D(idxs): return {i: 'done' for i in idxs}

# ---------- Bubble ----------
lb = ['def bubble_sort(a):', '    n = len(a)', '    for i in range(n - 1):', '        swapped = False', '        for j in range(n - 1 - i):',
      '            if a[j] > a[j + 1]:', '                a[j], a[j + 1] = a[j + 1], a[j]', '                swapped = True', '        if not swapped:', '            break', '    return a']
bv = V('Bubble sort on [5, 1, 4, 2, 8]', 'array', lb)
a = [5, 1, 4, 2, 8]; n = 5
bv.f('Start. Big values will "bubble" to the right end, one per pass.', 1, cells=a, dry=True)
for i in range(n - 1):
    sw = False
    bv.f(f'Pass {i+1} begins. Last {i} item(s) are already in final place.', [3, 4], states=D(range(n - i, n)), vars={'i': i, 'swapped': False})
    for j in range(n - 1 - i):
        st = D(range(n - i, n)); st[j] = 'compare'; st[j + 1] = 'compare'
        bv.f(f'Compare a[{j}]={a[j]} with a[{j+1}]={a[j+1]}.', 6, states=st, pointers={'j': j, 'j+1': j + 1}, vars={'i': i, 'j': j, 'swapped': sw})
        if a[j] > a[j + 1]:
            a[j], a[j + 1] = a[j + 1], a[j]; sw = True
            st[j] = 'swap'; st[j + 1] = 'swap'
            bv.f(f'{a[j+1]} > {a[j]}, so swap them.', [7, 8], cells=a, states=st, pointers={'j': j, 'j+1': j + 1}, vars={'i': i, 'j': j, 'swapped': sw}, dry=True)
    if not sw:
        bv.f('No swaps in this pass: the array is sorted. Stop early (best case O(n)).', [9, 10], states=D(range(n)), vars={'i': i, 'swapped': sw}, dry=True)
        break
    bv.f(f'Pass {i+1} done. Largest remaining value {a[n-1-i]} is locked at the end.', 9, states=D(range(n - 1 - i, n)), vars={'i': i, 'swapped': sw})
bv.f('Sorted: [1, 2, 4, 5, 8].', 11, cells=a, states=D(range(n)), dry=True)
topics.append(topic('bubble-sort', S, '🫧', 'Bubble Sort',
    'Repeatedly swap neighbours that are out of order; the largest value bubbles to the end each pass.',
    [('Idea', 'Walk through the array comparing each pair of neighbours. If the left one is bigger, swap them. After one full pass the largest value sits at the end. Repeat for the rest.', 'Bubbles rising in a glass: the biggest reach the top first.'),
     ('Early exit', 'If a whole pass makes no swaps, the array is already sorted. Tracking a swapped flag makes the best case O(n) on sorted input.'),
     ('Properties', 'Stable (equal items never jump over each other) and in-place (O(1) extra space). But it does about n^2/2 comparisons, so it is only for teaching and tiny inputs.'),
     ('When to use', 'Almost never in production. It is useful to learn compare-and-swap, and to detect "is it already sorted" cheaply.')],
    [bv],
    [ex('Bubble sort with early exit', 'def bubble_sort(a):\n    n = len(a)\n    for i in range(n - 1):\n        swapped = False\n        for j in range(n - 1 - i):\n            if a[j] > a[j + 1]:\n                a[j], a[j + 1] = a[j + 1], a[j]\n                swapped = True\n        if not swapped:\n            break\n    return a\n\nprint(bubble_sort([5, 1, 4, 2, 8]))',
        'static void bubbleSort(int[] a) {\n    int n = a.length;\n    for (int i = 0; i < n - 1; i++) {\n        boolean swapped = false;\n        for (int j = 0; j < n - 1 - i; j++) {\n            if (a[j] > a[j + 1]) {\n                int t = a[j]; a[j] = a[j + 1]; a[j + 1] = t;\n                swapped = true;\n            }\n        }\n        if (!swapped) break;\n    }\n}',
        'void bubbleSort(vector<int>& a) {\n    int n = a.size();\n    for (int i = 0; i < n - 1; i++) {\n        bool swapped = false;\n        for (int j = 0; j < n - 1 - i; j++) {\n            if (a[j] > a[j + 1]) {\n                swap(a[j], a[j + 1]);\n                swapped = true;\n            }\n        }\n        if (!swapped) break;\n    }\n}', dry=pick(bv.dry, 7))],
    ['Largest unsorted value moves to its final spot every pass.', 'O(n^2) average/worst, O(n) best with early exit.', 'Stable and in-place.'],
    ['Forgetting n - 1 - i makes you recompare sorted tail.', 'Using >= instead of > breaks stability.'],
    {'time': 'O(n^2) avg/worst, O(n) best', 'space': 'O(1)', 'notes': 'stable, in-place'}))

# ---------- Selection ----------
ls = ['def selection_sort(a):', '    n = len(a)', '    for i in range(n - 1):', '        m = i', '        for j in range(i + 1, n):', '            if a[j] < a[m]:', '                m = j', '        a[i], a[m] = a[m], a[i]', '    return a']
sv = V('Selection sort on [64, 25, 12, 22, 11]', 'array', ls)
a = [64, 25, 12, 22, 11]; n = 5
sv.f('Start. Each round finds the minimum of the unsorted part and puts it at the front.', 1, cells=a, dry=True)
for i in range(n - 1):
    m = i
    sv.f(f'Round {i+1}: assume a[{i}]={a[i]} is the minimum so far (m = {i}).', 4, states=D(range(i)) | {i: 'active'}, pointers={'i': i, 'm': m}, vars={'i': i, 'm': m})
    for j in range(i + 1, n):
        st = D(range(i)); st[m] = 'pivot'; st[j] = 'compare'
        better = a[j] < a[m]
        sv.f(f'Compare a[{j}]={a[j]} with current min a[{m}]={a[m]}.' + (' Smaller, so m moves here.' if better else ' Not smaller.'), [6, 7] if better else 6, states=st, pointers={'i': i, 'm': m, 'j': j}, vars={'i': i, 'j': j, 'm': m})
        if better: m = j
    a[i], a[m] = a[m], a[i]
    sv.f(f'Swap the minimum {a[i]} into position {i}.', 8, cells=a, states=D(range(i + 1)) | ({m: 'swap'} if m != i else {}), pointers={'i': i, 'm': m}, vars={'i': i, 'm': m}, dry=True)
sv.f('Sorted: [11, 12, 22, 25, 64]. Only 4 swaps were needed.', 9, cells=a, states=D(range(n)), dry=True)
topics.append(topic('selection-sort', S, '👆', 'Selection Sort',
    'Pick the smallest remaining item and swap it into the next position.',
    [('Idea', 'Split the array into a sorted left part and an unsorted right part. Scan the unsorted part for the smallest value, then swap it with the first unsorted slot. The sorted part grows by one each round.', 'Picking the shortest person from a crowd to stand first in line.'),
     ('Few swaps', 'It does at most n - 1 swaps, which is the fewest of the simple sorts. That helps when writing to memory is expensive.'),
     ('Always O(n^2)', 'It scans the whole unsorted part every round even if the data is sorted, so best, average and worst are all O(n^2).'),
     ('Not stable', 'The long-distance swap can jump an item over an equal item, so the usual version is not stable. It is in-place.')],
    [sv],
    [ex('Selection sort', 'def selection_sort(a):\n    n = len(a)\n    for i in range(n - 1):\n        m = i\n        for j in range(i + 1, n):\n            if a[j] < a[m]:\n                m = j\n        a[i], a[m] = a[m], a[i]\n    return a\n\nprint(selection_sort([64, 25, 12, 22, 11]))',
        'static void selectionSort(int[] a) {\n    int n = a.length;\n    for (int i = 0; i < n - 1; i++) {\n        int m = i;\n        for (int j = i + 1; j < n; j++)\n            if (a[j] < a[m]) m = j;\n        int t = a[i]; a[i] = a[m]; a[m] = t;\n    }\n}',
        'void selectionSort(vector<int>& a) {\n    int n = a.size();\n    for (int i = 0; i < n - 1; i++) {\n        int m = i;\n        for (int j = i + 1; j < n; j++)\n            if (a[j] < a[m]) m = j;\n        swap(a[i], a[m]);\n    }\n}', dry=sv.dry)],
    ['Always n^2/2 comparisons.', 'At most n-1 swaps.', 'In-place but not stable.'],
    ['Swapping inside the inner loop turns it into a different (slower) algorithm.'],
    {'time': 'O(n^2) best/avg/worst', 'space': 'O(1)', 'notes': 'not stable, n-1 swaps max'}))

# ---------- Insertion ----------
li = ['def insertion_sort(a):', '    for i in range(1, len(a)):', '        key = a[i]', '        j = i - 1', '        while j >= 0 and a[j] > key:', '            a[j + 1] = a[j]', '            j -= 1', '        a[j + 1] = key', '    return a']
iv = V('Insertion sort on [7, 3, 5, 1, 4]', 'array', li)
a = [7, 3, 5, 1, 4]; n = 5
iv.f('Start. The first item alone counts as a sorted prefix.', 1, cells=a, states={0: 'done'}, dry=True)
for i in range(1, n):
    key = a[i]; j = i - 1
    iv.f(f'Take key = {key} from index {i}. Insert it into the sorted prefix.', [3, 4], states=D(range(i)) | {i: 'active'}, pointers={'i': i, 'j': j}, vars={'i': i, 'key': key, 'j': j})
    while j >= 0 and a[j] > key:
        a[j + 1] = a[j]
        iv.f(f'{a[j]} > {key}: shift {a[j]} one step right.', [5, 6, 7], cells=a, states=D(range(i + 1)) | {j + 1: 'swap', j: 'compare'}, pointers={'j': j}, vars={'i': i, 'key': key, 'j': j})
        j -= 1
    a[j + 1] = key
    iv.f(f'Place key {key} at index {j+1}. Prefix of {i+1} is sorted.', 8, cells=a, states=D(range(i + 1)) | {j + 1: 'new'}, vars={'i': i, 'key': key, 'j': j}, dry=True)
iv.f('Sorted: [1, 3, 4, 5, 7].', 9, cells=a, states=D(range(n)), dry=True)
topics.append(topic('insertion-sort', S, '🃏', 'Insertion Sort',
    'Grow a sorted prefix by inserting each new item into its correct place.',
    [('Idea', 'Keep the left part sorted. Take the next item (the key), shift larger items one step to the right, and drop the key into the gap.', 'Sorting playing cards in your hand one card at a time.'),
     ('Fast on nearly sorted data', 'If the array is almost sorted, each key moves only a little. Best case is O(n). That is why real libraries use it for small chunks.'),
     ('Properties', 'Stable (we stop at items that are not greater), in-place, and online (it can sort items as they arrive). Worst case, a reversed array, is O(n^2).')],
    [iv],
    [ex('Insertion sort', 'def insertion_sort(a):\n    for i in range(1, len(a)):\n        key = a[i]\n        j = i - 1\n        while j >= 0 and a[j] > key:\n            a[j + 1] = a[j]\n            j -= 1\n        a[j + 1] = key\n    return a\n\nprint(insertion_sort([7, 3, 5, 1, 4]))',
        'static void insertionSort(int[] a) {\n    for (int i = 1; i < a.length; i++) {\n        int key = a[i], j = i - 1;\n        while (j >= 0 && a[j] > key) {\n            a[j + 1] = a[j];\n            j--;\n        }\n        a[j + 1] = key;\n    }\n}',
        'void insertionSort(vector<int>& a) {\n    for (int i = 1; i < (int)a.size(); i++) {\n        int key = a[i], j = i - 1;\n        while (j >= 0 && a[j] > key) {\n            a[j + 1] = a[j];\n            j--;\n        }\n        a[j + 1] = key;\n    }\n}', dry=pick(iv.dry, 7))],
    ['Great for small or nearly sorted inputs.', 'Stable, in-place, O(n) best, O(n^2) worst.'],
    ['Using a[j] >= key breaks stability.', 'Forgetting j >= 0 before reading a[j].'],
    {'time': 'O(n^2) avg/worst, O(n) best', 'space': 'O(1)', 'notes': 'stable, adaptive'}))

# ---------- Merge ----------
lm = ['def merge_sort(a, lo, hi):', '    if hi - lo <= 1:', '        return', '    mid = (lo + hi) // 2', '    merge_sort(a, lo, mid)', '    merge_sort(a, mid, hi)', '    merge(a, lo, mid, hi)',
      'def merge(a, lo, mid, hi):', '    left, right = a[lo:mid], a[mid:hi]', '    i = j = 0', '    k = lo', '    while i < len(left) and j < len(right):', '        if left[i] <= right[j]:', '            a[k] = left[i]; i += 1', '        else:', '            a[k] = right[j]; j += 1', '        k += 1',
      '    while i < len(left):', '        a[k] = left[i]; i += 1; k += 1', '    while j < len(right):', '        a[k] = right[j]; j += 1; k += 1']
mv = V('Merge sort on [6, 3, 8, 2, 7, 1]', 'array', lm)
a = [6, 3, 8, 2, 7, 1]
def msort(lo, hi):
    if hi - lo <= 1: return
    mid = (lo + hi) // 2
    mv.f(f'Split range [{lo}, {hi}) at mid={mid}: left [{lo},{mid}) and right [{mid},{hi}).', 4, cells=a, states={k: 'window' for k in range(lo, hi)}, pointers={'lo': lo, 'mid': mid, 'hi': min(hi, len(a))}, vars={'lo': lo, 'mid': mid, 'hi': hi})
    msort(lo, mid); msort(mid, hi)
    left, right = a[lo:mid], a[mid:hi]
    i = j = k = 0; k = lo
    mv.f(f'Merge sorted halves {left} and {right}.', [9, 10, 11], cells=a, states={q: 'window' for q in range(lo, hi)}, pointers={'lo': lo, 'mid': mid}, vars={'left': left, 'right': right}, lists=[{'name': 'Left', 'items': left, 'kind': 'list'}, {'name': 'Right', 'items': right, 'kind': 'list'}])
    while i < len(left) or j < len(right):
        if j >= len(right) or (i < len(left) and left[i] <= right[j]):
            a[k] = left[i]; ln_ = 14 if j < len(right) else 19; txt = f'Take {left[i]} from left'; i += 1
        else:
            a[k] = right[j]; ln_ = 16 if i < len(left) else 21; txt = f'Take {right[j]} from right'; j += 1
        mv.f(f'{txt} and write it to a[{k}].', ln_, cells=a, states={q: 'window' for q in range(lo, hi)} | {k: 'new'}, pointers={'k': k}, vars={'i': i, 'j': j, 'k': k}, lists=[{'name': 'Left', 'items': left[i:], 'kind': 'list'}, {'name': 'Right', 'items': right[j:], 'kind': 'list'}])
        k += 1
    mv.f(f'Range [{lo}, {hi}) is now sorted: {a[lo:hi]}.', 7, cells=a, states={q: 'done' for q in range(lo, hi)})
mv.f('Start: split the array in halves until single items remain.', 1, cells=a, dry=True)
msort(0, 6)
mv.f('Sorted: [1, 2, 3, 6, 7, 8]. log n levels, each does O(n) merging.', 7, cells=a, states=D(range(6)), dry=True)
topics.append(topic('merge-sort', S, '🔀', 'Merge Sort',
    'Divide in halves, sort each half recursively, then merge two sorted halves.',
    [('Divide and conquer', 'Split the array in half until each piece has one item (already sorted). Then merge neighbouring sorted pieces back together. The work is in the merge step.', 'Two sorted decks of cards zipped into one sorted deck.'),
     ('The merge step', 'Keep a pointer at the front of each sorted half. Repeatedly copy the smaller front value to the output and advance that pointer. Taking the left one on ties keeps it stable.'),
     ('Complexity', 'There are log n levels of splitting and each level merges n items: O(n log n) always. It needs O(n) extra space for the temporary copies.'),
     ('When to use', 'When you need guaranteed O(n log n) and stability, or when sorting linked lists and huge files on disk (external sort).')],
    [mv],
    [ex('Merge sort', 'def merge_sort(a):\n    if len(a) <= 1:\n        return a\n    mid = len(a) // 2\n    left = merge_sort(a[:mid])\n    right = merge_sort(a[mid:])\n    out, i, j = [], 0, 0\n    while i < len(left) and j < len(right):\n        if left[i] <= right[j]:\n            out.append(left[i]); i += 1\n        else:\n            out.append(right[j]); j += 1\n    return out + left[i:] + right[j:]\n\nprint(merge_sort([6, 3, 8, 2, 7, 1]))',
        'static int[] mergeSort(int[] a) {\n    if (a.length <= 1) return a;\n    int mid = a.length / 2;\n    int[] l = mergeSort(Arrays.copyOfRange(a, 0, mid));\n    int[] r = mergeSort(Arrays.copyOfRange(a, mid, a.length));\n    int[] out = new int[a.length];\n    int i = 0, j = 0, k = 0;\n    while (i < l.length && j < r.length)\n        out[k++] = (l[i] <= r[j]) ? l[i++] : r[j++];\n    while (i < l.length) out[k++] = l[i++];\n    while (j < r.length) out[k++] = r[j++];\n    return out;\n}',
        'void mergeSort(vector<int>& a, int lo, int hi) {   // [lo, hi)\n    if (hi - lo <= 1) return;\n    int mid = (lo + hi) / 2;\n    mergeSort(a, lo, mid);\n    mergeSort(a, mid, hi);\n    vector<int> tmp;\n    int i = lo, j = mid;\n    while (i < mid && j < hi)\n        tmp.push_back(a[i] <= a[j] ? a[i++] : a[j++]);\n    while (i < mid) tmp.push_back(a[i++]);\n    while (j < hi) tmp.push_back(a[j++]);\n    copy(tmp.begin(), tmp.end(), a.begin() + lo);\n}',
        dry=[{'step': 'split', 'state': '[6,3,8] | [2,7,1]'}, {'step': 'split again', 'state': '[6] [3,8] | [2] [7,1]'}, {'step': 'merge [3] [8]', 'state': '[3,8]'}, {'step': 'merge [6] [3,8]', 'state': '[3,6,8]'}, {'step': 'merge [7] [1]', 'state': '[1,7]'}, {'step': 'merge [2] [1,7]', 'state': '[1,2,7]'}, {'step': 'merge [3,6,8] [1,2,7]', 'state': '[1,2,3,6,7,8]'}])],
    ['O(n log n) in every case.', 'Stable; needs O(n) extra space.', 'Great for linked lists and external sorting.'],
    ['Using < instead of <= in the merge breaks stability.', 'Slicing in Python costs extra copies; fine for learning.'],
    {'time': 'O(n log n) best/avg/worst', 'space': 'O(n)', 'notes': 'stable, not in-place'}))

# ---------- Quick ----------
lq = ['def quick_sort(a, lo, hi):', '    if lo < hi:', '        p = partition(a, lo, hi)', '        quick_sort(a, lo, p - 1)', '        quick_sort(a, p + 1, hi)',
      'def partition(a, lo, hi):', '    pivot = a[hi]', '    i = lo - 1', '    for j in range(lo, hi):', '        if a[j] <= pivot:', '            i += 1', '            a[i], a[j] = a[j], a[i]', '    a[i + 1], a[hi] = a[hi], a[i + 1]', '    return i + 1']
qv = V('Quick sort (Lomuto partition) on [4, 7, 2, 6, 1, 5]', 'array', lq)
a = [4, 7, 2, 6, 1, 5]; fixed = set()
def qs(lo, hi):
    if lo >= hi:
        if lo == hi: fixed.add(lo)
        return
    pivot = a[hi]; i = lo - 1
    base = {k: 'done' for k in fixed} | {k: 'window' for k in range(lo, hi)}
    qv.f(f'Partition [{lo}..{hi}]. Pivot = last item = {pivot}. i marks the end of the "<= pivot" zone.', [7, 8], cells=a, states=base | {hi: 'pivot'}, pointers={'i': i, 'j': lo}, vars={'pivot': pivot, 'i': i})
    for j in range(lo, hi):
        ok = a[j] <= pivot
        qv.f(f'Is a[{j}]={a[j]} <= {pivot}? {"Yes" if ok else "No"}.', 10, states=base | {hi: 'pivot', j: 'compare'}, pointers={'i': i, 'j': j}, vars={'pivot': pivot, 'i': i, 'j': j})
        if ok:
            i += 1; a[i], a[j] = a[j], a[i]
            qv.f(f'Grow the small zone: i={i}, swap a[{i}] and a[{j}].', [11, 12], cells=a, states=base | {hi: 'pivot', i: 'swap', j: 'swap'}, pointers={'i': i, 'j': j}, vars={'pivot': pivot, 'i': i, 'j': j})
    a[i + 1], a[hi] = a[hi], a[i + 1]
    p = i + 1; fixed.add(p)
    qv.f(f'Put pivot {pivot} at index {p}. It is now in its final sorted position.', [13, 14], cells=a, states={k: 'done' for k in fixed}, pointers={'p': p}, vars={'p': p}, dry=True)
    qs(lo, p - 1); qs(p + 1, hi)
qv.f('Start. Pick a pivot, partition so smaller items go left and larger go right, then recurse on both sides.', 1, cells=a, dry=True)
qs(0, 5)
qv.f('Sorted: [1, 2, 4, 5, 6, 7].', 5, cells=a, states=D(range(6)), dry=True)
topics.append(topic('quick-sort', S, '⚡', 'Quick Sort',
    'Partition around a pivot so smaller items go left and larger go right, then sort both sides.',
    [('Idea', 'Pick a pivot. Rearrange so everything smaller is left of it and everything larger is right. The pivot is then in its final place. Recurse on the left and right parts.', 'Splitting a class into "shorter than Sam" and "taller than Sam", then repeating in each group.'),
     ('Lomuto partition', 'Use the last item as pivot. Keep i as the end of the small zone. Scan j from left; when a[j] <= pivot, grow the zone (i += 1) and swap a[i] with a[j]. At the end swap the pivot into i + 1.'),
     ('Complexity', 'Average O(n log n) with small constants and great cache use. Worst case O(n^2) when pivots are always the min or max, for example a sorted array with a last-item pivot. Random or median-of-three pivots avoid this.'),
     ('Properties', 'In-place (O(log n) stack on average), not stable. It is the usual fastest general-purpose sort in practice.')],
    [qv],
    [ex('Quick sort (Lomuto)', 'def quick_sort(a, lo, hi):\n    if lo < hi:\n        p = partition(a, lo, hi)\n        quick_sort(a, lo, p - 1)\n        quick_sort(a, p + 1, hi)\n\ndef partition(a, lo, hi):\n    pivot = a[hi]\n    i = lo - 1\n    for j in range(lo, hi):\n        if a[j] <= pivot:\n            i += 1\n            a[i], a[j] = a[j], a[i]\n    a[i + 1], a[hi] = a[hi], a[i + 1]\n    return i + 1\n\na = [4, 7, 2, 6, 1, 5]\nquick_sort(a, 0, len(a) - 1)\nprint(a)',
        'static void quickSort(int[] a, int lo, int hi) {\n    if (lo < hi) {\n        int p = partition(a, lo, hi);\n        quickSort(a, lo, p - 1);\n        quickSort(a, p + 1, hi);\n    }\n}\nstatic int partition(int[] a, int lo, int hi) {\n    int pivot = a[hi], i = lo - 1;\n    for (int j = lo; j < hi; j++) {\n        if (a[j] <= pivot) {\n            i++;\n            int t = a[i]; a[i] = a[j]; a[j] = t;\n        }\n    }\n    int t = a[i + 1]; a[i + 1] = a[hi]; a[hi] = t;\n    return i + 1;\n}',
        'int partition(vector<int>& a, int lo, int hi) {\n    int pivot = a[hi], i = lo - 1;\n    for (int j = lo; j < hi; j++)\n        if (a[j] <= pivot) swap(a[++i], a[j]);\n    swap(a[i + 1], a[hi]);\n    return i + 1;\n}\nvoid quickSort(vector<int>& a, int lo, int hi) {\n    if (lo < hi) {\n        int p = partition(a, lo, hi);\n        quickSort(a, lo, p - 1);\n        quickSort(a, p + 1, hi);\n    }\n}', dry=pick(qv.dry, 7))],
    ['Pivot lands in its final position after each partition.', 'Average O(n log n), worst O(n^2).', 'In-place, not stable.'],
    ['Sorted input with a last-element pivot gives O(n^2).', 'Wrong p-1 / p+1 bounds cause infinite recursion.'],
    {'time': 'O(n log n) avg, O(n^2) worst', 'space': 'O(log n) stack', 'notes': 'in-place, not stable'}))

# ---------- Heap ----------
lh = ['def heap_sort(a):', '    n = len(a)', '    for i in range(n // 2 - 1, -1, -1):', '        sift_down(a, n, i)', '    for end in range(n - 1, 0, -1):', '        a[0], a[end] = a[end], a[0]', '        sift_down(a, end, 0)',
      'def sift_down(a, n, i):', '    while True:', '        big = i', '        l, r = 2 * i + 1, 2 * i + 2', '        if l < n and a[l] > a[big]: big = l', '        if r < n and a[r] > a[big]: big = r', '        if big == i: return', '        a[i], a[big] = a[big], a[i]', '        i = big']
hv = V('Heap sort on [4, 10, 3, 5, 1, 7] (array view of a max-heap)', 'array', lh)
a = [4, 10, 3, 5, 1, 7]; n = 6
def sift(n, i, done):
    while True:
        big = i; l, r = 2 * i + 1, 2 * i + 2
        if l < n and a[l] > a[big]: big = l
        if r < n and a[r] > a[big]: big = r
        ptr = {'i': i}
        if l < n: ptr['l'] = l
        if r < n: ptr['r'] = r
        st = D(done) | {i: 'active'}
        if l < n: st[l] = 'compare'
        if r < n: st[r] = 'compare'
        hv.f(f'Node {i} (value {a[i]}) has children at {l} and {r}. Largest of the three is at index {big} (value {a[big]}).', [10, 11, 12, 13], states=st, pointers=ptr, vars={'i': i, 'big': big, 'n': n})
        if big == i:
            hv.f('Parent is already the largest: this subtree is a valid heap.', 14, states=D(done) | {i: 'found'}, vars={'i': i, 'n': n}); return
        a[i], a[big] = a[big], a[i]
        hv.f(f'Swap parent with larger child: a[{i}] <-> a[{big}].', 15, cells=a, states=D(done) | {i: 'swap', big: 'swap'}, vars={'i': i, 'big': big})
        i = big
hv.f('Children of index i are 2i+1 and 2i+2. Phase 1: build a max-heap so the parent is always >= its children.', 1, cells=a, dry=True)
for i in range(n // 2 - 1, -1, -1):
    hv.f(f'Heapify from index {i}.', [3, 4], states={i: 'active'}, vars={'i': i})
    sift(n, i, [])
hv.f(f'Max-heap built: {a}. The largest item is at index 0.', 4, cells=a, states={0: 'found'}, dry=True)
for end in range(n - 1, 0, -1):
    a[0], a[end] = a[end], a[0]
    hv.f(f'Swap the max {a[end]} to position {end}. It is now final.', [5, 6], cells=a, states=D(range(end, n)) | {0: 'swap'}, vars={'end': end}, dry=True)
    sift(end, 0, range(end, n))
hv.f('Sorted: [1, 3, 4, 5, 7, 10].', 7, cells=a, states=D(range(n)), dry=True)
topics.append(topic('heap-sort', S, '⛰️', 'Heap Sort',
    'Build a max-heap, then repeatedly move the maximum to the end.',
    [('Heap in an array', 'A binary heap stored in an array: children of index i are 2i+1 and 2i+2, and the parent of i is (i-1)//2. In a max-heap every parent is >= its children, so the maximum is at index 0.'),
     ('Sift down', 'To fix a node, compare it with its two children, swap with the larger child if needed, and continue downward. This takes O(log n).'),
     ('Two phases', 'Phase 1: heapify the array by sifting down from the last parent to the root (O(n)). Phase 2: swap the root with the last unsorted item, shrink the heap by one, and sift down the new root. Repeat n - 1 times.'),
     ('Properties', 'O(n log n) always, in-place with O(1) extra space, but not stable and less cache friendly than quick sort. Good when you need a worst-case guarantee without extra memory.')],
    [hv],
    [ex('Heap sort', 'def heap_sort(a):\n    n = len(a)\n    for i in range(n // 2 - 1, -1, -1):\n        sift_down(a, n, i)\n    for end in range(n - 1, 0, -1):\n        a[0], a[end] = a[end], a[0]\n        sift_down(a, end, 0)\n\ndef sift_down(a, n, i):\n    while True:\n        big = i\n        l, r = 2 * i + 1, 2 * i + 2\n        if l < n and a[l] > a[big]: big = l\n        if r < n and a[r] > a[big]: big = r\n        if big == i: return\n        a[i], a[big] = a[big], a[i]\n        i = big',
        'static void siftDown(int[] a, int n, int i) {\n    while (true) {\n        int big = i, l = 2 * i + 1, r = 2 * i + 2;\n        if (l < n && a[l] > a[big]) big = l;\n        if (r < n && a[r] > a[big]) big = r;\n        if (big == i) return;\n        int t = a[i]; a[i] = a[big]; a[big] = t;\n        i = big;\n    }\n}\nstatic void heapSort(int[] a) {\n    int n = a.length;\n    for (int i = n / 2 - 1; i >= 0; i--) siftDown(a, n, i);\n    for (int end = n - 1; end > 0; end--) {\n        int t = a[0]; a[0] = a[end]; a[end] = t;\n        siftDown(a, end, 0);\n    }\n}',
        'void siftDown(vector<int>& a, int n, int i) {\n    while (true) {\n        int big = i, l = 2 * i + 1, r = 2 * i + 2;\n        if (l < n && a[l] > a[big]) big = l;\n        if (r < n && a[r] > a[big]) big = r;\n        if (big == i) return;\n        swap(a[i], a[big]);\n        i = big;\n    }\n}\nvoid heapSort(vector<int>& a) {\n    int n = a.size();\n    for (int i = n / 2 - 1; i >= 0; i--) siftDown(a, n, i);\n    for (int end = n - 1; end > 0; end--) {\n        swap(a[0], a[end]);\n        siftDown(a, end, 0);\n    }\n}', dry=pick(hv.dry, 8))],
    ['Build max-heap in O(n), then n extractions of O(log n).', 'In-place, O(n log n) worst case, not stable.'],
    ['Wrong child indices for a 0-based array.', 'Sifting down over the whole array instead of the shrinking heap size.'],
    {'time': 'O(n log n) always', 'space': 'O(1)', 'notes': 'in-place, not stable'}))

# ---------- Counting ----------
lc = ['def counting_sort(a, k):', '    count = [0] * (k + 1)', '    for x in a:', '        count[x] += 1', '    for v in range(1, k + 1):', '        count[v] += count[v - 1]', '    out = [0] * len(a)', '    for x in reversed(a):', '        count[x] -= 1', '        out[count[x]] = x', '    return out']
cv = V('Counting sort on [3, 1, 2, 1, 3, 0, 2] (values 0..3)', 'array', lc)
a = [3, 1, 2, 1, 3, 0, 2]; k = 3
count = [0] * 4; out = ['_'] * 7
def arrs(ai=None, ci=None, oi=None, ast=None, cst=None, ost=None):
    return [{'name': 'a', 'cells': a, 'states': ast or {}, 'pointers': ai or {}}, {'name': 'count', 'cells': count, 'states': cst or {}, 'pointers': ci or {}}, {'name': 'out', 'cells': out, 'states': ost or {}, 'pointers': oi or {}}]
cv.f('Input a has values from 0 to 3, so count has 4 slots (one per value).', 2, arrays=arrs(), dry=False)
for idx, x in enumerate(a):
    count[x] += 1
    cv.f(f'Read {x}: increment count[{x}] to {count[x]}.', 4, arrays=arrs({'x': idx}, ast={idx: 'active'}, cst={x: 'new'}), vars={'x': x})
cv.f(f'Counting done: count = {count} means 1 zero, 2 ones, 2 twos, 2 threes.', 3, arrays=arrs(cst={q: 'done' for q in range(4)}))
for v in range(1, 4):
    count[v] += count[v - 1]
    cv.f(f'Prefix sum: count[{v}] += count[{v-1}] gives {count[v]}. It now means "items <= {v}" = end position.', [5, 6], arrays=arrs(cst={v: 'new', v - 1: 'compare'}), vars={'v': v})
for idx in range(6, -1, -1):
    x = a[idx]
    count[x] -= 1
    out[count[x]] = x
    cv.f(f'Go right to left (keeps stability): x={x}. count[{x}] becomes {count[x]}, so write {x} to out[{count[x]}].', [8, 9, 10], arrays=arrs({'x': idx}, ast={idx: 'active'}, cst={x: 'compare'}, ost={count[x]: 'new'}), vars={'x': x})
cv.f('Sorted output: [0, 1, 1, 2, 2, 3, 3]. No comparisons were made.', 11, arrays=arrs(ost=D(range(7))))
topics.append(topic('counting-sort', S, '🔢', 'Counting Sort',
    'Sort small integers by counting how many times each value appears, with no comparisons.',
    [('Idea', 'If values are integers in 0..k, make an array count of size k+1 and tally every value. Then build the output from the counts. It never compares two elements, so it can beat the O(n log n) comparison limit.', 'Counting votes: tally per candidate instead of comparing ballots.'),
     ('Prefix sums make it stable', 'After tallying, turn count into prefix sums so count[v] is the end position of value v in the output. Walk the input from right to left and place each item at --count[x]. Equal items keep their original order.'),
     ('Complexity', 'O(n + k) time and O(n + k) space. It is great when k is small (ages, digits, grades). If k is huge, such as 10^9, it is useless.'),
     ('Used inside radix sort', 'Radix sort sorts numbers digit by digit using a stable counting sort for each digit.')],
    [cv],
    [ex('Counting sort', 'def counting_sort(a, k):\n    count = [0] * (k + 1)\n    for x in a:\n        count[x] += 1\n    for v in range(1, k + 1):\n        count[v] += count[v - 1]\n    out = [0] * len(a)\n    for x in reversed(a):\n        count[x] -= 1\n        out[count[x]] = x\n    return out\n\nprint(counting_sort([3, 1, 2, 1, 3, 0, 2], 3))',
        'static int[] countingSort(int[] a, int k) {\n    int[] count = new int[k + 1];\n    for (int x : a) count[x]++;\n    for (int v = 1; v <= k; v++) count[v] += count[v - 1];\n    int[] out = new int[a.length];\n    for (int i = a.length - 1; i >= 0; i--)\n        out[--count[a[i]]] = a[i];\n    return out;\n}',
        'vector<int> countingSort(vector<int>& a, int k) {\n    vector<int> count(k + 1, 0), out(a.size());\n    for (int x : a) count[x]++;\n    for (int v = 1; v <= k; v++) count[v] += count[v - 1];\n    for (int i = a.size() - 1; i >= 0; i--)\n        out[--count[a[i]]] = a[i];\n    return out;\n}',
        dry=[{'step': 'tally', 'state': 'count = [1, 2, 2, 2]'}, {'step': 'prefix sums', 'state': 'count = [1, 3, 5, 7]'}, {'step': 'place last item 2', 'state': 'count[2]=4 -> out[4]=2'}, {'step': 'place 0', 'state': 'count[0]=0 -> out[0]=0'}, {'step': 'finish', 'state': 'out = [0, 1, 1, 2, 2, 3, 3]'}])],
    ['Works only for integer keys in a small range.', 'O(n + k) time and space.', 'Stable if the output pass goes right to left.'],
    ['Negative numbers need an offset.', 'Large k wastes memory and time.'],
    {'time': 'O(n + k)', 'space': 'O(n + k)', 'notes': 'stable, non-comparison'}))

# ---------- Comparison ----------
algos = [['Bubble', 'O(n)', 'O(n^2)', 'O(n^2)', 'O(1)', 'Yes', 'Yes'],
         ['Selection', 'O(n^2)', 'O(n^2)', 'O(n^2)', 'O(1)', 'No', 'Yes'],
         ['Insertion', 'O(n)', 'O(n^2)', 'O(n^2)', 'O(1)', 'Yes', 'Yes'],
         ['Merge', 'O(n log n)', 'O(n log n)', 'O(n log n)', 'O(n)', 'Yes', 'No'],
         ['Quick', 'O(n log n)', 'O(n log n)', 'O(n^2)', 'O(log n)', 'No', 'Yes'],
         ['Heap', 'O(n log n)', 'O(n log n)', 'O(n log n)', 'O(1)', 'No', 'Yes'],
         ['Counting', 'O(n + k)', 'O(n + k)', 'O(n + k)', 'O(n + k)', 'Yes', 'No']]
cols = ['Algorithm', 'Best', 'Average', 'Worst', 'Space', 'Stable', 'In-place']
cmpv = V('Sorting algorithms side by side', 'table')
cmpv.f('Seven sorts compared. Step through each property.', tables=[{'name': 'Sorting comparison', 'columns': cols, 'rows': algos}])
for c, msg in [(3, 'Worst case: only merge, heap and counting guarantee fast results. Quick sort can degrade to n^2.'),
               (4, 'Extra space: merge needs O(n) buffers; counting needs counts and output. Others are (almost) free.'),
               (5, 'Stable: bubble, insertion, merge, counting keep equal items in order. Selection, quick, heap do not.')]:
    cmpv.f(msg, tables=[{'name': 'Sorting comparison', 'columns': cols, 'rows': algos, 'cellStates': {f'{r},{c}': ('match' if algos[r][c] in ('Yes', 'O(1)', 'O(log n)', 'O(n log n)', 'O(n)', 'O(n + k)') and not (c == 4 and algos[r][c] in ('O(n)', 'O(n + k)')) else 'mismatch') for r in range(7)}}])
cmpv.f('Rule of thumb: tiny or nearly sorted -> insertion. General purpose -> quick or the built-in sort. Guaranteed time/stability -> merge. Small integer keys -> counting.',
       tables=[{'name': 'Sorting comparison', 'columns': cols, 'rows': algos, 'rowStates': {'2': 'active', '3': 'active', '4': 'active', '6': 'active'}}])
# stability demo
recs = ['3a', '1', '3b', '2']
key = lambda s: int(s[0])
sv2 = V('Stability: sorting records 3a and 3b with equal key 3', 'array')
x = list(recs)
sv2.f('Records sorted by the number. 3a came before 3b in the input. Will it stay that way?', cells=x, states={0: 'active', 2: 'active'})
n = len(x)
for i in range(n - 1):
    m = min(range(i, n), key=lambda q: (key(x[q]), q) if False else key(x[q]))
    # first minimum
    m = i
    for j in range(i + 1, n):
        if key(x[j]) < key(x[m]): m = j
    x[i], x[m] = x[m], x[i]
    sv2.f(f'Selection sort round {i}: swap position {i} with position {m}.', cells=x, states={i: 'swap', m: 'swap'})
sv2.f('Unstable result: 3b now sits before 3a. The order of equal keys changed.', cells=x, states={x.index('3a'): 'error', x.index('3b'): 'error'})
y = sorted(recs, key=key)
sv2.f('A stable sort (Python sorted, merge sort) gives 3a before 3b: equal keys keep input order.', cells=y, states={y.index('3a'): 'match', y.index('3b'): 'match'})
topics.append(topic('sorting-comparison', S, '⚖️', 'Sorting Comparison',
    'Know the trade-offs: speed, memory, stability and when each sort wins.',
    [('Comparison sorts have a limit', 'Any sort that works by comparing items needs at least n log n comparisons in the worst case. Merge and heap sort reach it. Counting sort avoids comparisons and so can be O(n + k).'),
     ('Stability', 'A stable sort keeps equal items in their original order. It matters when sorting by several keys (sort by name, then stable sort by city). Bubble, insertion, merge and counting are stable; selection, quick and heap are not.'),
     ('In-place and space', 'In-place sorts use O(1) (or O(log n)) extra memory: bubble, selection, insertion, quick, heap. Merge sort needs O(n) buffer space.'),
     ('Which to choose', 'Small or nearly sorted: insertion. Fast on average with low memory: quick. Worst-case guarantee: merge or heap. Need stability: merge. Small integer range: counting. In real code, use the built-in sort (Timsort in Python/Java objects, introsort in C++).')],
    [cmpv, sv2],
    [ex('Stable sort by a key in Python', 'people = [("Ann", 30), ("Bob", 25), ("Cid", 30), ("Dee", 25)]\n# sorted() is stable: equal ages keep input order\nprint(sorted(people, key=lambda p: p[1]))\n# [("Bob",25), ("Dee",25), ("Ann",30), ("Cid",30)]',
        'people.sort(Comparator.comparingInt(p -> p.age));   // stable for objects (Timsort)',
        'stable_sort(people.begin(), people.end(), [](auto& a, auto& b){ return a.age < b.age; });  // sort() is not guaranteed stable',
        dry=[{'step': 'Input', 'state': 'Ann30, Bob25, Cid30, Dee25'}, {'step': 'Stable sort by age', 'state': 'Bob25, Dee25, Ann30, Cid30 (Bob before Dee, Ann before Cid)'}])],
    ['n log n is the best a comparison sort can do.', 'Stable: bubble, insertion, merge, counting.', 'Pick by constraints: memory, stability, data size, range.'],
    ['Assuming quick sort is always the best choice.', 'Using counting sort on huge value ranges.'],
    {'time': 'see table', 'space': 'see table', 'notes': 'Merge: stable O(n log n). Quick: fastest on average. Heap: in-place worst-case O(n log n).'}))
write('topics/11-sorting.json', topics)
