from os_common import *
S = "Memory Management"
T = []

# ====================================================== contiguous allocation
def place(holes, size, policy):
    cand = [i for i, h in enumerate(holes) if h >= size]
    if not cand: return None
    if policy == 'first': return cand[0]
    if policy == 'best': return min(cand, key=lambda i: (holes[i], i))
    return max(cand, key=lambda i: (holes[i], -i))

def contig_visual(policy, holes0, procs):
    holes = list(holes0)
    fr = [{"note": f"Free holes (KB), in address order: {holes}. Requests arrive in order: {procs}. Policy: {policy}-fit.",
           "cells": list(holes), "pointers": {}, "states": {}, "out": "waiting: none"}]
    waiting = []
    for k, sz in enumerate(procs):
        cands = [i for i, h in enumerate(holes) if h >= sz]
        st = {str(i): "compare" for i in cands}
        fr.append({"note": f"Request {sz} KB: holes that are big enough are marked ({[holes[i] for i in cands] or 'none'}).",
                   "cells": list(holes), "states": st, "out": "waiting: " + (str(waiting) or "none")})
        i = place(holes, sz, policy)
        if i is None:
            waiting.append(sz)
            fr.append({"note": f"No hole is >= {sz} KB. Total free = {sum(holes)} KB but it is scattered: external fragmentation. The request waits.",
                       "cells": list(holes), "states": {str(j): "error" for j in range(len(holes))}, "out": "waiting: " + str(waiting)})
        else:
            old = holes[i]; holes[i] -= sz
            fr.append({"note": f"{policy.capitalize()}-fit picks hole #{i} ({old} KB). Allocate {sz} KB, leftover {holes[i]} KB.",
                       "cells": list(holes), "states": {str(i): "found"}, "pointers": {"alloc": i}, "out": "waiting: " + (str(waiting) or "none")})
    return {"title": f"{policy.capitalize()}-fit on holes {holes0}", "kind": "array", "frames": fr}, holes, waiting

H0 = [100, 500, 200, 300, 600]; PR = [212, 417, 112, 426]
vf, hf, wf = contig_visual('first', H0, PR)
vb, hb, wb = contig_visual('best', H0, PR)
vw, hw, ww = contig_visual('worst', H0, PR)
T.append(TOPIC("contiguous-allocation", S, "🧱", "Contiguous Allocation & Fragmentation",
 "Each process gets one unbroken block of memory; first, best and worst fit choose the hole.",
 [("Logical vs physical address", "The CPU generates logical (virtual) addresses. The MMU adds the relocation (base) register and checks the limit register: physical = base + logical, trap if logical >= limit. This gives protection and lets the OS relocate a process.", "A hotel room number (logical) mapped to a real door (physical)."),
  ("Variable partitions", "Memory is split into holes. A new process is placed in a hole big enough for it; the rest of the hole stays free. When a process ends, adjacent holes merge."),
  ("Placement strategies", "First fit: first hole that is big enough (fast). Best fit: smallest hole that is big enough (leaves tiny leftovers, must search all). Worst fit: largest hole (leftover stays big, usually performs worst). First and best fit are better than worst fit in speed and utilisation."),
  ("Fragmentation", "External: enough total free memory exists but not in one piece (cured by compaction or paging). Internal: a process gets more than it needs (fixed partitions, or the last page of a paged process). 50-percent rule: with first fit, about one third of memory may be lost to external fragmentation.")],
 [AV("First fit", vf["frames"]), AV("Best fit", vb["frames"]), AV("Worst fit", vw["frames"])],
 [EX("Placement code", lang="python", code="def place(holes, size, policy):\n    cand = [i for i, h in enumerate(holes) if h >= size]\n    if not cand: return None          # must wait\n    if policy == 'first': return cand[0]\n    if policy == 'best':  return min(cand, key=lambda i: holes[i])\n    return max(cand, key=lambda i: holes[i])   # worst",
     dry=[("Holes", str(H0)), ("Requests", str(PR)), ("First fit result", f"holes {hf}, waiting {wf}"), ("Best fit result", f"holes {hb}, waiting {wb}"), ("Worst fit result", f"holes {hw}, waiting {ww}")],
     expl="Best fit places all four requests here; first and worst fit leave 426 KB waiting.")],
 ["physical = base + logical, with limit check.", "First/best fit beat worst fit.", "Paging removes external fragmentation."],
 ["Compaction is expensive and only possible with dynamic relocation."]))

# ====================================================== paging
PS = 1024
pt = [5, 2, 7, 0, 4, 6, 1, 3]
def paging_frames(addrs):
    fr = [{"note": f"Page size {PS} bytes (10 offset bits). Logical memory has 8 pages; physical memory has 8 frames. The page table maps page -> frame.",
           "grid": [[i, pt[i]] for i in range(8)]}]
    for a in addrs:
        p, d = divmod(a, PS); f = pt[p]; ph = f * PS + d
        fr.append({"note": f"Logical address {a}: page = {a} // {PS} = {p}, offset = {a} % {PS} = {d}.", "grid": [[i, pt[i]] for i in range(8)],
                   "states": {f"{p},0": "active"}, "vars": {"page p": p, "offset d": d}})
        fr.append({"note": f"Page table[{p}] = frame {f}. Physical address = {f} * {PS} + {d} = {ph}.", "grid": [[i, pt[i]] for i in range(8)],
                   "states": {f"{p},0": "found", f"{p},1": "found"}, "vars": {"page p": p, "offset d": d, "frame f": f}, "out": f"physical = {ph}"})
    return fr
pf = paging_frames([3000, 100, 5200])
pg = GV("Address translation through the page table", pf, colLabels=["Page", "Frame"])
for f in pg["frames"]: pass
T.append(TOPIC("paging", S, "📄", "Paging & Page Tables",
 "Split memory into fixed-size frames and processes into pages; no external fragmentation.",
 [("Idea", "Physical memory is divided into fixed-size frames; the logical address space is divided into pages of the same size (power of two, e.g. 4 KB). Any page can go in any frame, so no contiguous hole is needed.", "A book split into pages stored in random shelves, with an index telling where each page is."),
  ("Address split", "A logical address of m bits with page size 2^n splits into page number p (top m-n bits) and offset d (low n bits). The page table gives frame f for p; physical address = f * pagesize + d."),
  ("Page table", "One per process, kept in memory; the PTBR register points to it. Entries also hold valid/invalid, protection (r/w/x), dirty and referenced bits. Page table size = number of pages * entry size."),
  ("Costs", "Internal fragmentation: on average half a page per process. Every memory access needs two accesses (page table + data) unless a TLB is used. Small pages: less waste, bigger tables.")],
 [pg],
 [EX("Compute address translation", lang="python", code=f"PAGE = {PS}\ntable = {pt}\ndef translate(addr):\n    p, d = divmod(addr, PAGE)\n    return table[p] * PAGE + d\nprint(translate(3000))",
     dry=[(f"addr {a}", f"page {a // PS}, offset {a % PS}, frame {pt[a // PS]} -> {pt[a // PS] * PS + a % PS}") for a in (3000, 100, 5200)],
     expl=f"Page table size example: 32-bit address, 4 KB pages: 2^20 pages; with 4-byte entries = 4 MB per process. Logical space {2**32 // 2**30} GB, frames needed for a 10 KB process = {-(-10 // 4)} (waste {3 * 4 - 10} KB).")],
 ["Address = (page number, offset).", "No external fragmentation; internal fragmentation in last page.", "Page table lookup costs an extra memory access."],
 ["Page size and frame size are equal; the offset is not translated."]))

# ====================================================== TLB / EAT
def eat(h, tlb, mem, levels=1):
    return h * (tlb + mem) + (1 - h) * (tlb + levels * mem + mem)
cases = [(0.0, "no hits"), (0.80, ""), (0.90, ""), (0.98, ""), (1.0, "all hits")]
tlbf = [{"note": "Assume TLB lookup = 20 ns and memory access = 100 ns. Hit: TLB + 1 memory access. Miss: TLB + page table access + data access.", "tables": [tab("EAT", ["Hit ratio", "EAT (ns)"], [])]}]
rows = []
for k, (h, _) in enumerate(cases):
    v = eat(h, 20, 100); rows.append([f"{int(h * 100)}%", f"{v:.1f}"])
    tlbf.append({"note": f"Hit ratio {int(h * 100)}%: EAT = {h} * (20+100) + {round(1 - h, 2)} * (20+100+100) = {v:.1f} ns.", "tables": [tab("EAT (TLB 20 ns, memory 100 ns)", ["Hit ratio", "EAT (ns)"], [r[:] for r in rows], rs={k: "found"})]})
steps2 = [{"note": "TLB hit: the (page, frame) pair is already cached. Cost = TLB time + one memory access.", "tables": [tab("Path", ["Step", "Time"], [["TLB lookup", "20 ns"], ["Memory access (data)", "100 ns"], ["Total", "120 ns"]], rs={2: "found"})]},
          {"note": "TLB miss: also read the page table entry from memory, then (usually) load it into the TLB.", "tables": [tab("Path", ["Step", "Time"], [["TLB lookup", "20 ns"], ["Page table access", "100 ns"], ["Memory access (data)", "100 ns"], ["Total", "220 ns"]], rs={3: "error"})]}]
T.append(TOPIC("tlb-eat", S, "⚡", "TLB & Effective Access Time",
 "A small fast cache of page-table entries; EAT shows how much it saves.",
 [("Why a TLB?", "Without help each memory access costs two accesses (page table, then data). The Translation Lookaside Buffer is a small associative hardware cache of recent page -> frame mappings (typically 64-1024 entries). It is searched in parallel.", "Keeping the phone numbers you call often on speed dial."),
  ("Hit and miss", "TLB hit: translation found, 1 memory access. TLB miss: walk the page table (extra memory accesses), then cache the entry. Context switch: flush the TLB, or tag entries with an address-space id (ASID) so no flush is needed."),
  ("Effective access time", "EAT = h * (t_tlb + t_mem) + (1 - h) * (t_tlb + t_mem + t_mem) for a one-level table, where h is the hit ratio. For a k-level table a miss costs t_tlb + (k+1) * t_mem. Some textbooks ignore t_tlb or write t_tlb as 0."),
  ("Locality", "High hit ratios (over 95%) come from locality of reference: programs reuse recent pages.")],
 [TV("Hit versus miss", steps2), TV("EAT versus hit ratio", tlbf)],
 [EX("EAT numerical", lang="python", code="def eat(h, tlb, mem, levels=1):\n    hit  = tlb + mem\n    miss = tlb + levels*mem + mem\n    return h*hit + (1-h)*miss\nprint(eat(0.9, 20, 100))        # 130.0\nprint(eat(0.9, 20, 100, 2))     # 150.0",
     dry=[("h=0.9, 1-level", f"{eat(.9, 20, 100):.1f} ns"), ("h=0.9, 2-level", f"{eat(.9, 20, 100, 2):.1f} ns"), ("h=0.98, 1-level", f"{eat(.98, 20, 100):.1f} ns")])],
 ["EAT = h*(hit time) + (1-h)*(miss time).", "TLB works because of locality.", "ASIDs avoid TLB flush on context switch."],
 ["Do not forget the final data access in the miss case."]))

# ====================================================== multi-level / inverted
def split32(a):
    return a >> 22, (a >> 12) & 0x3FF, a & 0xFFF
addr = 0x00403A7C
p1, p2, off = split32(addr)
ml = [{"note": f"32-bit address 0x{addr:08X} = {addr:032b}. Split as 10 bits (outer) | 10 bits (inner) | 12 bits (offset).", "vars": {"outer p1": p1, "inner p2": p2, "offset d": off}},
      {"note": f"Outer page table entry p1 = {p1} points to one inner page table (only needed inner tables exist, saving memory).", "vars": {"outer p1": p1}},
      {"note": f"Inner page table entry p2 = {p2} gives the frame number. Offset {off} (0x{off:X}) is appended unchanged.", "vars": {"outer p1": p1, "inner p2": p2, "offset d": off}},
      {"note": "Cost: 2 table accesses + 1 data access per TLB miss, but a sparse address space needs few inner tables."}]
mlv = {"title": "Two-level split of a 32-bit address", "kind": "code", "code": {"lang": "text", "lines": ["[ p1 : 10 bits ][ p2 : 10 bits ][ d : 12 bits ]", "outer[p1] -> inner table", "inner[p2] -> frame number", "physical = frame * 4096 + d"]},
       "frames": [dict(ml[0], line=1), dict(ml[1], line=2), dict(ml[2], line=[3, 4]), dict(ml[3], line=4)]}
T.append(TOPIC("multilevel-paging", S, "🗂️", "Multilevel & Inverted Page Tables",
 "How to keep page tables small for huge address spaces.",
 [("The problem", "A flat table for a 32-bit space with 4 KB pages has 2^20 entries (4 MB per process); for 64-bit it is impossible. Most of a process's address space is unused, so most entries are wasted."),
  ("Multilevel (hierarchical)", "Page the page table. The top bits index an outer table whose entries point to inner tables; inner tables are created only when used. Each level costs one more memory access on a TLB miss. x86-64 uses 4 levels."),
  ("Hashed page table", "The page number is hashed to a chain of (page, frame) entries. Good for sparse 64-bit spaces."),
  ("Inverted page table", "One entry per physical FRAME (frame -> (pid, page)). Table size depends on RAM, not on address space, but lookup needs a search (use a hash). Sharing pages is hard.")],
 [mlv],
 [EX("Split an address", lang="python", code=f"a = 0x{addr:08X}\np1 = a >> 22\np2 = (a >> 12) & 0x3FF\nd  = a & 0xFFF\nprint(p1, p2, d)",
     dry=[("p1", str(p1)), ("p2", str(p2)), ("d", f"{off}"), ("Table size", "outer 1024 entries; each inner 1024 entries; 4 KB each with 4-byte entries")])],
 ["Multilevel paging saves memory for sparse spaces.", "More levels = more accesses on a TLB miss.", "Inverted table size follows physical memory."],
 ["Inverted tables need a search or hash on every lookup."]))

# ====================================================== segmentation
seg = {0: (1400, 1000), 1: (6300, 400), 2: (4300, 400), 3: (3200, 1100), 4: (4700, 1000)}
def segtr(s, d):
    if s not in seg or d >= seg[s][1]: return None
    return seg[s][0] + d
rowsS = [[k, v[0], v[1]] for k, v in seg.items()]
sf = [{"note": "Segment table: each segment has a base (start) and limit (length). Logical address = (segment, offset).", "tables": [tab("Segment table", ["Seg", "Base", "Limit"], rowsS)]}]
for s, d in [(2, 53), (3, 852), (0, 1222), (1, 399), (4, 0)]:
    r = segtr(s, d)
    if r is None:
        sf.append({"note": f"Address ({s},{d}): offset {d} >= limit {seg[s][1]} -> addressing error (trap to OS).", "tables": [tab("Segment table", ["Seg", "Base", "Limit"], rowsS, rs={s: "error"})], "out": "TRAP"})
    else:
        sf.append({"note": f"Address ({s},{d}): {d} < limit {seg[s][1]}, so physical = base {seg[s][0]} + {d} = {r}.", "tables": [tab("Segment table", ["Seg", "Base", "Limit"], rowsS, rs={s: "found"})], "out": f"physical = {r}"})
T.append(TOPIC("segmentation", S, "🧩", "Segmentation",
 "Memory split by meaning (code, stack, heap), each segment with its own base and limit.",
 [("Programmer's view", "A program is a set of segments: main code, functions, stack, heap, symbol table. Segmentation keeps this view: an address is a pair (segment number, offset).", "A building divided into departments of different sizes."),
  ("Translation", "The segment table holds base and limit per segment. If offset < limit, physical = base + offset; otherwise trap. STBR points to the table and STLR gives its length."),
  ("Properties", "Segments have different sizes, so external fragmentation returns. Sharing and protection are easy (a segment is a logical unit: code segment read-only). No internal fragmentation."),
  ("Segmentation with paging", "Each segment is paged (Intel x86 originally, MULTICS): the segment table gives a page table base, which removes external fragmentation.")],
 [TV("Segment translation", sf)],
 [EX("Translate (segment, offset)", lang="python", code="seg = {0:(1400,1000), 1:(6300,400), 2:(4300,400)}\ndef translate(s, d):\n    base, limit = seg[s]\n    if d >= limit: raise MemoryError('trap')\n    return base + d",
     dry=[("(2,53)", str(segtr(2, 53))), ("(3,852)", str(segtr(3, 852))), ("(0,1222)", "trap, limit 1000"), ("(1,399)", str(segtr(1, 399)))])],
 ["Address = (segment, offset); check offset < limit.", "Segmentation: external fragmentation; paging: internal.", "Segments match logical units, so sharing/protection are natural."],
 ["Paging is invisible to the programmer; segmentation is visible."]))

# ====================================================== demand paging
msgs = [("CPU", "MMU", "access page 7"), ("MMU", "OS", "page fault trap (valid bit = 0)"), ("OS", "Disk", "read page 7 from swap"), ("Disk", "OS", "page data (DMA)", True), ("OS", "MMU", "update page table, valid = 1"), ("OS", "CPU", "restart instruction")]
notes = ["A process runs; page 7 is not in RAM (valid bit 0).", "The CPU executes an instruction that touches page 7.",
         "The MMU finds the valid bit 0 and raises a page-fault trap; the OS takes over.",
         "The OS checks the access is legal, finds a free frame (or evicts a victim) and starts a disk read.",
         "The disk transfers the page into the frame; meanwhile the CPU runs another process.",
         "The page table entry now holds the frame number with valid = 1 (the TLB is updated).",
         "The faulting instruction restarts and this time succeeds."]
dpv = SV("Servicing a page fault", ["CPU", "MMU", "OS", "Disk"], msgs, notes)
def pf_eat(p, mem=200, svc=8_000_000): return (1 - p) * mem + p * svc
pfrows = [[f"{p:g}", f"{pf_eat(p):,.1f}"] for p in (0, 1e-6, 1e-5, 1e-4, 1e-3)]
pff = [{"note": "Memory access 200 ns, page fault service time 8 ms = 8,000,000 ns. EAT = (1-p)*200 + p*8,000,000 where p = page fault rate.", "tables": [tab("EAT", ["p", "EAT (ns)"], [])]}]
for k in range(len(pfrows)):
    pff.append({"note": f"p = {pfrows[k][0]}: EAT = {pfrows[k][1]} ns.", "tables": [tab("EAT", ["p", "EAT (ns)"], pfrows[:k + 1], rs={k: "found" if k < 3 else "error"})]})
pmax = (0.1 * 200 - 200) / (200 - 8_000_000) * -1
pmax = 20 / (8_000_000 - 200)
T.append(TOPIC("demand-paging", S, "🪄", "Virtual Memory & Demand Paging",
 "Run programs bigger than RAM by loading pages only when they are touched.",
 [("Virtual memory", "A process sees a large private address space; only the pages in use sit in RAM, the rest live on disk (swap). This allows more processes at once, programs larger than memory, and faster start-up.", "Keep only the books you are reading on your desk, the rest in the library."),
  ("Demand paging (lazy loader)", "A page is brought in only on first use. Each page-table entry has a valid bit: 1 = in memory, 0 = not in memory (or illegal). Touching an invalid page causes a page fault."),
  ("Page-fault steps", "1) trap to OS; 2) check the address is legal (else kill process); 3) find a free frame, or run page replacement; 4) read the page from disk; 5) update page table; 6) restart the instruction."),
  ("Effective access time", "EAT = (1 - p) * t_mem + p * t_fault, p = page-fault rate. A fault costs milliseconds against nanoseconds for memory, so p must be tiny: with 200 ns memory and 8 ms service, keeping the slowdown under 10 percent needs p < about 0.0000025."),
  ("Extras", "Copy-on-write (fork shares pages until one writes), pre-paging, dirty bit (write back only modified victims), memory-mapped files.")],
 [dpv, TV("Page-fault rate versus EAT", pff)],
 [EX("EAT with page faults", lang="python", code="def eat(p, mem=200, fault=8_000_000):\n    return (1-p)*mem + p*fault\nprint(eat(0.001))   # about 8199.8 ns",
     dry=[("p = 0.001", f"{pf_eat(0.001):,.1f} ns, slowdown {pf_eat(0.001) / 200:.1f}x"), ("10% slowdown limit", f"p < {pmax:.2e}")],
     expl="Even one fault in a thousand accesses makes memory about 40 times slower.")],
 ["Valid bit tells whether a page is in RAM.", "Page fault = trap + disk read + restart.", "EAT is dominated by p * fault time."],
 ["A page fault is not an error unless the address is illegal."]))

# ====================================================== page replacement
def simulate(refs, nf, policy):
    frames = [None] * nf; order = []   # order: fifo = load order; lru = recency (LRU first)
    steps = []; faults = 0
    for t, r in enumerate(refs):
        ev = None; slot = None
        if r in frames:
            hit = True; slot = frames.index(r)
            if policy == 'lru': order.remove(r); order.append(r)
        else:
            hit = False; faults += 1
            if None in frames: slot = frames.index(None)
            else:
                if policy in ('fifo', 'lru'): victim = order[0]
                else:
                    def nxt(p):
                        for u in range(t + 1, len(refs)):
                            if refs[u] == p: return u
                        return 10**9
                    victim = max(frames, key=lambda p: (nxt(p), -frames.index(p)))
                slot = frames.index(victim); ev = victim; order.remove(victim)
            frames[slot] = r; order.append(r)
        steps.append(dict(t=t, ref=r, hit=hit, slot=slot, ev=ev, frames=list(frames), order=list(order), faults=faults))
    return steps, faults

def repl_visual(title, refs, nf, policy):
    steps, faults = simulate(refs, nf, policy)
    lab = {'fifo': "FIFO queue (oldest first)", 'lru': "Recency (least recent first)", 'opt': "Resident pages"}[policy]
    rowl = [f"Frame {i + 1}" for i in range(nf)] + ["Fault?"]
    def grid(k):
        g = [["" for _ in refs] for _ in range(nf + 1)]
        for j in range(k + 1):
            for i in range(nf):
                g[i][j] = "-" if steps[j]['frames'][i] is None else steps[j]['frames'][i]
            g[nf][j] = "hit" if steps[j]['hit'] else "FAULT"
        return g
    fr = [{"note": f"Reference string {refs}, {nf} frames, policy {policy.upper()}. Each column is one reference.", "grid": grid(-1)}]
    for s in steps:
        t = s['t']; st = {f"{nf},{t}": "found" if s['hit'] else "error"}
        if s['hit']:
            note = f"Ref {s['ref']}: already in frame {s['slot'] + 1}: HIT."
            st[f"{s['slot']},{t}"] = "found"
        else:
            note = f"Ref {s['ref']}: not in memory: PAGE FAULT." + (f" Load into free frame {s['slot'] + 1}." if s['ev'] is None else f" Evict page {s['ev']} ({'oldest loaded' if policy == 'fifo' else 'least recently used' if policy == 'lru' else 'used farthest in the future / never again'}), load {s['ref']} into frame {s['slot'] + 1}.")
            st[f"{s['slot']},{t}"] = "new"
        fr.append({"note": note + f" Faults so far: {s['faults']}.", "grid": grid(t), "states": st,
                   "vars": {"faults": s['faults'], "hits": t + 1 - s['faults']},
                   "lists": [{"name": lab, "items": list(s['order']) if policy != 'opt' else [p for p in s['frames'] if p is not None], "kind": "queue"}]})
    fr[-1]["note"] += f" Done: {faults} faults, {len(refs) - faults} hits, fault rate {faults}/{len(refs)}."
    return GV(title, fr, rowLabels=rowl, colLabels=[str(r) for r in refs]), faults

BEL = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
f3, n3 = repl_visual("FIFO, 3 frames", BEL, 3, 'fifo')
f4, n4 = repl_visual("FIFO, 4 frames (MORE frames, MORE faults)", BEL, 4, 'fifo')
assert (n3, n4) == (9, 10)
l3, nl3 = simulate(BEL, 3, 'lru'); l4, nl4 = simulate(BEL, 4, 'lru')
T.append(TOPIC("page-fifo-belady", S, "🚪", "FIFO Page Replacement & Belady's Anomaly",
 "Evict the page that has been in memory longest; more frames can paradoxically cause more faults.",
 [("Page replacement", "When a fault happens and no frame is free, the OS picks a victim page. If the victim is dirty it is written to disk first. A good algorithm minimises page faults. Algorithms are compared on a reference string."),
  ("FIFO", "Evict the page that was loaded first, using a queue. Easy to implement but ignores usage: a heavily used page may be evicted just because it is old."),
  ("Belady's anomaly", f"For FIFO, giving a process more frames can INCREASE faults. On the classic string {BEL}: 3 frames give {n3} faults, 4 frames give {n4}. Stack algorithms (LRU, Optimal) never show the anomaly because the set of pages in n frames is always a subset of that in n+1 frames."),
  ("Second chance (clock)", "FIFO plus a reference bit: when the oldest page has bit 1, clear it and give it a second chance; evict the first page with bit 0. Approximates LRU cheaply.")],
 [f3, f4],
 [EX("FIFO simulator", lang="python", code="def fifo(refs, nframes):\n    mem, q, faults = set(), [], 0\n    for r in refs:\n        if r not in mem:\n            faults += 1\n            if len(mem) == nframes:\n                mem.remove(q.pop(0))\n            mem.add(r); q.append(r)\n    return faults\nrefs = [1,2,3,4,1,2,5,1,2,3,4,5]\nprint(fifo(refs, 3), fifo(refs, 4))   # 9 10",
     dry=[("FIFO, 3 frames", f"{n3} faults"), ("FIFO, 4 frames", f"{n4} faults (anomaly)"), ("LRU, 3 frames", f"{nl3} faults"), ("LRU, 4 frames", f"{nl4} faults (no anomaly)")])],
 ["FIFO evicts the oldest loaded page.", "Belady's anomaly: more frames, more faults (FIFO only among the usual algorithms).", "Stack algorithms are immune."],
 ["Hit/fault counts: count the initial loads as faults too."]))

LR = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3]
lv, nl = repl_visual("LRU, 3 frames", LR, 3, 'lru')
fv, nf_ = repl_visual("FIFO on the same string, for comparison", LR, 3, 'fifo')
T.append(TOPIC("page-lru", S, "🕰️", "LRU Page Replacement",
 "Evict the page unused for the longest time; good approximation of the future using the past.",
 [("Idea", "Locality suggests that a page not used for a long time will probably not be used soon. LRU evicts the page whose last use is oldest. It does not suffer from Belady's anomaly."),
  ("Implementation", "Exact LRU needs hardware help: a counter/timestamp per page (search for the smallest on eviction) or a stack/linked list with the most recent page on top (update on every access). Both are costly, so real systems approximate: reference bit, additional-reference-bits (aging), clock algorithm."),
  ("Compare", f"On {LR} with 3 frames LRU has {nl} faults and FIFO has {nf_}. LRU is usually close to Optimal in practice."),
  ("Counting methods", "LFU evicts the least frequently used page; MFU the most frequently used (assuming the least-used page was just loaded). Neither is common.")],
 [lv, fv],
 [EX("LRU with an ordered list", lang="python", code="def lru(refs, nframes):\n    mem, faults = [], 0         # mem[0] = least recently used\n    for r in refs:\n        if r in mem:\n            mem.remove(r)       # refresh recency\n        else:\n            faults += 1\n            if len(mem) == nframes: mem.pop(0)\n        mem.append(r)\n    return faults",
     dry=[("String", str(LR)), ("LRU faults", str(nl)), ("FIFO faults", str(nf_))])],
 ["LRU = evict least recently used.", "Needs per-access bookkeeping, so approximated with reference bits.", "Stack algorithm: no Belady anomaly."],
 ["A hit must refresh the page's recency; forgetting this gives FIFO."]))

ov, no = repl_visual("Optimal, 3 frames", LR, 3, 'opt')
ov2, no2 = repl_visual("Optimal on the Belady string, 3 frames", BEL, 3, 'opt')
_, lb = simulate(BEL, 3, 'lru')
T.append(TOPIC("page-optimal", S, "🔮", "Optimal Page Replacement",
 "Evict the page that will not be used for the longest time: the best possible, but needs the future.",
 [("Idea (OPT / MIN)", "Replace the page whose next use is farthest in the future (or never). It gives the minimum possible number of page faults for a string and never has Belady's anomaly."),
  ("Why study it?", "It cannot be implemented (the OS cannot see future references), but it is the benchmark against which FIFO and LRU are measured. It can be used offline when the whole trace is known."),
  ("How to compute by hand", "At each fault with full memory, look ahead in the string for the next occurrence of every resident page; evict the one with the latest next use. If several are never used again, any of them may go (ties are broken by frame order here)."),
  ("Comparison", f"On {LR} (3 frames): OPT {no} faults, LRU {nl}, FIFO {nf_}. On the Belady string with 3 frames: OPT {no2}, LRU {lb}, FIFO {n3}. Always OPT <= LRU and OPT <= FIFO.")],
 [ov, ov2],
 [EX("Optimal simulator", lang="python", code="def opt(refs, nframes):\n    mem, faults = [], 0\n    for t, r in enumerate(refs):\n        if r in mem: continue\n        faults += 1\n        if len(mem) == nframes:\n            def nxt(p):\n                rest = refs[t+1:]\n                return rest.index(p) if p in rest else 10**9\n            mem.remove(max(mem, key=nxt))\n        mem.append(r)\n    return faults",
     dry=[("OPT on first string", str(no)), ("OPT on Belady string", str(no2))])],
 ["OPT is the lower bound on faults.", "Not implementable online; used as a benchmark.", "Stack algorithm: no anomaly."],
 ["Ties (pages never used again) may be broken arbitrarily; the fault count stays the same."]))

# ====================================================== thrashing / working set
WS = [1, 2, 1, 3, 2, 1, 4, 4, 4, 5, 6, 5, 6, 6, 5, 6]
D = 4
wsf = []
for t in range(len(WS)):
    window = WS[max(0, t - D + 1):t + 1]
    ws = sorted(set(window))
    wsf.append({"note": f"Time {t}: window of last {D} references = {window}, so working set WS = {ws}, size {len(ws)}.",
                "cells": list(WS), "states": {str(i): "window" for i in range(max(0, t - D + 1), t + 1)}, "pointers": {"t": t},
                "vars": {"WSS": len(ws)}, "out": "WS = " + str(ws)})
wsizes = [len(set(WS[max(0, t - D + 1):t + 1])) for t in range(len(WS))]
dem = [("P1", 5), ("P2", 6), ("P3", 7)]
T.append(TOPIC("thrashing-working-set", S, "🌪️", "Thrashing & Working Set",
 "When processes spend more time paging than computing, and how the working-set model prevents it.",
 [("Thrashing", "If a process does not have enough frames for its active pages, it faults constantly, replacing pages it needs again right away. The CPU idles while processes wait for the disk, utilisation falls; a naive OS then ADMITS more processes, which makes it worse.", "Studying with a desk so small you keep swapping books and never read."),
  ("Locality model", "Programs move through localities (a function and its data). If total memory is at least the sum of the current localities, faults are few; otherwise thrashing."),
  ("Working-set model", f"The working set WS(t, delta) is the set of pages used in the last delta references. WSS = size of the working set. If the sum of all WSS exceeds the frames available (D > m), the OS suspends a process. On our string with delta = {D} the WSS varies between {min(wsizes)} and {max(wsizes)}."),
  ("Page-fault frequency (PFF)", "Measure fault rate per process: above an upper bound, give it more frames; below a lower bound, take frames away; if none are free, suspend a process. Remedies: add RAM, lower multiprogramming, use local replacement.")],
 [AV(f"Working set with window delta = {D}", wsf)],
 [EX("Working-set size", lang="python", code=f"refs = {WS}\ndelta = {D}\nfor t in range(len(refs)):\n    ws = set(refs[max(0, t-delta+1):t+1])\n    print(t, sorted(ws), len(ws))",
     dry=[(f"t={t}", f"WS={sorted(set(WS[max(0, t - D + 1):t + 1]))}, WSS={wsizes[t]}") for t in (3, 6, 9, 15)],
     expl="If 3 processes have WSS 5, 6 and 7 the total demand is 18 frames. With only 15 frames available, thrashing begins unless one process is suspended.")],
 ["Thrashing: more time paging than executing.", "Working set = pages referenced in the last delta references.", "Fix by limiting multiprogramming, working-set or PFF control."],
 ["Raising multiprogramming when CPU utilisation is low can worsen thrashing."]))

import re
from os_common import save
save('60-memory.json', T)
