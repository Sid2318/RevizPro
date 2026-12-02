from dsa1_lib import *
d = {'sections': [
 {'title': 'Sorting', 'items': [
  ['Bubble', 'Best O(n) with early exit, avg/worst O(n^2), space O(1), stable'],
  ['Selection', 'O(n^2) always, space O(1), NOT stable, n-1 swaps max'],
  ['Insertion', 'Best O(n), avg/worst O(n^2), space O(1), stable; best for small/nearly sorted'],
  ['Merge', 'O(n log n) always, space O(n), stable'],
  ['Quick', 'Avg O(n log n), worst O(n^2), space O(log n), NOT stable; fastest in practice'],
  ['Heap', 'O(n log n) always, space O(1), NOT stable'],
  ['Counting', 'O(n + k), space O(n + k), stable; small integer keys only']]},
 {'title': 'Searching', 'items': [
  ['Linear search', 'O(n), any array'],
  ['Binary search', 'O(log n), sorted array; while lo <= hi, mid = lo + (hi - lo) // 2'],
  ['lower_bound', 'First index with a[i] >= t (bisect_left)'],
  ['upper_bound', 'First index with a[i] > t (bisect_right); count = upper - lower'],
  ['Binary search on answer', 'O(n log range): feasible(mid) -> hi = mid else lo = mid + 1'],
  ['Rotated array', 'O(log n): find the sorted half, test if target is inside']]},
 {'title': 'Arrays, Strings, Recursion', 'items': [
  ['Array index', 'O(1) read/write'],
  ['Insert/delete middle', 'O(n) shifting; append/pop end is O(1) amortized'],
  ['String += in loop', 'O(n^2) in Python/Java: use list + join or StringBuilder'],
  ['Recursion cost', 'time = calls x work per call; space = stack depth'],
  ['Naive fib', 'O(2^n) time: memoize to get O(n)']]},
 {'title': 'Pattern recognition: see X -> think Y', 'items': [
  ['Sorted array + pair/target sum', 'Two pointers (l, r) or binary search'],
  ['In-place remove/move items', 'Slow/fast pointers'],
  ['Longest/shortest contiguous substring or subarray', 'Sliding window (variable)'],
  ['Max/avg of every window of size k', 'Fixed sliding window'],
  ['Many range-sum queries', 'Prefix sum'],
  ['Count subarrays with sum k (negatives allowed)', 'Prefix sum + hashmap'],
  ['Maximum sum contiguous subarray', "Kadane's algorithm"],
  ['All subsets / permutations / combinations / N-Queens', 'Backtracking (choose, explore, un-choose)'],
  ['Minimum X such that condition holds (monotonic)', 'Binary search on answer'],
  ['Every element appears twice except one', 'XOR all'],
  ['Power of two / count set bits', 'n & (n - 1)'],
  ['Need stable sort or guaranteed O(n log n)', 'Merge sort'],
  ['Small integer range sort', 'Counting sort']]}],
 'extra': [
 {'title': 'Big-O ranking (best to worst)', 'rows': [['O(1)', 'array index, hash lookup'], ['O(log n)', 'binary search, heap push/pop'], ['O(n)', 'single loop, linear search'], ['O(n log n)', 'merge/heap/quick (avg) sort'], ['O(n^2)', 'nested loops, simple sorts'], ['O(2^n)', 'subsets, naive fib'], ['O(n!)', 'permutations']]},
 {'title': 'Input size guide (about 1 second)', 'rows': [['n <= 10', 'O(n!) ok'], ['n <= 20-25', 'O(2^n) ok'], ['n <= 5,000', 'O(n^2) ok'], ['n <= 10^6', 'O(n log n) ok'], ['n <= 10^8', 'O(n) only']]},
 {'title': 'Bit tricks', 'rows': [['n & 1', 'odd test'], ['n & (n - 1)', 'clear lowest set bit'], ['n & -n', 'isolate lowest set bit'], ['1 << i', 'mask with bit i'], ['x ^ x', '0 (pairs cancel)']]}]}
write('cheatsheet-1.json', d)
