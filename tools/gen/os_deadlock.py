from os_common import *
S = "Deadlocks"
T = []

T.append(TOPIC("deadlock-conditions", S, "🔗", "Deadlock & the Four Conditions",
 "Processes stuck forever, each waiting for something another holds.",
 [("What is deadlock?", "A set of processes is deadlocked when each one waits for a resource held by another process in the set, so none can ever continue. Example: P1 holds the printer and wants the scanner; P2 holds the scanner and wants the printer.", "Two cars meeting on a one-lane bridge: neither will reverse."),
  ("Four necessary conditions (Coffman)", "All four must hold at once: 1) Mutual exclusion: a resource can be used by only one process. 2) Hold and wait: a process holds some resources while waiting for others. 3) No preemption: a resource cannot be forcibly taken away. 4) Circular wait: a cycle P1 -> P2 -> ... -> P1 of waiting.", "Remember: MHNC."),
  ("Necessary, not sufficient", "If any one condition is missing, deadlock is impossible. All four present means deadlock is possible (for single-instance resources, a cycle means certain deadlock)."),
  ("Deadlock vs starvation", "In starvation a process waits a long time but others make progress (e.g. low priority). In deadlock nobody in the set can progress.")],
 [DV("Four conditions in the printer/scanner example",
     [N("P1", 110, 70, "P1", shape='circle'), N("P2", 110, 230, "P2", shape='circle'), N("R1", 400, 70, "Printer", w=90, h=40), N("R2", 400, 230, "Scanner", w=90, h=40)],
     [E("R1", "P1", "held by"), E("P1", "R2", "wants"), E("R2", "P2", "held by"), E("P2", "R1", "wants")],
     [{"note": "Two processes and two single-instance resources."},
      {"note": "1) Mutual exclusion: printer and scanner can be used by one process at a time. P1 holds the printer, P2 holds the scanner.", "states": {"R1": "found", "R2": "found"}, "edgeStates": {"R1-P1": "active", "R2-P2": "active"}},
      {"note": "2) Hold and wait: P1 keeps the printer while asking for the scanner; P2 keeps the scanner while asking for the printer.", "states": {"P1": "current", "P2": "current"}, "edgeStates": {"P1-R2": "active", "P2-R1": "active"}},
      {"note": "3) No preemption: the OS cannot take the printer from P1 by force.", "states": {"R1": "error", "R2": "error"}},
      {"note": "4) Circular wait: P1 -> scanner -> P2 -> printer -> P1. All four hold: deadlock.", "states": {"P1": "error", "P2": "error", "R1": "error", "R2": "error"}, "edgeStates": {"R1-P1": "active", "P1-R2": "active", "R2-P2": "active", "P2-R1": "active"}}],
     vb=(540, 300))],
 [EX("Deadlock in code (two mutexes)", lang="c", code="// Thread 1             // Thread 2\nlock(A);                 lock(B);\nlock(B);   // waits      lock(A);   // waits\n...                      ...\n// Fix: both threads lock in the SAME order (A then B)",
     dry=[("T1 lock(A)", "T1 owns A"), ("T2 lock(B)", "T2 owns B"), ("T1 lock(B)", "blocks: B owned by T2"), ("T2 lock(A)", "blocks: A owned by T1 -> DEADLOCK"), ("Fix", "global lock order breaks circular wait")])],
 ["Four conditions: mutual exclusion, hold and wait, no preemption, circular wait.", "All four must hold simultaneously.", "A fixed lock order removes circular wait."],
 ["A cycle in the graph with multiple-instance resources does not always mean deadlock."]))

# ---------------- RAG
rn = [N("P1", 90, 60, "P1", shape='circle'), N("P2", 90, 250, "P2", shape='circle'), N("P3", 530, 150, "P3", shape='circle'), N("R1", 310, 60, "R1", w=60, h=40), N("R2", 310, 250, "R2", w=60, h=40)]
re_ = [E("R1", "P1", "assign"), E("P1", "R2", "request"), E("R2", "P2", "assign"), E("P2", "R1", "request"), E("P3", "R1", "request", dashed=True)]
T.append(TOPIC("rag", S, "🕸️", "Resource Allocation Graph",
 "A picture of who holds and who wants which resource; cycles reveal deadlock.",
 [("Notation", "Circles are processes, rectangles are resources (dots inside show instances). Request edge: P -> R (P wants R). Assignment edge: R -> P (R is held by P). Claim edge (dashed P -> R) means P may request R in the future (used for avoidance).", ""),
  ("Reading the graph", "No cycle: no deadlock. Cycle with single-instance resources: deadlock for sure. Cycle with multiple instances: deadlock is possible but not certain; check whether some process outside the cycle can release an instance."),
  ("Wait-for graph", "For single-instance resources, remove the resource nodes and draw P1 -> P2 if P1 waits for something P2 holds. A cycle here equals deadlock. Detection algorithms search this graph."),
  ("Example", "Below: R1 held by P1, R2 held by P2, P1 wants R2, P2 wants R1: cycle P1 -> R2 -> P2 -> R1 -> P1 gives deadlock. P3 waiting for R1 is also stuck (blocked by the cycle but not part of it).")],
 [DV("RAG with a cycle", rn, re_,
     [{"note": "Start with assignments: R1 is allocated to P1 and R2 to P2."},
      {"note": "P1 requests R2 (held by P2). P1 now waits.", "edgeStates": {"R1-P1": "active", "R2-P2": "active", "P1-R2": "visited"}, "states": {"P1": "active"}},
      {"note": "P2 requests R1 (held by P1). A cycle closes: P1 -> R2 -> P2 -> R1 -> P1.", "edgeStates": {"P1-R2": "error", "R2-P2": "error", "P2-R1": "error", "R1-P1": "error"}, "states": {"P1": "error", "P2": "error", "R1": "error", "R2": "error"}},
      {"note": "Single-instance resources + cycle = DEADLOCK. P3 also asks for R1 and is stuck indirectly.", "edgeStates": {"P3-R1": "active"}, "states": {"P3": "current", "P1": "error", "P2": "error", "R1": "error", "R2": "error"}}],
     vb=(620, 310)),
  DV("Cycle but no deadlock (R1 has 2 instances)",
     [N("A", 100, 80, "P1", shape='circle'), N("B", 100, 230, "P2", shape='circle'), N("X", 330, 80, "R1 (x2)", w=90, h=40), N("Y", 330, 230, "R2", w=70, h=40), N("Z", 540, 80, "P3", shape='circle')],
     [E("X", "A", "inst 1"), E("X", "Z", "inst 2"), E("A", "Y", "request"), E("Y", "B", "assign"), E("B", "X", "request")],
     [{"note": "R1 has two instances: one held by P1, one by P3. R2 held by P2. P1 requests R2, P2 requests R1. Cycle P1 -> R2 -> P2 -> R1 -> P1 exists.", "states": {"A": "current", "B": "current"}},
      {"note": "But P3 is not waiting for anything. When P3 finishes it releases an instance of R1, P2 gets it, finishes, releases R2, and P1 continues. No deadlock.", "states": {"Z": "found", "B": "visited", "A": "visited"}, "edgeStates": {"X-Z": "active"}}],
     vb=(640, 300))],
 [EX("Wait-for graph from RAG", dry=[("RAG edges", "R1->P1, P1->R2, R2->P2, P2->R1"), ("P1 waits for", "R2 held by P2: edge P1 -> P2"), ("P2 waits for", "R1 held by P1: edge P2 -> P1"), ("Cycle P1->P2->P1", "deadlock")], expl="Algorithm: DFS cycle detection, O(n^2) for n processes.")],
 ["Request edge P->R, assignment edge R->P.", "No cycle = no deadlock; single-instance cycle = deadlock.", "Multi-instance cycle: maybe deadlock."],
 ["Do not confuse the direction of request and assignment edges."]))

# ---------------- prevention / avoidance
T.append(TOPIC("prevention-avoidance", S, "🛡️", "Deadlock Prevention & Avoidance",
 "Break one of the four conditions (prevention) or only grant requests that stay safe (avoidance).",
 [("Prevention: attack a condition", "Mutual exclusion: make resources shareable (read-only files); not always possible. Hold and wait: request all resources at once, or release everything before asking again (low utilisation, starvation). No preemption: if a request cannot be granted, take away what the process holds. Circular wait: give every resource a number and require requests in increasing order (most practical).", ""),
  ("Avoidance", "The OS has advance information (maximum demand of each process) and grants a request only if the system stays in a safe state. This needs more information but allows higher utilisation than prevention.", "A bank that only lends money if it can still satisfy all customers' maximum needs in some order."),
  ("Safe, unsafe, deadlock", "A state is safe if there is some order (safe sequence) in which every process can finish even if each asks for its maximum. Safe means no deadlock possible. Unsafe means deadlock MAY happen (not certain). Deadlock states are a subset of unsafe states."),
  ("Algorithms", "Single instance per resource: RAG with claim edges (grant only if converting a claim edge into assignment edge makes no cycle). Multiple instances: Banker's algorithm (next topic).")],
 [TV("Prevention: which condition is broken", [
     {"note": "Each prevention method removes one necessary condition.", "tables": [tab("Prevention", ["Condition", "How to break it", "Drawback"], [["Mutual exclusion", "spooling, shareable resources", "not possible for printers, locks"], ["Hold and wait", "request all at start / release before request", "low utilisation, starvation"], ["No preemption", "take resources from waiting process", "only for savable state (CPU, memory)"], ["Circular wait", "global resource ordering", "must know order in advance"]])]},
     {"note": "Resource ordering is the method used in practice (e.g. lock ordering in kernels).", "tables": [tab("Prevention", ["Condition", "How to break it", "Drawback"], [["Mutual exclusion", "spooling, shareable resources", "not possible for printers, locks"], ["Hold and wait", "request all at start / release before request", "low utilisation, starvation"], ["No preemption", "take resources from waiting process", "only for savable state (CPU, memory)"], ["Circular wait", "global resource ordering", "must know order in advance"]], rs={3: "found"})]}]),
  DV("Safe, unsafe and deadlock states",
     [N("all", 320, 40, "All states", w=140), N("safe", 150, 150, "SAFE\n(a safe sequence exists)", w=190, h=60), N("unsafe", 490, 150, "UNSAFE\n(deadlock possible)", w=190, h=60), N("dead", 490, 260, "DEADLOCK", w=140, h=40)],
     [E("all", "safe"), E("all", "unsafe"), E("unsafe", "dead")],
     [{"note": "Every system state is either safe or unsafe."},
      {"note": "Safe: the OS can finish all processes in some order. Avoidance keeps the system here.", "states": {"safe": "found"}},
      {"note": "Unsafe: not yet deadlocked, but a bad sequence of requests could cause it.", "states": {"unsafe": "compare"}},
      {"note": "Deadlock is a subset of unsafe states. Avoidance refuses requests that lead to unsafe states.", "states": {"dead": "error", "unsafe": "compare"}, "edgeStates": {"unsafe-dead": "active"}}], vb=(640, 310))],
 [EX("Breaking circular wait with ordering", lang="c", code="// number the locks: A=1, B=2, C=3\n// rule: acquire in increasing number only\nlock(A); lock(B);       // OK  (1 then 2)\n// lock(B); lock(A);    // FORBIDDEN (2 then 1)",
     dry=[("Rule", "request resource j only if you hold nothing numbered >= j"), ("Why no cycle", "an edge always goes to a higher number; a cycle needs a lower number somewhere"), ("Result", "circular wait impossible")])],
 ["Prevention breaks a condition; avoidance checks safety at run time.", "Safe state: a safe sequence exists.", "Unsafe does not mean deadlocked."],
 ["Resource ordering needs a fixed, known order."]))

# ---------------- Banker's
procs = ["P0", "P1", "P2", "P3", "P4"]
alloc = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
mx = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]
total = [10, 5, 7]
avail = [total[j] - sum(a[j] for a in alloc) for j in range(3)]
need = [[mx[i][j] - alloc[i][j] for j in range(3)] for i in range(5)]
fs = lambda v: "(" + ",".join(map(str, v)) + ")"
def mainrows(fin, a=alloc, n=need):
    return [[procs[i], fs(a[i]), fs(mx[i]), fs(n[i]), "done" if fin[i] else "no"] for i in range(5)]
def safety(alloc_, need_, avail_, label=""):
    work = list(avail_); fin = [False] * 5; seq = []; frames = []
    cols = ["Proc", "Allocation", "Max", "Need", "Finished"]
    def F(note, rs=None, cs=None):
        frames.append({"note": note, "tables": [tab("Banker's tables (A,B,C)", cols, mainrows(fin, alloc_, need_), rs=rs, cs=cs), tab("Work / Available", ["Work (A,B,C)", "Safe sequence so far"], [[fs(work), " -> ".join(seq) or "(none)"]])]})
    F(f"Total resources A=10, B=5, C=7. Available = Total - sum(Allocation) = {fs(avail_)}. Need = Max - Allocation. Work starts as Available.")
    while True:
        prog = False
        for i in range(5):
            if fin[i]: continue
            ok = all(need_[i][j] <= work[j] for j in range(3))
            if ok:
                F(f"Check {procs[i]}: Need {fs(need_[i])} <= Work {fs(work)}? YES.", rs={i: "active"})
                work = [work[j] + alloc_[i][j] for j in range(3)]; fin[i] = True; seq.append(procs[i]); prog = True
                F(f"{procs[i]} can finish and returns its allocation: Work = {fs(work)}. Add {procs[i]} to the sequence.", rs={i: "found"})
                break
            else:
                F(f"Check {procs[i]}: Need {fs(need_[i])} <= Work {fs(work)}? NO, skip for now.", rs={i: "error"})
        if not prog: break
    safe = all(fin)
    F("SAFE: all processes can finish. Safe sequence: " + " -> ".join(seq) if safe else "UNSAFE: no remaining process can finish.")
    return safe, seq, frames
safe, seq, bframes = safety(alloc, need, avail)
assert safe
# keep frame count in range
while len(bframes) > 40: bframes.pop(1)
# request algorithm
def request(pi, req):
    steps = []
    if any(req[j] > need[pi][j] for j in range(3)): return "denied: exceeds max claim", None
    if any(req[j] > avail[j] for j in range(3)): return "must wait: resources not available", None
    a2 = [r[:] for r in alloc]; n2 = [r[:] for r in need]; av2 = list(avail)
    for j in range(3): av2[j] -= req[j]; a2[pi][j] += req[j]; n2[pi][j] -= req[j]
    s, sq, _ = safety(a2, n2, av2)
    return ("GRANTED, safe sequence " + " -> ".join(sq)) if s else "DENIED (would be unsafe), request waits", (s, sq, av2)
r1 = request(1, [1, 0, 2]); r4 = request(4, [3, 3, 0]); r0 = request(0, [0, 2, 0])
reqframes = [
 {"note": "Resource-request algorithm. Current state: Available (3,3,2). P1 asks for (1,0,2).", "tables": [tab("Banker's tables (A,B,C)", ["Proc", "Allocation", "Max", "Need", "Finished"], mainrows([0] * 5)), tab("Request", ["Process", "Request", "Available"], [["P1", "(1,0,2)", fs(avail)]])]},
 {"note": "Step 1: Request (1,0,2) <= Need of P1 (1,2,2)? Yes. Step 2: Request <= Available (3,3,2)? Yes.", "tables": [tab("Checks", ["Check", "Result"], [["Request <= Need", "(1,0,2) <= (1,2,2) yes"], ["Request <= Available", "(1,0,2) <= (3,3,2) yes"]], rs={0: "found", 1: "found"})]},
 {"note": "Step 3: pretend to allocate. Available = (2,3,0); P1 Allocation = (3,0,2); P1 Need = (0,2,0). Now run the safety algorithm.", "tables": [tab("Pretend state", ["Item", "Value"], [["Available", "(2,3,0)"], ["P1 Allocation", "(3,0,2)"], ["P1 Need", "(0,2,0)"]], rs={0: "swap", 1: "swap", 2: "swap"})]},
 {"note": f"Safety check result: {r1[0]}.", "tables": [tab("Decision", ["Request", "Decision"], [["P1 asks (1,0,2)", r1[0]], ["P4 asks (3,3,0)", r4[0]], ["P0 asks (0,2,0)", r0[0]]], rs={0: "found"})]},
 {"note": f"P4 asks (3,3,0): available is only (3,3,2) minus the earlier grant, so ... result: {r4[0]}.", "tables": [tab("Decision", ["Request", "Decision"], [["P1 asks (1,0,2)", r1[0]], ["P4 asks (3,3,0)", r4[0]], ["P0 asks (0,2,0)", r0[0]]], rs={1: "error"})]},
]
reqframes[4]["note"] = f"P4 asks (3,3,0) in the ORIGINAL state: Available is (3,3,2) so resources exist, and the answer from the algorithm is: {r4[0]}. P0 asks (0,2,0): {r0[0]}."
T.append(TOPIC("bankers-algorithm", S, "🏦", "Banker's Algorithm",
 "Deadlock avoidance for multiple-instance resources: the safety algorithm and the resource-request algorithm.",
 [("Data structures", "For n processes and m resource types: Available[m] (free instances), Max[n][m] (maximum demand), Allocation[n][m] (currently held) and Need[n][m] = Max - Allocation (what each may still ask for).", "A banker who has promised each customer a credit limit (Max)."),
  ("Safety algorithm", "1) Work = Available, Finish[i] = false. 2) Find i with Finish[i] false and Need[i] <= Work. 3) Work = Work + Allocation[i]; Finish[i] = true; repeat. 4) If all Finish are true, the state is safe and the order found is a safe sequence. Complexity O(m * n^2)."),
  ("Resource-request algorithm", "When Pi requests Request[i]: if Request > Need, error; if Request > Available, wait; otherwise pretend to allocate (Available -= Request, Allocation += Request, Need -= Request) and run the safety algorithm. If safe, grant; otherwise restore and make Pi wait."),
  ("Numbers used here", "5 processes, resources A=10, B=5, C=7. Allocation P0..P4 = (0,1,0) (2,0,0) (3,0,2) (2,1,1) (0,0,2); Max = (7,5,3) (3,2,2) (9,0,2) (2,2,2) (4,3,3). Available = (3,3,2).")],
 [TV("Safety algorithm dry run", bframes), TV("Resource-request algorithm", reqframes)],
 [EX("Banker's algorithm in Python", lang="python", code="def is_safe(avail, alloc, need):\n    work, fin, seq = avail[:], [False]*len(alloc), []\n    while True:\n        for i in range(len(alloc)):\n            if not fin[i] and all(n <= w for n, w in zip(need[i], work)):\n                work = [w + a for w, a in zip(work, alloc[i])]\n                fin[i] = True; seq.append(i); break\n        else:\n            return all(fin), seq",
     dry=[("Need P0..P4", ", ".join(f"P{i}{fs(need[i])}" for i in range(5))), ("Available", fs(avail)), ("Safe sequence", " -> ".join(seq)), ("P1 asks (1,0,2)", r1[0]), ("P4 asks (3,3,0)", r4[0]), ("P0 asks (0,2,0)", r0[0])],
     expl="The safe sequence is not unique; the algorithm returns the first one found scanning P0..P4.")],
 ["Need = Max - Allocation.", "Safe sequence found by repeatedly choosing a process whose Need <= Work.", "Grant a request only if the resulting state is still safe."],
 ["Avoidance requires knowing Max in advance and a fixed number of processes.", "Safe sequence may not be unique."]))

# ---------------- detection & recovery
dp = ["P0", "P1", "P2", "P3", "P4"]
dalloc = [[0, 1, 0], [2, 0, 0], [3, 0, 3], [2, 1, 1], [0, 0, 2]]
dreq = [[0, 0, 0], [2, 0, 2], [0, 0, 1], [1, 0, 0], [0, 0, 2]]
def detect(req_):
    work = [0, 0, 0]; fin = [all(x == 0 for x in dalloc[i]) for i in range(5)]
    frames = []; seq = []
    def F(note, rs=None):
        frames.append({"note": note, "tables": [tab("Detection tables (A,B,C)", ["Proc", "Allocation", "Request", "Finish"], [[dp[i], fs(dalloc[i]), fs(req_[i]), "yes" if fin[i] else "no"] for i in range(5)], rs=rs), tab("Work", ["Work", "Order"], [[fs(work), " -> ".join(seq) or "-"]])]})
    F("Detection uses Allocation and Request (not Max). Available = (0,0,0). Work = Available.")
    while True:
        moved = False
        for i in range(5):
            if fin[i]: continue
            if all(req_[i][j] <= work[j] for j in range(3)):
                work = [work[j] + dalloc[i][j] for j in range(3)]; fin[i] = True; seq.append(dp[i]); moved = True
                F(f"{dp[i]}: Request {fs(req_[i])} <= Work, so it can finish; Work becomes {fs(work)}.", rs={i: "found"}); break
        if not moved: break
    dead = [dp[i] for i in range(5) if not fin[i]]
    F("No deadlock: everyone can finish." if not dead else f"DEADLOCK: processes {', '.join(dead)} can never finish.", rs={i: "error" for i in range(5) if not fin[i]})
    return frames, dead
f1, d1 = detect(dreq)
# no-deadlock variant: P2 requests (0,0,0)
dreq2 = [r[:] for r in dreq]; dreq2[2] = [0, 0, 0]
_, d2 = detect(dreq2)
assert d1 and not d2
T.append(TOPIC("deadlock-detection-recovery", S, "🩺", "Deadlock Detection & Recovery",
 "Let deadlocks happen, find them with an algorithm, then recover.",
 [("Strategies", "Prevention, avoidance, detection + recovery, or the ostrich algorithm (ignore it; used by Linux and Windows for general resources, because deadlocks are rare and the other methods are costly).", "Ostrich: head in the sand."),
  ("Detection", "Single-instance resources: look for a cycle in the wait-for graph. Multiple instances: use a Banker-like algorithm with the Request matrix instead of Need. Processes that can never finish are the deadlocked ones. Run it periodically or when CPU utilisation drops."),
  ("Recovery: kill processes", "Abort all deadlocked processes (simple, costly) or abort one at a time until the cycle breaks. Choose the victim by priority, how long it has run, resources it holds, and how many more it needs."),
  ("Recovery: preempt resources", "Take resources from some processes and give them to others. Needs: victim selection, rollback to a safe checkpoint, and protection against starvation (don't always pick the same victim).")],
 [DV("Wait-for graph with a cycle",
     [N("P1", 120, 70, "P1", shape='circle'), N("P2", 320, 70, "P2", shape='circle'), N("P3", 220, 220, "P3", shape='circle'), N("P4", 480, 220, "P4", shape='circle')],
     [E("P1", "P2", "waits for"), E("P2", "P3"), E("P3", "P1"), E("P4", "P2")],
     [{"note": "Edge Pa -> Pb means Pa waits for a resource held by Pb."},
      {"note": "Follow the edges: P1 -> P2 -> P3 -> P1. A cycle means deadlock.", "states": {"P1": "error", "P2": "error", "P3": "error"}, "edgeStates": {"P1-P2": "active", "P2-P3": "active", "P3-P1": "active"}},
      {"note": "P4 waits on the cycle but is not part of it. It is blocked, though.", "states": {"P4": "current", "P1": "error", "P2": "error", "P3": "error"}},
      {"note": "Recovery: kill P3 (victim). The cycle is broken, P2 and P1 can proceed, then P4.", "states": {"P3": "remove", "P1": "found", "P2": "found", "P4": "found"}}], vb=(600, 290)),
  TV("Detection algorithm (multiple instances)", f1)],
 [EX("Detection result", dry=[("Request matrix", "P0 (0,0,0), P1 (2,0,2), P2 (0,0,1), P3 (1,0,0), P4 (0,0,2)"), ("Work", "(0,0,0) at start"), ("P0 finishes", "Work = (0,1,0)"), ("Others", "no request fits in Work, so P1,P2,P3,P4 are deadlocked"), ("If P2 requested (0,0,0)", "no deadlock: all can finish")])],
 ["Detection: cycle in wait-for graph, or Banker-like algorithm with Request.", "Recovery: abort processes or preempt resources.", "Linux/Windows mostly ignore deadlock (ostrich)."],
 ["Detection uses Request; avoidance uses Max/Need."]))
save("50-deadlock.json", T)
print(r1[0], r4[0], r0[0], seq)
