from dsa3_lib import *
SEC = 'Dynamic Programming'

# ---------------- DP intro: fib call tree ----------------
def fib_tree(n):
    nodes, edges, order = [], [], []   # nodes: dict(id,n,depth,children)
    cnt = [0]
    def build(k, depth):
        nid = f'n{cnt[0]}'; cnt[0] += 1
        node = {'id': nid, 'n': k, 'depth': depth, 'kids': []}
        nodes.append(node)
        if k > 1:
            node['kids'] = [build(k-1, depth+1), build(k-2, depth+1)]
        return node
    root = build(n, 0)
    leafx = [0]
    def lay(nd):
        if not nd['kids']:
            nd['x'] = 40 + leafx[0]*62; leafx[0] += 1
        else:
            for k in nd['kids']: lay(k)
            nd['x'] = sum(k['x'] for k in nd['kids'])/len(nd['kids'])
        nd['y'] = 35 + nd['depth']*62
    lay(root)
    return root, nodes

def intro_tree_visual():
    root, nodes = fib_tree(5)
    dn = [{'id': x['id'], 'x': int(x['x']), 'y': x['y'], 'label': f"f{x['n']}"} for x in nodes]
    de = [{'from': x['id'], 'to': k['id'], 'directed': True} for x in nodes for k in x['kids']]
    W = max(d['x'] for d in dn) + 40
    lines = ['def fib(n):', '    if n <= 1:', '        return n', '    return fib(n-1) + fib(n-2)']
    frames = []
    states = {}; labels = {}
    seen = set(); calls = [0]; repeats = [0]
    def snap(note, line, vars, out=None):
        f = fr(note, line, vars); f['states'] = dict(states); f['labels'] = dict(labels)
        if out: f['out'] = out
        frames.append(f)
    def run(nd):
        calls[0] += 1
        rep = nd['n'] in seen and nd['n'] > 1
        if rep: repeats[0] += 1
        states[nd['id']] = 'error' if rep else 'active'
        snap(f"Call fib({nd['n']})." + (f" fib({nd['n']}) was already solved earlier, so this is repeated work." if rep else ""), 2 if nd['kids'] else 3, {'n': nd['n'], 'calls': calls[0], 'repeated': repeats[0]})
        if nd['kids']:
            val = run(nd['kids'][0]) + run(nd['kids'][1])
        else:
            val = nd['n']
        seen.add(nd['n'])
        if states[nd['id']] != 'error': states[nd['id']] = 'done'
        labels[nd['id']] = f'={val}'
        if nd['n'] > 1 or True:
            snap(f"fib({nd['n']}) returns {val}.", 4 if nd['kids'] else 3, {'n': nd['n'], 'result': val, 'calls': calls[0], 'repeated': repeats[0]})
        return val
    run(root)
    # compress: keep all frames (<=30)
    return V('Naive fib(5): the call tree (red = repeated work)', 'diagram', frames, code=code(lines), diagram={'viewBox': [W, 300], 'nodes': dn, 'edges': de}), len(frames), calls[0]

def fib_memo_visual():
    n = 7
    memo = [None]*(n+1)
    lines = ['memo = {}', 'def fib(n):', '    if n <= 1: return n', '    if n in memo: return memo[n]', '    memo[n] = fib(n-1) + fib(n-2)', '    return memo[n]']
    frames = [];
    def cells(): return ['?' if m is None else m for m in memo]
    stk = []
    def snap(note, line, states, vars):
        f = fr(note, line, vars); f['cells'] = cells(); f['states'] = istates(states)
        f['pointers'] = {'n': stk[-1]} if stk else {}
        f['lists'] = [{'name': 'Call stack', 'items': ['fib(%d)' % x for x in stk], 'kind': 'stack'}]
        frames.append(f)
    hits = [0]
    def fib(k):
        stk.append(k)
        if k <= 1:
            snap(f'fib({k}) is a base case, return {k}.', 3, {k: 'found'}, {'n': k})
            stk.pop(); return k
        if memo[k] is not None:
            hits[0] += 1
            snap(f'memo[{k}] already known = {memo[k]}. Return at once (cache hit #{hits[0]}).', 4, {k: 'match'}, {'n': k, 'hits': hits[0]})
            stk.pop(); return memo[k]
        snap(f'memo[{k}] is empty, we must compute fib({k-1}) + fib({k-2}).', 5, {k: 'active'}, {'n': k})
        a = fib(k-1); b = fib(k-2)
        memo[k] = a+b
        snap(f'Store memo[{k}] = {a} + {b} = {memo[k]}.', 6, {k: 'new'}, {'n': k, 'a': a, 'b': b})
        stk.pop(); return memo[k]
    memo[0] = 0; memo[1] = 1
    fib(n)
    return V('Memoized fib(7): each value computed once', 'array', frames, code=code(lines)), len(frames)

def intro_tab_visual():
    n = 8
    dp = [None]*(n+1); lines = ['dp = [0] * (n + 1)', 'dp[1] = 1', 'for i in range(2, n + 1):', '    dp[i] = dp[i-1] + dp[i-2]']
    dp[0] = 0; dp[1] = 1
    def cells(): return ['?' if m is None else m for m in dp]
    frames = [{'note': 'Tabulation fills the table from the smallest subproblem up. Base cases dp[0]=0, dp[1]=1 are known.', 'line': [1, 2], 'cells': cells(), 'states': istates({0: 'found', 1: 'found'}), 'vars': {'n': n}}]
    for i in range(2, n+1):
        dp[i] = dp[i-1]+dp[i-2]
        frames.append({'note': f'dp[{i}] = dp[{i-1}] + dp[{i-2}] = {dp[i-1]} + {dp[i-2]} = {dp[i]}. No recursion needed.', 'line': 4, 'cells': cells(), 'states': istates({i: 'active', i-1: 'compare', i-2: 'compare'}), 'pointers': {'i': i}, 'vars': {'i': i, 'dp[i]': dp[i]}})
    return V('Tabulation: bottom-up fib(8)', 'array', frames, code=code(lines))

def topic_intro():
    v1, nf, calls = intro_tree_visual()
    v2, _ = fib_memo_visual()
    v3 = intro_tab_visual()
    return T('dp-intro', SEC, '🧩', 'Dynamic Programming: The Big Idea',
      'DP solves a problem by caching answers to repeating subproblems, turning exponential work into polynomial work.',
      [C('Overlapping subproblems', 'A recursive solution often solves the same smaller problem many times. fib(5) calls fib(3) twice and fib(2) three times. DP stores each answer once and reuses it.', 'Writing a phone number on your hand instead of looking it up each time.'),
       C('Optimal substructure', 'The best answer to the big problem is built from best answers to smaller pieces. If both properties hold, DP applies. If subproblems do not overlap, plain divide and conquer is enough.'),
       C('Top-down: memoization', 'Write the natural recursion, then add a cache (dict or array). Before computing, check the cache. Easy to write, only solves needed states, but uses recursion stack.'),
       C('Bottom-up: tabulation', 'Fill a table from the smallest subproblem to the answer using loops. No recursion, easy to shrink memory (keep only the last row or two), but you must pick the right order.'),
       C('Cost = states x transition', 'Time is (number of states) x (work per state). fib has n states and O(1) work each, so O(n) instead of O(2^n).')],
      [v1, v2, v3],
      [X('Fibonacci three ways', {'python': 'from functools import lru_cache\n\ndef fib_naive(n):          # O(2^n)\n    return n if n <= 1 else fib_naive(n-1) + fib_naive(n-2)\n\n@lru_cache(None)\ndef fib_memo(n):           # top-down O(n)\n    return n if n <= 1 else fib_memo(n-1) + fib_memo(n-2)\n\ndef fib_tab(n):            # bottom-up O(n), O(1) space\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a',
         'java': 'import java.util.*;\nclass Fib {\n    static long[] memo = new long[91];\n    static long memoFib(int n) {\n        if (n <= 1) return n;\n        if (memo[n] != 0) return memo[n];\n        return memo[n] = memoFib(n - 1) + memoFib(n - 2);\n    }\n    static long tabFib(int n) {\n        long a = 0, b = 1;\n        for (int i = 0; i < n; i++) { long t = a + b; a = b; b = t; }\n        return a;\n    }\n}',
         'cpp': '#include <vector>\nusing namespace std;\nlong long memo[91];\nlong long memoFib(int n) {\n    if (n <= 1) return n;\n    if (memo[n]) return memo[n];\n    return memo[n] = memoFib(n - 1) + memoFib(n - 2);\n}\nlong long tabFib(int n) {\n    long long a = 0, b = 1;\n    for (int i = 0; i < n; i++) { long long t = a + b; a = b; b = t; }\n    return a;\n}'},
         dry=[('fib_naive(5)', f'{calls} calls in total, many repeated'), ('fib_memo(5)', '9 calls, each n computed once'), ('fib_tab(5)', 'a,b: (0,1)->(1,1)->(1,2)->(2,3)->(3,5)->(5,8); returns 5')],
         problem='Compute the n-th Fibonacci number efficiently.')],
      ['DP = recursion + remembering answers (or loops over a table).', 'Needs overlapping subproblems and optimal substructure.', 'Time = number of states x cost of one transition.', 'Memoization is top-down, tabulation is bottom-up.'],
      ['Forgetting the base case or mixing up the fill order in tabulation.', 'Using DP when subproblems do not overlap (just recursion is fine).', 'Memoizing a function whose answer depends on extra state that is not in the key.'],
      {'time': 'O(states x transition)', 'space': 'O(states), often reducible', 'notes': 'naive fib O(2^n) -> DP O(n)'})

# ---------------- 1D DP ----------------
def coin_visual():
    coins = [1, 2, 5]; A = 11
    lines = ['dp = [0] + [INF] * amount', 'for a in range(1, amount + 1):', '    for c in coins:', '        if c <= a:', '            dp[a] = min(dp[a], dp[a-c] + 1)', 'return dp[amount]']
    INF = float('inf'); dp = [0]+[INF]*A
    sh = lambda: ['inf' if x == INF else x for x in dp]
    frames = [{'note': 'dp[a] = fewest coins to make amount a. dp[0]=0, others start at infinity.', 'line': 1, 'cells': sh(), 'states': istates({0: 'found'}), 'vars': {'coins': str(coins)}}]
    for a in range(1, A+1):
        best = INF; cand = []
        for c in coins:
            if c <= a:
                v = dp[a-c]+1; cand.append(f'dp[{a-c}]+1={v}'); best = min(best, v)
        dp[a] = best
        s = {a: 'active'}
        for c in coins:
            if c <= a: s[a-c] = 'compare'
        frames.append({'note': f'Amount {a}: try each coin: ' + ', '.join(cand) + f'. Best is {best}.', 'line': 5, 'cells': sh(), 'states': istates(s), 'pointers': {'a': a}, 'vars': {'a': a, 'dp[a]': best}})
    frames.append({'note': f'Answer: {dp[A]} coins for amount {A} (5+5+1).', 'line': 6, 'cells': sh(), 'states': istates({A: 'found'}), 'vars': {'answer': dp[A]}})
    return V('Coin change (min coins) coins=[1,2,5], amount=11', 'array', frames, code=code(lines))

def rob_visual():
    h = [2, 7, 9, 3, 1]
    lines = ['prev2, prev1 = 0, 0', 'for x in nums:', '    prev2, prev1 = prev1, max(prev1, prev2 + x)', 'return prev1']
    dp = [0]*len(h)
    frames = []
    for i, x in enumerate(h):
        a = dp[i-1] if i >= 1 else 0
        b = (dp[i-2] if i >= 2 else 0) + x
        dp[i] = max(a, b)
        s = {i: 'active'}
        if i >= 1: s[i-1] = 'compare'
        if i >= 2: s[i-2] = 'compare'
        frames.append({'arrays': [{'name': 'houses', 'cells': h, 'states': istates({i: 'current'}), 'pointers': {'i': i}}, {'name': 'best', 'cells': [dp[k] if k <= i else '?' for k in range(len(h))], 'states': istates(s)}], 'note': f'House {i} (cash {x}): skip it -> {a}, or rob it -> {b} (best up to i-2 plus {x}). Take max = {dp[i]}.', 'line': 3, 'vars': {'i': i, 'skip': a, 'rob': b, 'best': dp[i]}})
    frames.append({'note': f'Answer is the last cell: {dp[-1]} (rob houses with 2, 9, 1).', 'line': 4, 'arrays': [{'name': 'houses', 'cells': h, 'states': {}}, {'name': 'best', 'cells': dp[:], 'states': istates({len(h)-1: 'found'})}], 'vars': {'answer': dp[-1]}})
    return V('House robber [2,7,9,3,1]', 'array', frames, code=code(lines))

def topic_1d():
    return T('dp-1d', SEC, '📏', '1D DP: Stairs, House Robber, Coin Change',
      'One-dimensional DP: dp[i] depends on a few earlier cells. The first thing to master.',
      [C('Pattern', 'The state is a single index i (a position, an amount, a count). The transition looks back at i-1, i-2 or i-coin. Fill left to right.'),
       C('Climbing stairs', 'ways[i] = ways[i-1] + ways[i-2]: you reach step i from step i-1 or i-2. It is Fibonacci in disguise.'),
       C('House robber', 'best[i] = max(best[i-1], best[i-2] + cash[i]). Either skip house i, or rob it and skip its neighbour.', 'Choosing non-adjacent seats to maximise tips.'),
       C('Coin change (min coins)', 'dp[a] = 1 + min(dp[a-c]) over all coins c <= a. Start with dp[0]=0 and infinity elsewhere. If dp[amount] stays infinity, the answer is -1.'),
       C('Space trick', 'When only the last 1-2 cells are used, keep two variables instead of the whole array to get O(1) space.')],
      [coin_visual(), rob_visual()],
      [X('Coin change, min coins', {'python': 'def coin_change(coins, amount):\n    INF = float("inf")\n    dp = [0] + [INF] * amount\n    for a in range(1, amount + 1):\n        for c in coins:\n            if c <= a:\n                dp[a] = min(dp[a], dp[a - c] + 1)\n    return dp[amount] if dp[amount] != INF else -1',
          'java': 'static int coinChange(int[] coins, int amount) {\n    int[] dp = new int[amount + 1];\n    java.util.Arrays.fill(dp, amount + 1);\n    dp[0] = 0;\n    for (int a = 1; a <= amount; a++)\n        for (int c : coins)\n            if (c <= a) dp[a] = Math.min(dp[a], dp[a - c] + 1);\n    return dp[amount] > amount ? -1 : dp[amount];\n}',
          'cpp': 'int coinChange(vector<int>& coins, int amount) {\n    vector<int> dp(amount + 1, amount + 1);\n    dp[0] = 0;\n    for (int a = 1; a <= amount; a++)\n        for (int c : coins)\n            if (c <= a) dp[a] = min(dp[a], dp[a - c] + 1);\n    return dp[amount] > amount ? -1 : dp[amount];\n}'},
          dry=[('a=1', 'coin 1 -> dp[0]+1 = 1'), ('a=3', 'coin1: dp[2]+1=2, coin2: dp[1]+1=2 -> 2'), ('a=5', 'coin 5 -> dp[0]+1 = 1'), ('a=11', 'coin5: dp[6]+1 = 3 (dp[6]=2 via 5+1) -> 3')]),
       X('Climbing stairs and house robber', {'python': 'def climb(n):\n    a, b = 1, 1\n    for _ in range(n - 1):\n        a, b = b, a + b\n    return b\n\ndef rob(nums):\n    prev2 = prev1 = 0\n    for x in nums:\n        prev2, prev1 = prev1, max(prev1, prev2 + x)\n    return prev1',
          'java': 'static int rob(int[] nums) {\n    int prev2 = 0, prev1 = 0;\n    for (int x : nums) {\n        int cur = Math.max(prev1, prev2 + x);\n        prev2 = prev1; prev1 = cur;\n    }\n    return prev1;\n}',
          'cpp': 'int rob(vector<int>& nums) {\n    int prev2 = 0, prev1 = 0;\n    for (int x : nums) {\n        int cur = max(prev1, prev2 + x);\n        prev2 = prev1; prev1 = cur;\n    }\n    return prev1;\n}'},
          dry=[('x=2', 'prev2=0, prev1=2'), ('x=7', 'prev2=2, prev1=max(2,0+7)=7'), ('x=9', 'prev2=7, prev1=max(7,2+9)=11'), ('x=3', 'prev2=11, prev1=max(11,7+3)=11'), ('x=1', 'prev2=11, prev1=max(11,11+1)=12')])],
      ['1D DP: dp[i] from earlier cells; fill left to right.', 'Write the recurrence in words before coding.', 'Coin change min = 1 + min over coins; use infinity as "impossible".', 'Rolling variables cut space to O(1).'],
      ['Initialising min-DP with 0 instead of infinity.', 'Greedy coin choice fails for coins like [1,3,4]; use DP.', 'Off-by-one on the base cases (n=0 and n=1).'],
      {'time': 'O(n) stairs/robber, O(amount x coins) coin change', 'space': 'O(1) to O(amount)'})

# ---------------- 0/1 knapsack ----------------
def knap_visual():
    wts = [1, 3, 4, 5]; vals = [1, 4, 5, 7]; W = 7; n = 4
    lines = ['for i in range(1, n + 1):', '    for w in range(W + 1):', '        dp[i][w] = dp[i-1][w]            # skip item', '        if wt[i-1] <= w:', '            dp[i][w] = max(dp[i][w], dp[i-1][w-wt[i-1]] + val[i-1])  # take', 'return dp[n][W]']
    dp = [[0]*(W+1) for _ in range(n+1)]
    show = [[''] * (W+1) for _ in range(n+1)]
    for w in range(W+1): show[0][w] = 0
    for i in range(n+1): show[i][0] = 0
    frames = [{'grid': copy.deepcopy(show), 'states': gstates({(0, w): 'done' for w in range(W+1)}), 'note': 'Rows = first i items (weights 1,3,4,5 values 1,4,5,7), columns = capacity 0..7. Row 0 (no items) is all 0, and capacity 0 is 0.', 'line': 1, 'vars': {'W': W}}]
    for i in range(1, n+1):
        for w in range(1, W+1):
            skip = dp[i-1][w]; take = None
            wt, v = wts[i-1], vals[i-1]
            dp[i][w] = skip
            s = {(i, w): 'active', (i-1, w): 'compare'}
            if wt <= w:
                take = dp[i-1][w-wt]+v; s[(i-1, w-wt)] = 'compare'
                dp[i][w] = max(skip, take)
            show[i][w] = dp[i][w]
            msg = f'Item {i} (w={wt}, v={v}), capacity {w}: skip = {skip}' + (f', take = dp[{i-1}][{w-wt}]+{v} = {take}. ' if take is not None else f'. Item too heavy ({wt} > {w}). ') + f'Best = {dp[i][w]}.'
            frames.append({'grid': copy.deepcopy(show), 'states': gstates(s), 'note': msg, 'line': 5 if take is not None else 3, 'vars': {'i': i, 'w': w, 'skip': skip, 'take': take if take is not None else '-', 'dp': dp[i][w]}})
    # traceback
    i, w = n, W; path = {(n, W): 'found'}; chosen = []
    frames.append({'grid': copy.deepcopy(show), 'states': gstates({(n, W): 'found'}), 'note': f'Answer dp[4][7] = {dp[n][W]}. Trace back to see which items were taken.', 'line': 6, 'vars': {'answer': dp[n][W]}})
    while i > 0 and w > 0:
        if dp[i][w] != dp[i-1][w]:
            chosen.append(i); w -= wts[i-1]; path[(i-1, w)] = 'found'
            frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': f'dp[{i}][..] differs from the row above, so item {i} (w={wts[i-1]}) was taken. Move up and left by its weight to column {w}.', 'vars': {'taken': str(chosen), 'cap left': w}})
        else:
            path[(i-1, w)] = 'found'
        i -= 1
    frames.append({'grid': copy.deepcopy(show), 'states': gstates(dict(path)), 'note': f'Items taken: {sorted(chosen)} -> weights 3+4=7, values 4+5=9.', 'vars': {'taken': str(sorted(chosen))}})
    return V('0/1 Knapsack table, W=7', 'grid', frames, code=code(lines), rowLabels=['none', 'i1 w1 v1', 'i2 w3 v4', 'i3 w4 v5', 'i4 w5 v7'], colLabels=[str(w) for w in range(W+1)])

def topic_knap():
    return T('knapsack-01', SEC, '🎒', '0/1 Knapsack',
      'Pick items (each at most once) to maximise value within a weight limit. The classic 2D DP table.',
      [C('The problem', 'Each item has a weight and a value. You may take it or leave it, never half. Maximise total value with total weight <= W.'),
       C('State', 'dp[i][w] = best value using only the first i items with capacity w. Rows are items, columns are capacities.'),
       C('Transition', 'dp[i][w] = max(dp[i-1][w], dp[i-1][w-wt] + val). The first term skips item i, the second takes it (only if wt <= w). Both look at the row above.'),
       C('Space optimisation', 'Row i only needs row i-1, so use one array and loop w downward from W to wt. Going downward stops an item being used twice.'),
       C('Traceback', 'Start at dp[n][W]. If dp[i][w] equals dp[i-1][w] the item was skipped; otherwise it was taken, subtract its weight and go up.')],
      [knap_visual()],
      [X('0/1 knapsack, 1D optimised', {'python': 'def knapsack(wt, val, W):\n    dp = [0] * (W + 1)\n    for i in range(len(wt)):\n        for w in range(W, wt[i] - 1, -1):   # downward!\n            dp[w] = max(dp[w], dp[w - wt[i]] + val[i])\n    return dp[W]',
         'java': 'static int knapsack(int[] wt, int[] val, int W) {\n    int[] dp = new int[W + 1];\n    for (int i = 0; i < wt.length; i++)\n        for (int w = W; w >= wt[i]; w--)\n            dp[w] = Math.max(dp[w], dp[w - wt[i]] + val[i]);\n    return dp[W];\n}',
         'cpp': 'int knapsack(vector<int>& wt, vector<int>& val, int W) {\n    vector<int> dp(W + 1, 0);\n    for (int i = 0; i < (int)wt.size(); i++)\n        for (int w = W; w >= wt[i]; w--)\n            dp[w] = max(dp[w], dp[w - wt[i]] + val[i]);\n    return dp[W];\n}'},
         dry=[('item (1,1)', 'dp = [0,1,1,1,1,1,1,1]'), ('item (3,4)', 'dp = [0,1,1,4,5,5,5,5]'), ('item (4,5)', 'dp = [0,1,1,4,5,6,6,9]'), ('item (5,7)', 'dp = [0,1,1,4,5,7,8,9] -> answer dp[7]=9')],
         problem='wt=[1,3,4,5], val=[1,4,5,7], W=7. Maximum value?')],
      ['dp[i][w] = max(skip, take) where take uses row i-1.', 'Time and space O(n x W); space drops to O(W) with a downward loop.', 'W appears in the complexity: it is pseudo-polynomial.', 'Traceback recovers the chosen items.'],
      ['Looping w upward in the 1D version turns it into unbounded knapsack.', 'Forgetting the wt <= w check (negative index).', 'Using greedy by value/weight ratio: wrong for 0/1 (right for fractional).'],
      {'time': 'O(n x W)', 'space': 'O(W) optimised', 'notes': 'pseudo-polynomial in W'})

# ---------------- Unbounded / coin change ways ----------------
def ways_visual():
    coins = [1, 2, 5]; A = 5
    lines = ['ways[0][0..] = 1 at amount 0', 'for i, c in enumerate(coins, 1):', '    for a in range(A + 1):', '        ways[i][a] = ways[i-1][a]          # not using coin c', '        if a >= c:', '            ways[i][a] += ways[i][a-c]     # use coin c again', 'return ways[n][A]']
    n = len(coins)
    dp = [[0]*(A+1) for _ in range(n+1)]
    for i in range(n+1): dp[i][0] = 1
    show = [['']*(A+1) for _ in range(n+1)]
    for i in range(n+1): show[i][0] = 1
    for a in range(1, A+1): show[0][a] = 0
    frames = [{'grid': copy.deepcopy(show), 'states': gstates({(i, 0): 'done' for i in range(n+1)} | {(0, a): 'done' for a in range(1, A+1)}), 'note': 'ways[i][a] = number of combinations using the first i coin types to make amount a. Amount 0 has exactly 1 way (take nothing). With no coins, positive amounts have 0 ways.', 'line': 1, 'vars': {'coins': str(coins), 'A': A}}]
    for i in range(1, n+1):
        c = coins[i-1]
        for a in range(1, A+1):
            up = dp[i-1][a]; left = dp[i][a-c] if a >= c else None
            dp[i][a] = up + (left or 0)
            show[i][a] = dp[i][a]
            s = {(i, a): 'active', (i-1, a): 'compare'}
            if left is not None: s[(i, a-c)] = 'compare'
            frames.append({'grid': copy.deepcopy(show), 'states': gstates(s), 'note': f'Coin {c}, amount {a}: without this coin = {up}' + (f', plus using it once more = ways[{i}][{a-c}] = {left}. ' if left is not None else f'. Coin is bigger than amount, nothing to add. ') + f'Total {dp[i][a]}.', 'line': 6 if left is not None else 4, 'vars': {'coin': c, 'a': a, 'up': up, 'left': left if left is not None else '-', 'ways': dp[i][a]}})
    frames.append({'grid': copy.deepcopy(show), 'states': gstates({(n, A): 'found'}), 'note': f'There are {dp[n][A]} ways to make 5 from [1,2,5]: 5, 2+2+1, 2+1+1+1, 1x5.', 'line': 7, 'vars': {'answer': dp[n][A]}})
    return V('Coin change: number of ways, coins [1,2,5], amount 5', 'grid', frames, code=code(lines), rowLabels=['none', 'coin 1', 'coin 2', 'coin 5'], colLabels=[str(a) for a in range(A+1)])

def topic_unb():
    return T('unbounded-knapsack', SEC, '♾️', 'Unbounded Knapsack & Coin Change (Ways)',
      'Items can be reused any number of times. Counting combinations vs permutations depends on loop order.',
      [C('Unbounded vs 0/1', 'In 0/1 knapsack each item is used once, so the transition reads the row above. In unbounded knapsack you may reuse an item, so the transition also reads the same row (to the left).'),
       C('Counting combinations', 'ways[a] += ways[a - coin] with the coin loop OUTSIDE and the amount loop inside. Each combination is counted once because coins are added in a fixed order.'),
       C('Counting permutations', 'Swap the loops (amount outside, coins inside) and 1+2 and 2+1 are counted separately. That is the climbing-stairs style count.'),
       C('Unbounded max value', 'dp[w] = max(dp[w], dp[w-wt] + val) with w going UPWARD, so the same item can be picked again.'),
       C('Rod cutting', 'Same shape: dp[len] = max over cuts of price[cut] + dp[len-cut].')],
      [ways_visual()],
      [X('Number of ways to make change', {'python': 'def change(amount, coins):\n    ways = [1] + [0] * amount\n    for c in coins:               # coins outer = combinations\n        for a in range(c, amount + 1):\n            ways[a] += ways[a - c]\n    return ways[amount]',
         'java': 'static int change(int amount, int[] coins) {\n    int[] ways = new int[amount + 1];\n    ways[0] = 1;\n    for (int c : coins)\n        for (int a = c; a <= amount; a++)\n            ways[a] += ways[a - c];\n    return ways[amount];\n}',
         'cpp': 'int change(int amount, vector<int>& coins) {\n    vector<int> ways(amount + 1, 0);\n    ways[0] = 1;\n    for (int c : coins)\n        for (int a = c; a <= amount; a++)\n            ways[a] += ways[a - c];\n    return ways[amount];\n}'},
         dry=[('coin 1', 'ways = [1,1,1,1,1,1]'), ('coin 2', 'ways = [1,1,2,2,3,3]'), ('coin 5', 'ways = [1,1,2,2,3,4] -> answer 4')],
         problem='coins=[1,2,5], amount=5. How many combinations?')],
      ['Unbounded: the transition reads the same row, so items repeat.', 'Coins outer loop counts combinations; amount outer counts permutations.', '1D unbounded loops upward; 0/1 loops downward.'],
      ['Wrong loop order gives permutations when combinations are asked.', 'Not initialising ways[0] = 1.'],
      {'time': 'O(n x amount)', 'space': 'O(amount)'})

if __name__ == '__main__':
    write_topics('30-dp.json', [topic_intro(), topic_1d(), topic_knap(), topic_unb()])
