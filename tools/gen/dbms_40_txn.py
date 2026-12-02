from dbms_lib import *
import inspect, itertools, sqlite3

topics = []
S1, S2, S3 = "Transactions", "Concurrency Control", "Recovery"

def src(*fns):
    return "\n\n".join(inspect.getsource(f).rstrip() for f in fns)

def sstr(s):
    return " ".join(f"{o.lower()}{t[1:]}({x})" if o in "RW" else f"{o.lower()}{t[1:]}" for t, o, x in s)

# ---------------------------------------------------------------- 1 ACID + states
STATE_NODES = [
 {"id": "active", "x": 90, "y": 120, "label": "Active", "shape": "box", "w": 100, "h": 40},
 {"id": "pc", "x": 280, "y": 60, "label": "Partially committed", "shape": "box", "w": 150, "h": 40},
 {"id": "com", "x": 500, "y": 60, "label": "Committed", "shape": "box", "w": 110, "h": 40},
 {"id": "fail", "x": 280, "y": 190, "label": "Failed", "shape": "box", "w": 100, "h": 40},
 {"id": "ab", "x": 500, "y": 190, "label": "Aborted", "shape": "box", "w": 100, "h": 40}]
STATE_EDGES = [
 {"from": "active", "to": "pc", "label": "last statement done", "directed": True},
 {"from": "pc", "to": "com", "label": "log flushed", "directed": True},
 {"from": "active", "to": "fail", "label": "error", "directed": True},
 {"from": "pc", "to": "fail", "label": "flush fails", "directed": True},
 {"from": "fail", "to": "ab", "label": "rollback", "directed": True}]
sv = V("diagram", "Transaction state diagram: a successful run and a failed run", [
 {"note": "A transaction starts in the Active state and executes its reads and writes.", "states": {"active": "active"}},
 {"note": "The last statement has run. The changes are still only in memory buffers: Partially committed.", "states": {"active": "done", "pc": "active"}, "edgeStates": {"active-pc": "active"}},
 {"note": "The log is safely on disk. The transaction is Committed. Its effects are now durable and cannot be undone by the DBMS.", "states": {"active": "done", "pc": "done", "com": "found"}, "edgeStates": {"active-pc": "visited", "pc-com": "active"}},
 {"note": "Second run: an error (division by zero, power cut, deadlock victim) hits while Active.", "states": {"active": "error"}},
 {"note": "The transaction moves to Failed: it cannot continue normally.", "states": {"active": "visited", "fail": "error"}, "edgeStates": {"active-fail": "active"}},
 {"note": "Rollback undoes every change using the log. The transaction is now Aborted. The system may restart it or report the error.", "states": {"active": "visited", "fail": "visited", "ab": "remove"}, "edgeStates": {"active-fail": "visited", "fail-ab": "active"}}],
 diagram=diagram(STATE_NODES, STATE_EDGES, (640, 260)))

def transfer_demo():
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE acct(name TEXT PRIMARY KEY, bal INT CHECK(bal >= 0))")
    db.execute("INSERT INTO acct VALUES ('A',100),('B',50)")
    snap = lambda: [list(r) for r in db.execute("SELECT name, bal FROM acct ORDER BY name")]
    fr = [("Start. Transfer 130 from A to B must be all or nothing.", snap(), None)]
    db.execute("BEGIN")
    db.execute("UPDATE acct SET bal = bal + 130 WHERE name='B'")
    fr.append(("Step 1 inside the transaction: credit B with 130. Not committed yet.", snap(), None))
    try:
        db.execute("UPDATE acct SET bal = bal - 130 WHERE name='A'")
        err = None
    except sqlite3.IntegrityError as e:
        err = str(e)
    fr.append((f"Step 2: debit A by 130 fails: CHECK constraint (balance would be -30). Error: {err}", snap(), None))
    db.execute("ROLLBACK")
    fr.append(("ROLLBACK: the credit to B is undone too. Atomicity: all or nothing.", snap(), None))
    return fr
td = transfer_demo()
av = V("table", "Atomicity in action (real SQLite run)", [
 tf(n, tb("acct", ["name", "bal"], rows, rs=({0: "error"} if i == 2 else {i2: "match" for i2 in range(2)} if i == 3 else None))) for i, (n, rows, _) in enumerate(td)])
topics.append(T("acid-states", S1, "⚛️", "Transactions, ACID & States",
 "A transaction is a group of operations that must succeed or fail as one unit.",
 [C("Transaction", "A logical unit of work, such as 'move 500 from account A to B'. It is a sequence of reads and writes that takes the database from one consistent state to another. In SQL it sits between BEGIN and COMMIT or ROLLBACK.", "A bank transfer: either both the debit and the credit happen, or neither."),
  C("Atomicity and Consistency", "Atomicity: all operations happen or none do (the recovery manager enforces it with a log). Consistency: a transaction that starts in a valid state ends in a valid state (constraints, and the programmer's logic, enforce it).", None),
  C("Isolation and Durability", "Isolation: concurrent transactions behave as if run one at a time (the concurrency-control manager). Durability: once committed, the effects survive crashes (log on disk, WAL).", "Isolation is separate checkout desks; durability is the receipt you keep."),
  C("States", "Active -> Partially committed -> Committed. On error: Active or Partially committed -> Failed -> Aborted. After an abort the system can restart the transaction (if the cause was not a logic bug) or kill it.", None),
  C("Who guarantees what", "Atomicity and Durability: recovery component (logging). Isolation: concurrency control (locks, timestamps, MVCC). Consistency: the application together with integrity constraints.", None)],
 [sv, av],
 [EX("Transfer as a transaction", "BEGIN;\nUPDATE acct SET bal = bal - 130 WHERE name = 'A';\nUPDATE acct SET bal = bal + 130 WHERE name = 'B';\nCOMMIT;   -- or ROLLBACK; if anything went wrong", [(n[:60], "; ".join(f"{a}={b}" for a, b in rows)) for n, rows, _ in td], "A has 100 and the debit of 130 violates CHECK(bal >= 0); rolling back also removes the credit to B.")],
 ["ACID = Atomicity, Consistency, Isolation, Durability", "Committed means durable; aborted means as if it never ran", "Failed and Aborted are different states: rollback happens between them"],
 ["Mixing up Consistency with Isolation: consistency is about valid states, isolation about concurrency", "DDL statements often auto-commit, so they cannot be rolled back in many systems"]))

# ---------------------------------------------------------------- 2 schedules and conflicts
def conflicts(sched):
    out = []
    for i, (t1, o1, x1) in enumerate(sched):
        for j in range(i + 1, len(sched)):
            t2, o2, x2 = sched[j]
            if t1 != t2 and x1 == x2 and "W" in (o1, o2):
                out.append((i, j))
    return out

SCH = [("T1", "R", "A"), ("T1", "W", "A"), ("T2", "R", "A"), ("T2", "W", "A"), ("T1", "R", "B"), ("T1", "W", "B"), ("T2", "R", "B"), ("T2", "W", "B")]
SERIAL = [s for t in ("T1", "T2") for s in SCH if s[0] == t]
def timeline_for(s, title):
    bars = [{"row": t, "start": i, "end": i + 1, "label": f"{o}({x})", "color": 0 if t == "T1" else 1} for i, (t, o, x) in enumerate(s)]
    return V("timeline", title, [{"note": f"Time {k}: " + (f"{s[k-1][0]} runs {s[k-1][1]}({s[k-1][2]})" if k else "start"), "time": k} for k in range(len(s) + 1)],
             rows=["T1", "T2"], bars=bars, maxTime=len(s))
cf = conflicts(SCH)
topics.append(T("schedules-conflicts", S1, "🗓️", "Schedules & Conflicting Operations",
 "A schedule is the interleaved order in which operations of many transactions run.",
 [C("Schedule", "The chronological order of operations of a set of transactions, keeping each transaction's own order. Serial schedule: one transaction finishes before the next starts. Non-serial: operations interleave.", "Two chefs sharing one kitchen: take turns (serial) or work at the same time (interleaved)."),
  C("Why interleave", "Interleaving keeps the CPU busy while another transaction waits for disk, and improves throughput and response time. But the result must still be correct.", None),
  C("Conflicting operations", "Two operations conflict if they are from different transactions, touch the same item, and at least one is a write. So R-R never conflicts; R-W, W-R and W-W do. Swapping a conflicting pair can change the outcome; swapping non-conflicting pairs cannot.", None),
  C("Counting schedules", "n serial schedules exist for n transactions: n!. A non-serial schedule is 'correct' if it is equivalent to some serial schedule (serializable).", None)],
 [timeline_for(SERIAL, "Serial schedule: T1 completely, then T2"), timeline_for(SCH, "Interleaved schedule: T1 and T2 take turns")],
 [EX("Find the conflicting pairs by code", src(conflicts) + "\n\nS = " + repr(SCH) + "\nfor i, j in conflicts(S):\n    print(S[i], '->', S[j])",
     [(f"op {i} vs op {j}", f"{SCH[i][0]} {SCH[i][1]}({SCH[i][2]}) before {SCH[j][0]} {SCH[j][1]}({SCH[j][2]})") for i, j in cf],
     "The A-conflicts all point T1 -> T2 and the B-conflicts too, so the interleaved schedule is equivalent to the serial order T1, T2.", lang="python")],
 ["Conflict = different txns + same item + at least one write", "n transactions have n! serial schedules", "Non-conflicting operations can be swapped freely"],
 ["Read-read on the same item is NOT a conflict"]))

# ---------------------------------------------------------------- 3 conflict serializability
def conflict_graph(sched):
    edges = set()
    for i, (t1, o1, x1) in enumerate(sched):
        for t2, o2, x2 in sched[i + 1:]:
            if t1 != t2 and x1 == x2 and "W" in (o1, o2):
                edges.add((t1, t2))
    return edges

def has_cycle(nodes, edges):
    adj = {n: [b for a, b in sorted(edges) if a == n] for n in nodes}
    color = {n: 0 for n in nodes}          # 0 white, 1 on stack, 2 done
    def dfs(u):
        color[u] = 1
        for v in adj[u]:
            if color[v] == 1:
                return True                # back edge: cycle
            if color[v] == 0 and dfs(v):
                return True
        color[u] = 2
        return False
    return any(color[n] == 0 and dfs(n) for n in nodes)

def topo_order(nodes, edges):
    indeg = {n: 0 for n in nodes}
    for a, b in edges: indeg[b] += 1
    order, ready = [], sorted(n for n in nodes if indeg[n] == 0)
    while ready:
        n = ready.pop(0); order.append(n)
        for a, b in sorted(edges):
            if a == n:
                indeg[b] -= 1
                if indeg[b] == 0: ready.append(b)
    return order if len(order) == len(nodes) else None

POS = {"T1": (320, 50), "T2": (170, 200), "T3": (470, 200)}
POS2 = {"T1": (170, 120), "T2": (470, 120)}
def graph_visual(title, sched):
    nodes = sorted({t for t, _, _ in sched})
    pos = POS2 if len(nodes) == 2 else POS
    final = sorted(conflict_graph(sched))
    dn = [{"id": n, "x": pos[n][0], "y": pos[n][1], "label": n} for n in nodes]
    de = [{"from": a, "to": b, "directed": True, "label": ""} for a, b in final]
    # edge labels = item of first conflict
    for e in de:
        for i, (t1, o1, x1) in enumerate(sched):
            for t2, o2, x2 in sched[i + 1:]:
                if (t1, t2) == (e["from"], e["to"]) and x1 == x2 and "W" in (o1, o2): e["label"] = x1; break
            if e["label"]: break
    frames, added = [], []
    fr_edges = lambda new=None: {f"{a}-{b}": ("active" if (a, b) == new else "visited" if (a, b) in added else "dim") for a, b in final}
    frames.append({"note": "Schedule: " + sstr(sched) + ". Build the precedence graph: one node per transaction; add Ti -> Tj when an operation of Ti conflicts with a LATER operation of Tj.", "states": {}, "edgeStates": fr_edges(), "lists": [{"name": "Schedule", "items": [sstr([o]) for o in sched], "kind": "list"}]})
    seen = set()
    for j, (t2, o2, x2) in enumerate(sched):
        new = []
        for t1, o1, x1 in sched[:j]:
            if t1 != t2 and x1 == x2 and "W" in (o1, o2) and (t1, t2) not in seen:
                seen.add((t1, t2)); new.append((t1, t2))
        if new:
            added.extend(n for n in new)
            frames.append({"note": f"{sstr([sched[j]])} conflicts with an earlier op on {x2}: add edge " + ", ".join(f"{a} -> {b}" for a, b in new) + ".", "states": {t2: "current"}, "edgeStates": fr_edges(new[-1]), "lists": [{"name": "Schedule", "items": [sstr([o]) for o in sched[:j + 1]], "kind": "list"}]})
    # traced DFS
    adj = {n: [b for a, b in final if a == n] for n in nodes}
    color = {n: 0 for n in nodes}; cyc = []; stack = []
    st = lambda: {n: ("error" if n in cyc else "current" if color[n] == 1 else "done" if color[n] == 2 else "dim") for n in nodes}
    found = [False]
    def dfs(u):
        color[u] = 1; stack.append(u)
        frames.append({"note": f"DFS enters {u} (grey: on the recursion stack).", "states": st(), "edgeStates": fr_edges(), "vars": {"stack": "->".join(stack)}})
        for v in adj[u]:
            if color[v] == 1:
                cyc.extend(stack[stack.index(v):])
                frames.append({"note": f"Edge {u} -> {v} reaches {v}, which is still on the stack: back edge, so there is a CYCLE ({' -> '.join(stack[stack.index(v):] + [v])}).", "states": st(), "edgeStates": {**fr_edges(), f"{u}-{v}": "error"}, "vars": {"stack": "->".join(stack)}})
                found[0] = True; return True
            if color[v] == 0 and dfs(v): return True
        color[u] = 2; stack.pop()
        frames.append({"note": f"{u} is finished (black).", "states": st(), "edgeStates": fr_edges(), "vars": {"stack": "->".join(stack)}})
        return False
    for n in nodes:
        if color[n] == 0 and dfs(n): break
    assert found[0] == has_cycle(nodes, set(final))
    if found[0]:
        frames.append({"note": "Cycle in the precedence graph: NOT conflict serializable. No serial order can give the same result.", "states": st(), "edgeStates": {f"{a}-{b}": ("error" if a in cyc and b in cyc else "visited") for a, b in final}})
    else:
        order = topo_order(nodes, set(final))
        frames.append({"note": f"No cycle: conflict serializable. A topological order is an equivalent serial schedule: {' , '.join(order)}.", "states": {n: "found" for n in nodes}, "edgeStates": {f"{a}-{b}": "visited" for a, b in final}, "out": "equivalent serial order: " + " ".join(order)})
    return V("diagram", title, frames, diagram=diagram(dn, de, (640, 260))), found[0], topo_order(nodes, set(final))
SA = [("T1", "R", "A"), ("T1", "W", "A"), ("T2", "R", "A"), ("T2", "W", "A"), ("T2", "R", "B"), ("T2", "W", "B"), ("T1", "R", "B"), ("T1", "W", "B")]
SB = [("T3", "R", "B"), ("T3", "W", "B"), ("T1", "R", "B"), ("T1", "R", "A"), ("T1", "W", "A"), ("T2", "R", "A"), ("T2", "W", "A")]
gva, cycA, _ = graph_visual("Schedule with a cycle (not serializable)", SA)
gvb, cycB, ordB = graph_visual("Schedule without a cycle (serializable)", SB)
assert cycA and not cycB
topics.append(T("conflict-serializability", S1, "🔀", "Conflict Serializability & Precedence Graph",
 "Test whether an interleaved schedule is equivalent to a serial one by looking for a cycle.",
 [C("Conflict equivalence", "Two schedules are conflict equivalent if they order every pair of conflicting operations the same way. A schedule is conflict serializable if it is conflict equivalent to some serial schedule.", None),
  C("Precedence (conflict) graph", "Nodes are transactions. Draw Ti -> Tj if some operation of Ti conflicts with, and comes before, an operation of Tj. Serializable if and only if the graph is acyclic.", "Edges say 'Ti must run before Tj'. A cycle is a contradiction: each must run first."),
  C("Cycle detection", "Run a depth-first search with three colours. If you meet a grey node (on the current stack) you found a back edge: a cycle. Cost O(V + E).", None),
  C("Equivalent serial order", "If acyclic, any topological order of the graph is a valid equivalent serial schedule. Several orders may exist.", None),
  C("Scope", "Conflict serializable schedules are a subset of view serializable ones. DBMSs use conflict serializability because it is cheap to enforce (locks).", None)],
 [gva, gvb],
 [EX("Precedence graph in Python", src(conflict_graph, has_cycle, topo_order) + "\n\nS = " + repr(SB) + "\nE = conflict_graph(S)\nprint(sorted(E), has_cycle({'T1','T2','T3'}, E))\nprint(topo_order({'T1','T2','T3'}, E))",
     [("Edges of S", ", ".join(f"{a}->{b}" for a, b in sorted(conflict_graph(SB)))), ("has_cycle", str(cycB)), ("serial order", " ".join(ordB))], lang="python"),
  EX("Hand check", None, [("S = " + sstr(SA), "w1(A) before r2(A): T1->T2.  w2(B) before r1(B): T2->T1."), ("Graph", "T1 -> T2 -> T1: cycle"), ("Verdict", "not conflict serializable")], "Exam shortcut: list conflicts item by item, draw the edges, look for a cycle.", lang="text")],
 ["Serializable iff the precedence graph is acyclic", "Topological order = equivalent serial schedule", "Edges only from conflicting pairs, earlier -> later"],
 ["Adding edges for read-read pairs", "Forgetting that Ti -> Tj needs the Ti operation to come first in the schedule"]))

# ---------------------------------------------------------------- 4 view serializability
def view_info(s):
    last_w, reads, cnt = {}, {}, {}
    for t, o, x in s:
        if o == "R":
            k = (t, x, cnt.get((t, x), 0)); cnt[(t, x)] = k[2] + 1
            reads[k] = last_w.get(x, "init")
        else:
            last_w[x] = t
    return reads, dict(last_w)
def serial_of(s, order):
    return [op for t in order for op in s if op[0] == t]
def view_serializable(s):
    txns = sorted({t for t, _, _ in s}); target = view_info(s); res = []
    for p in itertools.permutations(txns):
        res.append((p, view_info(serial_of(s, p)) == target))
    return res
SV = [("T1", "R", "A"), ("T2", "W", "A"), ("T1", "W", "A"), ("T3", "W", "A")]
vres = view_serializable(SV)
vtab = lambda i: tb("serial orders", ["order", "reads-from same?", "final write same?", "view equivalent"],
    [[" ".join(p), "yes" if view_info(serial_of(SV, p))[0] == view_info(SV)[0] else "no", "yes" if view_info(serial_of(SV, p))[1] == view_info(SV)[1] else "no", "YES" if ok else "no"] for p, ok in vres[:i]],
    rs={k: ("found" if vres[k][1] else "dim") for k in range(i)})
vv = V("table", "Is r1(A) w2(A) w1(A) w3(A) view serializable? Try all serial orders", [
 tf("Schedule S: r1(A) w2(A) w1(A) w3(A). It has a cycle T1->T2 (r1 before w2) and T2->T1 (w2 before w1), so it is NOT conflict serializable. Check view equivalence with every serial order: same reads-from and same final write.", tb("serial orders", ["order", "reads-from same?", "final write same?", "view equivalent"], [])),
 *[tf(f"Order {' '.join(vres[i-1][0])}: " + ("matches S: r1 reads the initial value and T3 writes last." if vres[i-1][1] else "differs from S."), vtab(i)) for i in range(1, len(vres) + 1)]])
topics.append(T("view-serializability", S1, "👁️", "View Serializability & Blind Writes",
 "A weaker test than conflict serializability: judge schedules by who reads from whom.",
 [C("View equivalence", "Schedules S and S' are view equivalent if (1) each transaction reads the initial value of an item in S iff it does in S', (2) every read reads the value written by the same transaction in both, and (3) the final write on each item is by the same transaction.", None),
  C("Relationship", "Conflict serializable implies view serializable, but not the other way. The gap consists of schedules containing blind writes (writes without a prior read).", "Overwritten writes are invisible: nobody reads them, so their order does not matter."),
  C("Cost", "Testing view serializability is NP-complete, so real systems enforce the stronger, cheaper conflict serializability.", None),
  C("Recipe for the exam", "Draw the precedence graph first. If acyclic: done (conflict, hence view serializable). If cyclic, look for blind writes and try serial orders.", None)],
 [vv],
 [EX("Brute-force view test", src(view_info, serial_of, view_serializable) + "\n\nS = " + repr(SV) + "\nprint(view_serializable(S))",
     [(" ".join(p), "view equivalent" if ok else "not equivalent") for p, ok in vres], "Only orders ending with T3 keep T3 as the final writer; T1 must come before T2 so that r1 reads the initial value. The answer is T1 T2 T3.", lang="python")],
 ["Conflict serializable => view serializable (not vice versa)", "Difference is caused by blind writes", "View-serializability testing is NP-complete"]))

# ---------------------------------------------------------------- 5 recoverability
def classify(s):
    commit = {t: i for i, (t, o, x) in enumerate(s) if o == "C"}
    recoverable = aca = strict = True; why = []
    last_w = {}
    for i, (t, o, x) in enumerate(s):
        if o in "RW":
            w = last_w.get(x)
            if w and w != t and not (w in commit and commit[w] < i):
                if o == "R":
                    aca = False; why.append(f"op {i}: {t} reads {x} written by uncommitted {w} (dirty read)")
                    if t in commit and not (w in commit and commit[w] < commit[t]):
                        recoverable = False; why.append(f"{t} commits before {w}: not recoverable")
                else:
                    strict = False; why.append(f"op {i}: {t} overwrites {x} of uncommitted {w}")
            if o == "W": last_w[x] = t
    if not recoverable: aca = strict = False
    if not aca: strict = False
    return "strict" if strict else "ACA" if aca else "recoverable" if recoverable else "non-recoverable", why
def parse(txt):
    out = []
    for tok in txt.split():
        o, t = tok[0].upper(), "T" + tok[1]
        out.append((t, o, tok[3] if o in "RW" else "-"))
    return out
RS = ["w1(A) r2(A) c2 c1", "w1(A) r2(A) c1 c2", "w1(A) w2(A) c1 c2", "w1(A) c1 r2(A) w2(A) c2"]
rres = [(t, classify(parse(t))) for t in RS]
rv = V("table", "Classifying four schedules", [
 tf("Classes nest: Strict is inside ACA, which is inside Recoverable. Let us classify four schedules with real code.", tb("schedules", ["schedule", "class"], [])),
 *[tf(f"{t}: {c}. " + ("; ".join(w) if w else "No dirty reads or dirty writes."), tb("schedules", ["schedule", "class"], [[a, b[0]] for a, b in rres[:i + 1]], rs={i: ("error" if rres[i][1][0] == "non-recoverable" else "match")})) for i, (t, (c, w)) in enumerate(rres)]])
topics.append(T("recoverability", S1, "🛟", "Recoverability: Recoverable, ACA & Strict",
 "Serializable is not enough: if a transaction aborts, others must not have depended on its writes.",
 [C("Dirty read", "Tj reads an item written by Ti before Ti commits. If Ti then aborts, Tj has used data that never existed.", None),
  C("Recoverable schedule", "If Tj reads from Ti, then Ti must commit before Tj commits. Otherwise a committed Tj depends on an aborted Ti and cannot be undone (durability vs atomicity clash).", None),
  C("Cascadeless (ACA)", "Transactions read only committed data: no dirty reads, so one abort never forces others to abort. Cascading rollbacks waste work.", "A chain of dominoes: ACA stops them from falling."),
  C("Strict", "No transaction reads OR overwrites an item until the last writer has committed or aborted. Rollback is then just restoring before-images. Strict 2PL produces strict schedules.", None),
  C("Hierarchy", "Strict is a subset of ACA, which is a subset of Recoverable. Serializability and recoverability are independent properties; real systems want both.", None)],
 [rv],
 [EX("Classifier code", src(classify, parse) + "\n\nfor s in " + repr(RS) + ":\n    print(s, '->', classify(parse(s))[0])", [(t, c[0]) for t, c in rres], lang="python")],
 ["Recoverable: commit order follows reads-from order", "ACA: no dirty reads", "Strict: no dirty reads and no dirty writes"],
 ["Believing a serializable schedule is automatically recoverable"]))

# ---------------------------------------------------------------- 6 isolation levels
ISO = [("READ UNCOMMITTED", "possible", "possible", "possible"), ("READ COMMITTED", "prevented", "possible", "possible"), ("REPEATABLE READ", "prevented", "prevented", "possible"), ("SERIALIZABLE", "prevented", "prevented", "prevented")]
iso_f = [
 tf("Account x = 100. T1 will update, T2 will read. Dirty read demo.", tb("x", ["who", "action", "value seen"], [["T1", "UPDATE x = 50 (uncommitted)", ""]])),
 tf("T2 reads x and sees 50, a value that is not committed.", tb("x", ["who", "action", "value seen"], [["T1", "UPDATE x = 50 (uncommitted)", ""], ["T2", "SELECT x", 50]], rs={1: "error"})),
 tf("T1 rolls back. x is 100 again, but T2 already acted on 50: DIRTY READ.", tb("x", ["who", "action", "value seen"], [["T1", "UPDATE x = 50 (uncommitted)", ""], ["T2", "SELECT x", 50], ["T1", "ROLLBACK", ""]], rs={1: "error", 2: "remove"})),
 tf("Non-repeatable read: T2 reads x = 100.", tb("x", ["who", "action", "value seen"], [["T2", "SELECT x", 100]], rs={0: "match"})),
 tf("T1 updates x to 70 and COMMITS in between.", tb("x", ["who", "action", "value seen"], [["T2", "SELECT x", 100], ["T1", "UPDATE x = 70; COMMIT", ""]], rs={1: "active"})),
 tf("T2 reads x again in the same transaction and gets 70: NON-REPEATABLE READ (same row, different value).", tb("x", ["who", "action", "value seen"], [["T2", "SELECT x", 100], ["T1", "UPDATE x = 70; COMMIT", ""], ["T2", "SELECT x", 70]], rs={0: "match", 2: "error"})),
 tf("Phantom: T2 runs SELECT COUNT(*) WHERE dept='CS' and gets 3.", tb("rows", ["who", "action", "result"], [["T2", "COUNT(dept=CS)", 3]], rs={0: "match"})),
 tf("T1 inserts a new CS row and commits. T2 repeats the same query and gets 4: PHANTOM (a new row appeared, existing rows unchanged).", tb("rows", ["who", "action", "result"], [["T2", "COUNT(dept=CS)", 3], ["T1", "INSERT CS row; COMMIT", ""], ["T2", "COUNT(dept=CS)", 4]], rs={2: "error"}))]
topics.append(T("isolation-levels", S1, "🚧", "Isolation Levels & Anomalies",
 "Stronger isolation is safer but slower. SQL defines four levels by which anomalies they allow.",
 [C("Dirty read", "Reading another transaction's uncommitted write.", None),
  C("Non-repeatable read", "Reading the same row twice and getting different values because another transaction committed an UPDATE in between.", None),
  C("Phantom read", "Running the same range query twice and getting different row sets because another transaction committed an INSERT or DELETE.", None),
  C("The four levels", "READ UNCOMMITTED allows all three anomalies, READ COMMITTED stops dirty reads, REPEATABLE READ also stops non-repeatable reads, SERIALIZABLE stops phantoms too. Lost update is prevented by every level except in the weakest ones.", None),
  C("Real systems", "PostgreSQL uses MVCC (snapshot) so its REPEATABLE READ also blocks phantoms but allows write skew; READ UNCOMMITTED behaves as READ COMMITTED. MySQL InnoDB defaults to REPEATABLE READ; Oracle and PostgreSQL default to READ COMMITTED.", None)],
 [V("table", "Dirty read, non-repeatable read, phantom", iso_f),
  V("table", "Which anomaly each level allows", [tf(f"{n}: dirty read {a}, non-repeatable read {b}, phantom {c}.", tb("isolation levels", ["level", "dirty read", "non-repeatable", "phantom"], [list(r) for r in ISO[:i + 1]], rs={i: "active"}, cs={(i, k): ("error" if r[k] == "possible" else "found") for k in (1, 2, 3)})) for i, r in enumerate(ISO) for n, a, b, c in [r]])],
 [EX("Setting a level", "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;\nBEGIN;\nSELECT balance FROM acct WHERE id = 1;\n-- another session updates and commits balance here\nSELECT balance FROM acct WHERE id = 1;   -- same value as the first read\nCOMMIT;", [("READ COMMITTED", "second SELECT would show the new value"), ("REPEATABLE READ", "second SELECT shows the old value")], "Locking systems hold read locks till commit; MVCC systems read from a snapshot.")],
 ["Higher isolation = fewer anomalies but less concurrency", "Dirty < non-repeatable < phantom in severity of what each level stops", "Only SERIALIZABLE guarantees serial-equivalent results"],
 ["Non-repeatable read concerns an existing row, phantom concerns new or removed rows", "Defaults differ across databases"]))

# ================================================================ CONCURRENCY CONTROL
class LockSim:
    def __init__(self, txns):
        self.txns = txns; self.pos = {t: 0 for t in txns}; self.status = {t: "running" for t in txns}
        self.locks = {}; self.waiting = {}; self.t = 0; self.ev = []; self.intervals = []; self.held_since = {}
    def holders(self, item): return self.locks.get(item, ("", set()))[1]
    def compatible(self, t, item, mode):
        if item not in self.locks or not self.locks[item][1]: return True
        m, h = self.locks[item]
        if h == {t}: return True
        return m == "S" and mode == "S"
    def grant(self, t, item, mode):
        if item in self.locks and self.locks[item][1]:
            m, h = self.locks[item]
            self.locks[item] = ("X" if "X" in (m, mode) else "S", h | {t})
        else: self.locks[item] = (mode, {t})
        self.held_since.setdefault((t, item), (self.t, mode))
    def waitfor(self):
        e = set()
        for t, (item, mode) in self.waiting.items():
            for h in self.holders(item):
                if h != t: e.add((t, h))
        return e
    def cycle_nodes(self):
        e = self.waitfor(); nodes = set(self.txns)
        for n in sorted(nodes):
            stack = []
            def dfs(u):
                if u in stack: return stack[stack.index(u):]
                stack.append(u)
                for a, b in sorted(e):
                    if a == u:
                        r = dfs(b)
                        if r: return r
                stack.pop(); return None
            r = dfs(n)
            if r: return r
        return None
    def release(self, t):
        for item in list(self.locks):
            m, h = self.locks[item]
            if t in h:
                h = h - {t}
                if h: self.locks[item] = (m, h)
                else: del self.locks[item]
        for (tt, item), (s, mode) in list(self.held_since.items()):
            if tt == t:
                self.intervals.append((t, item, s, self.t, mode)); del self.held_since[(tt, item)]
        self.retry_waiters()
    def retry_waiters(self):
        for w in list(self.waiting):
            item, mode = self.waiting[w]
            if self.compatible(w, item, mode):
                self.grant(w, item, mode); del self.waiting[w]; self.pos[w] += 1; self.status[w] = "running"
                self.note(f"{w} gets its lock on {item} ({mode}) and its operation runs.")
    def snap(self):
        return {"locks": [[i, m, ",".join(sorted(h)), ",".join(w for w, (it, md) in self.waiting.items() if it == i)] for i, (m, h) in sorted(self.locks.items())] or [["-", "-", "-", "-"]],
                "txns": [[t, ("done: " + self.txns[t][self.pos[t]] if False else (f"{self.txns[t][self.pos[t]][0]}({self.txns[t][self.pos[t]][1]})" if self.pos[t] < len(self.txns[t]) else "commit")) if self.status[t] in ("running", "blocked") else "-", self.status[t]] for t in sorted(self.txns)],
                "wf": sorted(self.waitfor()), "t": self.t}
    def note(self, text, **extra):
        d = {"note": text, **self.snap()}; d.update(extra); self.ev.append(d)
    def turn(self, t):
        self.t += 1
        if self.status[t] in ("committed", "aborted"): return
        if t in self.waiting:
            self.note(f"{t} is still blocked (waiting for a lock), it cannot proceed."); return
        if self.pos[t] >= len(self.txns[t]):
            self.status[t] = "committed"; self.release(t)
            self.note(f"{t} COMMITS and releases all its locks at once (strict 2PL)."); return
        op, item = self.txns[t][self.pos[t]]; mode = "S" if op == "R" else "X"
        if self.compatible(t, item, mode):
            self.grant(t, item, mode); self.pos[t] += 1
            self.note(f"{t}: lock-{mode}({item}) granted, then {op}({item}) executes.")
        else:
            self.waiting[t] = (item, mode); self.status[t] = "blocked"
            self.note(f"{t}: wants {mode}-lock on {item} but {','.join(sorted(self.holders(item) - {t}))} holds a conflicting lock. {t} WAITS.")
    def abort(self, t):
        self.status[t] = "aborted"; self.waiting.pop(t, None)
        self.note(f"{t} is chosen as victim and ABORTED: its changes are rolled back and its locks released.")
        self.release(t)

def lock_visual(title, sim):
    frames = []
    for e in sim.ev:
        frames.append(tf(e["note"], tb("lock table", ["item", "mode", "holders", "waiting"], e["locks"]), tb("transactions", ["txn", "next op", "status"], e["txns"], rs={i: ("error" if r[2] == "blocked" else "found" if r[2] == "committed" else "remove" if r[2] == "aborted" else "match") for i, r in enumerate(e["txns"])}), vars={"step": e["t"]}))
    return V("table", title, frames)

T2PL = {"T1": [("W", "A"), ("W", "B")], "T2": [("R", "A"), ("R", "B")]}
sim1 = LockSim(T2PL)
sim1.note("Initial: T1 = W(A) W(B) commit; T2 = R(A) R(B) commit. Each op needs a lock first; locks are kept until commit (strict 2PL).")
for t in ["T1", "T2", "T1", "T1", "T2", "T2", "T2"]: sim1.turn(t)
lv1 = lock_visual("Strict 2PL run: T2 waits for T1", sim1)
bars = [{"row": t, "start": s, "end": max(e, s + 0.5), "label": f"{m}({i})", "color": {"A": 2, "B": 3}[i]} for t, i, s, e, m in sim1.intervals]
lv2 = V("timeline", "Lock hold intervals (from the run)", [{"note": f"Time {k}.", "time": k} for k in range(sim1.t + 1)], rows=["T1", "T2"], bars=bars, maxTime=sim1.t)
LOCKCODE = '''def can_grant(lock_table, item, txn, mode):
    holders = lock_table.get(item, {})          # txn -> 'S' or 'X'
    others = {t: m for t, m in holders.items() if t != txn}
    if not others:
        return True                              # free, or upgrade by sole holder
    return mode == 'S' and all(m == 'S' for m in others.values())

def acquire(lock_table, wait_q, item, txn, mode):
    if can_grant(lock_table, item, txn, mode):
        cur = lock_table.setdefault(item, {})
        cur[txn] = 'X' if 'X' in (mode, cur.get(txn, 'S')) else 'S'
        return 'granted'
    wait_q.setdefault(item, []).append((txn, mode))
    return 'wait'

def release_all(lock_table, txn):                # called only at commit/abort
    for item in list(lock_table):
        lock_table[item].pop(txn, None)
        if not lock_table[item]:
            del lock_table[item]'''
topics.append(T("locks-2pl", S2, "🔐", "Locks & Two-Phase Locking (2PL)",
 "Shared and exclusive locks, plus the two-phase rule that guarantees serializability.",
 [C("Lock modes", "Shared (S) lock for reads: many holders allowed. Exclusive (X) lock for writes: one holder only. Compatibility: S-S ok; S-X, X-S, X-X conflict and the requester waits.", "A library book: many can read it in the room together, but only one person can write in it."),
  C("Two-phase locking", "Each transaction has a growing phase (only acquire locks) then a shrinking phase (only release). Once it releases any lock it may never acquire another. The point of the first release is the lock point. 2PL guarantees conflict serializability (equivalent serial order = order of lock points).", None),
  C("Strict and rigorous 2PL", "Strict 2PL: hold all EXCLUSIVE locks until commit or abort. Rigorous 2PL: hold ALL locks until commit. Both give strict schedules (no cascading aborts) and are what real systems use.", None),
  C("Upgrade and downgrade", "A transaction holding S may upgrade to X if it is the only holder (growing phase). Downgrading X to S is allowed in the shrinking phase.", None),
  C("What 2PL does not give", "2PL allows deadlock (two txns waiting for each other) and basic 2PL allows cascading rollback. Not every serializable schedule is 2PL.", None)],
 [lv1, lv2],
 [EX("Lock manager core", LOCKCODE, [(e["note"][:70], "; ".join(f"{r[0]}:{r[1]}:{r[2]}" for r in e["locks"])) for e in sim1.ev[1:6]], "The dry run reproduces the first steps of the visual above.", lang="python")],
 ["S shares, X excludes", "2PL: never acquire after the first release", "Strict 2PL holds X locks until commit", "2PL => conflict serializable, but deadlocks are possible"],
 ["Releasing a lock early 'to be nice' breaks serializability", "2PL does not prevent deadlock"]))

# deadlock
DL = {"T1": [("W", "A"), ("W", "B")], "T2": [("W", "B"), ("W", "A")]}
sim2 = LockSim(DL)
sim2.note("T1 = W(A) then W(B). T2 = W(B) then W(A). They need the same two items in opposite order.")
cyc = None
for t in ["T1", "T2", "T1", "T2"]:
    sim2.turn(t)
cyc = sim2.cycle_nodes(); assert cyc
sim2.note(f"Wait-for graph has a cycle {' -> '.join(cyc + [cyc[0]])}: DEADLOCK. Nobody can ever proceed.")
sim2.abort("T2")
sim2.turn("T1")
sim2.turn("T1")
dl_frames = []
for e in sim2.ev:
    dl_frames.append({"note": e["note"], "states": {"T1": "active" if True else "", "T2": "active"}, "edgeStates": {f"{a}-{b}": ("error" if cyc and "cycle" in e["note"].lower() else "active") for a, b in e["wf"]}})
for f, e in zip(dl_frames, sim2.ev):
    st = {r[0]: ("error" if r[2] == "blocked" else "found" if r[2] == "committed" else "remove" if r[2] == "aborted" else "active") for r in e["txns"]}
    f["states"] = st
    allowed = {"T1-T2", "T2-T1"}
    f["edgeStates"] = {k: ("error" if "DEADLOCK" in e["note"] else "active") for k in {f"{a}-{b}" for a, b in e["wf"]}}
    f["vars"] = {"wait-for edges": ", ".join(f"{a}->{b}" for a, b in e["wf"]) or "none"}
dlv = V("diagram", "Wait-for graph and deadlock detection", dl_frames, diagram=diagram(
 [{"id": "T1", "x": 170, "y": 100, "label": "T1"}, {"id": "T2", "x": 470, "y": 100, "label": "T2"}],
 [{"from": "T1", "to": "T2", "directed": True, "label": "waits for"}, {"from": "T2", "to": "T1", "directed": True, "label": "waits for", "dashed": True}], (640, 200)))
dlt = lock_visual("The same run as lock tables", sim2)
def find_deadlock(waits_for):
    state = {}
    def dfs(u, path):
        state[u] = 1; path.append(u)
        for v in waits_for.get(u, []):
            if state.get(v) == 1: return path[path.index(v):]
            if v not in state:
                r = dfs(v, path)
                if r: return r
        state[u] = 2; path.pop(); return None
    for n in list(waits_for):
        if n not in state:
            r = dfs(n, [])
            if r: return r
    return None
topics.append(T("deadlock-db", S2, "💀", "Deadlock in DBMS: Detection & Prevention",
 "Transactions waiting for each other forever, and how a database breaks the tie.",
 [C("What happens", "T1 holds A and wants B; T2 holds B and wants A. Neither can ever continue. Locking protocols like 2PL allow this.", None),
  C("Detection: wait-for graph", "Nodes are transactions; edge Ti -> Tj means Ti waits for a lock held by Tj. A cycle means deadlock. The DBMS runs a cycle check periodically or on each block, picks a victim (youngest, fewest locks, least work done), aborts it and restarts it. Avoid starvation by aging.", None),
  C("Prevention with timestamps", "Wait-Die (non-preemptive): an older txn may wait for a younger one; a younger requester dies (aborts). Wound-Wait (preemptive): an older requester wounds (aborts) the younger holder; a younger requester waits. Both use the txn's original timestamp so nobody starves and cycles are impossible.", "Wait-die: the young one is polite and backs off. Wound-wait: the old one pushes the young one aside."),
  C("Timeouts and ordering", "Simplest approach: abort anything waiting longer than a timeout. Or lock items in a global order to make cycles impossible (conservative 2PL gets all locks first).", None)],
 [dlv, dlt],
 [EX("Cycle detection in a wait-for graph", src(find_deadlock) + "\n\nprint(find_deadlock({'T1': ['T2'], 'T2': ['T3'], 'T3': ['T1'], 'T4': ['T1']}))\nprint(find_deadlock({'T1': ['T2'], 'T2': []}))",
     [("3-cycle graph", str(find_deadlock({'T1': ['T2'], 'T2': ['T3'], 'T3': ['T1'], 'T4': ['T1']}))), ("chain graph", str(find_deadlock({'T1': ['T2'], 'T2': []})))], "T4 waits on the cycle but is not part of it; aborting any one cycle member frees it too.", lang="python"),
  EX("Wait-die vs wound-wait", None, [("Requester older than holder", "wait-die: WAIT.  wound-wait: holder is WOUNDED (aborted)"), ("Requester younger than holder", "wait-die: requester DIES.  wound-wait: requester WAITS")], "Timestamp: smaller = older.", lang="text")],
 ["Deadlock = cycle in the wait-for graph", "Detect and abort a victim, or prevent with wait-die/wound-wait", "Restarted txns keep their old timestamp to avoid starvation"],
 ["Confusing the wait-for graph with the precedence graph"]))

# timestamp ordering
def to_sim(ops, ts, thomas=False):
    rts, wts, dead, log = {}, {}, set(), []
    for t, o, x in ops:
        if t in dead:
            log.append((t, o, x, "skipped: txn already aborted", None)); continue
        r, w = rts.get(x, 0), wts.get(x, 0)
        if o == "R":
            if ts[t] < w:
                dead.add(t); res = f"TS({t})={ts[t]} < WTS({x})={w}: value already overwritten by a younger txn -> ABORT {t}"
            else:
                rts[x] = max(r, ts[t]); res = f"TS={ts[t]} >= WTS={w}: read ok, RTS({x})={rts[x]}"
        else:
            if ts[t] < r:
                dead.add(t); res = f"TS({t})={ts[t]} < RTS({x})={r}: a younger txn already read {x} -> ABORT {t}"
            elif ts[t] < w:
                if thomas: res = f"TS={ts[t]} < WTS({x})={w}: obsolete write, Thomas rule IGNORES it"
                else:
                    dead.add(t); res = f"TS({t})={ts[t]} < WTS({x})={w}: write arrives too late -> ABORT {t}"
            else:
                wts[x] = ts[t]; res = f"write ok, WTS({x})={ts[t]}"
        log.append((t, o, x, res, (dict(rts), dict(wts), set(dead))))
    return log
TSOPS = [("T2", "R", "A"), ("T3", "W", "A"), ("T1", "W", "A"), ("T3", "W", "B"), ("T2", "W", "B"), ("T1", "R", "B")]
TS = {"T1": 1, "T2": 2, "T3": 3}
def to_visual(title, thomas):
    log = to_sim(TSOPS, TS, thomas); frames = []
    rts, wts, dead = {}, {}, set()
    frames.append(tf("Timestamps: T1=1, T2=2, T3=3 (older = smaller). Every item keeps RTS (largest TS that read it) and WTS (largest TS that wrote it).", tb("items", ["item", "RTS", "WTS"], [["A", 0, 0], ["B", 0, 0]]), tb("txns", ["txn", "TS", "status"], [[t, TS[t], "active"] for t in sorted(TS)])))
    for t, o, x, res, st in log:
        if st: rts, wts, dead = st
        bad = "ABORT" in res
        frames.append(tf(f"{o.lower()}{t[1:]}({x}): {res}.", tb("items", ["item", "RTS", "WTS"], [[i, rts.get(i, 0), wts.get(i, 0)] for i in "AB"], rs={"AB".index(x): "error" if bad else "match"}),
                         tb("txns", ["txn", "TS", "status"], [[tt, TS[tt], "ABORTED" if tt in dead else "active"] for tt in sorted(TS)], rs={i: "remove" for i, tt in enumerate(sorted(TS)) if tt in dead})))
    return V("table", title, frames), log
tv1, tlog1 = to_visual("Basic timestamp ordering", False)
tv2, tlog2 = to_visual("Same schedule with Thomas write rule", True)
topics.append(T("timestamp-ordering", S2, "⏱️", "Timestamp Ordering Protocol",
 "No locks: older transactions must appear to run first, and late operations are aborted.",
 [C("Idea", "Each transaction gets a unique timestamp TS(T) when it starts. The schedule must be equivalent to the serial schedule in timestamp order. Each item X stores RTS(X) and WTS(X).", None),
  C("Read rule", "Read(X) by T: if TS(T) < WTS(X), T would read a value from its future: abort T. Else allow and set RTS(X) = max(RTS(X), TS(T)).", None),
  C("Write rule", "Write(X) by T: if TS(T) < RTS(X) (a younger txn already read the old value) or TS(T) < WTS(X) (a younger txn already wrote), abort T. Else allow and set WTS(X) = TS(T).", None),
  C("Thomas write rule", "If TS(T) >= RTS(X) but TS(T) < WTS(X), the write is obsolete: nobody will ever read it. Just ignore it instead of aborting. This allows some view-serializable schedules.", None),
  C("Properties", "Conflict serializable, deadlock free (nobody waits), but may starve and may cause cascading rollbacks (not recoverable by itself; needs extra rules like commit dependencies).", None)],
 [tv1, tv2],
 [EX("Timestamp ordering rules", '''def to_read(x, ts):
    if ts < WTS[x]:
        return 'abort'
    RTS[x] = max(RTS[x], ts)
    return 'ok'

def to_write(x, ts, thomas=False):
    if ts < RTS[x]:
        return 'abort'
    if ts < WTS[x]:
        return 'ignore' if thomas else 'abort'
    WTS[x] = ts
    return 'ok\'''', [(f"{o.lower()}{t[1:]}({x})", r) for t, o, x, r, _ in tlog1], "The log above is the basic run; Thomas rule changes only w2(B): ignored instead of aborting T2.", lang="python")],
 ["Smaller timestamp = older = must come first", "Late read or write => abort and restart with a new timestamp", "Thomas rule ignores obsolete writes", "Deadlock free, but starvation and cascading aborts are possible"],
 ["Aborted transactions restart with a NEW (larger) timestamp"]))

# MVCC
class MVCC:
    def __init__(self):
        self.clock = 0; self.versions = {}; self.txn = {}; self.status = {}
    def put_initial(self, k, v): self.versions.setdefault(k, []).append([v, 0, None])
    def begin(self, t): self.clock += 1; self.txn[t] = {"snap": self.clock, "writes": {}}; self.status[t] = "active"
    def read(self, t, k):
        if k in self.txn[t]["writes"]: return self.txn[t]["writes"][k]
        for v, b, e in reversed(self.versions[k]):
            if b <= self.txn[t]["snap"] and (e is None or e > self.txn[t]["snap"]): return v
    def write(self, t, k, v): self.txn[t]["writes"][k] = v
    def commit(self, t):
        for k in self.txn[t]["writes"]:
            if self.versions[k][-1][1] > self.txn[t]["snap"]:
                self.status[t] = "aborted"; return False
        self.clock += 1
        for k, v in self.txn[t]["writes"].items():
            self.versions[k][-1][2] = self.clock; self.versions[k].append([v, self.clock, None])
        self.status[t] = "committed"; return True
m = MVCC(); m.put_initial("x", 100)
mv = lambda note, hl=None: tf(note, tb("versions of x", ["value", "begin_ts", "end_ts"], [[v, b, "inf" if e is None else e] for v, b, e in m.versions["x"]], rs=hl or {}), tb("txns", ["txn", "snapshot", "status", "pending write"], [[t, m.txn[t]["snap"], m.status[t], str(m.txn[t]["writes"].get("x", "-"))] for t in sorted(m.txn)] or [["-", "-", "-", "-"]]))
mf = [mv("Item x has one version: value 100, valid from timestamp 0 to infinity.")]
m.begin("T1"); mf.append(mv("T1 begins: it receives snapshot timestamp 1 and sees only versions committed at or before 1."))
m.begin("T2"); mf.append(mv("T2 begins with snapshot 2."))
m.write("T2", "x", 150); mf.append(mv("T2 writes x = 150. The write is buffered; no new version is visible yet."))
ok = m.commit("T2"); mf.append(mv("T2 commits at ts 3: a NEW version (150, begin 3) is added and the old version is closed (end 3). Nothing was overwritten.", {0: "dim", 1: "new"}))
r1 = m.read("T1", "x"); mf.append(mv(f"T1 reads x: its snapshot is 1, so it sees the old version: {r1}. Readers never block on writers.", {0: "match"}))
m.begin("T3"); r3 = m.read("T3", "x"); mf.append(mv(f"T3 begins (snapshot 4) and reads x = {r3}, the latest committed version.", {1: "match"}))
m.write("T1", "x", 120); okT1 = m.commit("T1"); mf.append(mv(f"T1 tries to write x = 120 and commit. Another txn committed x (ts 3) after T1's snapshot (1): write-write conflict. First committer wins, so T1 is ABORTED (commit returned {okT1}).", {1: "error"}))
assert (r1, r3, okT1) == (100, 150, False)
topics.append(T("mvcc", S2, "🗂️", "Multi-Version Concurrency Control (MVCC)",
 "Keep several versions of each row so readers never block writers.",
 [C("Idea", "Instead of overwriting, every write creates a new version stamped with begin and end timestamps. A reader picks the version that was valid at its snapshot time. Readers never block writers and writers never block readers.", "Wikipedia history: editors keep adding revisions while you read an older one."),
  C("Snapshot isolation (SI)", "Each transaction reads from a consistent snapshot taken at its start. Write-write conflicts are detected: first committer wins, the other aborts. Used by PostgreSQL (REPEATABLE READ), Oracle, InnoDB.", None),
  C("Write skew", "SI is not fully serializable. Two txns read overlapping data and write DIFFERENT items, each valid alone but invalid together (two doctors both go off call). Fix with SERIALIZABLE (SSI) or explicit locks (SELECT ... FOR UPDATE).", None),
  C("Costs", "Old versions pile up and need garbage collection (PostgreSQL VACUUM, InnoDB purge). Storage grows when long-running transactions pin old versions.", None)],
 [V("table", "MVCC run: versions of x", mf)],
 [EX("A tiny MVCC engine", src(MVCC.read, MVCC.commit), [("T1 reads", str(r1)), ("T3 reads", str(r3)), ("T1 commit", "aborted (first committer wins)")], lang="python")],
 ["Writes create versions; reads pick the version valid at the snapshot", "Readers and writers do not block each other", "SI aborts on write-write conflict but allows write skew", "Old versions need garbage collection"],
 ["Calling snapshot isolation 'serializable': it is not (write skew)"]))

# ================================================================ RECOVERY
WAL_EV = [("update", "T1", "A", 100, 80), ("update", "T2", "B", 50, 70), ("flush_page", "B"), ("commit", "T1"), ("flush_page", "A"), ("crash",)]
def wal_run(events):
    disk, buf, page_lsn, log, flushed, frames = {"A": 100, "B": 50}, {"A": 100, "B": 50}, {"A": 0, "B": 0}, [], 0, []
    def snap(note, hl=None):
        frames.append(tf(note, tb("log", ["LSN", "record", "on disk?"], [[i + 1, r, "yes" if i + 1 <= flushed else "no (buffer)"] for i, r in enumerate(log)] or [["-", "-", "-"]], rs={i: "found" for i in range(flushed)}),
                         tb("pages", ["page", "buffer value", "disk value", "pageLSN"], [[p, buf[p], disk[p], page_lsn[p]] for p in "AB"], rs=hl or {}), vars={"flushedLSN": flushed}))
    snap("Start: A=100, B=50 on disk and in the buffer pool. Log is empty.")
    for ev in events:
        if ev[0] == "update":
            _, t, p, old, new = ev; log.append(f"<{t}, {p}, {old}, {new}>"); buf[p] = new; page_lsn[p] = len(log)
            snap(f"{t} updates {p}: {old} -> {new}. Log record LSN {len(log)} is appended to the LOG BUFFER first. The page is dirty in memory only.", {"AB".index(p): "active"})
        elif ev[0] == "flush_page":
            p = ev[1]
            if flushed < page_lsn[p]:
                flushed = len(log)
                snap(f"WAL rule: before page {p} (pageLSN {page_lsn[p]}) is written, the log up to LSN {page_lsn[p]} must be forced to disk. Log flushed up to {flushed}.", {"AB".index(p): "match"})
            disk[p] = buf[p]
            snap(f"Page {p} is written to disk (STEAL: it may contain uncommitted data).", {"AB".index(p): "new"})
        elif ev[0] == "commit":
            log.append(f"<{ev[1]} commit>"); flushed = len(log)
            snap(f"{ev[1]} commits: commit record appended and the log is forced to disk. Pages need NOT be written (NO-FORCE). The commit is durable.", {})
        elif ev[0] == "crash":
            snap("CRASH! Buffer pool is lost. Only the disk (log up to flushedLSN + disk pages) survives. Disk shows A=80 (T1 committed) and B=70 (T2 uncommitted, flushed by STEAL).", {0: "found", 1: "error"})
    return frames, log, flushed, disk
walf, wlog, wfl, wdisk = wal_run(WAL_EV)
topics.append(T("wal-logging", S3, "📒", "Logging & Write-Ahead Logging (WAL)",
 "The log is how a database survives crashes: write the intention down before changing the data.",
 [C("Failure types", "Transaction failure (logic error, deadlock victim), system crash (power loss: memory lost, disk fine), media failure (disk dies: needs backups and archived logs).", None),
  C("Log records", "An append-only file of records: <T start>, <T, X, old, new> (update with undo and redo information), <T commit>, <T abort>, checkpoints. Each has a Log Sequence Number (LSN); each page stores the pageLSN of its last change.", "A ship's logbook: a record of every action that can be replayed or reversed."),
  C("WAL rule", "(1) Before a dirty page is written to disk, all log records describing it must be on disk (gives UNDO). (2) A transaction is committed only after its commit record is on disk (gives REDO). Together: log first, data later.", None),
  C("Steal / No-force", "STEAL: dirty pages of uncommitted transactions may be flushed (needs undo). NO-FORCE: committed pages need not be flushed at commit (needs redo). Steal + no-force is the fastest policy and needs both undo and redo, as ARIES does.", None),
  C("Why sequential log", "Commit costs one sequential log write instead of many random page writes.", None)],
 [V("table", "WAL in action: log buffer, pages and flushes", walf)],
 [EX("WAL flush rule in code", '''def flush_page(page):
    if page.page_lsn > log.flushed_lsn:
        log.force(upto=page.page_lsn)       # WAL: log first
    disk.write(page)

def commit(txn):
    log.append(("commit", txn))
    log.force()                              # durable once this returns''', [("Log at crash", "; ".join(wlog)), ("flushedLSN", str(wfl)), ("Disk", str(wdisk))], "After the crash the log has T1's commit (redo A) and T2's update without commit (undo B).", lang="python")],
 ["Log first, data later", "Commit = commit record on disk", "Steal needs UNDO, no-force needs REDO", "pageLSN links each page to the log"],
 ["Forgetting that a commit forces only the log, not the data pages"]))

# undo/redo + checkpoint
LOG = [("start", "T1"), ("upd", "T1", "A", 10, 20), ("start", "T2"), ("upd", "T2", "B", 5, 15), ("commit", "T1"), ("ckpt", ["T2"]), ("start", "T3"), ("upd", "T3", "C", 7, 9), ("upd", "T2", "A", 20, 30), ("commit", "T2")]
def logstr(r):
    k = r[0]
    return {"start": f"<{r[1]} start>", "commit": f"<{r[1]} commit>"}.get(k) or (f"<{r[1]}, {r[2]}, {r[3]}, {r[4]}>" if k == "upd" else f"<checkpoint {{{','.join(r[1])}}}>" if k == "ckpt" else str(r))
def recover(log, disk):
    ck = max([i for i, r in enumerate(log) if r[0] == "ckpt"], default=-1)
    undo = set(log[ck][1]) if ck >= 0 else set()
    steps = []
    db = dict(disk)
    for i in range(ck + 1, len(log)):                    # REDO: repeat history
        r = log[i]
        if r[0] == "start": undo.add(r[1])
        elif r[0] == "commit": undo.discard(r[1])
        elif r[0] == "upd":
            db[r[2]] = r[4]; steps.append(("redo", i, dict(db), set(undo)))
    for i in range(len(log) - 1, -1, -1):               # UNDO losers backwards
        r = log[i]
        if r[0] == "upd" and r[1] in undo:
            db[r[2]] = r[3]; steps.append(("undo", i, dict(db), set(undo)))
    return db, steps, ck, undo
state = {"A": 10, "B": 5, "C": 7}; ck_index = [i for i, r in enumerate(LOG) if r[0] == "ckpt"][0]
for r in LOG[:ck_index]:
    if r[0] == "upd": state[r[2]] = r[4]
disk_at_crash = dict(state)   # checkpoint flushed everything up to the checkpoint; nothing flushed later
final, steps, ckp, undo_set = recover(LOG, disk_at_crash)
assert final == {"A": 30, "B": 15, "C": 7}, final
def rows_log(hl=None): return tb("log", ["#", "record"], [[i, logstr(r)] for i, r in enumerate(LOG)], rs=hl or {})
rf = [tf("Crash after the last record. Disk holds everything up to the checkpoint (A=20, B=15, C=7). Later changes were only in memory and are lost. Log survives.", rows_log({ckp: "active"}), tb("database", ["item", "value"], [[k, v] for k, v in sorted(disk_at_crash.items())]))]
rf.append(tf("Find the last checkpoint (#5). Its active list is {T2}, so undo-list starts as {T2}. Scan forward from there.", rows_log({ckp: "active"}), tb("database", ["item", "value"], [[k, v] for k, v in sorted(disk_at_crash.items())]), vars={"undo-list": "{T2}"}))
for kind, i, db, und in steps:
    r = LOG[i]
    hl = {i: "new" if kind == "redo" else "error"}
    rf.append(tf(("REDO" if kind == "redo" else "UNDO") + f" {logstr(r)}: set {r[2]} = {r[4] if kind == 'redo' else r[3]}" + (" (repeat history, even for txns that may be losers)." if kind == "redo" else " (T3 never committed: restore the old value)."), rows_log(hl), tb("database", ["item", "value"], [[k, v] for k, v in sorted(db.items())], rs={"ABC".index(r[2]): "new"}), vars={"undo-list": "{" + ",".join(sorted(und)) + "}"}))
rf.append(tf("Done: T1 and T2 are committed and their effects (A=30, B=15) are present; T3 is rolled back (C=7). The database is consistent.", rows_log(), tb("database", ["item", "value"], [[k, v] for k, v in sorted(final.items())], rs={0: "found", 1: "found", 2: "found"})))
topics.append(T("undo-redo-checkpoint", S3, "♻️", "Undo/Redo Recovery & Checkpoints",
 "After a crash: redo what committed, undo what did not, starting from the last checkpoint.",
 [C("Log-based recovery", "UNDO uses the old value to roll back uncommitted changes. REDO uses the new value to re-apply committed changes that may not have reached disk. Both must be idempotent (safe to repeat) in case we crash during recovery.", None),
  C("Checkpoint", "Periodically write a checkpoint record (with the list of active transactions) after flushing dirty pages. Recovery then scans only from the last checkpoint instead of the whole log.", "A save point in a video game."),
  C("Recovery algorithm", "1. Find the last checkpoint; undo-list = its active txns. 2. REDO phase: scan forward, re-apply every update; add txns on start, remove them on commit. 3. UNDO phase: scan backward, undo updates of txns in the undo-list.", None),
  C("Deferred vs immediate update", "Deferred modification: writes reach the DB only after commit (needs redo, no undo). Immediate modification: writes may reach the DB before commit (needs undo and redo).", None),
  C("Other techniques", "Shadow paging: copy-on-write page table, atomic switch at commit; no log, but fragmentation and overhead. Media recovery uses backups plus log archives.", None)],
 [V("table", "Recovery run from the last checkpoint", rf)],
 [EX("Recovery algorithm", src(recover), [("Start", f"undo-list from checkpoint = {{T2}}"), *[(f"{k} {logstr(LOG[i])}", str(d)) for k, i, d, _ in steps], ("Final", str(final))], "T2 committed after the checkpoint, so it leaves the undo-list; T3 never committed and is undone.", lang="python")],
 ["Redo committed, undo uncommitted", "Checkpoint limits how far back to scan", "Recovery actions must be idempotent", "Redo phase scans forward, undo phase scans backward"],
 ["Undoing in forward order instead of backward"]))

# ARIES
def aries(log, disk_lsn, ckpt):
    """log: dicts {lsn, txn, type: update|commit|clr, page, prev}. returns phases"""
    dpt, tt = dict(ckpt["dpt"]), {t: v for t, v in ckpt["tt"].items()}
    start = ckpt["lsn"]; ph = {"analysis": [], "redo": [], "undo": []}
    for r in log:
        if r["lsn"] <= start: continue
        if r["type"] == "commit": tt.pop(r["txn"], None); ph["analysis"].append((r["lsn"], f"{r['txn']} committed: remove from txn table", dict(dpt), dict(tt)))
        else:
            tt[r["txn"]] = r["lsn"]
            if r["page"] not in dpt: dpt[r["page"]] = r["lsn"]
            ph["analysis"].append((r["lsn"], f"update {r['txn']} on {r['page']}: txn lastLSN={r['lsn']}; dirty page recLSN={dpt[r['page']]}", dict(dpt), dict(tt)))
    pagelsn = dict(disk_lsn); redo_from = min(dpt.values()); all_log = list(log)
    for r in all_log:
        if r["type"] != "update" or r["lsn"] < redo_from: continue
        p = r["page"]
        if p not in dpt or dpt[p] > r["lsn"]: ph["redo"].append((r["lsn"], f"skip: {p} not dirty at that point", dict(pagelsn)))
        elif pagelsn.get(p, 0) >= r["lsn"]: ph["redo"].append((r["lsn"], f"skip: pageLSN({p})={pagelsn[p]} >= {r['lsn']} already on disk", dict(pagelsn)))
        else: pagelsn[p] = r["lsn"]; ph["redo"].append((r["lsn"], f"REDO update on {p}: pageLSN becomes {r['lsn']}", dict(pagelsn)))
    by = {r["lsn"]: r for r in log}; nxt = max(log, key=lambda r: r["lsn"])["lsn"] + 1; todo = {t: l for t, l in tt.items()}
    while todo:
        t = max(todo, key=lambda x: todo[x]); r = by[todo[t]]
        ph["undo"].append((nxt, f"UNDO LSN {r['lsn']} ({t} on {r['page']}); write CLR {nxt} with undoNext={r['prev']}", r["lsn"]))
        nxt += 1
        if r["prev"]: todo[t] = r["prev"]
        else: ph["undo"].append((nxt, f"{t} fully undone: write end record", None)); del todo[t]; nxt += 1
    return ph, dpt, tt
ALOG = [
 dict(lsn=1, txn="T1", type="update", page="P5", prev=0),
 dict(lsn=2, txn="T2", type="update", page="P3", prev=0),
 dict(lsn=3, txn="-", type="ckpt", page="-", prev=0),
 dict(lsn=4, txn="T1", type="update", page="P1", prev=1),
 dict(lsn=5, txn="T2", type="commit", page="-", prev=2),
 dict(lsn=6, txn="T3", type="update", page="P2", prev=0)]
CK = {"lsn": 3, "dpt": {"P5": 1, "P3": 2}, "tt": {"T1": 1, "T2": 2}}
DISK_LSN = {"P5": 1, "P3": 0, "P1": 0, "P2": 0}
alog = [r for r in ALOG if r["type"] != "ckpt"]
ph, dpt_f, tt_f = aries(ALOG, DISK_LSN, CK)
aflog = lambda: tb("log", ["LSN", "txn", "type", "page", "prevLSN"], [[r["lsn"], r["txn"], r["type"], r["page"], r["prev"]] for r in ALOG])
af = [tf("Crash. The checkpoint (LSN 3) recorded dirty page table {P5:1, P3:2} and txn table {T1:1, T2:2}. Disk pageLSNs: P5=1, others 0. ARIES: Analysis, Redo, Undo.", aflog())]
for lsn, txt, d, t in ph["analysis"]:
    af.append(tf(f"ANALYSIS, LSN {lsn}: {txt}.", tb("log", ["LSN", "txn", "type", "page", "prevLSN"], [[r["lsn"], r["txn"], r["type"], r["page"], r["prev"]] for r in ALOG], rs={lsn - 1: "active"}), tb("dirty page table (page, recLSN)", ["page", "recLSN"], [[k, v] for k, v in sorted(d.items())]), tb("txn table (txn, lastLSN)", ["txn", "lastLSN"], [[k, v] for k, v in sorted(t.items())] or [["-", "-"]])))
af.append(tf(f"End of analysis. Losers (in txn table): {', '.join(sorted(tt_f))}. Redo starts at the smallest recLSN = {min(dpt_f.values())}.", aflog(), tb("dirty page table (page, recLSN)", ["page", "recLSN"], [[k, v] for k, v in sorted(dpt_f.items())]), tb("txn table (txn, lastLSN)", ["txn", "lastLSN"], [[k, v] for k, v in sorted(tt_f.items())])))
for lsn, txt, pl in ph["redo"]:
    af.append(tf(f"REDO, LSN {lsn}: {txt}.", tb("log", ["LSN", "txn", "type", "page", "prevLSN"], [[r["lsn"], r["txn"], r["type"], r["page"], r["prev"]] for r in ALOG], rs={lsn - 1: "new"}), tb("page LSNs on disk/buffer", ["page", "pageLSN"], [[k, v] for k, v in sorted(pl.items())])))
for lsn, txt, tgt in ph["undo"]:
    af.append(tf(f"UNDO: {txt}.", tb("log", ["LSN", "txn", "type", "page", "prevLSN"], [[r["lsn"], r["txn"], r["type"], r["page"], r["prev"]] for r in ALOG], rs=({tgt - 1: "error"} if tgt else {}))))
topics.append(T("aries", S3, "🏛️", "ARIES Recovery (Overview)",
 "The industry-standard recovery algorithm: analysis, redo, undo, with compensation log records.",
 [C("Three principles", "Write-ahead logging; REPEAT HISTORY during redo (redo everything, including losers, to restore the exact crash state); LOG CHANGES DURING UNDO with compensation log records (CLRs) so undo is never repeated.", None),
  C("Data structures", "Each log record has LSN and prevLSN (previous record of the same txn). Each page has pageLSN. The Transaction Table holds each active txn and its lastLSN. The Dirty Page Table holds each dirty page and its recLSN (first LSN that dirtied it). Fuzzy checkpoints save both tables without flushing pages.", None),
  C("Analysis", "Scan forward from the last checkpoint rebuilding the dirty page table and transaction table. Txns still in the table at the end are losers.", None),
  C("Redo", "Start at the smallest recLSN. For each update: skip if its page is not in the DPT, if recLSN > LSN, or if pageLSN >= LSN (already applied). Otherwise redo and set pageLSN.", None),
  C("Undo", "Walk the losers' prevLSN chains backwards, newest first. For each update undo it and write a CLR whose undoNextLSN points to the next record to undo. If we crash again, redo reapplies the CLRs and undo continues where it stopped.", None)],
 [V("table", "ARIES on a six-record log", af)],
 [EX("ARIES redo test", '''for rec in log[redo_from:]:
    if rec.type != 'update':
        continue
    page = buffer.get(rec.page)
    if rec.page not in dpt or dpt[rec.page] > rec.lsn:
        continue                  # page was not dirty then
    if page.page_lsn >= rec.lsn:
        continue                  # change already on disk
    apply(rec, page)
    page.page_lsn = rec.lsn''', [(f"redo LSN {l}", t) for l, t, _ in ph["redo"]], "The pageLSN test makes redo idempotent.", lang="python")],
 ["Analysis -> Redo -> Undo", "Redo repeats history; undo writes CLRs", "pageLSN vs LSN decides whether to redo", "Fuzzy checkpoints do not flush pages"],
 ["Redo starts at the smallest recLSN, not at the checkpoint record"]))

save("40-transactions.json", topics)
