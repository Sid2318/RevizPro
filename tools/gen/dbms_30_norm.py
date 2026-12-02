from dbms_lib import *
import itertools
S = "Normalization & Design"
topics = []

def closure(X, fds, trace=None):
    X = set(X)
    ch = True
    while ch:
        ch = False
        for i, (l, r) in enumerate(fds):
            if set(l) <= X and not set(r) <= X:
                if trace is not None: trace.append((i, set(X), set(r) - X))
                X |= set(r); ch = True
    return X
def fdstr(fds): return ", ".join(f"{l}->{r}" for l, r in fds)
def keys(R, fds):
    ks = []
    for n in range(1, len(R) + 1):
        for c in itertools.combinations(R, n):
            if any(set(k) <= set(c) for k in ks): continue
            if closure(c, fds) >= set(R): ks.append(c)
    return ks

# anomalies
topics.append(T("anomalies", S, "🐞", "Update, Insert & Delete Anomalies",
 "Why badly designed tables corrupt data, and what redundancy has to do with it.",
 [C("Redundancy", "If one fact (a department's phone) is repeated in many rows, every copy must be kept in sync. That is the root of all anomalies.", "The same phone number written on 20 sticky notes."),
  C("Update anomaly", "Change the fact in one row but forget the others, and the data now contradicts itself.", None),
  C("Insert anomaly", "You cannot record a fact until another unrelated fact exists, e.g. cannot add a new department until it has an employee.", None),
  C("Delete anomaly", "Deleting one fact accidentally destroys another: removing the last employee of a department erases the department's phone.", None)],
 [V("table", "Anomalies in one big table", [
   tf("Table EmpDept stores department phone with every employee.", tb("EmpDept", ["eid", "name", "dept", "dphone"], [[1, "Ann", "CS", "111"], [2, "Bob", "CS", "111"], [3, "Cy", "EE", "222"]])),
   tf("UPDATE anomaly: CS phone changes, but only row 1 is updated. CS now has two phones.", tb("EmpDept", ["eid", "name", "dept", "dphone"], [[1, "Ann", "CS", "999"], [2, "Bob", "CS", "111"], [3, "Cy", "EE", "222"]], rs={0: "match", 1: "error"}, cs={(0, 3): "new", (1, 3): "error"})),
   tf("INSERT anomaly: new department ME with no employee yet cannot be stored without NULL eid (primary key!).", tb("EmpDept", ["eid", "name", "dept", "dphone"], [[1, "Ann", "CS", "111"], [2, "Bob", "CS", "111"], [3, "Cy", "EE", "222"], [None, None, "ME", "333"]], rs={3: "error"})),
   tf("DELETE anomaly: Cy leaves; the fact 'EE phone is 222' disappears with him.", tb("EmpDept", ["eid", "name", "dept", "dphone"], [[1, "Ann", "CS", "111"], [2, "Bob", "CS", "111"], [3, "Cy", "EE", "222"]], rs={2: "remove"})),
   tf("Fix: split into Emp(eid,name,dept) and Dept(dept,dphone). Each fact stored once.", tb("Emp", ["eid", "name", "dept"], [[1, "Ann", "CS"], [2, "Bob", "CS"], [3, "Cy", "EE"]]), tb("Dept", ["dept", "dphone"], [["CS", "111"], ["EE", "222"], ["ME", "333"]], rs={2: "new"}))])],
 [EX("Where the anomaly comes from", "-- dept -> dphone, but dept is not a key of EmpDept.\n-- So dphone repeats for every employee of the dept.", [("Cause", "A functional dependency whose left side is not a key"), ("Cure", "Decompose until every FD is key-based (normal forms)")], lang="text")],
 ["Anomalies come from redundancy", "Normalization removes redundancy by splitting tables"]))

# FDs and Armstrong
topics.append(T("fd-armstrong", S, "➡️", "Functional Dependencies & Armstrong's Axioms",
 "X -> Y means X determines Y. Armstrong's axioms let us derive every implied FD.",
 [C("Functional dependency", "X -> Y holds in a table if whenever two rows agree on X they also agree on Y. Example: sid -> name. FDs are facts about meaning, not about one instance.", "Roll number determines name, but name does not determine roll number."),
  C("Trivial and non-trivial", "X -> Y is trivial if Y is a subset of X (AB -> A). Non-trivial if Y has something not in X. Completely non-trivial if X and Y are disjoint.", None),
  C("Armstrong's axioms", "Reflexivity: if Y subset of X then X -> Y. Augmentation: X -> Y gives XZ -> YZ. Transitivity: X -> Y and Y -> Z give X -> Z. They are sound and complete.", None),
  C("Derived rules", "Union: X->Y, X->Z gives X->YZ. Decomposition: X->YZ gives X->Y and X->Z. Pseudotransitivity: X->Y, WY->Z gives WX->Z.", None)],
 [V("table", "Checking whether A -> B holds", [
   tf("Instance R(A,B,C). Does A -> B hold? Rows with equal A must have equal B.", tb("R", ["A", "B", "C"], [[1, "x", 10], [1, "x", 20], [2, "y", 10], [3, "y", 30]])),
   tf("A=1 appears twice with the same B=x: fine so far.", tb("R", ["A", "B", "C"], [[1, "x", 10], [1, "x", 20], [2, "y", 10], [3, "y", 30]], rs={0: "match", 1: "match"})),
   tf("A -> B holds on this instance. But B -> A does not: B=y has A=2 and A=3.", tb("R", ["A", "B", "C"], [[1, "x", 10], [1, "x", 20], [2, "y", 10], [3, "y", 30]], rs={2: "error", 3: "error"}, cs={(2, 0): "error", (3, 0): "error"})),
   tf("A -> C does not hold: A=1 gives C=10 and C=20.", tb("R", ["A", "B", "C"], [[1, "x", 10], [1, "x", 20], [2, "y", 10], [3, "y", 30]], rs={0: "error", 1: "error"}, cs={(0, 2): "error", (1, 2): "error"}))])],
 [EX("Derivation", "Given F = {A -> B, B -> C}\n1. A -> B        (given)\n2. B -> C        (given)\n3. A -> C        (transitivity 1,2)\n4. AD -> CD      (augmentation of 3 with D)", None, lang="text")],
 ["FD X->Y: equal X means equal Y", "Armstrong: reflexive, augmentation, transitive", "FDs come from meaning, not from sample data"]))

# closure with trace
def closure_visual(R, fds, X):
    trace = []
    final = closure(X, fds, trace)
    frames = []
    cur = set(X)
    lists = lambda: [{"name": "FDs", "items": [f"{l}->{r}" for l, r in fds], "kind": "list"}]
    frames.append({"note": f"Start: closure = {{{','.join(sorted(cur))}}}. Repeatedly use any FD whose left side is inside the closure.", "cells": list(R), "states": {str(i): "found" for i, a in enumerate(R) if a in cur}, "lists": lists(), "vars": {"closure": "".join(sorted(cur))}})
    for i, before, add in trace:
        l, r = fds[i]
        frames.append({"note": f"FD {l}->{r}: left side {l} is in the closure, so add {r}. New attributes: {','.join(sorted(add))}.", "states": {str(j): ("new" if a in add else ("found" if a in before else "dim")) for j, a in enumerate(R) if a in before or a in add}, "lists": lists(), "vars": {"using": f"{l}->{r}", "closure": "".join(sorted(before | add))}})
    frames.append({"note": f"No FD adds anything new. Closure {{{','.join(sorted(X))}}}+ = {{{','.join(sorted(final))}}}" + (" = all attributes, so it is a key." if final >= set(R) else ", not all attributes: not a key."), "states": {str(j): ("done" if a in final else "dim") for j, a in enumerate(R)}, "vars": {"closure": "".join(sorted(final))}})
    return V("array", f"Closure of {{{','.join(sorted(X))}}}+ under {fdstr(fds)}", frames), final
R1 = "ABCDE"; F1 = [("A", "B"), ("B", "C"), ("CD", "E")]
v1, fin1 = closure_visual(R1, F1, "AD")
R2 = "ABCDEF"; F2 = [("A", "B"), ("BC", "DE"), ("AEF", "C")]
v2, fin2 = closure_visual(R2, F2, "AC")
v3, fin3 = closure_visual("ABCD", [("AB", "C"), ("C", "D"), ("D", "A")], "AB")
topics.append(T("attribute-closure", S, "🔒", "Attribute Closure",
 "X+ is the set of everything X determines. The most-used GATE tool in normalization.",
 [C("Definition", "The closure X+ is the set of all attributes that can be derived from X using the FDs. X is a super key iff X+ contains every attribute.", "Start with the keys you hold, keep opening doors whose lock you can already open."),
  C("Algorithm", "result = X. Loop: for each FD L -> R, if L is a subset of result, add R to result. Stop when nothing changes.", None),
  C("Uses", "Check if X is a key, test whether an FD X->Y follows from F (is Y inside X+?), find candidate keys, test equivalence of FD sets.", None),
  C("Exam tip", "Do the loop on paper by crossing out used FDs. The order does not change the final answer.", None)],
 [v1, v2],
 [EX("Closure in Python", """def closure(X, fds):
    res = set(X)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if set(lhs) <= res and not set(rhs) <= res:
                res |= set(rhs)
                changed = True
    return res

F = [("A","B"), ("B","C"), ("CD","E")]
print(sorted(closure("AD", F)))""", [("Result", str(sorted(fin1))), ("A -> E implied?", "E in A+? " + str('E' in closure('A', F1)) + ", but AD -> E: " + str('E' in fin1))], lang="python"),
  EX("Second dry run", f"R(ABCDEF), F = {fdstr(F2)}\nCompute (AC)+", [("Result", "".join(sorted(fin2)) ), ("Is AC a key?", str(fin2 >= set(R2)))], lang="text")],
 ["X+ = everything derivable from X", "X is a super key iff X+ = all attributes", "FD X->Y follows from F iff Y subset of X+"]))

# candidate keys
def keyvisual(R, fds):
    rows = []; frames = []
    ks = []
    prime = set()
    frames.append(tf(f"R({','.join(R)}), F = {fdstr(fds)}. Try attribute sets from small to large; skip supersets of keys already found.", tb("tests", ["set", "closure", "all attrs?", "verdict"], [])))
    for n in range(1, len(R) + 1):
        for c in itertools.combinations(R, n):
            if any(set(k) <= set(c) for k in ks): continue
            cl = closure(c, fds)
            ok = cl >= set(R)
            rows.append(["".join(c), "".join(sorted(cl)), "yes" if ok else "no", "CANDIDATE KEY" if ok else "not a key"])
            if ok: ks.append(c)
            frames.append(tf(f"Closure of {''.join(c)} is {''.join(sorted(cl))}: " + ("all attributes, and no smaller subset was a key, so it is a candidate key." if ok else "missing attributes."),
                             tb("tests", ["set", "closure", "all attrs?", "verdict"], rows, rs={len(rows) - 1: "found" if ok else "dim"})))
    frames.append(tf(f"Candidate keys: {', '.join(''.join(k) for k in ks)}. Prime attributes: {','.join(sorted(set(''.join(''.join(k) for k in ks))))}.", tb("tests", ["set", "closure", "all attrs?", "verdict"], rows, rs={i: "found" for i, r in enumerate(rows) if r[3] == "CANDIDATE KEY"})))
    return V("table", f"Candidate keys of R({R}) with {fdstr(fds)}", frames), ks
RK, FK = "ABCD", [("AB", "C"), ("C", "D"), ("D", "A")]
kv, kk = keyvisual(RK, FK)
print("keys", kk)
topics.append(T("candidate-keys", S, "🗝️", "Finding Candidate Keys",
 "A systematic method: attributes that never appear on a right side must be in every key.",
 [C("Shortcut 1: must-have attributes", "An attribute that never appears on the right side of any FD cannot be derived, so it must be in every candidate key. Start with those.", None),
  C("Shortcut 2: never-needed attributes", "An attribute that appears only on right sides is in no candidate key.", None),
  C("Grow and test", "Take the must-have set, compute its closure. If it is everything, done. Otherwise add other attributes one by one and test closures, keeping minimal sets only.", None),
  C("Prime attributes", "Attributes that belong to at least one candidate key are prime. Others are non-prime. 2NF and 3NF are defined with them.", "Prime = VIP who can open the vault.")],
 [kv],
 [EX("Same thing in code", """import itertools
def keys(R, F):
    ks = []
    for n in range(1, len(R)+1):
        for c in itertools.combinations(R, n):
            if any(set(k) <= set(c) for k in ks): continue
            if closure(c, F) >= set(R): ks.append(c)
    return ks""", [("R(ABCD), AB->C, C->D, D->A", "keys = " + ", ".join("".join(k) for k in kk)), ("Count", f"{len(kk)} candidate keys")], lang="python")],
 ["Attributes never on a right side must be in every key", "Test closures from small sets to big, keep minimal ones", "Prime = part of some candidate key"],
 ["Stopping at the first key; a table can have several"]))

# canonical cover
def canonical(F):
    F = [(l, r) for l, rr in F for r in rr]  # split rhs
    steps = [f"Split right sides: {fdstr(F)}"]
    # extraneous lhs
    G = list(F)
    for i, (l, r) in enumerate(G):
        if len(l) > 1:
            for a in l:
                nl = l.replace(a, "")
                if r in closure(nl, G):
                    G[i] = (nl, r); steps.append(f"{l}->{r}: {a} is extraneous ({nl}+ already contains {r}). Now {nl}->{r}"); l = nl
    G = list(dict.fromkeys(G))
    for fd in list(G):
        rest = [x for x in G if x != fd]
        if fd[1] in closure(fd[0], rest):
            G = rest; steps.append(f"{fd[0]}->{fd[1]} is redundant (derivable from the others). Remove it.")
    steps.append(f"Canonical cover: {fdstr(G)}")
    return G, steps
Fc = [("A", "BC"), ("B", "C"), ("A", "B"), ("AB", "C")]
G, st = canonical(Fc)
print(st)
cv = V("table", "Canonical cover steps", [tf(s, tb("steps", ["#", "action"], [[i + 1, x] for i, x in enumerate(st[:j + 1])], rs={j: "new"})) for j, s in enumerate(st)]) if len(st) >= 2 else None
topics.append(T("canonical-cover", S, "✂️", "Canonical Cover (Minimal Cover)",
 "The smallest FD set equivalent to the original: no redundant FDs or attributes.",
 [C("Why", "A smaller FD set means cheaper integrity checks and is the input to 3NF synthesis.", None),
  C("Three steps", "1) Make every right side a single attribute. 2) Remove extraneous attributes from left sides (A in AB->C is extraneous if B->C already follows). 3) Remove redundant FDs (an FD derivable from the others).", None),
  C("Not unique", "A set can have several canonical covers; all are equivalent. Equivalence check: each FD of one set must be in the closure of the other.", None)],
 [cv],
 [EX("Compute it", "F = {A->BC, B->C, A->B, AB->C}", [(f"step {i+1}", s) for i, s in enumerate(st)], lang="text")],
 ["Single-attribute RHS, no extraneous LHS, no redundant FD", "Canonical cover is equivalent but minimal"]))

# 1NF
topics.append(T("nf-1nf", S, "1️⃣", "First Normal Form (1NF)",
 "Every cell holds one atomic value; no repeating groups.",
 [C("Rule", "A table is in 1NF if every attribute holds atomic (indivisible) values: no lists, sets or nested tables in a cell, and each row is unique.", "One item per box, never 'pen, pencil' in one box."),
  C("Violations", "Multi-valued cells ('555, 777'), repeating columns (phone1, phone2, phone3), composite values you query separately.", None),
  C("Fix", "Put each value in its own row (repeat the other columns) or move the multi-valued attribute to a new table keyed by the owner.", None)],
 [V("table", "Making a table 1NF", [
   tf("Not 1NF: Ann has two phones in one cell.", tb("Student", ["sid", "name", "phones"], [[1, "Ann", "555, 777"], [2, "Bob", "888"]], cs={(0, 2): "error"})),
   tf("Split the cell into one row per phone.", tb("Student", ["sid", "name", "phone"], [[1, "Ann", "555"], [1, "Ann", "777"], [2, "Bob", "888"]], rs={0: "new", 1: "new"})),
   tf("Better: separate table so the name is not repeated. Student(sid,name) and Phone(sid,phone).", tb("Student", ["sid", "name"], [[1, "Ann"], [2, "Bob"]]), tb("Phone", ["sid", "phone"], [[1, "555"], [1, "777"], [2, "888"]], rs={0: "found", 1: "found"}))])],
 [EX("SQL", "CREATE TABLE Phone (\n  sid INT REFERENCES Student(sid),\n  phone VARCHAR(15),\n  PRIMARY KEY (sid, phone)\n);")],
 ["1NF = atomic cells", "Relational model already assumes 1NF"]))

# 2NF
R2n = "ABCD"  # sid cid sname grade
topics.append(T("nf-2nf", S, "2️⃣", "Second Normal Form (2NF)",
 "No non-prime attribute depends on part of a candidate key (no partial dependency).",
 [C("Rule", "1NF plus: every non-prime attribute must depend on the WHOLE candidate key. A partial dependency is part-of-key -> non-prime attribute.", None),
  C("Only matters for composite keys", "If every candidate key is a single attribute, the table is automatically 2NF.", None),
  C("Fix", "Move the partially dependent attributes into a new table together with the part of the key they depend on.", "Student's name belongs to the student, not to each (student, course) pair.")],
 [V("table", "Decomposing into 2NF", [
   tf("Enroll(sid, cid, sname, grade). Key (sid,cid). FDs: sid,cid->grade, sid->sname.", tb("Enroll", ["sid", "cid", "sname", "grade"], [[1, "C1", "Ann", "A"], [1, "C2", "Ann", "B"], [2, "C1", "Bob", "A"]])),
   tf("Partial dependency: sid -> sname uses only part of the key. Ann is stored twice.", tb("Enroll", ["sid", "cid", "sname", "grade"], [[1, "C1", "Ann", "A"], [1, "C2", "Ann", "B"], [2, "C1", "Bob", "A"]], rs={0: "error", 1: "error"}, cs={(0, 0): "active", (1, 0): "active", (0, 2): "error", (1, 2): "error"})),
   tf("Decompose: Student(sid, sname) and Enroll(sid, cid, grade).", tb("Student", ["sid", "sname"], [[1, "Ann"], [2, "Bob"]], rs={0: "new", 1: "new"}), tb("Enroll", ["sid", "cid", "grade"], [[1, "C1", "A"], [1, "C2", "B"], [2, "C1", "A"]], rs={0: "new", 1: "new", 2: "new"})),
   tf("Now sname is stored once; grade depends on the full key. Both tables are in 2NF.", tb("Student", ["sid", "sname"], [[1, "Ann"], [2, "Bob"]], rs={0: "done", 1: "done"}), tb("Enroll", ["sid", "cid", "grade"], [[1, "C1", "A"], [1, "C2", "B"], [2, "C1", "A"]], rs={0: "done", 1: "done", 2: "done"}))])],
 [EX("Check with closure", "R(sid,cid,sname,grade)\nF: sid,cid -> grade ; sid -> sname\nKey = (sid,cid)\nnon-prime: sname, grade\nsid -> sname is a partial dependency => not 2NF", None, lang="text")],
 ["2NF removes partial dependencies", "Single-attribute keys are always 2NF"]))

# 3NF
topics.append(T("nf-3nf", S, "3️⃣", "Third Normal Form (3NF)",
 "No non-prime attribute depends on another non-prime attribute (no transitive dependency).",
 [C("Rule", "2NF plus: for every non-trivial FD X -> A, either X is a super key or A is a prime attribute. Remember the slogan: every non-key attribute depends on the key, the whole key and nothing but the key.", "Key, whole key, nothing but the key."),
  C("Transitive dependency", "sid -> zip and zip -> city means sid -> city only through zip. City is stored again for every student in the same zip.", None),
  C("Fix and guarantee", "Split off (zip, city). 3NF decomposition is always lossless AND dependency preserving, which BCNF cannot always promise.", None)],
 [V("table", "Decomposing into 3NF", [
   tf("Student(sid, name, zip, city). FDs: sid->name,zip ; zip->city. Key sid.", tb("Student", ["sid", "name", "zip", "city"], [[1, "Ann", "411", "Pune"], [2, "Bob", "411", "Pune"], [3, "Cy", "110", "Delhi"]])),
   tf("Transitive: sid -> zip -> city. Pune is repeated for zip 411.", tb("Student", ["sid", "name", "zip", "city"], [[1, "Ann", "411", "Pune"], [2, "Bob", "411", "Pune"], [3, "Cy", "110", "Delhi"]], rs={0: "error", 1: "error"}, cs={(0, 2): "active", (1, 2): "active", (0, 3): "error", (1, 3): "error"})),
   tf("Decompose: Student(sid,name,zip) and Zip(zip,city).", tb("Student", ["sid", "name", "zip"], [[1, "Ann", "411"], [2, "Bob", "411"], [3, "Cy", "110"]], rs={0: "new", 1: "new", 2: "new"}), tb("Zip", ["zip", "city"], [["411", "Pune"], ["110", "Delhi"]], rs={0: "new", 1: "new"})),
   tf("Each city stored once; zip links the tables.", tb("Student", ["sid", "name", "zip"], [[1, "Ann", "411"], [2, "Bob", "411"], [3, "Cy", "110"]], rs={0: "done", 1: "done", 2: "done"}), tb("Zip", ["zip", "city"], [["411", "Pune"], ["110", "Delhi"]], rs={0: "done", 1: "done"}))])],
 [EX("Test for 3NF", "R(A,B,C), F: A->B, B->C. Key = A.\nB->C: B is not a super key, and C is non-prime => violates 3NF.\nDecompose: R1(A,B), R2(B,C).", None, lang="text")],
 ["3NF: for X->A, X is a super key OR A is prime", "3NF is always achievable losslessly with dependency preservation"],
 ["Forgetting the prime-attribute escape clause of 3NF"]))

# 4 BCNF with computation
def bcnf(R, fds):
    R = "".join(sorted(R))
    for l, r in fds:
        if not set(l + r) <= set(R): continue
        X = closure(l, [f for f in fds if set(f[0] + f[1]) <= set(R)]) & set(R)
        if set(r) <= set(l): continue
        if X != set(R) and not set(r) <= set(l):
            Y = X
            R1 = "".join(sorted(Y)); R2 = "".join(sorted((set(R) - Y) | set(l)))
            return bcnf(R1, fds) + bcnf(R2, fds)
    return [R]
# student(S) course(C) teacher(T): ST->? use letters S,C,T: SC->T, T->C
Fb = [("SC", "T"), ("T", "C")]
Rb = "CST"
print("keys", keys(Rb, Fb), "bcnf", bcnf(Rb, Fb))
rows = [("Ann", "DB", "Rao"), ("Bob", "DB", "Rao"), ("Cy", "OS", "Sen"), ("Ann", "OS", "Sen")]
r1 = sorted({(t, c) for s, c, t in rows}); r2 = sorted({(s, t) for s, c, t in rows})
join = sorted({(s, c, t) for s, t in r2 for t2, c in r1 if t == t2})
assert join == sorted(rows)
topics.append(T("nf-bcnf", S, "🅱️", "Boyce-Codd Normal Form (BCNF)",
 "Strict form: for every non-trivial FD X -> Y, X must be a super key.",
 [C("Rule", "For every non-trivial FD X -> Y in the table, X is a super key. No escape clause for prime attributes. Every BCNF table is also 3NF.", None),
  C("3NF but not BCNF", "Happens when a non-key attribute determines part of a key. Example: Teach(student, course, teacher) with teacher -> course. Key is (student, course) or (student, teacher), yet teacher is not a key.", "A teacher teaches only one course, so the course is hidden inside the teacher."),
  C("Decomposition algorithm", "While some FD X->Y violates BCNF, split R into (X+) and (R - X+ plus X). Result is lossless but may lose dependency preservation (here student,course -> teacher is no longer checkable in one table).", None)],
 [V("table", "BCNF decomposition of Teach(student, course, teacher)", [
   tf("FDs: (student,course) -> teacher, teacher -> course. Candidate keys: (student,course) and (student,teacher). In 3NF, since course is prime.", tb("Teach", ["student", "course", "teacher"], rows)),
   tf("Violation: teacher -> course, but teacher is not a super key. Rao-DB is repeated.", tb("Teach", ["student", "course", "teacher"], rows, rs={0: "error", 1: "error"}, cs={(0, 2): "active", (1, 2): "active", (0, 1): "error", (1, 1): "error"})),
   tf("Decompose with X=teacher: R1(teacher, course) = teacher+, R2(student, teacher).", tb("R1(teacher, course)", ["teacher", "course"], [list(x) for x in r1], rs={i: "new" for i in range(len(r1))}), tb("R2(student, teacher)", ["student", "teacher"], [list(x) for x in r2], rs={i: "new" for i in range(len(r2))})),
   tf("Lossless check: natural join on teacher rebuilds exactly the original 4 rows.", tb("R1 join R2", ["student", "course", "teacher"], [list(x) for x in join], rs={i: "match" for i in range(len(join))})),
   tf("Cost: the FD (student,course)->teacher spans both tables, so it is no longer enforceable without a join.", tb("R1(teacher, course)", ["teacher", "course"], [list(x) for x in r1]), tb("R2(student, teacher)", ["student", "teacher"], [list(x) for x in r2]))])],
 [EX("Test BCNF", "R(C,S,T), F = SC->T, T->C\nkeys: " + ", ".join("".join(k) for k in keys(Rb, Fb)) + "\nT->C : T+ = " + "".join(sorted(closure("T", Fb))) + " is not all attrs => violation\nBCNF result: " + " , ".join(bcnf(Rb, Fb)), None, lang="text")],
 ["BCNF: every determinant is a super key", "Always lossless, not always dependency preserving", "BCNF is stricter than 3NF"],
 ["Assuming 3NF implies BCNF"]))

# lossless / dependency preserving
lr = [(1, 'x', 'p'), (2, 'x', 'q')]  # A,B,C with B not determining C
ab = sorted({(a, b) for a, b, c in lr}); bc = sorted({(b, c) for a, b, c in lr})
lj = sorted({(a, b, c) for a, b in ab for b2, c in bc if b == b2})
print(lj)
topics.append(T("lossless-dependency", S, "🧩", "Lossless Join & Dependency Preservation",
 "Two tests every decomposition must be judged by.",
 [C("Lossless join", "Joining the decomposed tables must give back exactly the original rows, no more, no fewer. For a binary split R into R1, R2: lossless iff (R1 intersect R2) -> R1 or (R1 intersect R2) -> R2 is implied by F. In words: the common column must be a key of one side.", "Cutting a photo in two and gluing it back must reproduce the photo."),
  C("Lossy decomposition", "If the common attribute is not a key, the join creates spurious (fake) tuples. You lose information about which pairs were true.", None),
  C("Dependency preservation", "Every original FD should be checkable inside one decomposed table (or via the union of projected FDs). Otherwise enforcing it requires joins.", None),
  C("Summary of guarantees", "Lossless is mandatory. 3NF decomposition: lossless and dependency preserving. BCNF decomposition: lossless, maybe not dependency preserving.", None)],
 [V("table", "A lossy split creates fake rows", [
   tf("R(A,B,C) with F: A->B only. Rows: (1,x,p), (2,x,q).", tb("R", ["A", "B", "C"], lr)),
   tf("Decompose into R1(A,B) and R2(B,C). Common attribute B is not a key of either.", tb("R1(A,B)", ["A", "B"], [list(x) for x in ab]), tb("R2(B,C)", ["B", "C"], [list(x) for x in bc])),
   tf("Join on B: x matches both p and q, giving 4 rows instead of 2. Two are spurious.", tb("R1 join R2", ["A", "B", "C"], [list(x) for x in lj], rs={i: ("match" if x in lr else "error") for i, x in enumerate(lj)})),
   tf("A correct split uses the key: R1(A,B) and R2(A,C); the common attribute A is a key of both.", tb("R1(A,B)", ["A", "B"], [[1, "x"], [2, "x"]]), tb("R2(A,C)", ["A", "C"], [[1, "p"], [2, "q"]]))])],
 [EX("Test", "R(A,B,C), F: A->B ; decompose R1(AB), R2(BC)\nR1 intersect R2 = B ; B+ = B  (neither AB nor BC) => LOSSY\nDecompose R1(AB), R2(AC) : common A, A+ = AB contains R1 => LOSSLESS", None, lang="text")],
 ["Lossless: common attributes form a key of one side", "Dependency preserving: every FD checkable locally", "Spurious tuples = information loss"]))

# MVD 4NF
topics.append(T("mvd-4nf", S, "4️⃣", "Multivalued Dependencies & 4NF (Brief)",
 "When two independent multi-valued facts share a table, rows multiply.",
 [C("MVD", "X ->> Y means each X value has a set of Y values independent of the other attributes. Example: a student has several hobbies and several languages, unrelated to each other: sid ->> hobby and sid ->> lang.", None),
  C("The problem", "To store 2 hobbies and 2 languages for one student you need 2x2 = 4 rows, repeating combinations. Adding one language means adding rows for every hobby.", None),
  C("Fourth Normal Form", "BCNF plus: every non-trivial MVD X ->> Y has X as a super key. Fix by splitting each independent multi-valued fact into its own table.", None)],
 [V("table", "Splitting independent multi-valued facts", [
   tf("Student(sid, hobby, lang): hobbies and languages are independent, so every combination appears.", tb("Student", ["sid", "hobby", "lang"], [[1, "chess", "EN"], [1, "chess", "HI"], [1, "golf", "EN"], [1, "golf", "HI"]])),
   tf("4NF: two tables, 2 + 2 rows instead of 4, and no combinations to maintain.", tb("Hobby", ["sid", "hobby"], [[1, "chess"], [1, "golf"]], rs={0: "new", 1: "new"}), tb("Lang", ["sid", "lang"], [[1, "EN"], [1, "HI"]], rs={0: "new", 1: "new"}))])],
 [EX("SQL", "CREATE TABLE Hobby(sid INT, hobby TEXT, PRIMARY KEY(sid, hobby));\nCREATE TABLE Lang (sid INT, lang  TEXT, PRIMARY KEY(sid, lang));")],
 ["MVD = independent multi-valued facts", "4NF = no non-trivial MVD unless X is a super key"]))

# denormalization
topics.append(T("denormalization", S, "⚖️", "Denormalization Trade-offs",
 "Sometimes we deliberately add redundancy to make reads faster.",
 [C("What it is", "Merging tables or copying columns back to avoid joins. Typical in reporting, data warehouses and read-heavy systems.", None),
  C("Gains", "Fewer joins, faster reads, simpler queries.", None),
  C("Costs", "Redundancy returns: update anomalies, more storage, extra code or triggers to keep copies in sync, slower writes.", None),
  C("Rule of thumb", "Normalize first, measure, then denormalize only the hot paths. OLTP (many small writes) prefers normalized; OLAP (big reads) tolerates denormalized star schemas.", None)],
 [V("table", "Join vs pre-joined copy", [
   tf("Normalized: Orders and Customers. Showing the customer name needs a join.", tb("Orders", ["oid", "cid", "amt"], [[1, 7, 50], [2, 7, 20]]), tb("Customers", ["cid", "cname"], [[7, "Ann"]])),
   tf("Denormalized: cname copied into Orders. Reads are join-free.", tb("Orders", ["oid", "cid", "cname", "amt"], [[1, 7, "Ann", 50], [2, 7, "Ann", 20]], cs={(0, 2): "new", (1, 2): "new"})),
   tf("Cost: Ann renames herself; every order row must be updated or data disagrees.", tb("Orders", ["oid", "cid", "cname", "amt"], [[1, 7, "Anna", 50], [2, 7, "Ann", 20]], rs={0: "match", 1: "error"}))])],
 [EX("Read cost", "-- normalized\nSELECT o.oid, c.cname FROM Orders o JOIN Customers c USING (cid);\n-- denormalized\nSELECT oid, cname FROM Orders;", None, "Faster read, riskier writes.")],
 ["Denormalize deliberately, after measuring", "You trade write cost and consistency for read speed"]))
save("30-normalization.json", topics)
