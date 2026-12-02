import json, os, random
from os_common import OUT
random.seed(7)
Q = []
def q(topic, text, right, wrong, explain):
    assert len(wrong) == 3
    opts = [right] + wrong; random.shuffle(opts)
    Q.append({"topic": topic, "q": text, "options": opts, "answer": opts.index(right), "explain": explain})

B, P, S, Y, D, M, F, K, X = "Basics", "Processes & Threads", "CPU Scheduling", "Synchronization", "Deadlocks", "Memory Management", "File Systems", "Disk & I/O", "Security & Protection"
q(B, "Which mechanism lets a user program request a kernel service?", "System call (trap)", ["Direct jump into kernel code", "Calling a library macro only", "Editing the interrupt table"], "A system call switches from user to kernel mode via a trap instruction.")
q(B, "What does a dual-mode (user/kernel) design protect against?", "User code executing privileged instructions", ["Slow disks", "Deadlock", "Page faults"], "Privileged instructions trap if run in user mode, protecting the OS.")
q(B, "Which structure is the OS kernel design where all services run in kernel space as one program?", "Monolithic kernel", ["Microkernel", "Layered hypervisor", "Exokernel only"], "A monolithic kernel (Linux) puts most services in kernel space; a microkernel moves them to user space.")
q(B, "What is saved and restored during a context switch?", "The CPU state (registers, PC) stored in the PCB", ["The entire disk cache", "The page replacement queue", "All files of the process"], "The kernel saves the registers/PC of the old process in its PCB and loads the new one's.")
q(B, "The first program the CPU runs after power on is typically", "Firmware (BIOS/UEFI) which then loads the bootloader", ["The shell", "The init process", "The scheduler"], "Firmware performs POST, then loads the bootloader, which loads the kernel.")
q(P, "Which state transition happens when a running process's time quantum expires?", "Running -> Ready", ["Running -> Waiting", "Ready -> Running", "Waiting -> Ready"], "Preemption moves the process back to the ready queue; Waiting is for I/O or events.")
q(P, "After fork(), what does fork return in the child?", "0", ["The parent's pid", "The child's pid", "-1"], "fork returns 0 in the child, the child's pid in the parent, and -1 on error.")
q(P, "How many processes exist (including the original) after:\nfork(); fork(); fork();", "8", ["3", "6", "9"], "Each fork doubles the count: 2^3 = 8 processes.")
q(P, "Which is shared among threads of the same process?", "Heap and global data", ["Stack", "Registers", "Program counter"], "Threads share code, data, heap and open files, but each has its own stack, registers and PC.")
q(P, "Which IPC mechanism needs no kernel involvement after setup?", "Shared memory", ["Pipe", "Message queue", "Signal"], "After the kernel maps the shared region, processes read/write it directly; pipes and queues copy data through the kernel.")
q(P, "A zombie process is one that", "Has terminated but whose parent has not yet called wait()", ["Is blocked forever", "Has no parent", "Uses 100% CPU"], "The PCB entry remains so the parent can read the exit status.")
q(S, "Which scheduling algorithm gives the minimum average waiting time for a set of processes known in advance (all arriving at 0)?", "SJF", ["FCFS", "Round robin", "Priority with aging"], "SJF is provably optimal for average waiting time (non-preemptive, simultaneous arrival).")
q(S, "Processes with burst times 6, 8, 2 arrive in the order P1, P2, P3 at time 0. Average waiting time under FCFS?", "(0 + 6 + 14)/3 = 6.67", ["(0 + 2 + 8)/3 = 3.33", "(6 + 14 + 16)/3 = 12", "8"], "Waiting: P1=0, P2=6, P3=14; average 20/3 = 6.67.")
q(S, "Same bursts 6, 8, 2 (arrival 0), SJF non-preemptive: average waiting time?", "(0 + 2 + 8)/3 = 3.33", ["6.67", "5", "4"], "Order P3, P1, P2: waiting 0, 2, 8; average 10/3 = 3.33.")
q(S, "What is the convoy effect?", "Short processes wait behind one long CPU-bound process (FCFS)", ["Processes thrashing", "Priority inversion", "Processes starving a CPU"], "In FCFS a long job delays all short jobs behind it.")
q(S, "Round robin with a very large time quantum behaves like", "FCFS", ["SJF", "Priority scheduling", "Multilevel feedback queue"], "If the quantum exceeds all bursts, each process runs to completion in arrival order.")
q(S, "Starvation in priority scheduling is solved by", "Aging", ["Larger quantum", "Spooling", "Banker's algorithm"], "Aging gradually raises the priority of long-waiting processes.")
q(S, "In round robin, context-switch overhead becomes excessive when", "The quantum is too small compared to burst times", ["The quantum is too large", "All bursts are equal", "There is only one process"], "Small quanta cause many context switches, adding overhead.")
q(S, "Which is TRUE of SRTF?", "It is the preemptive version of SJF", ["It is non-preemptive", "It cannot starve any process", "It needs no knowledge of burst length"], "SRTF preempts when a new process has shorter remaining time; long jobs can starve; burst times must be estimated.")
q(Y, "A race condition occurs when", "The result depends on the order of interleaved access to shared data", ["Two processes use different data", "A process waits for I/O", "The CPU is idle"], "Unsynchronised access to shared data makes outcomes timing-dependent.")
q(Y, "Which are the three requirements for a critical-section solution?", "Mutual exclusion, progress, bounded waiting", ["Safety, liveness, fairness only", "Atomicity, durability, isolation", "Speed, size, cost"], "These are the classic requirements.")
q(Y, "A binary semaphore initialised to 1 is used as", "A mutex lock (wait before, signal after the critical section)", ["A counter of free buffers only", "A deadlock detector", "A condition variable replacement with no waiting"], "wait(s) acquires; signal(s) releases.")
q(Y, "In bounded-buffer producer-consumer with semaphores, the initial values are", "empty = N, full = 0, mutex = 1", ["empty = 0, full = N, mutex = 0", "empty = 1, full = 1, mutex = 1", "empty = N, full = N, mutex = 1"], "All N slots are initially empty and none is full.")
q(Y, "What does a spinlock do while the lock is held by another thread?", "Busy-waits in a loop", ["Sleeps in a queue", "Kills the other thread", "Raises an exception"], "Spinlocks avoid a context switch, so are good only for very short critical sections on multiprocessors.")
q(Y, "Dining philosophers: which approach prevents deadlock?", "Allow at most 4 of 5 philosophers to sit, or pick up forks in a global order", ["Everyone picks up the left fork first", "Add more philosophers", "Use a larger table"], "If everyone takes the left fork first, a circular wait results.")
q(Y, "Peterson's solution works for", "Two processes using flag[] and turn", ["Any number of processes with a single flag", "Only hardware with test-and-set", "Semaphores only"], "Peterson's algorithm uses flag[2] and turn for two processes (assuming no reordering).")
q(D, "Which is NOT a necessary condition for deadlock?", "Preemption", ["Mutual exclusion", "Hold and wait", "Circular wait"], "The condition is NO preemption; if preemption is allowed deadlock can be broken.")
q(D, "In a RAG with single-instance resources, a cycle means", "Deadlock", ["Possible deadlock only", "Safe state", "No deadlock"], "With single instances a cycle is both necessary and sufficient.")
q(D, "Banker's algorithm is an example of", "Deadlock avoidance", ["Deadlock prevention", "Deadlock detection", "Deadlock ignoring"], "It grants a request only if the resulting state is safe.")
q(D, "Which statement is correct?", "Every deadlocked state is unsafe, but not every unsafe state is deadlocked", ["Every unsafe state is deadlocked", "Safe states may be deadlocked", "Unsafe states are always safe"], "Deadlock states are a subset of unsafe states.")
q(D, "Available = (3,3,2). P1 has Need = (1,2,2). Can P1 be chosen next in the safety algorithm?", "Yes, since Need <= Available in every resource", ["No, since 1 < 3", "No, since 2 < 3 only for one resource", "Only if Allocation is zero"], "(1,2,2) <= (3,3,2) component by component.")
q(D, "Ordering resources and requesting them in increasing order prevents which condition?", "Circular wait", ["Mutual exclusion", "Hold and wait", "No preemption"], "Ordered requests can never form a cycle.")
q(M, "With 4 KB pages, the logical address 8200 has page number and offset", "page 2, offset 8", ["page 8, offset 200", "page 2, offset 200", "page 1, offset 4104"], "8200 // 4096 = 2, 8200 % 4096 = 8.")
q(M, "Paging suffers from", "Internal fragmentation", ["External fragmentation", "Neither kind", "Only compaction problems"], "The last page of a process may be partly empty; any free frame can be used, so no external fragmentation.")
q(M, "Segmentation suffers from", "External fragmentation", ["Internal fragmentation only", "Belady's anomaly", "Thrashing only"], "Variable-size segments leave variable-size holes.")
q(M, "TLB hit ratio 90%, TLB time 20 ns, memory 100 ns, single-level paging. EAT?", "130 ns", ["120 ns", "140 ns", "100 ns"], "0.9*(20+100) + 0.1*(20+100+100) = 108 + 22 = 130 ns.")
q(M, "Best fit chooses", "The smallest hole that is large enough", ["The largest hole", "The first hole", "A random hole"], "Best fit searches all holes for the tightest fit.")
q(M, "Reference string 1,2,3,4,1,2,5,1,2,3,4,5 with FIFO: faults with 3 frames vs 4 frames?", "9 and 10", ["9 and 9", "10 and 9", "8 and 10"], "This is Belady's anomaly: more frames, more faults.")
q(M, "Which page replacement algorithm gives the fewest faults but is not implementable?", "Optimal", ["LRU", "FIFO", "Clock"], "OPT needs future knowledge.")
q(M, "Which algorithms are stack algorithms (free from Belady's anomaly)?", "LRU and Optimal", ["FIFO and LRU", "FIFO and Optimal", "FIFO only"], "Their frame sets for n frames are subsets of those for n+1 frames.")
q(M, "LRU with 3 frames on 7,0,1,2,0,3,0,4,2,3,0,3 gives how many page faults?", "9", ["7", "8", "10"], "Faults on 7,0,1,2,3,4,2,3,0: nine in total; hits on the 0 (twice) and the final 3.")
q(M, "A page fault happens when", "The referenced page's valid bit is 0", ["The TLB is full", "The disk is busy", "A process finishes"], "A valid bit of 0 means the page is not in memory (or illegal).")
q(M, "Thrashing is best described as", "A process spending more time paging than executing", ["A TLB flush", "Fragmentation of disk", "Excess CPU utilisation"], "Insufficient frames cause constant faults and low CPU use.")
q(M, "The working set of a process is", "The set of pages referenced in the most recent delta references", ["All pages of the process", "Dirty pages only", "Pages in the TLB"], "It estimates the pages the process currently needs.")
q(M, "EAT with page-fault rate p = 0.001, memory 200 ns, fault service 8 ms is closest to", "8200 ns", ["200 ns", "1000 ns", "80000 ns"], "0.999*200 + 0.001*8,000,000 = about 8199.8 ns.")
q(F, "Where is a file's NAME stored in a Unix file system?", "In the directory entry", ["In the inode", "In the data blocks", "In the superblock"], "The inode holds metadata and block pointers; the directory maps names to inode numbers.")
q(F, "Which allocation method supports efficient direct access and has no external fragmentation?", "Indexed allocation", ["Contiguous allocation", "Linked allocation", "None"], "Indexed gives direct access via the index; contiguous suffers fragmentation, linked has slow direct access.")
q(F, "Maximum file size with 12 direct pointers, 4 KB blocks, 4-byte pointers, using only direct and single indirect?", "(12 + 1024) * 4 KB = 4144 KB", ["12 * 4 KB = 48 KB", "1024 * 4 KB = 4096 KB", "(12 + 4096) * 4 KB"], "One indirect block holds 4096/4 = 1024 pointers.")
q(F, "A hard link differs from a symbolic link in that it", "Points to the same inode and increments the link count", ["Stores a path string", "Can cross file systems", "Breaks when the target is renamed"], "Hard links are extra directory entries to one inode; symlinks store a path.")
q(F, "In linked allocation, reading logical block 5 of a file requires", "Following pointers through the earlier blocks", ["One read at start + 5", "Reading the inode only", "A binary search"], "No direct access: pointers must be followed in order (FAT keeps them in memory).")
q(F, "A bitmap for a 1 TB disk with 4 KB blocks needs", "32 MB", ["4 MB", "256 MB", "1 GB"], "2^40 / 2^12 = 2^28 bits = 2^25 bytes = 32 MB.")
q(K, "Average rotational latency of a 7200 RPM disk is about", "4.17 ms", ["8.33 ms", "1 ms", "16.7 ms"], "One rotation is 8.33 ms; the average is half of that.")
q(K, "Queue 98,183,37,122,14,124,65,67; head at 53. Total head movement under FCFS?", "640", ["236", "208", "382"], "|53-98|+|98-183|+|183-37|+|37-122|+|122-14|+|14-124|+|124-65|+|65-67| = 45+85+146+85+108+110+59+2 = 640.")
q(K, "Same queue, SSTF total head movement?", "236", ["640", "208", "299"], "Order 65,67,37,14,98,122,124,183: 12+2+30+23+84+24+2+59 = 236.")
q(K, "Which disk scheduling algorithm can starve requests?", "SSTF", ["SCAN", "C-SCAN", "FCFS"], "A stream of nearby requests may keep far ones waiting forever.")
q(K, "LOOK differs from SCAN in that LOOK", "Reverses at the last request rather than the disk edge", ["Never reverses", "Serves requests only in one direction", "Ignores the head position"], "SCAN travels to the disk end; LOOK stops at the furthest request.")
q(K, "C-SCAN is preferred over SCAN because it", "Gives more uniform waiting times", ["Always has less total movement", "Needs no direction", "Avoids all seeks"], "After the sweep the head returns to the start and serves in the same direction.")
q(K, "RAID 5 with 5 disks of 2 TB gives usable capacity", "8 TB", ["10 TB", "6 TB", "4 TB"], "One disk's worth of space holds parity: (5-1) * 2 = 8 TB.")
q(K, "Which RAID level offers no fault tolerance?", "RAID 0", ["RAID 1", "RAID 5", "RAID 6"], "RAID 0 only stripes data; any disk failure loses the array.")
q(K, "In RAID 5, a lost block is reconstructed by", "XOR of the surviving blocks in the stripe", ["Reading a mirror", "Copying from the TLB", "Re-running fsck"], "Parity is the XOR of data, so XOR of survivors yields the missing block.")
q(X, "An Access Control List is stored with", "Each object, listing which subjects may do what", ["Each subject, listing its tickets", "The CPU registers", "The page table"], "ACL = a column of the access matrix; capabilities are rows.")
q(X, "chmod 754 gives the owner, group and others which permissions?", "rwx, r-x, r--", ["rw-, r-x, r--", "rwx, rwx, r--", "r-x, r--, r--"], "7=rwx, 5=r-x, 4=r--.")
q(X, "Which is a defence against buffer-overflow attacks?", "Stack canaries and non-executable stacks (NX)", ["Larger page size", "Round robin scheduling", "Disk mirroring"], "Canaries detect overwrites; NX stops execution of injected code; ASLR randomises addresses.")
q(X, "Passwords should be stored as", "Salted hashes", ["Plain text", "Encrypted with a key kept in the same file", "Reversible Base64"], "Salted slow hashes defeat rainbow tables and prevent recovering the passwords.")
q(Y, "Test-and-set based locking guarantees mutual exclusion because", "The test and set happen atomically", ["It disables the scheduler forever", "It uses two flags", "It sleeps"], "An atomic hardware instruction ensures only one thread sees the old value 0.")
q(P, "Which is a benefit of threads over processes?", "Cheaper creation and context switch, easy data sharing", ["Better isolation", "No need for synchronisation", "Separate address spaces"], "Threads share the address space, so they are lighter, but need synchronisation.")
q(M, "Which of these reduces page-table size for sparse address spaces?", "Multilevel page tables", ["Larger TLB", "FIFO replacement", "More frames"], "Inner tables are allocated only for the used regions.")
assert len(Q) >= 40
print(len(Q), "questions")
json.dump(Q, open(os.path.join(OUT, 'quiz-1.json'), 'w'), indent=1, ensure_ascii=False)

cs = {"sections": [
 {"title": "Basics & Processes", "items": [
  ["System call", "User -> kernel mode via trap; kernel returns result"],
  ["Process states", "New, Ready, Running, Waiting, Terminated; Running->Ready on quantum expiry"],
  ["fork()", "Returns 0 in child, child pid in parent; n forks = 2^n processes"],
  ["Thread shares", "code, data, heap, files; own stack, registers, PC"],
  ["IPC", "Shared memory (fastest), pipes, message queues, sockets, signals"]]},
 {"title": "CPU Scheduling", "items": [
  ["FCFS", "Non-preemptive; convoy effect"],
  ["SJF / SRTF", "Optimal avg waiting time; SRTF preemptive; starvation of long jobs"],
  ["Round robin", "Preemptive, quantum q; large q -> FCFS, tiny q -> overhead"],
  ["Priority", "Starvation fixed by aging"],
  ["Formulas", "TAT = CT - AT; WT = TAT - BT; RT = first run - AT"]]},
 {"title": "Synchronization", "items": [
  ["CS requirements", "Mutual exclusion, progress, bounded waiting"],
  ["Semaphore", "wait (P): decrement/block; signal (V): increment/wake"],
  ["Producer-consumer", "empty=N, full=0, mutex=1"],
  ["Peterson", "flag[2] + turn, two processes"],
  ["Dining philosophers", "Limit to N-1 seats or order forks to avoid deadlock"]]},
 {"title": "Deadlocks", "items": [
  ["Coffman", "Mutual exclusion, hold and wait, no preemption, circular wait"],
  ["Prevention", "Break one condition (resource ordering breaks circular wait)"],
  ["Avoidance", "Banker's: Need = Max - Allocation; grant only if safe"],
  ["RAG", "Single instance: cycle = deadlock; multi instance: maybe"]]},
 {"title": "Memory Management", "items": [
  ["Fit strategies", "First, best, worst; external fragmentation"],
  ["Paging", "Addr = (page, offset); phys = frame*size + offset; internal frag"],
  ["Segmentation", "(segment, offset), check offset < limit; external frag"],
  ["EAT (TLB)", "h(t+m) + (1-h)(t+(k+1)m) for k-level table"],
  ["EAT (faults)", "(1-p)*m + p*fault_time"],
  ["Replacement", "OPT <= LRU; FIFO has Belady's anomaly; LRU/OPT are stack algorithms"],
  ["Thrashing", "Too little memory per process; fix with working set / PFF"]]},
 {"title": "Files, Disk & Security", "items": [
  ["Allocation", "Contiguous (fast, fragments), linked/FAT (slow random), indexed/inode (direct + indirect)"],
  ["Inode", "Metadata + pointers; name lives in the directory"],
  ["Free space", "Bitmap, linked list, grouping, counting"],
  ["Disk access time", "seek + 0.5*60/RPM + transfer"],
  ["Disk scheduling", "FCFS fair; SSTF may starve; SCAN/C-SCAN/LOOK elevator"],
  ["RAID", "0 stripe, 1 mirror, 5 parity (n-1), 6 double parity (n-2), 10 striped mirrors"],
  ["Protection", "ACL (per object), capability (per subject), least privilege, chmod 754 = rwxr-xr--"]]}],
 "extra": [
  {"title": "Disk scheduling example (head 53, queue 98,183,37,122,14,124,65,67)", "rows": [["FCFS", "640"], ["SSTF", "236"], ["SCAN (to 0 first)", "236"], ["LOOK (down first)", "208"], ["C-SCAN (with jump)", "382"], ["C-LOOK (with jump)", "322"]]},
  {"title": "Belady string 1,2,3,4,1,2,5,1,2,3,4,5", "rows": [["FIFO 3 frames", "9 faults"], ["FIFO 4 frames", "10 faults"], ["LRU 3 / 4 frames", "10 / 8"], ["OPT 3 frames", "7"]]}]}
json.dump(cs, open(os.path.join(OUT, 'cheatsheet-1.json'), 'w'), indent=1, ensure_ascii=False)
