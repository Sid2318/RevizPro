import json, os, sqlite3, itertools, math
from dbms_lib import OUT

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE emp(id INT, name TEXT, dept TEXT, salary INT, mgr INT, bonus INT);
INSERT INTO emp VALUES (1,'Ann','Eng',90,NULL,10),(2,'Bob','Eng',70,1,NULL),(3,'Cy','Eng',70,1,5),(4,'Di','HR',50,1,NULL),(5,'Eve','HR',60,4,8),(6,'Fay','Ops',40,4,NULL),(7,'Gus','Eng',80,2,NULL);
CREATE TABLE dept(dname TEXT, city TEXT);
INSERT INTO dept VALUES ('Eng','Pune'),('HR','Delhi'),('Ops','Goa'),('Law','Pune');
CREATE TABLE stu(sid INT, name TEXT, cid TEXT);
INSERT INTO stu VALUES (1,'Ann','C1'),(2,'Bob','C2'),(3,'Cy',NULL),(4,'Di','C1');
CREATE TABLE crs(cid TEXT, title TEXT);
INSERT INTO crs VALUES ('C1','DB'),('C2','OS'),('C3','ML');
""")
SETUP = {"emp": "emp(id, name, dept, salary, mgr, bonus):\n(1,Ann,Eng,90,NULL,10) (2,Bob,Eng,70,1,NULL) (3,Cy,Eng,70,1,5) (4,Di,HR,50,1,NULL) (5,Eve,HR,60,4,8) (6,Fay,Ops,40,4,NULL) (7,Gus,Eng,80,2,NULL)",
         "dept": "dept(dname, city): (Eng,Pune) (HR,Delhi) (Ops,Goa) (Law,Pune)",
         "stu": "stu(sid, name, cid): (1,Ann,C1) (2,Bob,C2) (3,Cy,NULL) (4,Di,C1)   crs(cid, title): (C1,DB) (C2,OS) (C3,ML)"}
def run(sql):
    return [tuple(r) for r in db.execute(sql)]
def fmt(rows):
    if len(rows) == 1 and len(rows[0]) == 1: return str(rows[0][0])
    if rows and all(len(r) == 1 for r in rows): return ", ".join(str(r[0]) for r in rows)
    return "; ".join("(" + ", ".join("NULL" if x is None else str(x) for x in r) + ")" for r in rows) or "no rows"

Q = []
def mc(topic, q, correct, wrong, explain):
    assert len(wrong) == 3 and correct not in wrong, (q, correct, wrong)
    pos = len(Q) % 4
    opts = list(wrong); opts.insert(pos, correct)
    Q.append({"topic": topic, "q": q, "options": opts, "answer": pos, "explain": explain})
def sq(topic, tables, sql, wrong, explain, intro="What does this query return?"):
    out = fmt(run(sql))
    wr = [w for w in wrong if w != out]
    print("SQL>", sql[:70], "=>", out)
    assert len(wr) >= 3, (sql, out)
    wr = wr[:3]
    mc(topic, f"{intro}\n{chr(10).join(SETUP[t] for t in tables)}\n\n{sql}", out, wr, explain + f" Verified output: {out}.")

# ---- Fundamentals
mc("Fundamentals", "Which level of the three-schema architecture lets you change how files are stored on disk without changing the logical tables?", "Physical data independence (internal/conceptual mapping)", ["Logical data independence", "View-level encapsulation", "Referential integrity"], "Physical data independence: the conceptual schema is unaffected by changes in the internal (storage) schema.")
mc("Fundamentals", "In an ER diagram, a many-to-many relationship between STUDENT and COURSE becomes what in the relational model?", "A separate table with the keys of both entities as foreign keys", ["A foreign key column inside STUDENT only", "A foreign key column inside COURSE only", "Two tables merged into one"], "M:N needs a junction table whose primary key is usually the combination of both foreign keys.")
mc("Fundamentals", "R(A,B,C,D) has candidate keys {A} and {B,C}. How many super keys does R have?", "10", ["8", "12", "6"], "Supersets of {A}: 2^3 = 8. Supersets of {B,C}: 2^2 = 4. Both: supersets of {A,B,C} = 2. By inclusion-exclusion 8 + 4 - 2 = 10.")
mc("Fundamentals", "Which relational algebra operator is needed to answer 'students who have taken ALL courses'?", "Division", ["Selection", "Natural join", "Union"], "Division (R / S) returns tuples of R related to every tuple of S. It can be expressed with projection, product and difference, but division is the natural operator.")
mc("Fundamentals", "A foreign key value in the child table must either be NULL or match a key in the parent table. This rule is called:", "Referential integrity", ["Entity integrity", "Domain integrity", "Functional dependency"], "Referential integrity ties foreign keys to existing parent keys. Entity integrity says primary keys are not NULL.")
mc("Fundamentals", "In relational algebra, if R has 4 tuples and S has 3 tuples, how many tuples does R x S (Cartesian product) have?", "12", ["7", "3", "4"], "The product pairs every tuple of R with every tuple of S: 4 x 3 = 12.")
mc("Fundamentals", "Which statement about a weak entity is TRUE?", "It has no key of its own and depends on an owner entity through an identifying relationship", ["It never participates in relationships", "It always has more attributes than a strong entity", "It is stored without a primary key in the final schema"], "A weak entity has only a partial key (discriminator); its table key is owner key + partial key.")

# ---- SQL (verified)
SETUP[""] = "(no tables needed)"
sq("SQL", ["emp"], "SELECT dept, COUNT(*) FROM emp GROUP BY dept HAVING COUNT(*) > 1 ORDER BY dept;", ["(Eng, 4); (HR, 2); (Ops, 1)", "(Eng, 5); (HR, 2)", "(Eng, 3); (HR, 2)"], "HAVING filters groups after aggregation; Ops has only 1 row and is dropped.")
sq("SQL", ["emp"], "SELECT COUNT(*), COUNT(bonus), AVG(bonus) FROM emp;", ["(7, 7, 7.666666666666667)", "(7, 3, 3.2857142857142856)", "(3, 3, 7.666666666666667)"], "COUNT(*) counts rows, COUNT(col) skips NULLs, and AVG ignores NULLs: (10+5+8)/3.")
sq("SQL", ["stu"], "SELECT COUNT(*) FROM stu WHERE cid NOT IN (SELECT cid FROM stu WHERE sid = 3);", ["3", "1", "4"], "The subquery returns {NULL}. x NOT IN (NULL) is UNKNOWN for every row, so no row qualifies.")
sq("SQL", ["stu"], "SELECT s.name, c.title FROM stu s LEFT JOIN crs c ON s.cid = c.cid WHERE c.title IS NULL;", ["(Ann, NULL)", "(Cy, NULL); (ML, NULL)", "no rows"], "Cy has no course, so the LEFT JOIN keeps Cy with NULLs; ML is not in the left table.")
sq("SQL", ["stu"], "SELECT COUNT(*) FROM crs c LEFT JOIN stu s ON s.cid = c.cid;", ["3", "5", "6"], "C1 matches 2 students (2 rows), C2 matches 1 and C3 matches none but is kept once: 2+1+1 = 4.")
sq("SQL", ["emp"], "SELECT name, RANK() OVER (ORDER BY salary DESC) AS r FROM emp WHERE dept = 'Eng' ORDER BY r, name;", ["(Ann, 1); (Gus, 2); (Bob, 3); (Cy, 4)", "(Ann, 1); (Gus, 2); (Bob, 2); (Cy, 2)", "(Ann, 1); (Gus, 2); (Bob, 2); (Cy, 3)"], "RANK gives ties the same rank: 90->1, 80->2, 70 and 70 both get 3.")
sq("SQL", ["emp"], "SELECT name, DENSE_RANK() OVER (ORDER BY salary DESC) FROM emp WHERE salary < 80 ORDER BY 2, name;", ["(Bob, 1); (Cy, 1); (Eve, 3); (Di, 4); (Fay, 5)", "(Bob, 1); (Cy, 2); (Eve, 3); (Di, 4); (Fay, 5)", "(Bob, 1); (Cy, 1); (Eve, 2); (Di, 2); (Fay, 3)"], "DENSE_RANK leaves no gaps after ties; the second option is RANK, the third is ROW_NUMBER.")
sq("SQL", ["emp"], "SELECT name FROM emp e WHERE salary > (SELECT AVG(salary) FROM emp WHERE dept = e.dept) ORDER BY name;", ["Ann, Gus", "Ann, Bob, Cy, Gus", "Ann, Eve"], "Correlated subquery: Eng average is 77.5 (Ann 90 and Gus 80 above); HR average 55 (Eve 60 above); Ops has only Fay (equal, not above).")
sq("SQL", ["emp"], "SELECT e.name, m.name FROM emp e JOIN emp m ON e.mgr = m.id WHERE m.dept = 'HR' ORDER BY e.name;", ["(Eve, Di)", "(Bob, Ann); (Cy, Ann); (Di, Ann)", "(Di, Ann)"], "Self join: employees whose manager (id 4 = Di) is in HR are Eve and Fay.")
sq("SQL", ["emp"], "SELECT dept, SUM(CASE WHEN bonus IS NULL THEN 0 ELSE 1 END) FROM emp GROUP BY dept ORDER BY dept;", ["(Eng, 4); (HR, 2); (Ops, 1)", "(Eng, 1); (HR, 1); (Ops, 0)", "(Eng, 2); (HR, 2); (Ops, 0)"], "The CASE yields 1 when a bonus exists: Eng has Ann and Cy, HR has Eve.")
sq("SQL", ["emp", "dept"], "SELECT COUNT(*) FROM (SELECT dept FROM emp UNION SELECT dname FROM dept);", ["7", "11", "8"], "UNION removes duplicates: Eng, HR, Ops, Law = 4 distinct names. UNION ALL would give 11.")
sq("SQL", ["emp"], "SELECT name FROM emp ORDER BY salary DESC, name LIMIT 2 OFFSET 2;", ["Gus, Bob", "Cy, Eve", "Ann, Gus"], "Sorted: Ann 90, Gus 80, Bob 70, Cy 70, ...; skip 2 and take 2.")
sq("SQL", [""], "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 5) SELECT SUM(x) FROM n;", ["10", "5", "21"], "The recursive CTE generates 1..5; the sum is 15.")
sq("SQL", ["emp"], "SELECT COUNT(DISTINCT mgr) FROM emp;", ["4", "7", "2"], "COUNT(DISTINCT col) ignores NULL; the distinct managers are 1, 2 and 4.")

# ---- Normalization
def closure(X, fds):
    X = set(X); ch = True
    while ch:
        ch = False
        for l, r in fds:
            if set(l) <= X and not set(r) <= X: X |= set(r); ch = True
    return X
F = [("A", "B"), ("B", "C"), ("CD", "E")]
cl = "".join(sorted(closure("AD", F)))
mc("Normalization", "R(A,B,C,D,E) with F = {A->B, B->C, CD->E}. What is (AD)+ ?", cl, ["ABC", "ABCD", "ADE"], "Start AD; A->B adds B; B->C adds C; CD->E adds E. Result ABCDE, so AD is a key.")
def keys(R, fds):
    ks = []
    for n in range(1, len(R) + 1):
        for c in itertools.combinations(R, n):
            if any(set(k) <= set(c) for k in ks): continue
            if closure(c, fds) >= set(R): ks.append("".join(c))
    return ks
kk = keys("ABCD", [("AB", "C"), ("C", "D"), ("D", "A")])
mc("Normalization", "R(A,B,C,D) with F = {AB->C, C->D, D->A}. How many candidate keys does R have?", str(len(kk)), ["1", "2", "4"], f"The candidate keys are {', '.join(kk)}: each determines everything. AB, BC and BD.")
mc("Normalization", "R(A,B,C) with F = {AB->C, C->B}. What is the highest normal form?", "3NF but not BCNF", ["BCNF", "2NF but not 3NF", "1NF only"], "Keys are AB and AC. C->B violates BCNF (C is not a super key) but B is prime, so 3NF holds.")
mc("Normalization", "Which statement is TRUE about decompositions into BCNF?", "It is always lossless but may not preserve all dependencies", ["It always preserves dependencies but may be lossy", "It is always both lossless and dependency preserving", "It removes all anomalies including multivalued ones"], "BCNF decomposition guarantees lossless join; 3NF synthesis guarantees both lossless and dependency preservation.")
mc("Normalization", "A relation is in 2NF if it is in 1NF and has no:", "Partial dependency of a non-prime attribute on part of a candidate key", ["Transitive dependency of a prime attribute", "Multivalued dependency", "Composite attribute"], "2NF removes partial dependencies; 3NF removes transitive dependencies of non-prime attributes.")
mc("Normalization", "Decompose R(A,B,C) into R1(A,B) and R2(B,C) with F = {A->B}. Is the join lossless?", "No, because B is not a key of R1 or R2", ["Yes, because they share B", "Yes, because A->B holds", "Only if C is a key"], "Lossless needs R1 ∩ R2 -> R1 or R2. B determines neither (only A->B holds).")
mc("Normalization", "Multivalued dependencies are removed in:", "4NF", ["BCNF", "3NF", "2NF"], "4NF requires that every non-trivial MVD X ->> Y has X as a super key.")
mc("Normalization", "Why do data warehouses often use denormalized (star) schemas?", "Reads dominate; avoiding joins speeds reports and updates are rare", ["Normalized tables cannot store large data", "Denormalization removes redundancy", "Foreign keys are not supported"], "Denormalization trades redundancy and slower writes for faster reads.")

# ---- Transactions
mc("Transactions", "Which ACID property is mainly ensured by the recovery manager using the log?", "Atomicity and durability", ["Isolation", "Consistency alone", "Availability"], "Undo implements atomicity, redo implements durability. Isolation is the job of concurrency control.")
S1 = [("T1", "R", "A"), ("T1", "W", "A"), ("T2", "R", "A"), ("T2", "W", "A"), ("T2", "R", "B"), ("T2", "W", "B"), ("T1", "R", "B"), ("T1", "W", "B")]
def edges(s):
    e = set()
    for i, (a, o, x) in enumerate(s):
        for b, p, y in s[i + 1:]:
            if a != b and x == y and "W" in (o, p): e.add((a, b))
    return e
assert edges(S1) == {("T1", "T2"), ("T2", "T1")}
mc("Transactions", "Schedule: r1(A) w1(A) r2(A) w2(A) r2(B) w2(B) r1(B) w1(B). Is it conflict serializable?", "No: the precedence graph has the cycle T1 -> T2 -> T1", ["Yes: equivalent to T1 then T2", "Yes: equivalent to T2 then T1", "No: because there are write-write conflicts"], "w1(A) before r2(A) gives T1->T2; w2(B) before r1(B) gives T2->T1: a cycle.")
mc("Transactions", "Schedule w1(A) r2(A) c2 c1 is:", "Not recoverable", ["Recoverable but not cascadeless", "Cascadeless but not strict", "Strict"], "T2 read from T1 but committed before T1: if T1 aborts T2 cannot be undone.")
mc("Transactions", "Which isolation level allows phantom reads but prevents non-repeatable reads (SQL standard)?", "REPEATABLE READ", ["READ COMMITTED", "READ UNCOMMITTED", "SERIALIZABLE"], "Standard REPEATABLE READ locks rows read, but new rows matching a range predicate can still appear.")
mc("Transactions", "T1 reads x twice and sees different values because T2 updated x and committed in between. This anomaly is:", "Non-repeatable read", ["Dirty read", "Phantom read", "Lost update"], "Same row, different value across two reads of one transaction.")
mc("Transactions", "How many serial schedules exist for 4 transactions?", "24", ["4", "16", "256"], "n! = 4! = 24.")
mc("Transactions", "In which transaction state is a transaction after its last statement executed but before the commit is durable?", "Partially committed", ["Active", "Committed", "Failed"], "After the last statement the state is partially committed; it becomes committed once the log is safely written.")
mc("Transactions", "Which schedules are always conflict serializable AND avoid cascading rollbacks when transactions follow strict 2PL?", "All schedules produced by strict 2PL", ["Only serial schedules", "Schedules with no writes", "Schedules where all transactions commit in order of start"], "Strict 2PL gives conflict serializability plus strict (hence cascadeless) schedules.")

# ---- Concurrency control
mc("Concurrency Control", "In two-phase locking, once a transaction releases a lock it:", "May not acquire any new lock", ["May acquire only shared locks", "May acquire locks on new items only", "Must immediately commit"], "The shrinking phase begins at the first unlock; no lock requests are allowed after it.")
mc("Concurrency Control", "Does two-phase locking prevent deadlocks?", "No, deadlocks are possible", ["Yes, always", "Only with exclusive locks", "Only for read-only transactions"], "Two transactions can wait for each other's locks; 2PL needs a separate deadlock strategy.")
mc("Concurrency Control", "A cycle in the wait-for graph means:", "Deadlock", ["A non-serializable schedule", "A recoverable schedule", "A lost update"], "Wait-for cycle = deadlock; precedence-graph cycle = non-serializable. They are different graphs.")
mc("Concurrency Control", "Wait-die scheme: an OLDER transaction requests a lock held by a YOUNGER one. What happens?", "The older transaction waits", ["The older transaction aborts", "The younger transaction is wounded", "Both abort"], "Wait-die: older waits, younger dies. Wound-wait: older wounds the younger.")
mc("Concurrency Control", "Timestamp ordering: transaction T with TS=5 wants to write X, where RTS(X)=7. What happens?", "T is aborted and restarted with a new timestamp", ["The write succeeds and WTS(X)=5", "The write is ignored (Thomas rule)", "T waits for the transaction with TS=7"], "TS(T) < RTS(X): a younger transaction already read X, so T's write would invalidate that read.")
mc("Concurrency Control", "Which anomaly can occur under snapshot isolation (MVCC) but not under true serializability?", "Write skew", ["Dirty read", "Lost update", "Non-repeatable read"], "Two transactions read overlapping data and update different rows; SI sees no write-write conflict.")

# ---- Recovery
mc("Recovery", "The write-ahead logging rule says that:", "Log records for a page must be on disk before the page itself is written", ["Data pages must be written before the log", "All dirty pages are flushed at commit", "The log is written only at checkpoints"], "WAL gives undo ability (log before data) and commit durability (log forced at commit).")
mc("Recovery", "A buffer policy of STEAL + NO-FORCE requires the recovery manager to support:", "Both undo and redo", ["Only undo", "Only redo", "Neither"], "Steal allows uncommitted changes on disk (undo); no-force allows committed changes to be missing on disk (redo).")
mc("Recovery", "In ARIES, which phase runs first after a crash?", "Analysis", ["Redo", "Undo", "Checkpoint"], "Analysis rebuilds the dirty page and transaction tables, then redo repeats history, then undo rolls back losers.")
mc("Recovery", "ARIES writes compensation log records (CLRs) during:", "Undo", ["Analysis", "Redo", "Checkpointing"], "CLRs record undo actions so that undo is never repeated if recovery itself crashes.")

# ---- Storage and indexing
mc("Storage & Indexing", "Disk: seek 8 ms, 6000 RPM, transfer negligible. Average time to read a random block is about:", "13 ms", ["8 ms", "18 ms", "5 ms"], "Average rotational latency = half a rotation = 60000/6000/2 = 5 ms; 8 + 5 = 13 ms.")
mc("Storage & Indexing", "Which index must be dense?", "A secondary index on a non-ordering attribute", ["A primary index on the sorted key", "A multilevel index above the first level", "A sparse index"], "The file is not sorted on that attribute, so every record needs its own entry.")
mc("Storage & Indexing", "In a B+ tree, when a LEAF node splits, the separator key sent to the parent is:", "Copied up and also kept in the right leaf", ["Moved up and removed from the leaves", "Chosen at random", "Not sent to the parent"], "Leaves must contain all keys, so the separator is copied; internal splits move the key up.")
mc("Storage & Indexing", "A B+ tree has fan-out about 100 and stores 1,000,000 keys. Roughly how many page reads for a key lookup?", "3", ["20", "100", "1,000,000"], "ceil(log_100(10^6)) = 3 levels.")
mc("Storage & Indexing", "Why are B+ trees better than hash indexes for the query WHERE age BETWEEN 20 AND 30?", "Leaves are sorted and linked, so a range is a sequential scan", ["Hash indexes cannot store integers", "B+ trees need no disk I/O", "Hash indexes are always larger"], "Hashing destroys order; B+ trees descend once then scan leaves.")
mc("Storage & Indexing", "Extendible hashing: bucket full, local depth = global depth. What happens first?", "The directory doubles", ["The bucket chains an overflow page only", "All buckets split", "The hash function changes"], "When ld = gd the directory must double so that the two split buckets can get separate pointers.")
mc("Storage & Indexing", "Which file organization gives about one I/O for an equality search but cannot answer range queries?", "Hashed file", ["Heap file", "Sorted file", "B+ tree file"], "Hash maps a key to a bucket page directly; it does not preserve order.")

# ---- Query processing
mc("Query Processing", "Block nested loop join, R has 100 pages, S has 1000, M = 12 buffer pages (R outer). Page I/Os?", f"{100 + math.ceil(100 / 10) * 1000:,}", ["110,000", "100,100", "1,100"], "bR + ceil(bR/(M-2)) * bS = 100 + 10 * 1000 = 10,100.")
mc("Query Processing", "Which join algorithm works for any join condition including R.a < S.b?", "Nested loop join", ["Hash join", "Sort-merge join on equality", "Grace hash join"], "Hash and plain merge joins need equality; nested loop evaluates any predicate.")
mc("Query Processing", "Which is a standard heuristic in query optimization?", "Push selections down toward the base relations", ["Perform Cartesian products first", "Delay projections to the end", "Run the largest joins first"], "Early selections shrink intermediate results.")
mc("Query Processing", "The optimizer estimates the size of R JOIN S on attribute A as:", "|R| * |S| / max(V(R,A), V(S,A))", ["|R| + |S|", "|R| * |S|", "min(|R|, |S|) / 2"], "Uses distinct-value counts V under the uniformity assumption.")

# ---- Distributed
mc("Distributed & NoSQL", "During a network partition a CP system will:", "Reject some requests to remain consistent", ["Accept all writes on every node", "Return stale data from any replica", "Ignore the partition"], "CP gives up availability on the minority side.")
mc("Distributed & NoSQL", "N = 5 replicas, W = 3. Which R guarantees that reads see the latest acknowledged write?", "R = 3", ["R = 1", "R = 2 only if W = 4", "R = 0"], "R + W > N: 3 + 3 = 6 > 5; R=2 gives 5 which is not greater than 5.")
mc("Distributed & NoSQL", "In two-phase commit, a participant that voted YES and then loses contact with the coordinator:", "Must wait (blocked) until it learns the decision", ["May abort unilaterally", "May commit unilaterally", "Elects a new coordinator automatically"], "After voting YES it promised to follow the decision, so it blocks holding locks.")
mc("Distributed & NoSQL", "Compared with hash(key) mod N sharding, consistent hashing when a shard is added:", "Moves only about 1/N of the keys", ["Moves all keys", "Moves none", "Cannot add shards"], "Only keys on the ring segment taken over by the new node move.")
mc("Distributed & NoSQL", "A social network wants 'friends of friends' queries. Which NoSQL family fits best?", "Graph database", ["Key-value store", "Wide-column store", "Document store"], "Graph stores traverse relationships natively without repeated joins.")

# clean None entries and sanity
Q = [q for q in Q if q]
assert len(Q) >= 45, len(Q)
for q in Q:
    assert len(q["options"]) == 4 and 0 <= q["answer"] < 4
    assert len(set(q["options"])) == 4, q["q"]

with open(os.path.join(OUT, "quiz-1.json"), "w", encoding="utf-8") as f:
    json.dump(Q, f, indent=1, ensure_ascii=False)
print("quiz", len(Q))

CHEAT = {"sections": [
 {"title": "Fundamentals", "items": [["Keys", "super key > candidate key > primary key; foreign key references parent key"], ["Integrity", "entity (PK not null), referential (FK matches or null), domain"], ["Relational algebra", "select, project, union, difference, product, join, rename, division"], ["ER to tables", "1:N FK on many side; M:N junction table; weak entity key = owner key + partial key"], ["Data independence", "physical (internal change) and logical (conceptual change) between schema levels"]]},
 {"title": "SQL", "items": [["Execution order", "FROM, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY, LIMIT"], ["NULL", "comparisons give UNKNOWN; use IS NULL; NOT IN with NULL returns nothing"], ["COUNT", "COUNT(*) counts rows, COUNT(col) skips NULL"], ["Joins", "INNER matches; LEFT keeps all left rows; FULL keeps both"], ["Set ops", "UNION removes duplicates, UNION ALL keeps them"], ["Windows", "RANK has gaps, DENSE_RANK none, ROW_NUMBER unique"]]},
 {"title": "Normalization", "items": [["1NF", "atomic values"], ["2NF", "no partial dependency on part of a key"], ["3NF", "for X->A: X super key or A prime"], ["BCNF", "every determinant is a super key"], ["4NF", "no non-trivial MVD unless left side is a super key"], ["Closure", "X+ = all attributes derivable; X is a key iff X+ = R"], ["Decomposition", "lossless: common attrs form a key of a part; BCNF may lose dependencies, 3NF synthesis keeps them"]]},
 {"title": "Transactions", "items": [["ACID", "Atomicity, Consistency, Isolation, Durability"], ["States", "active, partially committed, committed, failed, aborted"], ["Conflict", "different txns, same item, at least one write"], ["Serializable test", "precedence graph acyclic; topological order = serial order"], ["Recoverable classes", "strict < ACA < recoverable"], ["Isolation anomalies", "dirty read, non-repeatable read, phantom, lost update, write skew"]]},
 {"title": "Concurrency Control", "items": [["2PL", "growing then shrinking phase; gives conflict serializability, allows deadlock"], ["Strict 2PL", "hold X locks to commit; gives strict schedules"], ["Deadlock", "wait-for graph cycle; wait-die (older waits) / wound-wait (older wounds)"], ["Timestamp ordering", "read: TS<WTS abort; write: TS<RTS abort; TS<WTS abort or Thomas ignore"], ["MVCC", "versions + snapshot; readers never block; first committer wins; write skew possible"]]},
 {"title": "Recovery", "items": [["WAL", "log before data; force log at commit"], ["Steal / no-force", "needs undo and redo"], ["Checkpoint", "bounds the log scan"], ["ARIES", "analysis, redo (repeat history), undo with CLRs; pageLSN, recLSN"]]},
 {"title": "Storage & Indexing", "items": [["Disk access", "seek + rotational latency (half rotation) + transfer"], ["Dense / sparse", "dense: entry per record; sparse: entry per block, file sorted"], ["B-tree", "keys and data in all nodes; median moves up on split"], ["B+ tree", "data in linked leaves; leaf split copies up, internal split moves up; height = log_fanout(n)"], ["Extendible hashing", "directory of 2^gd entries; double directory only if ld = gd"], ["File organization", "heap fast insert; sorted binary search; hash ~1 I/O equality"]]},
 {"title": "Query Processing", "items": [["Pipeline", "parse, optimize, execute"], ["Heuristics", "push selections and projections down, avoid cross products"], ["Join size", "|R||S| / max(V(R,A), V(S,A))"], ["Block NLJ", "bR + ceil(bR/(M-2)) * bS"], ["Hash join", "about 3(bR + bS) with partitioning; equality only"], ["Sort-merge", "sort cost + bR + bS; handles sorted output"]]},
 {"title": "Distributed & NoSQL", "items": [["CAP", "partition forces choice: consistency or availability"], ["Quorum", "R + W > N for read-your-latest"], ["2PC", "prepare/vote then commit/abort; blocking if coordinator fails"], ["Sharding", "range, hash, consistent hashing (moves ~1/N keys)"], ["NoSQL", "key-value, document, wide-column, graph; BASE"]]}],
 "extra": [
  {"title": "Isolation levels (SQL standard)", "rows": [["READ UNCOMMITTED", "dirty, non-repeatable, phantom possible"], ["READ COMMITTED", "non-repeatable, phantom possible"], ["REPEATABLE READ", "phantom possible"], ["SERIALIZABLE", "none"]]},
  {"title": "Lock compatibility", "rows": [["S with S", "compatible"], ["S with X", "conflict"], ["X with X", "conflict"]]},
  {"title": "Normal form ladder", "rows": [["1NF", "atomic"], ["2NF", "no partial deps"], ["3NF", "no transitive deps"], ["BCNF", "determinants are keys"], ["4NF", "no MVD"]]}]}
with open(os.path.join(OUT, "cheatsheet-1.json"), "w", encoding="utf-8") as f:
    json.dump(CHEAT, f, indent=1, ensure_ascii=False)
print("cheatsheet written")
