from os_common import *
from collections import deque

S = "CPU Scheduling"
PROCS = {1: (0, 5, 3), 2: (1, 3, 1), 3: (2, 8, 4), 4: (3, 6, 2), 5: (4, 2, 5)}  # pid: (arrival, burst, priority)

def pr(p): return f"P{p}"

def sim_tick(procs, key, preempt, aging=0, label_snap=None):
    rem = {p: v[1] for p, v in procs.items()}
    eff = {p: v[2] for p, v in procs.items()}
    wait = {p: 0 for p in procs}
    t, cur, segs, comp, first = 0, None, [], {}, {}
    while len(comp) < len(procs):
        ready = [p for p in procs if procs[p][0] <= t and rem[p] > 0]
        if not ready:
            t += 1; continue
        if cur is None or (preempt and cur in ready and min(ready, key=lambda p: key(p, rem, eff, procs)) != cur
                           and key(min(ready, key=lambda p: key(p, rem, eff, procs)), rem, eff, procs) < key(cur, rem, eff, procs)):
            cur = min(ready, key=lambda p: key(p, rem, eff, procs))
        first.setdefault(cur, t)
        if segs and segs[-1]['pid'] == cur and segs[-1]['e'] == t: segs[-1]['e'] += 1
        else: segs.append({'pid': cur, 's': t, 'e': t + 1})
        rem[cur] -= 1; t += 1
        if aging:
            for p in procs:
                if p != cur and procs[p][0] < t and rem[p] > 0:
                    wait[p] += 1
                    if wait[p] % aging == 0 and eff[p] > 0: eff[p] -= 1
        segs[-1]['snap'] = None
        if rem[cur] == 0:
            comp[cur] = t; segs[-1]['fin'] = cur; cur = None
        # snapshot recorded per tick; keep latest for the segment
        rd = sorted([p for p in procs if procs[p][0] <= t and rem[p] > 0], key=lambda p: key(p, rem, eff, procs))
        segs[-1]['snap'] = [f"P{p}({rem[p] if not aging and label_snap is None else ('pr' + str(eff[p]))})" for p in rd]
        segs[-1]['eff'] = dict(eff)
    return segs, comp, first

def sim_rr(procs, q):
    rem = {p: v[1] for p, v in procs.items()}
    t, queue, segs, comp, first = 0, deque(), [], {}, {}
    added = set()
    def arrive(upto):
        for p in sorted(procs, key=lambda x: (procs[x][0], x)):
            if p not in added and procs[p][0] <= upto: queue.append(p); added.add(p)
    arrive(0)
    while len(comp) < len(procs):
        if not queue:
            t += 1; arrive(t); continue
        p = queue.popleft(); first.setdefault(p, t)
        run = min(q, rem[p]); s = t; t += run; rem[p] -= run
        arrive(t)
        seg = {'pid': p, 's': s, 'e': t}
        if rem[p] > 0: queue.append(p)
        else: comp[p] = t; seg['fin'] = p
        seg['snap'] = [f"P{x}({rem[x]})" for x in queue]
        segs.append(seg)
    return segs, comp, first

def sim_mlfq(procs, quanta=(2, 4, None)):
    rem = {p: v[1] for p, v in procs.items()}
    Q = [deque(), deque(), deque()]
    lvl = {}
    added = set(); t = 0; cur = None; used = 0; segs = []; comp = {}; first = {}
    while len(comp) < len(procs):
        for p in sorted(procs, key=lambda x: (procs[x][0], x)):
            if p not in added and procs[p][0] <= t: Q[0].append(p); lvl[p] = 0; added.add(p)
        hi = next((i for i in range(3) if Q[i]), None)
        if cur is None and hi is None:
            t += 1; continue
        if cur is not None and hi is not None and hi < lvl[cur]:
            Q[lvl[cur]].append(cur); cur = None  # preempted by higher queue, same level
        if cur is None:
            hi = next(i for i in range(3) if Q[i]); cur = Q[hi].popleft(); used = 0
        first.setdefault(cur, t)
        lab = f"P{cur}(Q{lvl[cur]})"
        if segs and segs[-1]['pid'] == cur and segs[-1]['e'] == t and segs[-1]['lab'] == lab: segs[-1]['e'] += 1
        else: segs.append({'pid': cur, 's': t, 'e': t + 1, 'lab': lab})
        rem[cur] -= 1; used += 1; t += 1
        seg = segs[-1]; seg.pop('fin', None)
        done_cur = cur
        if rem[cur] == 0:
            comp[cur] = t; seg['fin'] = cur; cur = None
        elif quanta[lvl[cur]] is not None and used >= quanta[lvl[cur]]:
            nl = min(lvl[cur] + 1, 2); seg['demote'] = (cur, lvl[cur], nl)
            lvl[cur] = nl; Q[nl].append(cur); cur = None
        # arrivals at time t before snapshot
        for p in sorted(procs, key=lambda x: (procs[x][0], x)):
            if p not in added and procs[p][0] <= t: Q[0].append(p); lvl[p] = 0; added.add(p)
        seg['qs'] = [[f"P{x}({rem[x]})" for x in Q[i]] + ([f"[run P{cur}({rem[cur]})]"] if cur and lvl[cur] == i else []) for i in range(3)]
    return segs, comp, first

def metrics(procs, comp, first):
    m = {}
    for p, (a, b, _) in procs.items():
        ct = comp[p]; tat = ct - a; wt = tat - b; rt = first[p] - a
        m[p] = (a, b, ct, tat, wt, rt)
    return m

def visuals(procs, segs, comp, first, title, mlfq=False):
    m = metrics(procs, comp, first)
    pids = sorted(procs)
    bars = []
    for s in segs:
        lab = s.get('lab', pr(s['pid']))
        bars.append({"row": "CPU", "start": s['s'], "end": s['e'], "label": lab, "color": s['pid'] - 1})
        bars.append({"row": pr(s['pid']), "start": s['s'], "end": s['e'], "label": lab if mlfq else "", "color": s['pid'] - 1})
    arr = ", ".join(f"{pr(p)}@{procs[p][0]}" for p in pids)
    frames = [{"time": 0, "note": f"Start. Arrival times: {arr}. Bars grow as time moves.", "lists": [{"name": "Ready queue", "items": [f"{pr(p)}({procs[p][1]})" for p in pids if procs[p][0] == 0], "kind": "queue"}], "vars": {"t": 0}}]
    done = []
    for s in segs:
        p = s['pid']
        txt = f"{pr(p)} runs from {s['s']} to {s['e']}."
        if 'fin' in s: txt += f" {pr(p)} finishes at {s['e']}."; done.append(pr(p))
        if 'demote' in s: txt += f" Its quantum is used up: demoted to Q{s['demote'][2]}."
        fr = {"time": s['e'], "note": txt, "vars": {"t": s['e'], "finished": ",".join(done) or "none"}}
        if mlfq: fr["lists"] = [{"name": f"Q{i}", "items": s['qs'][i], "kind": "queue"} for i in range(3)]
        else: fr["lists"] = [{"name": "Ready queue", "items": s['snap'], "kind": "queue"}]
        frames.append(fr)
    tl = {"title": title + ": Gantt chart", "kind": "timeline", "rows": ["CPU"] + [pr(p) for p in pids], "bars": bars, "maxTime": segs[-1]['e'], "frames": frames}
    cols = ["PID", "AT", "BT", "CT", "TAT", "WT", "RT"]
    tf = []
    order = sorted(comp, key=lambda p: comp[p]); shown = []
    def rows():
        r = []
        for p in pids:
            if p in shown: r.append([pr(p), *m[p]])
            else: r.append([pr(p), procs[p][0], procs[p][1], "-", "-", "-", "-"])
        return r
    tf.append({"note": "Table of results. CT = completion time, TAT = CT - AT, WT = TAT - BT, RT = first run - AT.", "tables": [tab("Metrics", cols, rows())]})
    for p in order:
        shown.append(p)
        a, b, ct, tat, wt, rt = m[p]
        idx = pids.index(p)
        tf.append({"note": f"{pr(p)} finished at {ct}: TAT = {ct} - {a} = {tat}; WT = {tat} - {b} = {wt}; RT = {first[p]} - {a} = {rt}.", "tables": [tab("Metrics", cols, rows(), rs={idx: "found"})]})
    avg_w = sum(v[4] for v in m.values()) / len(m); avg_t = sum(v[3] for v in m.values()) / len(m)
    tf.append({"note": f"Averages: waiting = {avg_w:.2f}, turnaround = {avg_t:.2f}.", "tables": [tab("Metrics", cols, rows() + [["AVG", "", "", "", round(avg_t, 2), round(avg_w, 2), round(sum(v[5] for v in m.values()) / len(m), 2)]], rs={len(pids): "done"})]})
    tv = {"title": title + ": waiting and turnaround table", "kind": "table", "frames": tf}
    return [tl, tv], m, avg_w, avg_t

def dry(m):
    d = [(f"P{p}", f"AT={v[0]} BT={v[1]} CT={v[2]} TAT={v[3]} WT={v[4]} RT={v[5]}") for p, v in sorted(m.items())]
    aw = sum(v[4] for v in m.values()) / len(m); at = sum(v[3] for v in m.values()) / len(m)
    d.append(("Average", f"waiting = {aw:.2f}, turnaround = {at:.2f}"))
    return d

def gantt_text(segs):
    return " | ".join(f"P{s['pid']}[{s['s']}-{s['e']}]" for s in segs)

key_fcfs = lambda p, rem, eff, pr_: (pr_[p][0], p)
key_sjf = lambda p, rem, eff, pr_: (pr_[p][1], pr_[p][0], p)
key_srtf = lambda p, rem, eff, pr_: (rem[p], pr_[p][0], p)
key_pri = lambda p, rem, eff, pr_: (eff[p], pr_[p][0], p)

T = []
TBL = lambda: None

# ---- criteria
conv = {1: (0, 4, 1), 2: (1, 3, 1), 3: (2, 2, 1)}
sg, cp, fs = sim_tick(conv, key_fcfs, False)
vs, mm, aw, at = visuals(conv, sg, cp, fs, "Metrics demo (FCFS, 3 processes)")
T.append(TOPIC("scheduling-criteria", S, "📏", "Scheduling Criteria & Metrics",
 "What a scheduler tries to optimise and the formulas used to compare algorithms.",
 [("Why scheduling?", "With many ready processes and one CPU, the short-term scheduler decides who runs next. The dispatcher then does the context switch and jumps to the chosen process. Dispatch latency is the time this takes.", "A single cashier and a line of customers: the rule for picking the next customer is the scheduling policy."),
  ("Key times", "Arrival time (AT): when it enters the ready queue. Burst time (BT): CPU time needed. Completion time (CT): when it finishes. Turnaround TAT = CT - AT. Waiting WT = TAT - BT (time spent in the ready queue). Response RT = first CPU time - AT.", ""),
  ("What we optimise", "Maximise CPU utilisation and throughput (jobs per unit time). Minimise average turnaround, waiting and response time. Interactive systems care about response time; batch systems care about throughput and turnaround. Fairness and no starvation also matter."),
  ("Preemptive vs non-preemptive", "Non-preemptive: once a process gets the CPU it keeps it until it finishes or blocks. Preemptive: the OS can take the CPU away (timer interrupt or a higher priority process arrives). Preemptive is more responsive but needs care with shared data."),
  ("CPU-I/O burst cycle", "Processes alternate between CPU bursts and I/O waits. I/O-bound processes have many short CPU bursts; CPU-bound ones have a few long bursts. Good schedulers favour short bursts to keep devices busy.")],
 vs,
 [EX("Compute metrics by hand", problem="P1(AT0,BT4), P2(AT1,BT3), P3(AT2,BT2) under FCFS.", lang="python",
     code="# for each process after simulation:\ntat = completion - arrival\nwt  = tat - burst\nrt  = first_run - arrival\navg_wt = sum(wt) / n", dry=dry(mm),
     expl="Gantt: " + gantt_text(sg))],
 ["TAT = CT - AT, WT = TAT - BT, RT = first run - AT.", "Preemptive schedulers can take the CPU away.", "Batch: throughput. Interactive: response time."],
 ["Waiting time excludes time spent running or doing I/O.", "Response time is not the same as turnaround."]))

def algo_topic(id, emoji, title, summary, concepts, procs, sim, vtitle, code, expl_extra="", takeaways=None, pitfalls=None, extra_vis=None):
    segs, comp, first = sim
    vs, m, aw, at = visuals(procs, segs, comp, first, vtitle)
    ex = [EX(f"{title} on 5 processes", problem="P1(AT0,BT5), P2(1,3), P3(2,8), P4(3,6), P5(4,2). Priority (lower = higher): P1=3, P2=1, P3=4, P4=2, P5=5.", lang="python", code=code, dry=dry(m), expl="Gantt: " + gantt_text(segs) + ". " + expl_extra)]
    return TOPIC(id, S, emoji, title, summary, concepts, vs + (extra_vis or []), ex, takeaways, pitfalls), m, aw

fcfs = sim_tick(PROCS, key_fcfs, False)
t, m, aw = algo_topic("fcfs", "🚶", "First-Come First-Served (FCFS)", "Run processes in the order they arrive; simple but suffers from the convoy effect.",
 [("Idea", "FCFS keeps a FIFO ready queue. The CPU is given to the process at the head and it runs until it finishes or blocks. It is non-preemptive and easy to implement.", "A single supermarket queue."),
  ("Convoy effect", "One long CPU-bound process at the front makes many short processes wait behind it, so the average waiting time is large and devices sit idle. Example: BT 24,3,3 gives average wait 17; order 3,3,24 gives 3.", ""),
  ("Properties", "Fair in arrival order, no starvation, but poor average waiting time and bad for interactive systems. Waiting time depends on arrival order.")],
 PROCS, fcfs, "FCFS", "ready = sorted by arrival\nt = 0\nfor p in ready:\n    t = max(t, p.arrival)\n    p.start = t\n    t += p.burst          # runs to completion\n    p.ct = t",
 takeaways=["FCFS = FIFO, non-preemptive.", "Convoy effect hurts short jobs.", "No starvation but high average waiting time."], pitfalls=["If the CPU is idle until the next arrival, start time is the arrival time, not the previous finish."])
T.append(t); R = {"FCFS": (aw, m)}

sjf = sim_tick(PROCS, key_sjf, False)
t, m, aw = algo_topic("sjf", "📏", "Shortest Job First (SJF, non-preemptive)", "Pick the ready process with the smallest burst; gives minimum average waiting time but can starve long jobs.",
 [("Idea", "When the CPU becomes free, choose among the arrived processes the one with the shortest next CPU burst. Ties are broken by FCFS. Once started it runs to completion.", "Express checkout lane: few items go first."),
  ("Optimal but...", "SJF gives the minimum average waiting time among non-preemptive algorithms. Problem 1: you must know the burst length in advance; real systems predict it by exponential averaging: tau(n+1) = a*t(n) + (1-a)*tau(n). Problem 2: long jobs may starve.", ""),
  ("Tip for numericals", "Only processes that have already arrived can be chosen. If none has arrived, the CPU is idle until the next arrival.")],
 PROCS, sjf, "SJF", "t = 0\nwhile not all done:\n    ready = [p for p in procs if p.arrival <= t and not p.done]\n    if not ready: t += 1; continue\n    p = min(ready, key=lambda x: x.burst)\n    t += p.burst\n    p.ct = t",
 takeaways=["SJF minimises average waiting time (non-preemptive).", "Needs burst estimates; starvation possible.", "Choose only among arrived processes."], pitfalls=["Do not pick the shortest of all processes, only of those that have arrived."])
T.append(t); R["SJF"] = (aw, m)

srtf = sim_tick(PROCS, key_srtf, True)
t, m, aw = algo_topic("srtf", "⏩", "Shortest Remaining Time First (SRTF)", "Preemptive SJF: whenever a shorter job arrives, it takes the CPU.",
 [("Idea", "SRTF is the preemptive version of SJF. At every arrival the scheduler compares the new process's burst with the remaining time of the running one. If shorter, the running process is preempted.", "Doctor stops a long checkup when an emergency that takes 1 minute walks in."),
  ("Pros and cons", "Gives the minimum average waiting time of all algorithms (for known bursts). But it has more context switches, needs prediction, and long jobs can starve."),
  ("How to solve", "Keep a table of remaining times. At each arrival (or completion) choose the smallest remaining. Draw the Gantt chart in pieces; the number of segments may be larger than the number of processes.")],
 PROCS, srtf, "SRTF", "t = 0\nwhile not all done:\n    ready = [p for p in procs if p.arrival <= t and p.rem > 0]\n    p = min(ready, key=lambda x: x.rem)   # re-checked each time unit\n    p.rem -= 1; t += 1\n    if p.rem == 0: p.ct = t",
 takeaways=["SRTF = preemptive SJF, best average waiting time.", "Compare new arrival with REMAINING time of the running process.", "More switches, starvation possible."], pitfalls=["Compare with remaining time, not the original burst."])
T.append(t); R["SRTF"] = (aw, m)

rr = sim_rr(PROCS, 2)
t, m, aw = algo_topic("round-robin", "🔁", "Round Robin (RR)", "Each process gets a fixed time quantum in turn; the standard for time-sharing systems.",
 [("Idea", "RR is FCFS with preemption. Each process runs for at most one quantum q. If it is not finished, it goes to the back of the ready queue. New arrivals go to the back too (an arrival at the same instant as a preemption is queued before the preempted process).", "Children taking turns on a swing: two minutes each."),
  ("Choosing the quantum", "If q is very large, RR becomes FCFS. If q is very small, there are too many context switches and overhead dominates. Rule of thumb: about 80% of CPU bursts should be shorter than q. With n processes, each waits at most (n-1)*q before its next turn.", ""),
  ("Properties", "Good response time and no starvation, but the average turnaround is often worse than SJF. Fair to all processes.")],
 PROCS, rr, "Round Robin (q=2)", "queue = [first arrivals]\nwhile queue:\n    p = queue.pop(0)\n    run = min(q, p.rem)\n    t += run; p.rem -= run\n    add new arrivals up to t to queue\n    if p.rem > 0: queue.append(p)\n    else: p.ct = t",
 expl_extra="Quantum q=2. ",
 takeaways=["RR = FCFS + time quantum.", "Large q -> FCFS, tiny q -> overhead.", "Each process waits at most (n-1)*q between turns."], pitfalls=["Context switch time is ignored in textbook problems but is real overhead."])
# extra: compare quanta
cmp = []
for q in (1, 2, 4, 8):
    sg_, cp_, fs_ = sim_rr(PROCS, q); mm_ = metrics(PROCS, cp_, fs_)
    cmp.append((f"q={q}", f"avg WT = {sum(v[4] for v in mm_.values())/5:.2f}, avg TAT = {sum(v[3] for v in mm_.values())/5:.2f}, context switches = {len(sg_)-1}"))
t["examples"].append(EX("Effect of the quantum", dry=cmp, expl="q=8 is larger than every burst, so RR behaves exactly like FCFS."))
T.append(t); R["RR(q=2)"] = (aw, m)

pri = sim_tick(PROCS, key_pri, True)
pri_ag = sim_tick(PROCS, key_pri, True, aging=3)
vs_ag, m_ag, aw_ag, at_ag = visuals(PROCS, *pri_ag, "Priority with aging (priority improves by 1 every 3 units of waiting)")
t, m, aw = algo_topic("priority", "🏅", "Priority Scheduling & Aging", "Each process has a priority; the highest runs first. Aging prevents starvation.",
 [("Idea", "Every process gets a priority number (here: smaller number = higher priority). The CPU goes to the highest-priority ready process. Can be preemptive (a new higher-priority arrival takes the CPU) or non-preemptive. SJF is priority scheduling where priority = 1/burst.", "Hospital triage."),
  ("Starvation", "Low-priority processes may wait forever if high-priority ones keep arriving. Famous story: an IBM 7094 job submitted in 1967 was found waiting in 1973."),
  ("Aging", "Aging gradually raises the priority of processes that wait a long time (for example by 1 every few minutes), so every process eventually runs.", "Like a queue number that gets more urgent the longer you wait."),
  ("Priority assignment", "Internal priorities come from measurable things (time limits, memory, I/O-to-CPU ratio). External ones come from importance, money or policy.")],
 PROCS, pri, "Priority (preemptive)", "p = min(ready, key=lambda x: x.priority)   # lower number = higher priority\n# aging: every 3 time units a process waits:\n#     p.priority = max(0, p.priority - 1)",
 expl_extra="With aging (every 3 units): " + gantt_text(pri_ag[0]) + f"; average waiting = {aw_ag:.2f} (without aging {{}}).",
 takeaways=["Highest priority runs first; preemptive or not.", "Starvation is the main danger.", "Aging raises priority with waiting time."], pitfalls=["Check whether lower number means higher priority in the question."], extra_vis=vs_ag)
t["examples"][0]["explanation"] = t["examples"][0]["explanation"].replace("{}", f"{aw:.2f}")
T.append(t); R["Priority(pre)"] = (aw, m)

ml = sim_mlfq(PROCS)
vs, m, aw, at = visuals(PROCS, *ml, "MLFQ (Q0 q=2, Q1 q=4, Q2 FCFS)", mlfq=True)
T.append(TOPIC("mlfq", S, "🪜", "Multilevel Queue & Multilevel Feedback Queue",
 "Several ready queues with different rules; feedback lets processes move between them.",
 [("Multilevel queue", "The ready queue is split into separate queues, for example foreground (interactive, RR) and background (batch, FCFS). A process is permanently assigned to one queue. Queues are scheduled by fixed priority (foreground first) or by time slices (80% / 20%).", "An airport: separate lines for first class and economy."),
  ("Multilevel feedback queue (MLFQ)", "Processes can move between queues. New jobs start in the top queue with a short quantum. If a job uses its entire quantum it is demoted (it is probably CPU-bound). Jobs that wait too long can be promoted (aging). This favours short and I/O-bound jobs without knowing burst lengths.", ""),
  ("Parameters", "Number of queues, scheduling algorithm per queue, rules for promotion and demotion, and which queue a new process enters. Here: Q0 RR q=2, Q1 RR q=4, Q2 FCFS. Lower queues run only when all higher queues are empty."),
  ("Why it is popular", "It approximates SJF without needing to know burst times, has good response time for interactive jobs, and is used (in variants) by Windows, macOS and old Linux/BSD schedulers.")],
 vs,
 [EX("MLFQ on 5 processes", problem="Same processes. Q0: RR q=2, Q1: RR q=4, Q2: FCFS. Higher queue pre-empts lower.", lang="python",
     code="on arrival: put in Q0\npick front of the highest non-empty queue\nrun it; if it uses full quantum: move to next lower queue\nif a higher queue gets a process: preempt (stay in same queue)\nQ2 is FCFS (run to completion)", dry=dry(m), expl="Gantt: " + gantt_text(ml[0]))],
 ["MLQ: fixed queues. MLFQ: processes move between queues.", "Use a full quantum -> demote; this favours short jobs.", "Aging/promotion prevents starvation."],
 ["MLFQ can be gamed by a program that gives up the CPU just before the quantum ends."]))
R["MLFQ"] = (aw, m)
T[-1]["examples"][0]["explanation"] += ""
save("30-scheduling.json", T)
import json
json.dump({k: [v[0]] for k, v in R.items()}, open("/tmp/os_sched_avg.json", "w"))
print({k: round(v[0], 2) for k, v in R.items()})
