from dsa3_lib import *
import bisect
SEC = 'Dynamic Programming'

def lcs_visual(a, b):
    n, m = len(a), len(b)
    lines = ['for i in range(1, n + 1):', '    for j in range(1, m + 1):', '        if a[i-1] == b[j-1]:', '            dp[i][j] = dp[i-1][j-1] + 1', '        else:', '            dp[i][j] = max(dp[i-1][j], dp[i][j-1])', 'return dp[n][m]']
    dp = [[0]*(m+1) for _ in range(n+1)]
    show = [[0]*(m+1) for _ in range(n+1)]
    for i in range(1, n+1):
        for j in range(1, m+1): show[i][j] = ''
    frames = [{'grid': copy.deepcopy(show), 'states': {}, 'note': f'dp[i][j] = LCS length of the first i letters of "{a}" and the first j letters of "{b}". Row 0 and column 0 are 0 (empty prefix).', 'line': 1, 'vars': {'a': a, 'b': b}}]
    for i in range(1, n+1):
        for j in range(1, m+1):
            if a[i-1] == b[j-1]:
                dp[i][j] = dp[i-1][j-1]+1
                s = {(i, j): 'match', (i-1, j-1): 'compare'}
                note = f'{a[i-1]} == {b[j-1]}: letters match, extend the diagonal: dp = {dp[i-1][j-1]} + 1 = {dp[i][j]}.'; ln = 4
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
                s = {(i, j): 'active', (i-1, j): 'compare', (i, j-1): 'compare'}
                note = f'{a[i-1]} != {b[j-1]}: take the max of up ({dp[i-1][j]}) and left ({dp[i][j-1]}) = {dp[i][j]}.'; ln = 6
            show[i][j] = dp[i][j]
            frames.append({'grid': copy.deepcopy(show), 'states': gstates(s), 'note': note, 'line': ln, 'vars': {'i': i, 'j': j, 'dp[i][j]': dp[i][j]}})
    i, j = n, m; path = {(n, m): 'found'}; res = []
    frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': f'LCS length = {dp[n][m]}. Trace back from the bottom-right corner.', 'line': 7, 'vars': {'answer': dp[n][m]}})
    while i > 0 and j > 0:
        if a[i-1] == b[j-1]:
            res.append(a[i-1]); i -= 1; j -= 1; path[(i, j)] = 'found'
            note = f'Letters match, so "{res[-1]}" is part of the LCS. Move diagonally.'
        elif dp[i-1][j] >= dp[i][j-1]:
            i -= 1; path[(i, j)] = 'found'; note = 'No match: the larger neighbour is above, so move up.'
        else:
            j -= 1; path[(i, j)] = 'found'; note = 'No match: the larger neighbour is on the left, so move left.'
        frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': note, 'vars': {'lcs so far (reversed)': ''.join(res)}})
    frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': f'Collected letters reversed give the LCS: "{"".join(reversed(res))}".', 'vars': {'LCS': ''.join(reversed(res))}})
    return V(f'LCS of "{a}" and "{b}"', 'grid', frames, code=code(lines), rowLabels=['""'] + list(a), colLabels=['""'] + list(b)), ''.join(reversed(res)), dp[n][m]

def topic_lcs():
    v, s, L = lcs_visual('ABCB', 'BCAB')
    return T('lcs', SEC, '🧬', 'Longest Common Subsequence (LCS)',
      'Find the longest sequence that appears in the same order (not necessarily adjacent) in two strings.',
      [C('Subsequence vs substring', 'A subsequence keeps order but may skip letters ("ACE" in "ABCDE"). A substring must be contiguous. LCS allows gaps.'),
       C('State', 'dp[i][j] = LCS length of a[:i] and b[:j]. The table is (n+1) x (m+1) with a zero row and column for empty prefixes.'),
       C('Transition', 'If a[i-1] == b[j-1] then dp[i][j] = dp[i-1][j-1] + 1. Otherwise dp[i][j] = max(dp[i-1][j], dp[i][j-1]): drop one letter from either string.'),
       C('Traceback', 'From (n,m): on a match go diagonal and keep the letter; else move toward the larger neighbour. Reverse the collected letters.'),
       C('Related problems', 'Edit distance, shortest common supersequence (n + m - LCS), longest palindromic subsequence (LCS of s and reverse(s)), diff tools.')],
      [v],
      [X('LCS with reconstruction', {'python': 'def lcs(a, b):\n    n, m = len(a), len(b)\n    dp = [[0] * (m + 1) for _ in range(n + 1)]\n    for i in range(1, n + 1):\n        for j in range(1, m + 1):\n            if a[i-1] == b[j-1]:\n                dp[i][j] = dp[i-1][j-1] + 1\n            else:\n                dp[i][j] = max(dp[i-1][j], dp[i][j-1])\n    out, i, j = [], n, m\n    while i > 0 and j > 0:\n        if a[i-1] == b[j-1]:\n            out.append(a[i-1]); i -= 1; j -= 1\n        elif dp[i-1][j] >= dp[i][j-1]:\n            i -= 1\n        else:\n            j -= 1\n    return "".join(reversed(out))',
         'java': 'static int lcsLen(String a, String b) {\n    int n = a.length(), m = b.length();\n    int[][] dp = new int[n + 1][m + 1];\n    for (int i = 1; i <= n; i++)\n        for (int j = 1; j <= m; j++)\n            dp[i][j] = a.charAt(i-1) == b.charAt(j-1)\n                ? dp[i-1][j-1] + 1\n                : Math.max(dp[i-1][j], dp[i][j-1]);\n    return dp[n][m];\n}',
         'cpp': 'int lcsLen(string a, string b) {\n    int n = a.size(), m = b.size();\n    vector<vector<int>> dp(n + 1, vector<int>(m + 1, 0));\n    for (int i = 1; i <= n; i++)\n        for (int j = 1; j <= m; j++)\n            dp[i][j] = a[i-1] == b[j-1]\n                ? dp[i-1][j-1] + 1\n                : max(dp[i-1][j], dp[i][j-1]);\n    return dp[n][m];\n}'},
         dry=[('i=1 (A)', 'row: 0 0 1 1 (A matches j=3)'), ('i=2 (B)', 'row: 1 1 1 2'), ('i=3 (C)', 'row: 1 2 2 2'), ('i=4 (B)', 'row: 1 2 2 3'), ('answer', f'dp[4][4] = {L}, LCS = "{s}"')],
         problem='a="ABCB", b="BCAB".')],
      ['2D table over prefixes; match -> diagonal + 1, mismatch -> max(up, left).', 'Time/space O(nm); space O(min(n,m)) if you only need the length.', 'Traceback rebuilds the actual subsequence.'],
      ['Mixing up subsequence with substring (substring resets to 0 on mismatch).', 'Off-by-one between dp index i and string index i-1.'],
      {'time': 'O(n x m)', 'space': 'O(n x m), O(min) for length only'})

def lis_visual():
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    lines = ['tails = []', 'for x in nums:', '    i = bisect_left(tails, x)', '    if i == len(tails):', '        tails.append(x)', '    else:', '        tails[i] = x', 'return len(tails)']
    tails = []; frames = []
    for k, x in enumerate(nums):
        i = bisect.bisect_left(tails, x)
        before = list(tails)
        if i == len(tails):
            tails.append(x); act = 'append'
            note = f'x={x}: bisect_left finds position {i}, past the end (x is bigger than every tail). Append it: the longest increasing run grows to {len(tails)}.'; ln = 5
        else:
            tails[i] = x
            note = f'x={x}: it fits at position {i} (first tail >= x was {before[i]}). Replace it with {x}: a smaller tail keeps more future options open.'; ln = 7
        st_t = {i: 'new' if act_is(i, before) else 'swap'} if False else ({i: 'new'} if ln == 5 else {i: 'swap'})
        frames.append({'arrays': [{'name': 'nums', 'cells': nums, 'states': istates({k: 'current', **{q: 'done' for q in range(k)}}), 'pointers': {'x': k}}, {'name': 'tails (sorted)', 'cells': list(tails), 'states': istates(st_t)}], 'note': note, 'line': ln, 'vars': {'x': x, 'pos': i, 'LIS length': len(tails)}})
    frames.append({'arrays': [{'name': 'nums', 'cells': nums, 'states': {}}, {'name': 'tails (sorted)', 'cells': list(tails), 'states': istates({q: 'found' for q in range(len(tails))})}], 'note': f'LIS length = len(tails) = {len(tails)}. Note: tails is NOT itself the subsequence, only its length is meaningful.', 'line': 8, 'vars': {'answer': len(tails)}})
    return V('LIS in O(n log n): patience tails on [10,9,2,5,3,7,101,18]', 'array', frames, code=code(lines)), len(tails)

def act_is(*a): return False

def lis_n2_visual():
    nums = [3, 1, 4, 1, 5, 9, 2, 6]
    lines = ['dp = [1] * n', 'for i in range(n):', '    for j in range(i):', '        if nums[j] < nums[i]:', '            dp[i] = max(dp[i], dp[j] + 1)', 'return max(dp)']
    n = len(nums); dp = [1]*n
    frames = [{'arrays': [{'name': 'nums', 'cells': nums, 'states': {}}, {'name': 'dp = LIS ending here', 'cells': list(dp), 'states': {}}], 'note': 'dp[i] = length of the longest increasing subsequence that ENDS at index i. Everyone starts at 1 (the element alone).', 'line': 1}]
    for i in range(1, n):
        cand = [j for j in range(i) if nums[j] < nums[i]]
        for j in cand: dp[i] = max(dp[i], dp[j]+1)
        s = {j: 'compare' for j in cand}
        frames.append({'arrays': [{'name': 'nums', 'cells': nums, 'states': istates({i: 'current', **s}), 'pointers': {'i': i}}, {'name': 'dp = LIS ending here', 'cells': list(dp), 'states': istates({i: 'active'})}], 'note': (f'nums[{i}]={nums[i]}: smaller earlier values at indexes {cand}; best dp[j]+1 = {dp[i]}.' if cand else f'nums[{i}]={nums[i]}: nothing smaller before it, dp stays 1.'), 'line': 5, 'vars': {'i': i, 'dp[i]': dp[i]}})
    frames.append({'arrays': [{'name': 'nums', 'cells': nums, 'states': {}}, {'name': 'dp = LIS ending here', 'cells': list(dp), 'states': istates({dp.index(max(dp)): 'found'})}], 'note': f'Answer = max(dp) = {max(dp)} (not necessarily the last cell).', 'line': 6, 'vars': {'answer': max(dp)}})
    return V('LIS in O(n^2): dp[i] on [3,1,4,1,5,9,2,6]', 'array', frames, code=code(lines))

def topic_lis():
    v1, L = lis_visual()
    return T('lis', SEC, '📈', 'Longest Increasing Subsequence (LIS)',
      'Longest strictly increasing subsequence: an O(n^2) DP and a clever O(n log n) binary-search version.',
      [C('O(n^2) DP', 'dp[i] = longest increasing subsequence ending exactly at i. dp[i] = 1 + max(dp[j]) for j < i with nums[j] < nums[i]. The answer is max(dp), not dp[n-1].'),
       C('Patience / tails idea', 'Keep tails[k] = the smallest possible last value of an increasing subsequence of length k+1. tails is always sorted.'),
       C('Binary search step', 'For each x, find the first tail >= x with bisect_left. If none, append x (longer LIS). Otherwise overwrite that tail with x (a smaller ending is better).', 'Piles of cards: place each card on the leftmost pile whose top is >= it.'),
       C('Variants', 'Use bisect_right for non-decreasing LIS. To rebuild the sequence, store parent links. Related: Russian doll envelopes, longest chain.')],
      [lis_n2_visual(), v1],
      [X('LIS two ways', {'python': 'from bisect import bisect_left\n\ndef lis_n2(nums):\n    dp = [1] * len(nums)\n    for i in range(len(nums)):\n        for j in range(i):\n            if nums[j] < nums[i]:\n                dp[i] = max(dp[i], dp[j] + 1)\n    return max(dp)\n\ndef lis_fast(nums):\n    tails = []\n    for x in nums:\n        i = bisect_left(tails, x)\n        if i == len(tails): tails.append(x)\n        else: tails[i] = x\n    return len(tails)',
         'java': 'static int lisFast(int[] nums) {\n    int[] tails = new int[nums.length];\n    int size = 0;\n    for (int x : nums) {\n        int lo = 0, hi = size;\n        while (lo < hi) {\n            int mid = (lo + hi) / 2;\n            if (tails[mid] < x) lo = mid + 1; else hi = mid;\n        }\n        tails[lo] = x;\n        if (lo == size) size++;\n    }\n    return size;\n}',
         'cpp': 'int lisFast(vector<int>& nums) {\n    vector<int> tails;\n    for (int x : nums) {\n        auto it = lower_bound(tails.begin(), tails.end(), x);\n        if (it == tails.end()) tails.push_back(x);\n        else *it = x;\n    }\n    return tails.size();\n}'},
         dry=[('x=10', 'tails=[10]'), ('x=9', 'tails=[9]'), ('x=2', 'tails=[2]'), ('x=5', 'tails=[2,5]'), ('x=3', 'tails=[2,3]'), ('x=7', 'tails=[2,3,7]'), ('x=101', 'tails=[2,3,7,101]'), ('x=18', 'tails=[2,3,7,18] -> LIS=4')])],
      ['O(n^2): dp[i] ends at i; answer is max(dp).', 'O(n log n): sorted tails + bisect_left.', 'tails stores best endings, not the real subsequence.'],
      ['Reading dp[n-1] as the answer.', 'Using bisect_right for a strict LIS (allows equal values).'],
      {'time': 'O(n^2) or O(n log n)', 'space': 'O(n)'})

def edit_visual(a, b):
    n, m = len(a), len(b)
    lines = ['for i in range(n + 1): dp[i][0] = i', 'for j in range(m + 1): dp[0][j] = j', 'for i in range(1, n + 1):', '    for j in range(1, m + 1):', '        if a[i-1] == b[j-1]:', '            dp[i][j] = dp[i-1][j-1]', '        else:', '            dp[i][j] = 1 + min(dp[i-1][j],      # delete', '                               dp[i][j-1],      # insert', '                               dp[i-1][j-1])    # replace', 'return dp[n][m]']
    dp = [[0]*(m+1) for _ in range(n+1)]
    show = [['']*(m+1) for _ in range(n+1)]
    for i in range(n+1): dp[i][0] = i; show[i][0] = i
    for j in range(m+1): dp[0][j] = j; show[0][j] = j
    frames = [{'grid': copy.deepcopy(show), 'states': gstates({(i, 0): 'done' for i in range(n+1)} | {(0, j): 'done' for j in range(m+1)}), 'note': f'dp[i][j] = min edits to turn the first i letters of "{a}" into the first j letters of "{b}". First row/column: turning to/from empty needs i or j operations.', 'line': [1, 2]}]
    for i in range(1, n+1):
        for j in range(1, m+1):
            if a[i-1] == b[j-1]:
                dp[i][j] = dp[i-1][j-1]; s = {(i, j): 'match', (i-1, j-1): 'compare'}
                note = f'{a[i-1]} == {b[j-1]}: no edit needed, copy the diagonal {dp[i][j]}.'; ln = 6
            else:
                d, ins, r = dp[i-1][j], dp[i][j-1], dp[i-1][j-1]
                dp[i][j] = 1 + min(d, ins, r)
                s = {(i, j): 'active', (i-1, j): 'compare', (i, j-1): 'compare', (i-1, j-1): 'compare'}
                note = f'{a[i-1]} != {b[j-1]}: 1 + min(delete={d}, insert={ins}, replace={r}) = {dp[i][j]}.'; ln = 8
            show[i][j] = dp[i][j]
            frames.append({'grid': copy.deepcopy(show), 'states': gstates(s), 'note': note, 'line': ln, 'vars': {'i': i, 'j': j, 'dp[i][j]': dp[i][j]}})
    i, j = n, m; path = {(n, m): 'found'}; ops = []
    frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': f'Edit distance = {dp[n][m]}. Trace back to list the operations.', 'line': 11, 'vars': {'answer': dp[n][m]}})
    while i > 0 or j > 0:
        if i > 0 and j > 0 and a[i-1] == b[j-1] and dp[i][j] == dp[i-1][j-1]:
            i -= 1; j -= 1; op = 'keep'
        elif i > 0 and j > 0 and dp[i][j] == dp[i-1][j-1]+1:
            op = f'replace {a[i-1]}->{b[j-1]}'; i -= 1; j -= 1
        elif i > 0 and dp[i][j] == dp[i-1][j]+1:
            op = f'delete {a[i-1]}'; i -= 1
        else:
            op = f'insert {b[j-1]}'; j -= 1
        path[(i, j)] = 'found'; ops.append(op)
        frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': f'Traceback step: {op}.', 'vars': {'ops (from the end)': ', '.join(o for o in ops if o != 'keep')}})
    return V(f'Edit distance "{a}" -> "{b}"', 'grid', frames, code=code(lines), rowLabels=['""'] + list(a), colLabels=['""'] + list(b)), dp[n][m]

def topic_edit():
    v, d = edit_visual('horse', 'ros')
    return T('edit-distance', SEC, '✏️', 'Edit Distance (Levenshtein)',
      'Minimum insertions, deletions and replacements to turn one string into another.',
      [C('Problem', 'Given words a and b, each operation (insert a letter, delete a letter, replace a letter) costs 1. Find the fewest operations to make a equal to b.'),
       C('State', 'dp[i][j] = edits to convert a[:i] into b[:j]. Size (n+1) x (m+1).'),
       C('Base cases', 'dp[i][0] = i (delete everything) and dp[0][j] = j (insert everything).'),
       C('Transition', 'If letters match, dp[i][j] = dp[i-1][j-1]. Otherwise 1 + min(dp[i-1][j] delete, dp[i][j-1] insert, dp[i-1][j-1] replace).', 'Up = delete, left = insert, diagonal = replace.'),
       C('Uses', 'Spell checkers, DNA alignment, diff tools, fuzzy search.')],
      [v],
      [X('Edit distance', {'python': 'def edit_distance(a, b):\n    n, m = len(a), len(b)\n    dp = [[0] * (m + 1) for _ in range(n + 1)]\n    for i in range(n + 1): dp[i][0] = i\n    for j in range(m + 1): dp[0][j] = j\n    for i in range(1, n + 1):\n        for j in range(1, m + 1):\n            if a[i-1] == b[j-1]:\n                dp[i][j] = dp[i-1][j-1]\n            else:\n                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])\n    return dp[n][m]',
         'java': 'static int editDistance(String a, String b) {\n    int n = a.length(), m = b.length();\n    int[][] dp = new int[n + 1][m + 1];\n    for (int i = 0; i <= n; i++) dp[i][0] = i;\n    for (int j = 0; j <= m; j++) dp[0][j] = j;\n    for (int i = 1; i <= n; i++)\n        for (int j = 1; j <= m; j++)\n            dp[i][j] = a.charAt(i-1) == b.charAt(j-1) ? dp[i-1][j-1]\n                : 1 + Math.min(dp[i-1][j-1], Math.min(dp[i-1][j], dp[i][j-1]));\n    return dp[n][m];\n}',
         'cpp': 'int editDistance(string a, string b) {\n    int n = a.size(), m = b.size();\n    vector<vector<int>> dp(n + 1, vector<int>(m + 1));\n    for (int i = 0; i <= n; i++) dp[i][0] = i;\n    for (int j = 0; j <= m; j++) dp[0][j] = j;\n    for (int i = 1; i <= n; i++)\n        for (int j = 1; j <= m; j++)\n            dp[i][j] = a[i-1] == b[j-1] ? dp[i-1][j-1]\n                : 1 + min({dp[i-1][j-1], dp[i-1][j], dp[i][j-1]});\n    return dp[n][m];\n}'},
         dry=[('row h', '1 1 2 3'), ('row o', '2 2 1 2'), ('row r', '3 2 2 2'), ('row s', '4 3 3 2'), ('row e', f'5 4 4 {d}')],
         problem='"horse" -> "ros": minimum edits?')],
      ['Three neighbours = three operations (up delete, left insert, diagonal replace).', 'Match costs nothing: copy the diagonal.', 'O(nm) time; can roll to two rows.'],
      ['Forgetting the base row and column.', 'Adding 1 even when the letters match.'],
      {'time': 'O(n x m)', 'space': 'O(n x m), O(m) rolling'})

def path_visual():
    g = [[1, 3, 1, 2], [1, 5, 1, 3], [4, 2, 1, 1]]
    R, Cc = 3, 4
    lines = ['dp[0][0] = grid[0][0]', 'for i in range(R):', '    for j in range(C):', '        if i == 0 and j == 0: continue', '        up   = dp[i-1][j] if i > 0 else INF', '        left = dp[i][j-1] if j > 0 else INF', '        dp[i][j] = grid[i][j] + min(up, left)', 'return dp[R-1][C-1]']
    INF = 10**9
    dp = [[0]*Cc for _ in range(R)]
    show = [['']*Cc for _ in range(R)]
    frames = [{'grid': copy.deepcopy(g), 'states': {}, 'note': 'Cell costs: [[1,3,1,2],[1,5,1,3],[4,2,1,1]]. We move only right or down from top-left to bottom-right and minimise total cost. Table below will hold the cheapest cost to reach each cell.', 'line': 1}]
    for i in range(R):
        for j in range(Cc):
            if i == 0 and j == 0:
                dp[0][0] = g[0][0]; s = {(0, 0): 'active'}; note = 'Start: cost to reach (0,0) is its own cost 1.'
            else:
                up = dp[i-1][j] if i > 0 else INF; left = dp[i][j-1] if j > 0 else INF
                dp[i][j] = g[i][j] + min(up, left)
                s = {(i, j): 'active'}
                if i > 0: s[(i-1, j)] = 'compare'
                if j > 0: s[(i, j-1)] = 'compare'
                note = f'Cell ({i},{j}) costs {g[i][j]}. Arrive from up ({up if up < INF else "none"}) or left ({left if left < INF else "none"}): {g[i][j]} + {min(up, left)} = {dp[i][j]}.'
            show[i][j] = dp[i][j]
            frames.append({'grid': copy.deepcopy(show), 'states': gstates(s), 'note': note, 'line': 7, 'vars': {'i': i, 'j': j, 'dp[i][j]': dp[i][j]}})
    i, j = R-1, Cc-1; path = {(i, j): 'found'}
    frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': f'Minimum path sum = {dp[R-1][Cc-1]}. Trace back choosing the cheaper predecessor.', 'line': 8, 'vars': {'answer': dp[R-1][Cc-1]}})
    while i > 0 or j > 0:
        if i == 0: j -= 1
        elif j == 0: i -= 1
        elif dp[i-1][j] <= dp[i][j-1]: i -= 1
        else: j -= 1
        path[(i, j)] = 'found'
        frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': f'Step back to ({i},{j}).', 'vars': {'i': i, 'j': j}})
    return V('Min path sum on a 3x4 grid', 'grid', frames, code=code(lines)), dp[R-1][Cc-1]

def paths_count_visual():
    R, Cc = 4, 4
    lines = ['dp = [[1] * C for _ in range(R)]', 'for i in range(1, R):', '    for j in range(1, C):', '        dp[i][j] = dp[i-1][j] + dp[i][j-1]', 'return dp[R-1][C-1]']
    dp = [[1]*Cc for _ in range(R)]
    show = [[1 if i == 0 or j == 0 else '' for j in range(Cc)] for i in range(R)]
    frames = [{'grid': copy.deepcopy(show), 'states': {}, 'note': 'Count unique right/down paths in a 4x4 grid. First row and column have exactly 1 path each.', 'line': 1}]
    for i in range(1, R):
        for j in range(1, Cc):
            dp[i][j] = dp[i-1][j]+dp[i][j-1]; show[i][j] = dp[i][j]
            frames.append({'grid': copy.deepcopy(show), 'states': gstates({(i, j): 'active', (i-1, j): 'compare', (i, j-1): 'compare'}), 'note': f'paths to ({i},{j}) = from above {dp[i-1][j]} + from left {dp[i][j-1]} = {dp[i][j]}.', 'line': 4, 'vars': {'i': i, 'j': j, 'paths': dp[i][j]}})
    frames.append({'grid': copy.deepcopy(show), 'states': gstates({(R-1, Cc-1): 'found'}), 'note': f'{dp[R-1][Cc-1]} unique paths. (It equals C(6,3) = 20.)', 'line': 5})
    return V('Unique paths in a 4x4 grid', 'grid', frames, code=code(lines))

def topic_grid():
    v, ans = path_visual()
    return T('grid-paths-dp', SEC, '🗺️', 'Grid Paths & Min Path Sum',
      'DP on a matrix: each cell depends on the cell above and the cell to the left.',
      [C('State', 'dp[i][j] = answer for the sub-grid ending at cell (i,j): number of paths or cheapest cost to get there.'),
       C('Transition', 'Counting paths: dp[i][j] = dp[i-1][j] + dp[i][j-1]. Minimum cost: dp[i][j] = cost[i][j] + min(dp[i-1][j], dp[i][j-1]).'),
       C('Fill order', 'Row by row, left to right, so both dependencies are ready. First row and first column only have one predecessor.'),
       C('Obstacles', 'If a cell is blocked, set dp = 0 (counting) or infinity (minimising). Variants add diagonals (triangle, dungeon game).'),
       C('Space', 'Only the previous row is needed, so one array of length C is enough.')],
      [v, paths_count_visual()],
      [X('Minimum path sum', {'python': 'def min_path_sum(grid):\n    R, C = len(grid), len(grid[0])\n    dp = [[0] * C for _ in range(R)]\n    for i in range(R):\n        for j in range(C):\n            if i == 0 and j == 0:\n                dp[i][j] = grid[0][0]\n            elif i == 0:\n                dp[i][j] = dp[i][j-1] + grid[i][j]\n            elif j == 0:\n                dp[i][j] = dp[i-1][j] + grid[i][j]\n            else:\n                dp[i][j] = grid[i][j] + min(dp[i-1][j], dp[i][j-1])\n    return dp[R-1][C-1]',
         'java': 'static int minPathSum(int[][] g) {\n    int R = g.length, C = g[0].length;\n    int[][] dp = new int[R][C];\n    for (int i = 0; i < R; i++)\n        for (int j = 0; j < C; j++) {\n            if (i == 0 && j == 0) dp[i][j] = g[0][0];\n            else if (i == 0) dp[i][j] = dp[i][j-1] + g[i][j];\n            else if (j == 0) dp[i][j] = dp[i-1][j] + g[i][j];\n            else dp[i][j] = g[i][j] + Math.min(dp[i-1][j], dp[i][j-1]);\n        }\n    return dp[R-1][C-1];\n}',
         'cpp': 'int minPathSum(vector<vector<int>>& g) {\n    int R = g.size(), C = g[0].size();\n    vector<vector<int>> dp(R, vector<int>(C));\n    for (int i = 0; i < R; i++)\n        for (int j = 0; j < C; j++) {\n            if (i == 0 && j == 0) dp[i][j] = g[0][0];\n            else if (i == 0) dp[i][j] = dp[i][j-1] + g[i][j];\n            else if (j == 0) dp[i][j] = dp[i-1][j] + g[i][j];\n            else dp[i][j] = g[i][j] + min(dp[i-1][j], dp[i][j-1]);\n        }\n    return dp[R-1][C-1];\n}'},
         dry=[('row 0', '1 4 5 7'), ('row 1', '2 7 6 9'), ('row 2', f'6 8 7 {ans}')])],
      ['Each cell = f(up, left); fill row by row.', 'Count paths with +, minimise cost with min.', 'Handle the first row/column and blocked cells explicitly.'],
      ['Initialising the whole first row with the same value when obstacles exist.', 'Using min where the problem asks for a count.'],
      {'time': 'O(R x C)', 'space': 'O(C) rolling'})

def pal_visual(s):
    n = len(s)
    lines = ['for i in range(n - 1, -1, -1):', '    dp[i][i] = 1', '    for j in range(i + 1, n):', '        if s[i] == s[j]:', '            dp[i][j] = dp[i+1][j-1] + 2', '        else:', '            dp[i][j] = max(dp[i+1][j], dp[i][j-1])', 'return dp[0][n-1]']
    dp = [[0]*n for _ in range(n)]
    show = [['']*n for _ in range(n)]
    frames = [{'grid': copy.deepcopy(show), 'states': {}, 'note': f'dp[i][j] = longest palindromic subsequence inside s[i..j] of "{s}". Only the upper triangle (i <= j) matters. We fill rows from the bottom up so row i+1 is ready.', 'line': 1}]
    for i in range(n-1, -1, -1):
        dp[i][i] = 1; show[i][i] = 1
        frames.append({'grid': copy.deepcopy(show), 'states': gstates({(i, i): 'done'}), 'note': f'A single letter "{s[i]}" is a palindrome of length 1: dp[{i}][{i}] = 1.', 'line': 2, 'vars': {'i': i}})
        for j in range(i+1, n):
            if s[i] == s[j]:
                inner = dp[i+1][j-1] if j-1 >= i+1 else 0
                dp[i][j] = inner+2; stt = {(i, j): 'match'}
                if j-1 >= i+1: stt[(i+1, j-1)] = 'compare'
                note = f'Ends match ({s[i]} == {s[j]}): inside = {inner}, so {inner} + 2 = {dp[i][j]}.'; ln = 5
            else:
                dp[i][j] = max(dp[i+1][j], dp[i][j-1])
                stt = {(i, j): 'active', (i+1, j): 'compare', (i, j-1): 'compare'}
                note = f'Ends differ ({s[i]} != {s[j]}): drop one end, max({dp[i+1][j]}, {dp[i][j-1]}) = {dp[i][j]}.'; ln = 7
            show[i][j] = dp[i][j]
            frames.append({'grid': copy.deepcopy(show), 'states': gstates(stt), 'note': note, 'line': ln, 'vars': {'i': i, 'j': j, 'dp[i][j]': dp[i][j]}})
    frames.append({'grid': copy.deepcopy(show), 'states': gstates({(0, n-1): 'found'}), 'note': f'Answer dp[0][{n-1}] = {dp[0][n-1]}.', 'line': 8, 'vars': {'answer': dp[0][n-1]}})
    return V(f'Longest palindromic subsequence of "{s}"', 'grid', frames, code=code(lines), rowLabels=list(s), colLabels=list(s)), dp[0][n-1]

def topic_pal():
    v, a = pal_visual('BBCAB')
    return T('palindromic-dp', SEC, '🪞', 'Interval / Palindromic DP (and Matrix Chain)',
      'DP over substrings s[i..j]: solve small intervals first and grow to the whole string.',
      [C('State: an interval', 'dp[i][j] describes the substring (or sub-array) from i to j. There are O(n^2) states.'),
       C('Order: by length', 'Intervals depend on shorter intervals inside them, so iterate by increasing length, or by i from the end and j from i upward.'),
       C('Longest palindromic subsequence', 'If s[i]==s[j]: dp[i][j] = dp[i+1][j-1] + 2. Else max(dp[i+1][j], dp[i][j-1]).'),
       C('Palindromic substring check', 'isPal[i][j] = (s[i]==s[j]) and isPal[i+1][j-1]. Used for palindrome partitioning and counting.'),
       C('Matrix chain multiplication', 'Same family: dp[i][j] = min over split k of dp[i][k] + dp[k+1][j] + cost(i,k,j). It adds an inner loop over k so it is O(n^3).')],
      [v],
      [X('Longest palindromic subsequence', {'python': 'def lps(s):\n    n = len(s)\n    dp = [[0] * n for _ in range(n)]\n    for i in range(n - 1, -1, -1):\n        dp[i][i] = 1\n        for j in range(i + 1, n):\n            if s[i] == s[j]:\n                dp[i][j] = dp[i+1][j-1] + 2\n            else:\n                dp[i][j] = max(dp[i+1][j], dp[i][j-1])\n    return dp[0][n-1]',
         'java': 'static int lps(String s) {\n    int n = s.length();\n    int[][] dp = new int[n][n];\n    for (int i = n - 1; i >= 0; i--) {\n        dp[i][i] = 1;\n        for (int j = i + 1; j < n; j++)\n            dp[i][j] = s.charAt(i) == s.charAt(j) ? dp[i+1][j-1] + 2\n                : Math.max(dp[i+1][j], dp[i][j-1]);\n    }\n    return dp[0][n-1];\n}',
         'cpp': 'int lps(string s) {\n    int n = s.size();\n    vector<vector<int>> dp(n, vector<int>(n, 0));\n    for (int i = n - 1; i >= 0; i--) {\n        dp[i][i] = 1;\n        for (int j = i + 1; j < n; j++)\n            dp[i][j] = s[i] == s[j] ? dp[i+1][j-1] + 2\n                : max(dp[i+1][j], dp[i][j-1]);\n    }\n    return dp[0][n-1];\n}'},
         dry=[('i=4', 'dp[4][4]=1'), ('i=3 (A)', 'dp[3][3]=1, dp[3][4]=1 (A vs B)'), ('i=0', f'dp[0][4] = {a} for "BBCAB"')],
         expl='When j = i+1 and the letters match, dp[i+1][j-1] refers to an empty interval and is treated as 0 (the code above relies on dp being 0 there).')],
      ['Interval DP: dp[i][j] over substrings, filled by growing length.', 'Match ends -> shrink both and add 2; else drop one end.', 'Matrix chain adds a split-point loop: O(n^3).'],
      ['Wrong iteration order: dp[i+1][..] must exist before dp[i][..].', 'Confusing palindromic subsequence with substring.'],
      {'time': 'O(n^2) (O(n^3) for matrix chain)', 'space': 'O(n^2)'})

def mask_visual():
    items = [3, 5, 7]; target = 10
    lines = ['for mask in range(1 << n):', '    total = 0', '    for i in range(n):', '        if mask >> i & 1:', '            total += items[i]', '    if total == target: return True']
    frames = []; cells = []; found = None
    n = 3
    for mask in range(1 << n):
        chosen = [items[i] for i in range(n) if mask >> i & 1]
        total = sum(chosen)
        cells.append(format(mask, '03b'))
        s = {mask: 'found' if total == target else 'active'}
        for k in range(mask): s[k] = 'done'
        frames.append({'cells': list(cells) + ['?']*(7-mask), 'states': istates(s), 'pointers': {'mask': mask}, 'note': f'mask {format(mask, "03b")} (bit i set = take item i of [3,5,7]) picks {chosen if chosen else "nothing"}, sum = {total}.' + (' Equals the target 10!' if total == target else ''), 'line': 6 if total == target else 5, 'vars': {'mask': mask, 'subset': str(chosen), 'sum': total}})
        if total == target: break
    return V('Bitmask enumeration of subsets of [3,5,7], target 10', 'array', frames, code=code(lines))

def topic_mask():
    return T('bitmask-dp', SEC, '🔢', 'DP on Subsets (Bitmask DP)',
      'Encode "which items are used" as the bits of an integer, so a set becomes a DP state. Works for n up to about 20.',
      [C('Set as an integer', 'Bit i of mask is 1 if item i is in the set. There are 2^n masks, from 0 (empty) to 2^n - 1 (all).'),
       C('Bit tricks', 'Test: mask >> i & 1. Add: mask | (1 << i). Remove: mask & ~(1 << i). Count items: bin(mask).count("1").'),
       C('State and transition', 'dp[mask] = best value having already used the items in mask. From dp[mask] try each unused item i and update dp[mask | 1<<i].'),
       C('Travelling salesman', 'dp[mask][last] = shortest route that visited cities in mask and ends at last. O(2^n x n^2) beats n! brute force.'),
       C('When to use', 'Small n (<= 20), "assign each item to a slot", "visit every node once", partition into groups.')],
      [mask_visual()],
      [X('TSP with bitmask DP', {'python': 'def tsp(dist):\n    n = len(dist)\n    INF = float("inf")\n    dp = [[INF] * n for _ in range(1 << n)]\n    dp[1][0] = 0                        # start at city 0\n    for mask in range(1 << n):\n        for last in range(n):\n            if dp[mask][last] == INF: continue\n            for nxt in range(n):\n                if mask >> nxt & 1: continue\n                nm = mask | (1 << nxt)\n                dp[nm][nxt] = min(dp[nm][nxt], dp[mask][last] + dist[last][nxt])\n    full = (1 << n) - 1\n    return min(dp[full][i] + dist[i][0] for i in range(n))',
         'java': 'static int tsp(int[][] d) {\n    int n = d.length, INF = 1_000_000_000;\n    int[][] dp = new int[1 << n][n];\n    for (int[] r : dp) java.util.Arrays.fill(r, INF);\n    dp[1][0] = 0;\n    for (int m = 0; m < (1 << n); m++)\n        for (int last = 0; last < n; last++) {\n            if (dp[m][last] == INF) continue;\n            for (int nx = 0; nx < n; nx++) {\n                if ((m >> nx & 1) == 1) continue;\n                int nm = m | (1 << nx);\n                dp[nm][nx] = Math.min(dp[nm][nx], dp[m][last] + d[last][nx]);\n            }\n        }\n    int best = INF;\n    for (int i = 0; i < n; i++) best = Math.min(best, dp[(1 << n) - 1][i] + d[i][0]);\n    return best;\n}'},
         dry=[('start', 'mask=001, at city 0, cost 0'), ('go to 1', 'mask=011, at 1, cost d[0][1]'), ('go to 2', 'mask=111, at 2, cost d[0][1]+d[1][2]'), ('close tour', 'add d[2][0]')])],
      ['A mask is a set; 2^n states, so n <= ~20.', 'Learn: test, set, clear bit.', 'TSP: dp[mask][last].'],
      ['Using 1 << n with n too big (memory blow-up).', 'Forgetting to mark the starting mask.'],
      {'time': 'O(2^n x n) to O(2^n x n^2)', 'space': 'O(2^n x n)'})

def approach_visual():
    cols = ['Clue in the problem', 'Likely state', 'Typical transition']
    rows = [['min/max cost to reach amount or index', 'dp[i]', 'dp[i] = best over dp[i-k] + cost'],
            ['count the ways to ...', 'dp[i]', 'dp[i] = sum of smaller dp'],
            ['choose items under a capacity', 'dp[i][w]', 'take / skip'],
            ['two strings or two arrays', 'dp[i][j]', 'match -> diagonal, else up/left'],
            ['substring / interval s[i..j]', 'dp[i][j]', 'shrink ends or split at k'],
            ['grid, move right/down', 'dp[r][c]', 'from up and left'],
            ['visit every node / set of items (n<=20)', 'dp[mask]', 'add one bit'],
            ['ends with element i (subsequence)', 'dp[i]', 'look at all j < i']]
    notes = ['Cost or best value up to a position: classic 1D DP (coin change, stairs).', 'Counting with a total in mind: sum the ways of smaller states.', 'Items plus a limit: 0/1 or unbounded knapsack tables.', 'Two sequences compared: LCS, edit distance.', 'Substrings: interval DP, palindromes.', 'Matrix path: each cell from its neighbours.', 'Small n set problems: bitmask DP.', 'Subsequence ending at i: LIS.']
    frames = []
    for k in range(len(rows)):
        frames.append({'tables': [{'name': 'DP recognition table', 'columns': cols, 'rows': rows, 'rowStates': {str(k): 'match'}}], 'note': notes[k]})
    return V('DP recognition table: clue -> state -> transition', 'table', frames)

def topic_approach():
    return T('dp-approach', SEC, '🧭', 'How to Approach Any DP Problem',
      'A repeatable five-step recipe, plus a table that maps problem clues to the right DP shape.',
      [C('Step 1: define the state', 'Say in one English sentence what dp[...] means, for example "dp[i] = fewest coins for amount i". A fuzzy state means a wrong DP.'),
       C('Step 2: write the transition', 'Express dp[state] using smaller states. Ask: what was the last decision? (take or skip, which coin, which split point).'),
       C('Step 3: base cases', 'The smallest states you can answer directly: dp[0], empty string, first row/column. Pick values that do not break min/max (0 for sums, infinity for min).'),
       C('Step 4: order and answer', 'Pick loop order so dependencies are computed first (increasing i, rows top to bottom, shorter intervals first). Say which cell holds the final answer.'),
       C('Step 5: optimise', 'Try the recursion + memo first for correctness, convert to a table, then shrink space by keeping only needed rows.')],
      [approach_visual()],
      [X('Applying the recipe: House Robber', {'python': '# 1. state:  best[i] = max cash using houses 0..i\n# 2. trans:  best[i] = max(best[i-1], best[i-2] + cash[i])\n# 3. base:   best[-1] = best[-2] = 0\n# 4. order:  i from 0 to n-1, answer = best[n-1]\n# 5. space:  only last two values are needed\ndef rob(cash):\n    p2 = p1 = 0\n    for x in cash:\n        p2, p1 = p1, max(p1, p2 + x)\n    return p1'},
         dry=[('state', 'best[i] = max cash from houses 0..i'), ('transition', 'skip i -> best[i-1]; rob i -> best[i-2] + cash[i]'), ('base', 'no houses -> 0'), ('order', 'left to right; answer is last value'), ('check', 'cash [2,7,9,3,1] -> 12')])],
      ['State in a sentence, transition from the last decision.', 'Base cases and fill order prevent bugs.', 'Memo first, then table, then optimise space.', 'Recognise the shape: 1D, knapsack, two strings, interval, grid, mask.'],
      ['Skipping the state definition and coding straight away.', 'Too many dimensions in the state (extra dimensions explode time).'],
      {'time': 'states x transition', 'space': 'states (often reducible)'})

if __name__ == '__main__':
    write_topics('31-dp-patterns.json', [topic_lcs(), topic_lis(), topic_edit(), topic_grid(), topic_pal(), topic_mask(), topic_approach()])
