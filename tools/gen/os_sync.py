from os_common import *
S = "Synchronization"
T = []

# ---------------- race condition (real interleaving simulation)
lines = ["// shared: counter = 0   (both threads run counter++)",
         "T1: R1 = counter        // load", "T1: R1 = R1 + 1        // add", "T1: counter = R1        // store",
         "T2: R2 = counter        // load", "T2: R2 = R2 + 1        // add", "T2: counter = R2        // store"]
def run_sched(sched):
    st = {"counter": 0, "R1": None, "R2": None}; steps = [(None, "Start: counter = 0, two threads will each do counter++.", dict(st))]
    ops = {1: [("load", 2), ("add", 3), ("store", 4)], 2: [("load", 5), ("add", 6), ("store", 7)]}
    pc = {1: 0, 2: 0}
    for th in sched:
        op, ln = ops[th][pc[th]]; pc[th] += 1; R = f"R{th}"
        if op == "load": st[R] = st["counter"]; msg = f"T{th} loads counter ({st['counter']}) into {R}."
        elif op == "add": st[R] += 1; msg = f"T{th} adds 1: {R} = {st[R]}."
        else: st["counter"] = st[R]; msg = f"T{th} stores {R} ({st[R]}) into counter."
        steps.append((ln, msg, dict(st)))
    return steps
bad = run_sched([1, 2, 1, 1, 2, 2])
good = run_sched([1, 1, 1, 2, 2, 2])
assert bad[-1][2]["counter"] == 1 and good[-1][2]["counter"] == 2
def cvs(steps):
    out = []
    for ln, msg, st in steps:
        out.append((ln, msg, {k: ("-" if v is None else v) for k, v in st.items()}))
    return out
bs = cvs(bad); bs[-1] = (bs[-1][0], bs[-1][1] + " Final counter = 1, but two increments were done: one update was LOST.", bs[-1][2])
T.append(TOPIC("race-condition", S, "🏁", "Race Condition",
 "When the result depends on the timing of threads touching shared data.",
 [("What is a race?", "A race condition happens when two or more threads access shared data at the same time, at least one writes, and the final result depends on who runs first. Bugs appear rarely and are hard to reproduce.", "Two people editing the same bank balance sheet at once: each reads 100, adds 10, writes 110; one deposit disappears."),
  ("counter++ is not atomic", "counter++ compiles to three machine steps: load into a register, add 1, store back. A context switch between the steps lets another thread read the old value, so updates are lost.", ""),
  ("Fix", "Make the update atomic by putting it in a critical section protected by a lock, or use an atomic hardware instruction (e.g. atomic_fetch_add). Then only one thread at a time can run the load-add-store sequence."),
  ("Where races hide", "Shared global variables, shared heap objects, files, check-then-act code such as 'if (file not exists) create', and lazy initialisation.")],
 [CV("Bad interleaving: lost update", lines, bs), CV("Good interleaving: T1 finishes before T2", lines, cvs(good))],
 [EX("Protect the counter", lang="c", code="pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;\nvoid* inc(void* a) {\n    for (int i = 0; i < 100000; i++) {\n        pthread_mutex_lock(&m);\n        counter++;              // critical section\n        pthread_mutex_unlock(&m);\n    }\n}",
     dry=[("T1 load", "R1 = 0"), ("T2 load", "R2 = 0 (stale!)"), ("T1 store", "counter = 1"), ("T2 store", "counter = 1 (should be 2)"), ("with mutex", "T2 blocks until T1 unlocks: counter = 2")])],
 ["Race = shared data + concurrent access + at least one write.", "counter++ is load, add, store: not atomic.", "Fix with mutual exclusion or atomic operations."],
 ["Testing may pass many times and still be wrong."]))

# ---------------- critical section
T.append(TOPIC("critical-section", S, "🚧", "Critical Section Problem",
 "Designing a protocol so only one process at a time touches shared data.",
 [("Critical section", "The critical section (CS) is the part of code that accesses shared resources. Every process has the structure: entry section, critical section, exit section, remainder section, repeated forever.", "A single-person toilet with a lock on the door."),
  ("Requirement 1: Mutual exclusion", "If one process is in its critical section, no other can be in theirs."),
  ("Requirement 2: Progress", "If no one is in the CS and some processes want in, only those wanting in take part in deciding who goes next, and the decision cannot be postponed forever. A process in its remainder section must not block others."),
  ("Requirement 3: Bounded waiting", "After a process asks to enter, there is a limit on how many times others may enter before it does. This prevents starvation. (No assumption about relative CPU speeds is allowed.)")],
 [DV("Structure of a process",
     [N("entry", 120, 60, "Entry section\n(ask permission)", w=170, h=50), N("cs", 120, 170, "Critical section\n(shared data)", w=170, h=50), N("exit", 400, 170, "Exit section\n(release)", w=170, h=50), N("rem", 400, 60, "Remainder section", w=170, h=50)],
     [E("entry", "cs"), E("cs", "exit"), E("exit", "rem"), E("rem", "entry")],
     [{"note": "Process starts in the remainder section doing private work.", "states": {"rem": "active"}},
      {"note": "It wants shared data: runs the entry section (lock). It may have to wait here.", "states": {"entry": "active"}, "edgeStates": {"rem-entry": "active"}},
      {"note": "Permission granted: only this process is in the critical section.", "states": {"cs": "found"}, "edgeStates": {"entry-cs": "active"}},
      {"note": "Exit section unlocks so another waiting process may enter.", "states": {"exit": "active"}, "edgeStates": {"cs-exit": "active"}},
      {"note": "Back to remainder section; the loop continues.", "states": {"rem": "active"}, "edgeStates": {"exit-rem": "active"}}], vb=(520, 240))],
 [EX("Check the three requirements", dry=[("Mutual exclusion", "never 2 in CS"), ("Progress", "no needless blocking; decision not postponed forever"), ("Bounded waiting", "limit on overtaking"), ("Solution: 'disable interrupts'", "works on a single core only; unsafe for users"), ("Solution: strict alternation turn=i", "violates PROGRESS (a process in remainder blocks the other)")],
     expl="Strict alternation is a classic wrong answer: if P0 is slow in its remainder section, P1 cannot enter twice in a row.")],
 ["Three requirements: mutual exclusion, progress, bounded waiting.", "Structure: entry, CS, exit, remainder.", "A correct solution must satisfy all three."],
 ["Mutual exclusion alone is not a full solution."]))

# ---------------- Peterson (interpreter)
pl = ["flag[i] = true;          // I want in", "turn = j;                // you go first", "while (flag[j] && turn == j) ;  // wait", "/* CRITICAL SECTION */", "flag[i] = false;         // done"]
flag = [False, False]; turn = 0; pc = [1, 1]; steps = []
def snap(): return {"flag[0]": flag[0], "flag[1]": flag[1], "turn": turn, "P0 at": pc[0], "P1 at": pc[1]}
steps.append((None, "Both processes are about to run (i=0, j=1 and i=1, j=0). flag = [F,F].", snap(), ""))
sched = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1]
for i in sched:
    j = 1 - i; l = pc[i]
    if l == 1: flag[i] = True; msg = f"P{i} sets flag[{i}] = true."; pc[i] = 2
    elif l == 2: turn = j; msg = f"P{i} sets turn = {j} (politely gives the turn to P{j})."; pc[i] = 3
    elif l == 3:
        if flag[j] and turn == j: msg = f"P{i} checks: flag[{j}]=true and turn={j}: condition TRUE, so P{i} spins."
        else: msg = f"P{i} checks: flag[{j}]={str(flag[j]).lower()}, turn={turn}: condition FALSE, P{i} enters."; pc[i] = 4
    elif l == 4: msg = f"P{i} is inside the critical section."; pc[i] = 5
    else: flag[i] = False; msg = f"P{i} leaves: flag[{i}] = false."; pc[i] = 6
    steps.append((l, msg, snap(), ""))
    if pc[i] == 6: pc[i] = 1 if False else 6
T.append(TOPIC("peterson", S, "🤝", "Peterson's Solution",
 "A classic software-only solution for two processes, using flag[] and turn.",
 [("The idea", "Two shared variables: boolean flag[2] (flag[i] = process i wants to enter) and int turn (whose turn it is to wait). To enter, a process raises its flag and then politely gives the turn to the other.", "Two people at a narrow door: each says 'after you!'. The one who said it last waits."),
  ("Why it works", "If both want in, both set their flags but turn can hold only one value, and the process that set turn last is the one that waits. So exactly one enters. A process leaving drops its flag, so the other gets in: progress and bounded waiting hold (at most one turn of overtaking)."),
  ("Limits", "Works for exactly two processes. On modern CPUs, compilers and CPUs reorder memory operations, so it can fail without memory barriers. In practice we use hardware atomic instructions or OS locks.")],
 [CV("Peterson trace: both want the critical section", pl, steps)],
 [EX("Peterson for process i", lang="c", code="// shared: bool flag[2] = {false,false}; int turn;\ndo {\n    flag[i] = true;\n    turn = j;\n    while (flag[j] && turn == j) ;   // busy wait\n    /* critical section */\n    flag[i] = false;\n    /* remainder section */\n} while (1);",
     dry=[("flag[i]=true; turn=j", "I want in; you go first"), ("flag[j]=false", "other not interested: I enter at once"), ("flag[j]=true, turn=j", "other wants in and has priority: I spin"), ("flag[j]=true, turn=i", "other set turn last: I enter")])],
 ["Peterson uses flag[2] and turn.", "The last writer of turn waits.", "Satisfies all three requirements for 2 processes (without reordering)."],
 ["Setting turn BEFORE the flag breaks the algorithm.", "It uses busy waiting."]))

# ---------------- mutex / spinlock
T.append(TOPIC("mutex-spinlock", S, "🔒", "Mutex Locks & Spinlocks",
 "Locks built on atomic hardware instructions.",
 [("Hardware support", "Software tricks are fragile, so CPUs provide atomic instructions: test-and-set and compare-and-swap (CAS). Atomic means the read and write happen as one indivisible step, even with several cores.", ""),
  ("Spinlock", "A spinlock keeps looping (busy waiting) until the lock is free: while (test_and_set(&lock)) ;. It wastes CPU while waiting, but needs no context switch, so it is good for very short critical sections on multicore machines (used inside the kernel).", "Standing at the door tapping your foot."),
  ("Mutex", "A mutex (mutual exclusion lock) has lock() and unlock(). If the lock is taken, the thread is put to sleep (blocked) and woken when the lock is released, so no CPU is wasted. Only the owner should unlock it.", "Taking a ticket and sitting down until your number is called."),
  ("Which to use?", "Short wait (less than two context switches): spin. Long wait: sleep. Single CPU: never spin, since the lock holder cannot run while you spin.")],
 [SV("Mutex with two threads", ["Thread A", "Mutex", "Thread B"],
     [("Thread A", "Mutex", "lock()"), ("Mutex", "Thread A", "acquired", True), ("Thread B", "Mutex", "lock()"), ("Mutex", "Thread B", "BLOCKED (sleep)", True), ("Thread A", "Mutex", "unlock()"), ("Mutex", "Thread B", "wake up + acquired", True)],
     ["Mutex is free. Two threads want it.", "A calls lock(): the mutex is free so ...", "A owns it and enters the critical section.", "B calls lock() while A holds it.", "B is put to sleep. No CPU used.", "A finishes and calls unlock().", "Mutex wakes B and gives it the lock."],
     [None, {"Mutex": "free"}, {"Mutex": "owner A"}, {"Mutex": "owner A"}, {"Thread B": "sleeping"}, {"Mutex": "free"}, {"Mutex": "owner B", "Thread B": "running"}]),
  TV("Spinlock vs Mutex", [{"note": "Compare the two lock types.", "tables": [tab("Locks", ["", "Spinlock", "Mutex"], [["Waiting", "busy loop", "sleeps (blocked)"], ["CPU use while waiting", "100%", "0%"], ["Context switch", "none", "yes (costly)"], ["Best for", "very short CS, multicore", "longer CS"], ["Used in", "kernel, drivers", "user programs"]])]},
     {"note": "Rule: spin only when the wait is shorter than a context switch.", "tables": [tab("Locks", ["", "Spinlock", "Mutex"], [["Waiting", "busy loop", "sleeps (blocked)"], ["CPU use while waiting", "100%", "0%"], ["Context switch", "none", "yes (costly)"], ["Best for", "very short CS, multicore", "longer CS"], ["Used in", "kernel, drivers", "user programs"]], rs={3: "found"})]}])],
 [EX("Test-and-set spinlock", lang="c", code="bool test_and_set(bool *t) {   // executed ATOMICALLY\n    bool old = *t; *t = true; return old;\n}\nbool lock = false;\nvoid enter() { while (test_and_set(&lock)) ; }  // spin\nvoid leave() { lock = false; }",
     dry=[("lock=false; A enters()", "returns false -> loop ends; lock=true"), ("B enters()", "returns true -> keeps spinning"), ("A leave()", "lock=false"), ("B retries", "returns false -> B in; lock=true")])],
 ["Atomic instructions (TAS, CAS) are the base of locks.", "Spinlock busy-waits; mutex sleeps.", "Spin only for very short critical sections."],
 ["Never hold a spinlock while sleeping or doing I/O.", "Plain TAS spinlock gives no bounded waiting."]))

# ---------------- semaphores (real simulation)
class Sem:
    def __init__(s, v): s.v = v; s.q = []
sem = Sem(2); states = {"P1": "-", "P2": "-", "P3": "-", "P4": "-"}
frames = []
def fr(note, hl=None):
    rows = [["S (value)", sem.v], ["Blocked queue", ", ".join(sem.q) or "(empty)"]] + [[p, states[p]] for p in states]
    t = tab("Semaphore S (initial 2)", ["Item", "Now"], rows, rs=({hl: "found"} if hl is not None else None))
    frames.append({"note": note, "tables": [t]})
def wait(p):
    sem.v -= 1
    if sem.v < 0: sem.q.append(p); states[p] = "BLOCKED"; fr(f"{p} calls wait(S): S becomes {sem.v} (negative) so {p} blocks. |S| = number waiting.", list(states).index(p) + 2)
    else: states[p] = "in CS"; fr(f"{p} calls wait(S): S becomes {sem.v} (not negative) so {p} enters.", list(states).index(p) + 2)
def signal(p):
    sem.v += 1; states[p] = "done"
    if sem.v <= 0:
        w = sem.q.pop(0); states[w] = "in CS (woken)"; fr(f"{p} calls signal(S): S becomes {sem.v} (<= 0) so one blocked process, {w}, is woken.", list(states).index(w) + 2)
    else: fr(f"{p} calls signal(S): S becomes {sem.v}, nobody is waiting.", list(states).index(p) + 2)
fr("Counting semaphore S = 2: two identical resources (e.g. 2 printers). Four processes want one.")
for p in ("P1", "P2", "P3", "P4"): wait(p)
for p in ("P1", "P2"): signal(p)
sl = ["wait(S):    S = S - 1;", "            if (S < 0) block();", "signal(S):  S = S + 1;", "            if (S <= 0) wakeup(one blocked);"]
T.append(TOPIC("semaphores", S, "🚦", "Semaphores",
 "A counter with atomic wait (P) and signal (V) used for mutual exclusion and ordering.",
 [("Definition", "A semaphore is an integer variable accessed only by two atomic operations: wait(S) (also P, down) and signal(S) (V, up). wait decrements and blocks the caller if the result is negative; signal increments and wakes one waiting process if any.", "A bucket of tokens: take one to proceed; if empty, wait; put one back when done."),
  ("Binary vs counting", "Binary semaphore (0 or 1) works like a mutex lock. Counting semaphore (any value) controls access to a pool of N identical resources. Initialise to N."),
  ("Uses", "Mutual exclusion: init 1, wait before CS, signal after. Ordering: init 0; process B does wait(S), process A does signal(S) after its work, so B runs after A."),
  ("Negative value meaning", "In the blocking implementation S can go negative: |S| is the number of blocked processes. Implementation must make wait and signal atomic.")],
 [TV("Counting semaphore trace, S = 2, four processes", frames)],
 [EX("Order two statements with a semaphore", lang="c", code="semaphore S = 0;\n// Process A:            // Process B:\nprint(\"first\");         wait(S);\nsignal(S);              print(\"second\");",
     dry=[("S = 0", "B calls wait: S=-1, B blocks"), ("A prints first", "output: first"), ("A signal", "S=0, B woken"), ("B prints second", "output: second"), ("Result", "always 'first' then 'second'")]),
  EX("GATE style: semaphore value", problem="S initialised to 10. 6 P (wait) and 4 V (signal) operations complete. What is S?", dry=[("Start", "S = 10"), ("6 waits", "S = 4"), ("4 signals", "S = 8"), ("Answer", "8")])],
 ["wait = decrement and maybe block; signal = increment and maybe wake.", "Binary for mutex; counting for pools; init 0 for ordering.", "Wrong order of waits can deadlock."],
 ["Forgetting signal leaves others blocked forever.", "Swapping wait(mutex) and wait(empty) in producer-consumer deadlocks."]))

# ---------------- producer consumer
N_ = 4
buf = ["-"] * N_; inn = out = 0; empty = N_; full = 0; mutex = 1
pcsteps = []
pending = []
def pshot(note, st=None, ptrs=True):
    d = {"note": note, "cells": list(buf), "vars": {"empty": empty, "full": full, "mutex": mutex}}
    d["pointers"] = {"in": inn % N_, "out": out % N_}
    if st: d["states"] = st
    pcsteps.append(d)
pshot("Bounded buffer of 4 slots. empty=4 (free slots), full=0 (items), mutex=1. in = next write slot, out = next read slot.")
item = [0]
def produce():
    global inn, empty, full
    if empty == 0: pshot("Producer: wait(empty) with empty=0: the buffer is full, so the producer BLOCKS.", {str((inn) % N_): "error"}); pending.append("P"); return
    item[0] += 1; empty -= 1; i = inn % N_; buf[i] = item[0]; inn += 1; full += 1
    pshot(f"Producer: wait(empty), wait(mutex), buf[{i}] = {item[0]}, signal(mutex), signal(full).", {str(i): "new"})
def consume():
    global out, empty, full
    if full == 0: pshot("Consumer: wait(full) with full=0: nothing to consume, BLOCKS."); return
    full -= 1; i = out % N_; v = buf[i]; buf[i] = "-"; out += 1; empty += 1
    pshot(f"Consumer: wait(full), wait(mutex), takes {v} from buf[{i}], signal(mutex), signal(empty).", {str(i): "remove"})
    if pending: pending.pop(); pshot("The signal(empty) wakes the blocked producer; it can now insert its item."); produce()
for op in "PPPPPCCPCCCC":
    produce() if op == "P" else consume()
pcl = ["// semaphores: mutex=1, empty=N, full=0", "Producer:  wait(empty); wait(mutex);", "           buffer[in] = item; in = (in+1) % N;", "           signal(mutex); signal(full);", "Consumer:  wait(full); wait(mutex);", "           item = buffer[out]; out = (out+1) % N;", "           signal(mutex); signal(empty);"]
T.append(TOPIC("producer-consumer", S, "🏭", "Producer-Consumer (Bounded Buffer)",
 "Producers add items to a fixed-size buffer, consumers remove them; needs three semaphores.",
 [("The problem", "Producers put items in a buffer of N slots; consumers take them out. A producer must wait when the buffer is full; a consumer must wait when it is empty; and only one process may change the buffer indexes at a time.", "A sushi conveyor belt with limited plates."),
  ("The solution", "Three semaphores: empty = N (free slots), full = 0 (filled slots), mutex = 1 (protects buffer). Producer: wait(empty), wait(mutex), insert, signal(mutex), signal(full). Consumer: wait(full), wait(mutex), remove, signal(mutex), signal(empty)."),
  ("Order matters", "If a producer does wait(mutex) before wait(empty) and the buffer is full, it holds the mutex while sleeping, the consumer cannot get the mutex, and both are deadlocked.")],
 [AV("Bounded buffer (N=4) trace", pcsteps), CV("Code reference (read with the trace)", pcl, [(2, "Producer waits for a free slot, then takes the lock.", {"empty": "N", "full": 0}), (3, "Insert the item at index in, advance in circularly.", None), (4, "Release the lock and announce one more full slot.", None), (5, "Consumer waits for an item, then takes the lock.", None), (6, "Remove the item at out; advance out circularly.", None), (7, "Release lock; announce one more free slot.", None)])],
 [EX("Producer-consumer pseudo code", lang="c", code="semaphore mutex = 1, empty = N, full = 0;\nvoid producer() { while (1) { item = make();\n    wait(empty); wait(mutex);\n    put(item);\n    signal(mutex); signal(full); } }\nvoid consumer() { while (1) {\n    wait(full); wait(mutex);\n    item = get();\n    signal(mutex); signal(empty); use(item); } }",
     dry=[("empty+full", "always equals N when no one is inside"), ("buffer full", "empty=0: producer blocks"), ("buffer empty", "full=0: consumer blocks"), ("mutex", "protects in/out indexes")])],
 ["empty counts free slots, full counts items, mutex guards the buffer.", "Always wait on the counting semaphore BEFORE the mutex.", "empty + full = N."],
 ["Wrong order of wait operations causes deadlock."]))

# ---------------- readers-writers
readers = 0; writing = False; waiting = []
rw_frames = []
def rwf(note, hl=None):
    rows = [["Active readers", readers], ["Writer active", "yes" if writing else "no"], ["Waiting", ", ".join(waiting) or "-"], ["wrt semaphore", "locked" if (writing or readers > 0) else "free"]]
    rw_frames.append({"note": note, "tables": [tab("Readers-Writers (reader preference)", ["State", "Value"], rows, rs=({hl: "found"} if hl is not None else None))]})
rwf("Shared database. Many readers may read together, but a writer needs exclusive access.")
def r_enter(n):
    global readers
    if writing: waiting.append(n); rwf(f"{n} wants to read but a writer is active: waits.", 2); return
    readers += 1; rwf(f"{n} enters. readcount = {readers}." + (" First reader locks out writers (wait(wrt))." if readers == 1 else " Others readers join freely."), 0)
def r_exit(n):
    global readers
    readers -= 1; rwf(f"{n} leaves. readcount = {readers}." + (" Last reader does signal(wrt): writers may enter." if readers == 0 else ""), 0)
def w_enter(n):
    global writing
    if readers > 0 or writing: waiting.append(n); rwf(f"{n} wants to write but readers are active: waits on wrt.", 2); return
    writing = True; rwf(f"{n} enters and writes alone.", 1)
r_enter("R1"); r_enter("R2"); w_enter("W1"); r_enter("R3"); r_exit("R1"); r_exit("R2"); r_exit("R3")
waiting.remove("W1"); writing = True; rwf("W1 gets wrt and starts writing alone. (With many readers it could have starved.)", 1)
writing = False; rwf("W1 finishes: wrt released.", 1)
T.append(TOPIC("readers-writers", S, "📖", "Readers-Writers Problem",
 "Many readers may share data, but writers need exclusive access.",
 [("The problem", "A shared database is read and written by many threads. Readers do not change data, so any number can read simultaneously. A writer must be alone: no readers and no other writers.", "A library reference book: many can read, but only one person can rewrite a page, and nobody reads while it is being rewritten."),
  ("First readers-writers (reader preference)", "Uses semaphores mutex (protects readcount) and wrt (exclusive lock), and an integer readcount. First reader locks wrt, last reader unlocks it. Readers never wait because a writer is waiting, so writers can starve."),
  ("Second variant (writer preference)", "If a writer is waiting, new readers must wait. This avoids writer starvation but can starve readers. Fair solutions use a queue so neither starves (e.g. read-write locks in pthreads or Java)."),
  ("Real world", "Database locks, file locks and read-write locks (pthread_rwlock_t) implement this pattern.")],
 [TV("Reader-preference trace", rw_frames)],
 [EX("Reader and writer code", lang="c", code="semaphore mutex = 1, wrt = 1; int readcount = 0;\nvoid reader() {\n    wait(mutex); readcount++;\n    if (readcount == 1) wait(wrt);   // first reader locks writers out\n    signal(mutex);\n    /* read */\n    wait(mutex); readcount--;\n    if (readcount == 0) signal(wrt); // last reader lets writers in\n    signal(mutex);\n}\nvoid writer() { wait(wrt); /* write */ signal(wrt); }",
     dry=[("R1 arrives", "readcount=1, wrt locked"), ("R2 arrives", "readcount=2"), ("W waits", "blocked on wrt"), ("R1, R2 leave", "readcount=0 -> signal(wrt) -> W runs")])],
 ["Readers share, writers exclude.", "wrt semaphore + readcount (guarded by mutex).", "Reader preference can starve writers."],
 ["Forgetting mutex around readcount causes a race on readcount itself."]))

# ---------------- dining philosophers
ph_nodes = []
import math
for i in range(5):
    a = -math.pi / 2 + i * 2 * math.pi / 5
    ph_nodes.append(N(f"P{i}", round(300 + 130 * math.cos(a)), round(170 + 130 * math.sin(a)), f"Ph{i}", shape='circle'))
for i in range(5):
    a = -math.pi / 2 + (i + 0.5) * 2 * math.pi / 5
    ph_nodes.append(N(f"C{i}", round(300 + 70 * math.cos(a)), round(170 + 70 * math.sin(a)), f"c{i}", shape='box', w=34, h=26))
# philosopher i uses chopstick i (left) and (i+1)%5 (right)... chopstick Ci sits between Ph i and i+1
ph_edges = [E(f"P{i}", f"C{i}", directed=False) for i in range(5)] + [E(f"P{i}", f"C{(i-1)%5}", directed=False) for i in range(5)]
T.append(TOPIC("dining-philosophers", S, "🍝", "Dining Philosophers",
 "Five philosophers, five chopsticks: the classic deadlock and starvation puzzle.",
 [("The setup", "Five philosophers sit at a round table with a chopstick between each pair. To eat, a philosopher needs both the left and right chopstick. Think, pick up left, pick up right, eat, put both down, repeat.", "Five people sharing five forks and needing two each."),
  ("Naive solution deadlocks", "Each philosopher picks up the left chopstick with wait(c[i]) and then the right. If all five pick their left chopstick at the same time, everyone holds one and waits forever for the other: circular wait, deadlock."),
  ("Fixes", "(1) Allow at most 4 philosophers at the table. (2) Pick up both chopsticks only if both are free (inside a critical section). (3) Asymmetric: odd philosophers pick left first, even pick right first. (4) Use a monitor with states THINKING, HUNGRY, EATING."),
  ("What it teaches", "It models processes competing for several shared resources: deadlock (circular wait) and starvation (a philosopher whose neighbours always eat).")],
 [DV("Deadlock when everyone takes the left chopstick", ph_nodes, ph_edges,
     [{"note": "Five philosophers (circles) and five chopsticks (small boxes) alternate around the table. Philosopher i uses chopsticks c(i-1) and c(i).", "states": {}},
      {"note": "All philosophers get hungry and each picks up one chopstick (the one on the left).", "states": {f"P{i}": "active" for i in range(5)} | {f"C{i}": "visited" for i in range(5)}},
      {"note": "Now each holds one chopstick and wants the other, which his neighbour holds. Nobody can proceed: DEADLOCK.", "states": {f"P{i}": "error" for i in range(5)} | {f"C{i}": "error" for i in range(5)}},
      {"note": "Fix: allow only 4 at the table. Ph4 waits outside, so Ph3 can take both c2... and c3 and eat.", "states": {"P4": "dim", "P0": "active", "P1": "active", "P2": "active", "P3": "found", "C2": "found", "C3": "found"}},
      {"note": "When Ph3 finishes it releases both chopsticks, and the others can continue. No circular wait is possible.", "states": {"P3": "done", "P4": "active"}}], vb=(600, 340))],
 [EX("Deadlock-free pseudo code (at most 4 seated)", lang="c", code="semaphore chopstick[5] = {1,1,1,1,1};\nsemaphore room = 4;          // at most 4 may try\nvoid philosopher(int i) {\n    while (1) {\n        think();\n        wait(room);\n        wait(chopstick[i]);\n        wait(chopstick[(i+1) % 5]);\n        eat();\n        signal(chopstick[(i+1) % 5]);\n        signal(chopstick[i]);\n        signal(room);\n    }\n}",
     dry=[("room=4", "4 philosophers may hold a left chopstick"), ("5th philosopher", "blocks on room"), ("Pigeonhole", "among 4 philosophers and 5 chopsticks one can always get 2"), ("Result", "no deadlock")])],
 ["Naive left-then-right causes circular wait deadlock.", "Fixes: limit to N-1, take both atomically, or asymmetric order.", "It models multi-resource competition."],
 ["Solving deadlock may still leave starvation."]))

# ---------------- monitors
mstate = {"count": 0}
mon_steps = []
lm = ["monitor BoundedBuffer {", "  int count = 0; condition notFull, notEmpty;", "  void put(x) {", "    while (count == N) wait(notFull);", "    buffer.add(x); count++;", "    signal(notEmpty);", "  }", "  int get() {", "    while (count == 0) wait(notEmpty);", "    x = buffer.remove(); count--;", "    signal(notFull); return x;", "  }", "}"]
cnt = 0; N2 = 2
def mv(line, note, extra=None):
    d = {"count": cnt}; d.update(extra or {}); mon_steps.append((line, note, d))
mv(2, "Monitor with N=2 slots: only one thread may be inside the monitor at a time (automatic mutual exclusion).")
mv(3, "Producer calls put(1): enters the monitor.", {"inside": "Producer"})
mv(4, "count (0) != N so no waiting.", {"inside": "Producer"}); cnt += 1
mv(5, "Item added, count = 1.", {"inside": "Producer"})
mv(6, "signal(notEmpty): nobody waiting, so the signal is lost (unlike a semaphore). Leaves monitor.", {"inside": "-"})
mv(8, "Consumer calls get(): enters the monitor.", {"inside": "Consumer"})
mv(10, "Item removed; count = 0.", {"inside": "Consumer"}); cnt -= 1
mv(11, "signal(notFull): nobody waiting.", {"inside": "Consumer"})
mv(8, "Consumer calls get() again.", {"inside": "Consumer"})
mv(9, "count == 0, so wait(notEmpty): consumer sleeps on the condition and RELEASES the monitor lock.", {"inside": "-", "sleeping on notEmpty": "Consumer"})
mv(3, "Producer calls put(2): can enter because the consumer released the lock.", {"inside": "Producer", "sleeping on notEmpty": "Consumer"})
cnt += 1
mv(5, "Item added, count = 1.", {"inside": "Producer", "sleeping on notEmpty": "Consumer"})
mv(6, "signal(notEmpty) wakes the consumer; it re-checks count in the while loop.", {"inside": "Producer -> Consumer", "sleeping on notEmpty": "-"})
T.append(TOPIC("monitors", S, "🖥️", "Monitors & Condition Variables",
 "A language-level construct that bundles shared data, mutual exclusion and waiting.",
 [("Why monitors?", "Semaphores are powerful but easy to misuse (swap wait/signal, forget one) and the bugs are hard to find. A monitor is an abstract data type: shared data plus the procedures that use it. Only one thread can be active inside the monitor at any time, enforced automatically by the compiler/runtime.", "A room with a single door and a guard: one person inside at a time."),
  ("Condition variables", "Inside a monitor a thread may need to wait for a condition (buffer not empty). x.wait() releases the monitor lock and sleeps. x.signal() wakes one thread sleeping on x; if no one is waiting, the signal does nothing (no memory, unlike semaphores)."),
  ("Signal semantics", "Hoare: signaller gives the monitor to the woken thread at once. Mesa (Java, pthreads): signaller continues, woken thread competes again later, so always re-check the condition with while, not if."),
  ("In real code", "Java: synchronized + wait()/notify(). pthreads: mutex + pthread_cond_wait()/pthread_cond_signal().")],
 [CV("Monitor-based bounded buffer", lm, mon_steps)],
 [EX("pthreads condition variable pattern", lang="c", code="pthread_mutex_lock(&m);\nwhile (count == 0)                 // WHILE, not if\n    pthread_cond_wait(&notEmpty, &m); // unlock m, sleep, relock on wake\nitem = remove();\ncount--;\npthread_cond_signal(&notFull);\npthread_mutex_unlock(&m);",
     dry=[("count==0", "wait: lock released, thread sleeps"), ("producer adds + signal", "consumer wakes, reacquires lock"), ("re-check while", "if another consumer took the item, sleep again")])],
 ["Monitor = data + procedures + automatic mutual exclusion.", "wait() releases the lock; signal() wakes a waiter and is lost if none.", "Use while loops around wait (Mesa semantics)."],
 ["Using if instead of while can cause wrong behaviour after spurious or stolen wakeups."]))

save("40-sync.json", T)
