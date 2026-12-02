from os_common import *
FS, DK, SC = "File Systems", "Disk & I/O", "Security & Protection"
T = []

# ====================================================== file concept
fd = DV("Open-file tables: fd -> system table -> inode",
  [N("fd", 90, 70, "Process fd table", sub=["0 stdin", "1 stdout", "2 stderr", "3 -> entry A"], w=140),
   N("sys", 320, 70, "System open-file table", sub=["entry A:", "offset=0, mode=r", "refcount=1"], w=170),
   N("ino", 550, 70, "Inode table", sub=["inode 42:", "size, owner, perms", "block pointers"], w=170),
   N("disk", 550, 230, "Disk blocks", w=140, h=40)],
  [E("fd", "sys"), E("sys", "ino"), E("ino", "disk")],
  [{"note": "open(\"a.txt\", O_RDONLY): the OS finds the file's inode via the directory."},
   {"note": "A new entry is created in the system-wide open-file table (current offset, mode, reference count) pointing to the inode.", "states": {"sys": "new", "ino": "active"}, "edgeStates": {"sys-ino": "active"}},
   {"note": "The lowest free descriptor (3) in the per-process table points to that entry; open returns 3.", "states": {"fd": "new", "sys": "active"}, "edgeStates": {"fd-sys": "active"}},
   {"note": "read(3, buf, 100): follow fd -> entry -> inode -> disk block, copy bytes, advance the entry's offset to 100.", "states": {"disk": "found", "ino": "active", "sys": "active", "fd": "active"}, "edgeStates": {"ino-disk": "active", "sys-ino": "active", "fd-sys": "active"}},
   {"note": "close(3) frees the descriptor and decrements the refcount; at 0 the system entry is removed. fork() copies the fd table, so parent and child SHARE the entry (and the offset).", "states": {"fd": "remove"}}], vb=(660, 290))
T.append(TOPIC("file-concept", FS, "📁", "File Concept & Access Methods",
 "A named, persistent collection of bytes with attributes and a set of operations.",
 [("What a file is", "A file is a named sequence of bytes (or records) stored on secondary storage. The OS maps it onto disk blocks. Attributes: name, type, location, size, protection (owner/permissions), timestamps, link count. Attributes are kept in the directory entry or in an inode.", "A labelled folder: the label is the name, the sheets inside are the data."),
  ("Operations", "create, open, read, write, seek (reposition), truncate, delete, close. open() searches the directory once and caches the metadata in the open-file tables, so later reads need no directory lookup."),
  ("Open-file tables", "Per-process table (file descriptors) points to the system-wide open-file table (offset, access mode, refcount) which points to the inode. Two processes opening the same file get separate offsets; a forked child shares the parent's entry."),
  ("Access methods", "Sequential: read next / write next (tapes, most files). Direct (random): read block n, needs fixed-size records. Indexed: an index maps keys to records (like a database). Files are typed by extension or magic number; Unix treats all files as byte streams.")],
 [fd],
 [EX("Descriptors and offsets", lang="c", code="int fd = open(\"a.txt\", O_RDONLY);\nchar buf[100];\nread(fd, buf, 100);        // offset 0 -> 100\nlseek(fd, 10, SEEK_SET);   // offset = 10\nread(fd, buf, 50);         // offset 10 -> 60\nclose(fd);",
     dry=[("open", "returns fd 3, offset 0"), ("read 100", "offset 100"), ("lseek(10)", "offset 10"), ("read 50", "offset 60"), ("close", "fd 3 free")])],
 ["Metadata lives in the inode/directory entry.", "open() builds the fd -> system table -> inode chain.", "Sequential, direct and indexed access."],
 ["A file descriptor is a small integer index, not the offset or the inode."]))

# ====================================================== directories
tree = {"/": ["home", "etc"], "home": ["amy", "bob"], "amy": ["docs", "notes.txt"], "docs": ["a.pdf"]}
pos = {"/": (320, 40), "home": (200, 120), "etc": (440, 120), "amy": (120, 200), "bob": (280, 200), "docs": (80, 280), "notes.txt": (200, 280), "a.pdf": (80, 350)}
nid = {k: "n" + str(i) for i, k in enumerate(pos)}
nodes = [N(nid[k], x, y, k, w=90, h=34) for k, (x, y) in pos.items()]
edges = [E(nid[p], nid[c], directed=False) for p, cs in tree.items() for c in cs]
def resolve(path):
    cur = "/"; fr = [{"note": f"Resolve {path}: start at the root inode (known location).", "states": {nid["/"]: "active"}, "vars": {"current": "/", "remaining": path}}]
    done = {nid["/"]: "visited"}; ed = {}
    parts = [p for p in path.split("/") if p]
    for i, part in enumerate(parts):
        ok = part in tree.get(cur, [])
        if not ok:
            fr.append({"note": f"Directory {cur} has no entry '{part}': error ENOENT.", "states": dict(done, **{nid[cur]: "error"}), "edgeStates": dict(ed)}); break
        done = dict(done); done[nid[cur]] = "visited"; ed = dict(ed); ed[f"{nid[cur]}-{nid[part]}"] = "active"
        last = i == len(parts) - 1
        fr.append({"note": f"Read directory {cur} (1 disk access), find '{part}', follow its inode" + (": the file is found." if last else "."),
                   "states": dict(done, **{nid[part]: "found" if last else "active"}), "edgeStates": dict(ed), "vars": {"current": part, "remaining": "/".join(parts[i + 1:]) or "(none)"}})
        cur = part
    return fr
rf = resolve("/home/amy/docs/a.pdf")
T.append(TOPIC("directories", FS, "🌳", "Directory Structure & Path Lookup",
 "How names map to files: single-level, two-level, tree, acyclic graph and links.",
 [("Directory", "A directory is a special file holding (name, inode) entries. Operations: search, create, delete, list, rename, traverse.", "A phone book: name -> number."),
  ("Structures", "Single-level: one list for all users (name clashes). Two-level: one directory per user. Tree: arbitrary nesting, absolute (/home/amy) and relative (docs/a.pdf) paths, a current working directory. Acyclic graph: files may be shared via links, no cycles allowed. General graph: cycles need garbage collection."),
  ("Hard and symbolic links", "Hard link: another directory entry pointing to the same inode; the inode has a link count and data is freed only when it reaches 0 (same file system only, not for directories). Symbolic link: a small file holding a path; it can dangle if the target is removed, and may cross file systems."),
  ("Path resolution", "To open /home/amy/docs/a.pdf the OS reads each directory in turn: root, home, amy, docs, so with n components there are about n directory reads before the file itself. A cache of names (dentry cache) avoids this.")],
 [DV("Resolving /home/amy/docs/a.pdf", nodes, edges, rf, vb=(640, 390))],
 [EX("Walking a path", lang="python", code="def resolve(path, tree):\n    cur = '/'\n    for part in path.strip('/').split('/'):\n        if part not in tree.get(cur, []):\n            raise FileNotFoundError(part)\n        cur = part\n    return cur",
     dry=[("/home/amy/docs/a.pdf", "4 components -> root, home, amy, docs read -> found"), ("/home/bob/x", "bob exists, 'x' missing -> ENOENT")])],
 ["Directories map names to inodes.", "Hard link = same inode, link count; symlink = path text.", "Resolution reads one directory per path component."],
 ["Deleting a hard-linked name does not delete the data until link count is 0."]))

# ====================================================== allocation: contiguous & linked
NB = 16
def contiguous_run():
    disk = ["."] * NB; fr = []
    def F(note, st=None): fr.append({"note": note, "cells": list(disk), "states": st or {}, "out": f"free blocks: {disk.count('.')}"})
    def alloc(name, n):
        for s in range(NB - n + 1):
            if all(disk[s + k] == "." for k in range(n)):
                for k in range(n): disk[s + k] = name
                F(f"Create file {name} of {n} blocks: first-fit finds a free run at blocks {s}..{s + n - 1}.", {str(s + k): "new" for k in range(n)}); return
        F(f"Create file {name} of {n} blocks: no contiguous run of {n} blocks even though {disk.count('.')} blocks are free: EXTERNAL FRAGMENTATION.", {str(i): "error" for i in range(NB) if disk[i] == "."})
    def free(name):
        idx = [i for i in range(NB) if disk[i] == name]
        for i in idx: disk[i] = "."
        F(f"Delete file {name}: blocks {idx} become free.", {str(i): "remove" for i in idx})
    F("Empty disk of 16 blocks ('.' = free).")
    alloc("A", 3); alloc("B", 2); alloc("C", 4); free("B"); alloc("D", 3); alloc("E", 5)
    return fr
cf = contiguous_run()
nxt = {3: 7, 7: 1, 1: 12, 12: -1}
lcells = ["free"] * NB
for k, v in nxt.items(): lcells[k] = f"->{v}" if v >= 0 else "EOF"
lfr = [{"note": "File F occupies scattered blocks. Directory stores start = 3 (and for FAT a table holds the next pointers). Each block holds the number of the next block.", "cells": list(lcells), "pointers": {"start": 3}, "states": {}}]
cur = 3; hops = 0; chain = []
while cur != -1:
    chain.append(cur)
    lfr.append({"note": f"Read block {cur} (disk access #{hops + 1})" + (f"; its pointer says next = {nxt[cur]}." if nxt[cur] >= 0 else "; pointer is EOF, the file ends."), "cells": list(lcells), "pointers": {"cur": cur}, "states": {str(b): "visited" for b in chain[:-1]} | {str(cur): "active"}, "vars": {"accesses": hops + 1}})
    hops += 1; cur = nxt[cur]
lfr.append({"note": f"To reach logical block 3 of F (the 4th) the OS must follow {hops - 1} pointers: random access is slow ({hops} reads in total).", "cells": list(lcells), "pointers": {"cur": 12}, "states": {"12": "found"}})
T.append(TOPIC("alloc-contiguous-linked", FS, "🧱", "Allocation: Contiguous & Linked",
 "How file blocks are placed on disk: one run, or a chain of pointers.",
 [("Contiguous allocation", "Each file occupies consecutive blocks; the directory stores (start, length). Fast sequential and direct access (block i is start + i), minimal seeks. Drawbacks: external fragmentation, the file size must be known (or the file moved when it grows), compaction needed."),
  ("Linked allocation", "Each block contains a pointer to the next; the directory stores the first (and last) block. No external fragmentation, files grow easily. Drawbacks: no efficient direct access (i-th block needs i reads), pointer space per block, one bad pointer breaks the chain, poor reliability."),
  ("FAT (file allocation table)", "Pointers are moved into a table at the start of the volume (one entry per block) which is cached in memory. Direct access now only walks the cached table. Used by FAT16/FAT32."),
  ("Comparison", "Contiguous: best performance, fragmentation. Linked: simple growth, slow random access. Indexed (next topic): good for both.")],
 [AV("Contiguous allocation with fragmentation", cf), AV("Linked allocation: following the chain", lfr)],
 [EX("Block address calculation", lang="text", code="Contiguous: block i of file = start + i          (1 read)\nLinked:     block i needs i+1 reads (follow chain)\nFAT:        i table lookups in RAM + 1 disk read",
     dry=[("File starts at 14, length 3", "blocks 14,15,16"), ("Linked, logical block 3", "4 reads"), ("Pointer overhead", "4-byte pointer in a 512-byte block leaves 508 bytes of data")])],
 ["Contiguous: fast but fragments.", "Linked: no fragmentation, slow random access.", "FAT keeps the chain in a cached table."],
 ["Linked allocation wastes pointer space and is unreliable if a block is lost."]))

# ====================================================== indexed / inode
BS, PTR = 4096, 4
K = BS // PTR; ND = 12
cap = [("Direct (12)", ND * BS), ("Single indirect", K * BS), ("Double indirect", K * K * BS), ("Triple indirect", K ** 3 * BS)]
def human(n):
    for u, s in (("TB", 2**40), ("GB", 2**30), ("MB", 2**20), ("KB", 2**10)):
        if n >= s: return f"{n / s:g} {u}"
    return f"{n} B"
def locate(off):
    b = off // BS
    if b < ND: return "direct", b, 1 + 1
    b -= ND
    if b < K: return "single indirect", b, 2 + 1
    b -= K
    if b < K * K: return "double indirect", b, 3 + 1
    return "triple indirect", b - K * K, 4 + 1
irows = []; ifr = [{"note": f"Block size {BS} B, pointer size {PTR} B, so one index block holds {K} pointers. The inode keeps {ND} direct pointers + 1 single + 1 double + 1 triple indirect pointer.", "tables": [tab("Reach of each pointer type", ["Pointer type", "Max bytes"], [])]}]
tot = 0
for i, (n, c) in enumerate(cap):
    tot += c; irows.append([n, human(c)])
    ifr.append({"note": f"{n}: {human(c)}. Running total {human(tot)}.", "tables": [tab("Reach of each pointer type", ["Pointer type", "Max bytes"], [r[:] for r in irows], rs={i: "found"})]})
offs = [20000, 100000, 5_000_000, 10**10]
lrows = []; lfr2 = [{"note": "Which pointer does a byte offset need, and how many disk reads (index blocks + data block; inode assumed in memory)?", "tables": [tab("Lookup", ["Offset", "Level", "Disk reads"], [])]}]
for k, o in enumerate(offs):
    lv, idx, rd = locate(o)
    lrows.append([f"{o:,}", lv, str(rd - 1)])
    lfr2.append({"note": f"Byte {o:,} is in file block {o // BS}: reached through the {lv} pointer; {rd - 1} disk read(s).", "tables": [tab("Lookup", ["Offset", "Level", "Disk reads"], [r[:] for r in lrows], rs={k: "active"})]})
T.append(TOPIC("alloc-indexed-inode", FS, "🗄️", "Indexed Allocation & the Unix Inode",
 "An index block lists a file's blocks; Unix combines direct and multi-level indirect pointers.",
 [("Indexed allocation", "Each file has an index block holding the addresses of its data blocks. Direct access is fast and there is no external fragmentation, but the index block costs space even for tiny files and limits file size (one block of pointers)."),
  ("Large files", "Linked scheme: the last pointer points to another index block. Multilevel: an outer index points to inner index blocks. Combined scheme (Unix inode): 12 direct pointers for small files plus single, double and triple indirect pointers."),
  ("Inode contents", "Owner, permissions, timestamps, size, link count and the block pointers. The file NAME is not in the inode; it is in the directory entry."),
  ("Maximum file size", f"With {BS}-byte blocks and {PTR}-byte pointers: {K} pointers per block. Max size = (12 + {K} + {K}^2 + {K}^3) * {BS} bytes, about {human(tot)}. Small files need only direct blocks, so most reads cost one disk access.")],
 [TV("Maximum file size of an inode", ifr), TV("Reads needed for an offset", lfr2)],
 [EX("Locate a block", lang="python", code=f"BS, K, ND = {BS}, {K}, {ND}\ndef level(offset):\n    b = offset // BS\n    if b < ND: return 'direct'\n    b -= ND\n    if b < K: return 'single'\n    b -= K\n    if b < K*K: return 'double'\n    return 'triple'",
     dry=[(f"offset {o:,}", f"{locate(o)[0]}, {locate(o)[2] - 1} reads") for o in offs[:3]], expl="Offset 20,000 is block 4 (direct). Offset 100,000 is block 24, 12 of them direct, so single-indirect index 12.")],
 ["Indexed allocation: no external fragmentation, fast direct access.", "Inode = metadata + block pointers (no name).", "Direct pointers serve small files cheaply."],
 ["The directory entry holds the name; the inode holds everything else."]))

# ====================================================== free space
bm = [1, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 0, 1, 1, 1]   # 1 = in use here? define 1 = used
need = 3
bfr = [{"note": "Bitmap of 16 blocks (1 = used, 0 = free). Goal: find 3 contiguous free blocks (first fit).", "cells": list(bm), "states": {str(i): "dim" for i, b in enumerate(bm) if b}}]
run = 0; found = None
for i, b in enumerate(bm):
    if b == 0:
        run += 1
        st = {str(j): "window" for j in range(i - run + 1, i + 1)}
        if run == need:
            found = i - need + 1
            bfr.append({"note": f"Block {i} free: run length {run} = {need}. Found at blocks {found}..{i}.", "cells": list(bm), "states": {str(j): "found" for j in range(found, i + 1)}, "pointers": {"i": i}}); break
        bfr.append({"note": f"Block {i} free: current run length {run}.", "cells": list(bm), "states": st, "pointers": {"i": i}, "vars": {"run": run}})
    else:
        if run: bfr.append({"note": f"Block {i} used: run of {run} too short, reset.", "cells": list(bm), "states": {str(i): "error"}, "pointers": {"i": i}, "vars": {"run": 0}})
        else: bfr.append({"note": f"Block {i} used, skip.", "cells": list(bm), "states": {str(i): "dim"}, "pointers": {"i": i}, "vars": {"run": 0}})
        run = 0
bm2 = list(bm)
for j in range(found, found + need): bm2[j] = 1
bfr.append({"note": f"Set bits {found}..{found + need - 1} to 1 to allocate. Bitmap for N blocks needs N bits: a 1 TB disk with 4 KB blocks has 2^28 blocks = 32 MB of bitmap.", "cells": bm2, "states": {str(j): "new" for j in range(found, found + need)}})
T.append(TOPIC("free-space", FS, "🧮", "Free-Space Management",
 "How the OS remembers which blocks are free: bitmap, linked list, grouping, counting.",
 [("Bitmap (bit vector)", "One bit per block (0 free, 1 used, or the reverse). Simple and good for finding contiguous runs; needs the bitmap in memory (1 TB / 4 KB blocks = 2^28 bits = 32 MB)."),
  ("Linked list", "Free blocks are chained through their first word; only the head pointer is kept. No wasted space, but listing many free blocks is slow (one read per block)."),
  ("Grouping and counting", "Grouping: the first free block holds addresses of n free blocks, the last of which points to another such block. Counting: store (first free block, count of following contiguous free blocks), compact when runs are long."),
  ("Others", "Space maps (ZFS) and free extent trees (ext4, XFS) scale better. The OS must also keep the free list consistent across crashes (journaling).")],
 [AV("Find 3 free contiguous blocks in a bitmap", bfr)],
 [EX("Bitmap scan", lang="python", code="def find_run(bitmap, n):\n    run = 0\n    for i, b in enumerate(bitmap):\n        run = run + 1 if b == 0 else 0\n        if run == n:\n            return i - n + 1\n    return -1",
     dry=[("bitmap", "".join(map(str, bm))), ("find_run(.., 3)", str(found)), ("memory for 1 TB disk", "32 MB at 4 KB blocks")])],
 ["Bitmap: simple, easy contiguous search, memory cost.", "Linked list: no extra space, slow scan.", "Counting suits contiguous free extents."],
 ["Do not confuse the free list with the file allocation chain."]))

# ====================================================== disk structure
rpm = 7200; seek = 9.0; xfer_mb = 100; sect = 4096
rot = 0.5 * 60000 / rpm; tr = sect / (xfer_mb * 1e6) * 1000; ctrl = 0.1
tot_t = seek + rot + tr + ctrl
dtab = [["Seek time", f"{seek:.2f} ms"], ["Rotational latency (avg, half a turn)", f"0.5 * 60000/{rpm} = {rot:.2f} ms"], ["Transfer time", f"4 KB / {xfer_mb} MB/s = {tr:.3f} ms"], ["Controller overhead", f"{ctrl:.2f} ms"]]
dfr = [{"note": "Access time of one random 4 KB read on a 7200 RPM disk with 9 ms average seek and 100 MB/s transfer rate.", "tables": [tab("Disk access time", ["Part", "Value"], [])]}]
for k in range(len(dtab)):
    dfr.append({"note": dtab[k][0] + ": " + dtab[k][1], "tables": [tab("Disk access time", ["Part", "Value"], dtab[:k + 1], rs={k: "active"})]})
dfr.append({"note": f"Total = {tot_t:.2f} ms. Seek and rotation dominate; transfer is tiny. This is why scheduling and sequential layout matter.", "tables": [tab("Disk access time", ["Part", "Value"], dtab + [["TOTAL", f"{tot_t:.2f} ms"]], rs={4: "found"})]})
def lba(c, h, s, H=4, S=63): return (c * H + h) * S + (s - 1)
T.append(TOPIC("disk-structure", DK, "💽", "Disk Structure & Access Time",
 "Platters, tracks, sectors, and what a disk read costs.",
 [("Geometry", "A hard disk has platters with two surfaces each, read by heads on an arm. A surface is divided into concentric tracks, tracks into sectors (smallest unit, 512 B or 4 KB). The same track on all surfaces forms a cylinder. Modern disks are addressed by logical block number (LBA), not by CHS.", "A stack of vinyl records with one tonearm per side."),
  ("Access time", "Access time = seek time (move arm to the track) + rotational latency (wait for the sector, average half a rotation = 0.5 * 60/RPM) + transfer time (size / rate). Seek is the biggest part, so OS scheduling minimises head movement."),
  ("Disk capacity", "Capacity = surfaces * tracks per surface * sectors per track * bytes per sector. Example: 8 surfaces, 1000 tracks, 100 sectors, 512 B = 8 * 1000 * 100 * 512 = " + f"{8 * 1000 * 100 * 512 / 1e6:.1f} MB."),
  ("SSD vs HDD", "SSDs have no moving parts: no seek, no rotation, uniform random access, but limited write endurance (wear levelling) and erase-before-write blocks. Disk-scheduling algorithms matter mainly for HDDs; SSDs mostly use simple FIFO/noop schedulers.")],
 [TV("Access time breakdown", dfr)],
 [EX("Access-time computation", lang="python", code=f"rpm, seek, rate, size = {rpm}, {seek}, 100e6, 4096\nrot = 0.5 * 60000 / rpm            # ms\nxfer = size / rate * 1000          # ms\nprint(seek + rot + xfer)",
     dry=[("rotational latency", f"{rot:.2f} ms"), ("transfer", f"{tr:.3f} ms"), ("total (no controller)", f"{seek + rot + tr:.2f} ms"), ("LBA of (c=2,h=1,s=5), 4 heads, 63 sectors", f"(2*4+1)*63 + 4 = {lba(2, 1, 5)}")])],
 ["Access = seek + rotation + transfer.", "Average rotation delay = half a revolution.", "Seek dominates, so reduce head movement."],
 ["RPM must be converted: 7200 RPM = 120 rev/s = 8.33 ms per revolution."]))

# ====================================================== disk scheduling
REQ = [98, 183, 37, 122, 14, 124, 65, 67]; HEAD = 53; MAXC = 199
def path_for(alg):
    r = sorted(REQ); lo = [x for x in r if x < HEAD][::-1]; hi = [x for x in r if x >= HEAD]
    if alg == 'FCFS': return [(x, True) for x in REQ]
    if alg == 'SSTF':
        rem = list(REQ); cur = HEAD; out = []
        while rem:
            x = min(rem, key=lambda y: (abs(y - cur), y)); rem.remove(x); out.append((x, True)); cur = x
        return out
    if alg == 'SCAN': return [(x, True) for x in lo] + [(0, False)] + [(x, True) for x in hi]
    if alg == 'LOOK': return [(x, True) for x in lo] + [(x, True) for x in hi]
    if alg == 'C-SCAN': return [(x, True) for x in hi] + [(MAXC, False), (0, False)] + [(x, True) for x in sorted(lo)]
    if alg == 'C-LOOK': return [(x, True) for x in hi] + [(x, True) for x in sorted(lo)]
def disk_visual(alg, note_extra=""):
    path = path_for(alg); cur = HEAD; cum = 0; bars = []; frames = []; remaining = list(REQ)
    frames.append({"time": 0, "note": f"{alg}: head at {HEAD}, queue {REQ}, cylinders 0..{MAXC}.", "vars": {"head": HEAD, "total": 0}, "lists": [{"name": "Pending requests", "items": list(remaining), "kind": "queue"}]})
    moves = []
    for k, (x, serve) in enumerate(path):
        d = abs(x - cur)
        jump = (alg in ('C-SCAN', 'C-LOOK')) and ((alg == 'C-SCAN' and cur == MAXC and x == 0) or (alg == 'C-LOOK' and k > 0 and path[k - 1][0] == max(REQ) and x < cur and x == min(REQ)))
        bars.append({"row": "Head", "start": cum, "end": cum + d, "label": f"{cur}>{x}", "color": 7 if jump else k % 7})
        cum += d
        if serve and x in remaining: remaining.remove(x)
        why = {"FCFS": "next request in arrival order", "SSTF": "closest pending request", "SCAN": "sweeping along the current direction", "LOOK": "sweeping, turning at the last request", "C-SCAN": "one-way sweep", "C-LOOK": "one-way sweep, jump to lowest request"}[alg]
        txt = f"Move {cur} -> {x} (distance {d}): {why}." + ("" if serve else " Head goes to the disk edge (no request here).") + (" Return jump without serving." if jump else "")
        frames.append({"time": cum, "note": txt + f" Total movement = {cum}.", "vars": {"head": x, "total": cum}, "lists": [{"name": "Pending requests", "items": list(remaining), "kind": "queue"}]})
        cur = x
    return {"title": f"{alg}: head {HEAD}, queue {REQ}", "kind": "timeline", "rows": ["Head"], "bars": bars, "maxTime": cum, "frames": frames}, cum
res = {a: disk_visual(a) for a in ['FCFS', 'SSTF', 'SCAN', 'LOOK', 'C-SCAN', 'C-LOOK']}
assert res['FCFS'][1] == 640 and res['SSTF'][1] == 236 and res['SCAN'][1] == 236 and res['LOOK'][1] == 208
sm = " ".join(f"{a}={v[1]}" for a, v in res.items())
T.append(TOPIC("disk-fcfs-sstf", DK, "💿", "Disk Scheduling: FCFS & SSTF",
 "Order pending disk requests to cut head movement.",
 [("Goal", "With many requests queued, the order decides total seek distance. Metrics: total head movement, average response time, fairness. The queue used here is 98, 183, 37, 122, 14, 124, 65, 67 with the head at cylinder 53 on a 200-cylinder disk (0..199).", ""),
  ("FCFS", f"Serve in arrival order: fair, no starvation, but long zig-zags. Total movement {res['FCFS'][1]} cylinders."),
  ("SSTF (shortest seek time first)", f"Serve the request closest to the head (like SJF). Total {res['SSTF'][1]}. Much better than FCFS but may STARVE far requests if new nearby ones keep arriving, and it is not optimal in general."),
  ("Which to use", "Both ignore direction; the elevator algorithms (next topic) give fairness plus good throughput. Performance of any scheduler matters most when the queue is long.")],
 [res['FCFS'][0], res['SSTF'][0]],
 [EX("SSTF in code", lang="python", code=f"def sstf(head, reqs):\n    reqs, total = list(reqs), 0\n    while reqs:\n        nxt = min(reqs, key=lambda r: abs(r - head))\n        total += abs(nxt - head); head = nxt\n        reqs.remove(nxt)\n    return total\nprint(sstf({HEAD}, {REQ}))   # {res['SSTF'][1]}",
     dry=[("FCFS total", str(res['FCFS'][1])), ("SSTF total", str(res['SSTF'][1])), ("SSTF order", "65, 67, 37, 14, 98, 122, 124, 183")])],
 ["FCFS: fair but slow (long seeks).", "SSTF: greedy, low movement, can starve.", "Total movement = sum of |differences|."],
 ["Ties in SSTF are broken arbitrarily; state your rule."]))
T.append(TOPIC("disk-scan-family", DK, "🛗", "Disk Scheduling: SCAN, C-SCAN, LOOK",
 "Elevator algorithms sweep the arm across the disk, serving requests on the way.",
 [("SCAN (elevator)", f"The head moves in one direction serving requests, reaches the end of the disk, reverses and serves on the way back. Here it goes toward 0 first. Total {res['SCAN'][1]}. No starvation; requests just behind the head wait the longest."),
  ("C-SCAN (circular)", f"Serve in one direction only; at the end, jump back to the other end without serving, then continue. More uniform waiting times. Total {res['C-SCAN'][1]} counting the return jump (183 if the jump is not counted; state your convention)."),
  ("LOOK and C-LOOK", f"Like SCAN/C-SCAN but the head only goes as far as the LAST request in each direction instead of the disk edge. LOOK total {res['LOOK'][1]}, C-LOOK {res['C-LOOK'][1]} (with jump). They are what real systems implement."),
  ("Summary", f"Totals for this queue: {sm}.")],
 [res['SCAN'][0], res['LOOK'][0], res['C-SCAN'][0], res['C-LOOK'][0]],
 [EX("SCAN path", lang="python", code=f"def scan(head, reqs, maxc, down_first=True):\n    lo = sorted(r for r in reqs if r < head)[::-1]\n    hi = sorted(r for r in reqs if r >= head)\n    path = lo + [0] + hi if down_first else hi + [maxc] + lo[::-1]\n    total, cur = 0, head\n    for p in path:\n        total += abs(p - cur); cur = p\n    return total",
     dry=[(a, str(v[1])) for a, v in res.items()], expl="SCAN and C-SCAN visit the disk ends even if no request is there; LOOK and C-LOOK do not.")],
 ["SCAN: sweep both ways to the edges.", "C-SCAN: one-way service, fast return.", "LOOK/C-LOOK: stop at the last request."],
 ["Check the starting direction in the question; the answer depends on it."]))

# ====================================================== RAID
D4, ST = 4, 4
data = [[5, 9, 3], [12, 6, 10], [7, 1, 14], [2, 8, 4]]
layout = []
for s in range(ST):
    pdisk = (D4 - 1 - s) % D4
    ds = iter(data[s]); row = []
    for d in range(D4): row.append(None if d == pdisk else next(ds))
    par = 0
    for v in data[s]: par ^= v
    row[pdisk] = par; layout.append((pdisk, row))
def grid_r5(mask=None, failed=None, upto=ST):
    g = [[("" if s >= upto and False else layout[s][1][d]) for s in range(ST)] for d in range(D4)]
    if failed is not None:
        for s in range(ST):
            if mask is None or s not in mask: g[failed][s] = "X"
    return g
def cell(s, d): return f"P={layout[s][1][d]}" if layout[s][0] == d else str(layout[s][1][d])
base = [[cell(s, d) for s in range(ST)] for d in range(D4)]
rr = [{"note": "RAID 5 with 4 disks: each stripe has 3 data blocks + 1 parity block (P = XOR of the data). Parity rotates across disks so no disk is a bottleneck.", "grid": [r[:] for r in base]}]
for s in range(ST):
    p, row = layout[s]; ds = [row[d] for d in range(D4) if d != p]
    rr.append({"note": f"Stripe {s}: data {ds}, parity = {' ^ '.join(map(str, ds))} = {row[p]} stored on disk {p}.", "grid": [r[:] for r in base], "states": {f"{d},{s}": ("pivot" if d == p else "active") for d in range(D4)}})
FD = 2
g = [r[:] for r in base]
for s in range(ST): g[FD][s] = "X"
rr.append({"note": f"Disk {FD} fails! All its blocks are lost (X). The array keeps working in degraded mode.", "grid": [r[:] for r in g], "states": {f"{FD},{s}": "error" for s in range(ST)}})
for s in range(ST):
    p, row = layout[s]; others = [row[d] for d in range(D4) if d != FD]
    x = 0
    for v in others: x ^= v
    assert x == row[FD]
    g[FD][s] = cell(s, FD) if True else x
    rr.append({"note": f"Rebuild stripe {s}: XOR of surviving blocks {' ^ '.join(map(str, others))} = {x}, which is exactly the lost block " + ("(parity)." if p == FD else "(data).") , "grid": [r[:] for r in g], "states": {f"{d},{s}": ("found" if d == FD else "active") for d in range(D4)}})
rr[-1]["note"] += " The array is fully rebuilt (single-disk failure tolerated; a second failure during rebuild would lose data)."
n, sz = 4, 1
rl = [["RAID 0", "striping", f"{n * sz} TB", "none", "fast read/write, no redundancy"],
      ["RAID 1", "mirroring", f"{n * sz // 2} TB", "1 disk per pair", "simple; 50% overhead"],
      ["RAID 5", "stripe + distributed parity", f"{(n - 1) * sz} TB", "1 disk", "good read, small-write penalty"],
      ["RAID 6", "stripe + double parity", f"{(n - 2) * sz} TB", "2 disks", "survives two failures"],
      ["RAID 10", "mirror then stripe", f"{n * sz // 2} TB", "1+ (one per mirror)", "fast and safe, 50% overhead"]]
rlf = []
for k in range(len(rl) + 1):
    rlf.append({"note": "RAID level comparison for 4 disks of 1 TB each." if k == 0 else f"{rl[k - 1][0]}: {rl[k - 1][1]}, usable {rl[k - 1][2]}, tolerates {rl[k - 1][3]}.",
                "tables": [tab("RAID levels (n = 4, 1 TB each)", ["Level", "Method", "Usable", "Failures", "Notes"], [r[:] for r in rl[:k]], rs={k - 1: "active"} if k else None)]})
T.append(TOPIC("raid", DK, "🧱", "RAID",
 "Combine disks for speed, reliability or both.",
 [("Why RAID", "A Redundant Array of Independent Disks looks like one big disk to the OS. Striping splits data across disks for speed; mirroring or parity gives fault tolerance.", ""),
  ("Levels", "RAID 0: striping, no redundancy, capacity n. RAID 1: mirroring, capacity n/2, reads can use either copy. RAID 5: striping with one rotating parity block per stripe, capacity n-1, survives one failure. RAID 6: two parity blocks, capacity n-2, survives two. RAID 10: striped mirrors."),
  ("Parity", "Parity = XOR of the data blocks of a stripe. A lost block equals the XOR of all survivors. A small write needs read old data + old parity, write new data + new parity (4 I/Os: the RAID 5 write penalty)."),
  ("Notes", "RAID is not a backup: it does not protect against deletion, corruption or fire. Rebuild time is a risky window; hot spares start rebuilding automatically.")],
 [GV("RAID 5: parity and rebuild after disk 2 fails", rr, rowLabels=[f"Disk {i}" for i in range(D4)], colLabels=[f"Stripe {s}" for s in range(ST)]), TV("RAID levels compared", rlf)],
 [EX("XOR parity", lang="python", code="data = [5, 9, 3]\nparity = data[0] ^ data[1] ^ data[2]      # 15\n# disk holding 9 fails:\nrecovered = data[0] ^ data[2] ^ parity    # 9\nprint(parity, recovered)",
     dry=[("parity", str(5 ^ 9 ^ 3)), ("recover 9", str(5 ^ 3 ^ (5 ^ 9 ^ 3))), ("RAID 5 capacity, 5 disks of 2 TB", "(5-1)*2 = 8 TB")])],
 ["RAID 5 capacity (n-1), RAID 6 (n-2), RAID 1/10 (n/2).", "Parity is XOR; rebuild by XOR of survivors.", "RAID 5 tolerates exactly one disk failure."],
 ["RAID is not a substitute for backups."]))

# ====================================================== security
subs = ["alice", "bob", "guest"]; objs = ["file1", "file2", "printer"]
M = {("alice", "file1"): "rw", ("alice", "file2"): "r", ("bob", "file2"): "rw", ("bob", "printer"): "p", ("guest", "file2"): "r"}
def check(s, o, a):
    return a in M.get((s, o), "")
mrows = [[s] + [M.get((s, o), "-") or "-" for o in objs] for s in subs]
qs = [("alice", "file1", "w"), ("guest", "file1", "r"), ("bob", "printer", "p"), ("guest", "file2", "w")]
mf = [{"note": "Access matrix: rows are domains (users), columns are objects, cells are rights (r, w, p = print).", "tables": [tab("Access matrix", ["Domain"] + objs, mrows)]}]
for s, o, a in qs:
    ok = check(s, o, a); r = subs.index(s); c = objs.index(o) + 1
    mf.append({"note": f"{s} requests '{a}' on {o}: cell holds '{M.get((s, o), '-')}' -> " + ("ALLOWED." if ok else "DENIED (trap/permission error)."), "tables": [tab("Access matrix", ["Domain"] + objs, mrows, rs={r: "found" if ok else "error"}, cs={f"{r},{c}": "found" if ok else "error"})], "out": "allowed" if ok else "denied"})
def octal(m):
    return "".join(("r" if v & 4 else "-") + ("w" if v & 2 else "-") + ("x" if v & 1 else "-") for v in [int(c) for c in str(m)])
T.append(TOPIC("security-protection", SC, "🔐", "Protection & Security Basics",
 "Who may do what to which resource, and what attackers try.",
 [("Protection vs security", "Protection is the internal mechanism controlling access of processes/users to resources (policy + mechanism). Security defends against external and internal attack. Goals: confidentiality, integrity, availability (CIA)."),
  ("Access matrix", "A matrix of domains x objects with rights. Stored by column as an Access Control List (per object: who may do what, e.g. Unix permissions) or by row as capabilities (per subject: tickets it holds). Principle of least privilege: give only the rights needed."),
  ("Unix permissions", f"Nine bits: owner, group, other, each r(4) w(2) x(1). chmod 754 means {octal(754)}: owner rwx, group r-x, other r--. The setuid bit runs a program with the owner's rights (risky)."),
  ("Authentication", "Passwords should be stored salted and hashed (never plain). Multi-factor authentication combines something you know, have and are. Modes: user mode vs kernel mode and hardware rings enforce that user code cannot touch kernel memory directly."),
  ("Common threats", "Buffer overflow (overwrite a return address; defences: stack canaries, NX bit, ASLR, bounds checking), malware (virus, worm, trojan, ransomware), privilege escalation, denial of service, phishing and social engineering. Defences: patching, firewalls, least privilege, logging, encryption.")],
 [TV("Access matrix checks", mf)],
 [EX("Permission arithmetic", lang="bash", code="chmod 754 report.sh\nls -l report.sh\n# -rwxr-xr-- 1 amy staff 120 report.sh",
     dry=[("7 = 4+2+1", "owner: rwx"), ("5 = 4+0+1", "group: r-x"), ("4 = 4+0+0", "other: r--"), ("umask 022 on new file 666", "644 = rw-r--r--")])],
 ["Protection = mechanism, security = defence against attack.", "ACL = column of access matrix, capability = row.", "Least privilege and salted password hashing."],
 ["Storing passwords in plain text or with unsalted fast hashes."]))

fs_dk = [t for t in T if t["section"] in (FS, DK)]
sec = [t for t in T if t["section"] == SC]
save('70-files-disk.json', fs_dk)
save('80-security.json', sec)
