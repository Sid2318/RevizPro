from dbms_lib import *
import itertools
S = "Fundamentals"
topics = []

# 1 DBMS vs file system
topics.append(T("dbms-vs-fs", S, "🗄️", "DBMS vs File System",
 "Why we use a database system instead of plain files: less redundancy, safe sharing, and fast queries.",
 [C("What is a DBMS", "A Database Management System is software that stores data and lets many users and programs read, change and protect it. Examples: PostgreSQL, MySQL, Oracle, SQL Server, SQLite.", "A DBMS is a librarian; a file system is a pile of loose papers."),
  C("Problems with plain files", "Files copy the same data in many places (redundancy), so copies disagree (inconsistency). Every program must parse the file format itself. There is no built-in locking, so two writers corrupt each other. No access control, no crash recovery.", None),
  C("What a DBMS adds", "Query language (SQL), integrity constraints, concurrency control, crash recovery, security and data independence. The cost: more memory, more complexity and sometimes more money.", None),
  C("Who uses it", "End users run apps, application programmers write code that calls the DBMS, and the DBA (database administrator) designs schemas, tunes indexes, manages backups and permissions.", None)],
 [V("table", "Same student stored in two files vs one table", [
   tf("File system: the student 'Ann' is copied into the Library file and the Fees file.", tb("library.txt", ["name", "city"], [["Ann", "Pune"], ["Bob", "Delhi"]]), tb("fees.txt", ["name", "city", "paid"], [["Ann", "Pune", 500], ["Bob", "Delhi", 0]])),
   tf("Ann moves to Mumbai. Only one file gets updated by the programmer.", tb("library.txt", ["name", "city"], [["Ann", "Mumbai"], ["Bob", "Delhi"]], cs={(0, 1): "new"}), tb("fees.txt", ["name", "city", "paid"], [["Ann", "Pune", 500], ["Bob", "Delhi", 0]], cs={(0, 1): "error"})),
   tf("Result: inconsistency. Ann lives in two cities at once.", tb("library.txt", ["name", "city"], [["Ann", "Mumbai"], ["Bob", "Delhi"]], rs={0: "mismatch"}), tb("fees.txt", ["name", "city", "paid"], [["Ann", "Pune", 500], ["Bob", "Delhi", 0]], rs={0: "mismatch"})),
   tf("DBMS: city is stored once in Student; Fees refers to it by id. One update is enough.", tb("Student", ["sid", "name", "city"], [[1, "Ann", "Mumbai"], [2, "Bob", "Delhi"]], rs={0: "match"}), tb("Fees", ["sid", "paid"], [[1, 500], [2, 0]]))])],
 [EX("A task that is trivial in SQL", "SELECT name FROM Student WHERE city = 'Mumbai';", [("File system", "Write a program, open file, parse each line, filter, print"), ("DBMS", "One declarative line; the engine picks the best way to run it")], "You say WHAT you want. The DBMS decides HOW.")],
 ["DBMS removes redundancy and inconsistency", "It gives concurrency, recovery, security and a query language", "Cost: complexity and overhead"],
 ["Thinking a DBMS is only storage; it also guarantees correctness"]))

# 2 three schema
topics.append(T("three-schema", S, "🏛️", "3-Schema Architecture & Data Independence",
 "External, conceptual and internal levels hide storage details from users.",
 [C("Internal level", "How data is physically stored: files, pages, indexes, compression. Only the DBMS and DBA care.", "The warehouse layout."),
  C("Conceptual level", "The logical design of the whole database: tables, columns, keys, constraints. One conceptual schema per database.", "The catalogue of everything the shop sells."),
  C("External level (views)", "Each user group sees a customised part of the data, e.g. a clerk sees Student without the fees column. Many external schemas exist.", "A shop window showing only some items."),
  C("Data independence", "Logical independence: change the conceptual schema (add a column) without breaking views or apps. Physical independence: change storage (add an index, move files) without changing the conceptual schema. Physical independence is easier to achieve.", None)],
 [V("diagram", "Three schema layers", [
   {"note": "Three levels, top to bottom.", "states": {}},
   {"note": "External level: views per user group.", "states": {"V1": "active", "V2": "active"}},
   {"note": "Mapping external/conceptual gives LOGICAL data independence.", "states": {"V1": "done", "V2": "done", "CS": "active"}, "edgeStates": {"V1-CS": "active", "V2-CS": "active"}},
   {"note": "Conceptual/internal mapping gives PHYSICAL data independence.", "states": {"CS": "done", "IS": "active"}, "edgeStates": {"CS-IS": "active"}}],
   diagram=diagram([
    {"id": "V1", "x": 160, "y": 50, "label": "View: Clerk", "shape": "box", "w": 130, "h": 40},
    {"id": "V2", "x": 480, "y": 50, "label": "View: Teacher", "shape": "box", "w": 130, "h": 40},
    {"id": "CS", "x": 320, "y": 160, "label": "Conceptual schema", "sub": ["Student, Course, Enroll"], "shape": "box", "w": 220, "h": 50},
    {"id": "IS", "x": 320, "y": 290, "label": "Internal schema", "sub": ["files, B+ trees, pages"], "shape": "box", "w": 220, "h": 50}],
    [{"from": "V1", "to": "CS", "label": "logical map"}, {"from": "V2", "to": "CS"}, {"from": "CS", "to": "IS", "label": "physical map"}]))],
 [EX("Data independence in SQL", "-- Physical independence: no query changes\nCREATE INDEX idx_name ON Student(name);\n-- Logical independence: view keeps old shape\nALTER TABLE Student ADD COLUMN email TEXT;\nCREATE VIEW ClerkView AS SELECT sid, name FROM Student;", [("Add index", "queries unchanged, only faster"), ("Add column", "ClerkView still returns sid,name")])],
 ["3 levels: external, conceptual, internal", "Logical independence: schema change without app change", "Physical independence: storage change without schema change"]))

# 3 data models
topics.append(T("data-models", S, "🧱", "Data Models",
 "A data model is the set of ideas used to describe data: structure, operations and constraints.",
 [C("Conceptual models", "High level, close to humans. The Entity-Relationship (ER) model is the classic example. Used for design on paper.", None),
  C("Logical / record-based models", "Relational (tables), hierarchical (trees), network (graphs with links), object-oriented and document. The relational model dominates because of its simple maths foundation.", "Tables are spreadsheets with rules."),
  C("Physical models", "Describe bytes on disk: file formats, B+ tree pages, record layout.", None),
  C("Schema vs instance", "Schema is the design (table names, column types) and rarely changes. Instance is the data at a moment, which changes constantly.", "Schema = blueprint; instance = the building as it stands today.")],
 [V("table", "Schema vs instance", [
   tf("Schema: Student(sid INT, name TEXT, cgpa REAL). Just the header.", tb("Student", ["sid", "name", "cgpa"], []), ),
   tf("Instance at 9am: two rows.", tb("Student", ["sid", "name", "cgpa"], [[1, "Ann", 8.5], [2, "Bob", 7.9]], rs={0: "new", 1: "new"})),
   tf("Instance at 10am: another row. Schema did not change.", tb("Student", ["sid", "name", "cgpa"], [[1, "Ann", 8.5], [2, "Bob", 7.9], [3, "Cy", 9.1]], rs={2: "new"}))])],
 [EX("Same fact in three models", "-- Relational\nStudent(1, 'Ann')\n-- Document (JSON)\n{ \"sid\": 1, \"name\": \"Ann\" }\n-- Graph\n(:Student {sid:1, name:'Ann'})", None, "The data is the same; the model changes how you query it.", lang="text")],
 ["Schema = structure, instance = current data", "Relational model is the most widely used", "ER model is for design; relational is for implementation"]))

# 4 ER model w/ diagram animation
er_nodes = [
 {"id": "Student", "x": 110, "y": 180, "label": "Student", "shape": "box", "w": 100, "h": 40},
 {"id": "sid", "x": 50, "y": 70, "label": "sid", "shape": "circle"},
 {"id": "sname", "x": 140, "y": 60, "label": "name", "shape": "circle"},
 {"id": "Enrolls", "x": 320, "y": 180, "label": "Enrolls", "sub": ["M : N"], "shape": "box", "w": 100, "h": 40},
 {"id": "grade", "x": 320, "y": 70, "label": "grade", "shape": "circle"},
 {"id": "Course", "x": 530, "y": 180, "label": "Course", "shape": "box", "w": 100, "h": 40},
 {"id": "cid", "x": 480, "y": 60, "label": "cid", "shape": "circle"},
 {"id": "title", "x": 580, "y": 70, "label": "title", "shape": "circle"}]
er_edges = [{"from": "Student", "to": "sid"}, {"from": "Student", "to": "sname"}, {"from": "Student", "to": "Enrolls", "label": "M"},
 {"from": "Enrolls", "to": "Course", "label": "N"}, {"from": "Enrolls", "to": "grade"}, {"from": "Course", "to": "cid"}, {"from": "Course", "to": "title"}]
order = [(["Student"], "Step 1: entity Student (a real-world thing we store)."),
 (["sid", "sname"], "Step 2: attributes. sid is the key attribute (underlined in ER notation)."),
 (["Course", "cid", "title"], "Step 3: second entity Course with its attributes."),
 (["Enrolls"], "Step 4: relationship Enrolls connects Student and Course."),
 (["grade"], "Step 5: grade belongs to the relationship itself, not to Student or Course alone."),]
fr = []
built = set()
for ns, note in order:
    built |= set(ns)
    st = {n["id"]: ("new" if n["id"] in ns else "done") if n["id"] in built else "dim" for n in er_nodes}
    es = {}
    for e in er_edges:
        if e["from"] in built and e["to"] in built: es[f'{e["from"]}-{e["to"]}'] = "done"
    fr.append({"note": note, "states": st, "edgeStates": es})
fr.append({"note": "Cardinality: one student takes many courses and one course has many students, so M:N.", "states": {n["id"]: "done" for n in er_nodes}, "edgeStates": {"Student-Enrolls": "active", "Enrolls-Course": "active"}})
topics.append(T("er-model", S, "🧩", "ER Model: Entities, Attributes, Relationships",
 "Draw the real world as entities, attributes and relationships before creating tables.",
 [C("Entity and entity set", "An entity is a distinguishable thing (one student). An entity set is the collection of all such things (all students). Drawn as a rectangle.", "Entity = one row's worth of real-world thing."),
  C("Attributes", "Properties of an entity. Types: simple vs composite (name = first+last), single-valued vs multi-valued (phones), derived (age from birthdate), and key attribute (unique identifier).", None),
  C("Relationships and cardinality", "A relationship links entities (Student Enrolls Course). Cardinality ratio: 1:1, 1:N, M:N. Participation is total (every entity must take part, double line) or partial.", "Marriage is 1:1; a mother has many children is 1:N; students and courses is M:N."),
  C("Degree", "Number of entity sets in a relationship: binary (2) is common, ternary (3) exists, unary (recursive, Employee manages Employee).", None)],
 [V("diagram", "Building an ER diagram step by step", fr, diagram=diagram(er_nodes, er_edges))],
 [EX("Reading an ER diagram", "Student(sid, name)  --M--<Enrolls(grade)>--N--  Course(cid, title)", [("Entity sets", "Student, Course"), ("Key attributes", "sid, cid"), ("Relationship", "Enrolls, M:N, attribute grade"), ("Business rule", "A student can take many courses; a course has many students")], lang="text")],
 ["Entities become tables, attributes become columns", "Cardinality tells you where to put foreign keys", "Relationship can have its own attributes"],
 ["Putting grade inside Student or Course; it depends on the pair"]))

# 5 weak entity + generalization
topics.append(T("er-weak-generalization", S, "🪆", "Weak Entities & Generalization",
 "Advanced ER ideas: entities that depend on another, and is-a hierarchies.",
 [C("Weak entity", "A weak entity has no key of its own. It is identified by the key of an owner (strong) entity plus its own partial key (discriminator). Drawn with a double rectangle. Example: Dependent of Employee, identified by (emp_id, dep_name).", "A room number only makes sense inside a hotel."),
  C("Identifying relationship", "The relationship connecting the weak entity to its owner has total participation of the weak entity. Delete the owner and its weak entities go too.", None),
  C("Generalization and specialization", "Generalization: combine entity sets with common attributes into a superclass (Car + Truck -> Vehicle). Specialization is the reverse: split Employee into Engineer and Manager. Subclasses inherit attributes. The link is called is-a.", "Bottom-up merge vs top-down split."),
  C("Constraints on hierarchies", "Disjoint (a person is only one subtype) vs overlapping. Total (every superclass entity must be in a subtype) vs partial.", None)],
 [V("diagram", "Employee, weak Dependent and an is-a hierarchy", [
   {"note": "Strong entity Employee with key emp_id.", "states": {"Employee": "active", "Dependent": "dim", "Engineer": "dim", "Manager": "dim"}},
   {"note": "Weak entity Dependent: needs emp_id plus dep_name to be unique.", "states": {"Employee": "done", "Dependent": "new"}, "edgeStates": {"Employee-Dependent": "active"}},
   {"note": "Specialization: Engineer and Manager are-a Employee, inheriting its attributes.", "states": {"Employee": "done", "Dependent": "done", "Engineer": "new", "Manager": "new"}, "edgeStates": {"Employee-Engineer": "active", "Employee-Manager": "active"}}],
   diagram=diagram([
    {"id": "Employee", "x": 320, "y": 70, "label": "Employee", "sub": ["emp_id (key)", "name"], "shape": "box", "w": 140, "h": 40},
    {"id": "Dependent", "x": 110, "y": 250, "label": "Dependent (weak)", "sub": ["dep_name (partial key)", "age"], "shape": "box", "w": 170, "h": 40},
    {"id": "Engineer", "x": 360, "y": 260, "label": "Engineer", "sub": ["branch"], "shape": "box", "w": 110, "h": 40},
    {"id": "Manager", "x": 540, "y": 260, "label": "Manager", "sub": ["bonus"], "shape": "box", "w": 110, "h": 40}],
    [{"from": "Employee", "to": "Dependent", "label": "has (identifying)"}, {"from": "Employee", "to": "Engineer", "label": "is-a", "directed": True}, {"from": "Employee", "to": "Manager", "directed": True}]))],
 [EX("Weak entity table", "CREATE TABLE Dependent (\n  emp_id INT REFERENCES Employee(emp_id) ON DELETE CASCADE,\n  dep_name TEXT,\n  age INT,\n  PRIMARY KEY (emp_id, dep_name)\n);", [("PK", "(emp_id, dep_name) = owner key + partial key"), ("Delete employee 7", "all dependents of 7 vanish via CASCADE")])],
 ["Weak entity key = owner key + partial key", "Double rectangle / double diamond in notation", "is-a hierarchies: disjoint or overlapping, total or partial"]))

# 6 ER to relational
topics.append(T("er-to-relational", S, "🔁", "ER to Relational Mapping",
 "Rules to turn an ER diagram into CREATE TABLE statements.",
 [C("Entities", "Each strong entity becomes a table. Simple attributes become columns. Key attribute becomes primary key. Composite attributes are flattened; multi-valued attributes get their own table (owner key + value).", None),
  C("Relationships by cardinality", "1:1 and 1:N: add a foreign key on the N side (or either side for 1:1). M:N: create a new table whose primary key is the combination of both foreign keys, plus relationship attributes.", "M:N is a 'guest list' table recording who comes with whom."),
  C("Weak entities and hierarchies", "Weak entity table includes the owner's key as foreign key and part of its PK. For is-a: one table per class with the superclass key as FK, or a single table with a type column.", None),
  C("Count the tables", "GATE favourite: with entities E1, E2 and M:N relationship you get 3 tables; with 1:N you get 2 (merge relationship into N side).", None)],
 [V("table", "Mapping Student M:N Course to tables", [
   tf("ER: Student(sid,name), Course(cid,title), Enrolls(grade) is M:N.", tb("Student", ["sid", "name"], [[1, "Ann"], [2, "Bob"]]), tb("Course", ["cid", "title"], [["C1", "DB"], ["C2", "OS"]])),
   tf("M:N becomes a new table Enroll with a foreign key to each side.", tb("Student", ["sid", "name"], [[1, "Ann"], [2, "Bob"]]), tb("Course", ["cid", "title"], [["C1", "DB"], ["C2", "OS"]]), tb("Enroll", ["sid (FK)", "cid (FK)", "grade"], [[1, "C1", "A"], [1, "C2", "B"], [2, "C1", "A"]], rs={0: "new", 1: "new", 2: "new"})),
   tf("Primary key of Enroll is (sid, cid). Ann appears twice, DB appears twice: that is the many-to-many.", tb("Enroll", ["sid (FK)", "cid (FK)", "grade"], [[1, "C1", "A"], [1, "C2", "B"], [2, "C1", "A"]], rs={0: "match", 1: "match"}, cs={(0, 0): "active", (0, 1): "active", (1, 0): "active", (1, 1): "active"}))]),
  V("table", "1:N: Department has many Employees", [
   tf("Department 1:N Employee. No new table; foreign key goes on the N side.", tb("Department", ["did", "dname"], [[10, "CS"], [20, "EE"]]), tb("Employee", ["eid", "name", "did (FK)"], [[1, "Ann", 10], [2, "Bob", 10], [3, "Cy", 20]], cs={(0, 2): "active", (1, 2): "active", (2, 2): "active"})),
   tf("Many employees share did=10 (the 'many' side), each employee has exactly one department.", tb("Department", ["did", "dname"], [[10, "CS"], [20, "EE"]], rs={0: "match"}), tb("Employee", ["eid", "name", "did (FK)"], [[1, "Ann", 10], [2, "Bob", 10], [3, "Cy", 20]], rs={0: "match", 1: "match"}))])],
 [EX("SQL for M:N mapping", "CREATE TABLE Enroll (\n  sid INT REFERENCES Student(sid),\n  cid TEXT REFERENCES Course(cid),\n  grade CHAR(1),\n  PRIMARY KEY (sid, cid)\n);", None, "Minimum tables for 3 entities with two M:N relationships: 5.")],
 ["Entity -> table", "1:N -> FK on N side; M:N -> new table", "Multi-valued attribute -> separate table"],
 ["Forgetting that M:N needs its own table"]))

# 7 keys: compute super keys
R = ["sid", "email", "name", "phone"]
rows = [[1, "a@x.com", "Ann", 111], [2, "b@x.com", "Bob", 111], [3, "c@x.com", "Ann", 222]]
def distinct(cols):
    idx = [R.index(c) for c in cols]
    return len({tuple(r[i] for i in idx) for r in rows}) == len(rows)
sk = []
for n in range(1, 5):
    for comb in itertools.combinations(R, n):
        if distinct(comb): sk.append(comb)
ck = [k for k in sk if not any(set(o) < set(k) for o in sk)]
print("super", sk, "cand", ck)
kf = [tf("Table Student. Which column sets can identify a row uniquely?", tb("Student", R, rows)),
      tf("name alone fails: Ann appears twice.", tb("Student", R, rows, rs={0: "error", 2: "error"}, cs={(0, 2): "error", (2, 2): "error"})),
      tf("phone alone fails: 111 appears twice.", tb("Student", R, rows, rs={0: "error", 1: "error"}, cs={(0, 3): "error", (1, 3): "error"})),
      tf("sid is unique, so sid is a candidate key.", tb("Student", R, rows, cs={(i, 0): "found" for i in range(3)})),
      tf("email is unique too: a second candidate key.", tb("Student", R, rows, cs={(i, 1): "found" for i in range(3)})),
      tf("We pick sid as PRIMARY KEY; email stays an alternate key.", tb("Student", R, rows, cs={(i, 0): "match" for i in range(3)})),
      tf("Super keys = any superset of a candidate key, e.g. (sid,name), (email,phone), (sid,email,name,phone).", tb("Student", R, rows, cs={(i, j): "active" for i in range(3) for j in (0, 2)}))]
topics.append(T("relational-keys", S, "🔑", "Relational Model & Keys",
 "A relation is a table; keys decide which column sets identify a row.",
 [C("Relation terms", "Relation = table, tuple = row, attribute = column, domain = allowed values, degree = number of columns, cardinality = number of rows. A relation is a set: no duplicate rows, row order is irrelevant.", None),
  C("Super key and candidate key", "A super key is any set of attributes that is unique per row. A candidate key is a minimal super key: remove any attribute and it stops being unique. A table may have several.", "Super key: a full address. Candidate key: just the shortest address that still finds the house."),
  C("Primary, alternate, foreign", "Primary key: the candidate key chosen as main id (no NULL). Alternate keys: the other candidates. Foreign key: columns that must match a primary/candidate key of another table; can be NULL and can repeat.", None),
  C("Composite key", "A key made of more than one attribute, like (sid, cid) in Enroll. Counting super keys: with n attributes and one single-attribute candidate key, there are 2^(n-1) super keys.", None)],
 [V("table", "Finding keys by inspection", kf)],
 [EX("Keys computed by code", f"# attributes {R}\n# candidate keys found: {ck}\n# number of super keys: {len(sk)}", [("Candidate keys", str(ck)), ("Super keys", f"{len(sk)} total")], "Run by dbms_10_basics.py: brute force over every column subset.", lang="python")],
 ["Candidate key = minimal super key", "Primary key = chosen candidate, never NULL", "Foreign key links tables and may be NULL"],
 ["Calling a super key a candidate key; candidate keys must be minimal"]))

# 8 integrity constraints
topics.append(T("integrity-constraints", S, "🛡️", "Integrity Constraints",
 "Rules the DBMS enforces so that bad data cannot enter.",
 [C("Domain and NOT NULL", "Each value must come from its type: age INT, grade in ('A','B','C'). NOT NULL forbids missing values. CHECK adds custom conditions, e.g. CHECK (age >= 0).", None),
  C("Entity integrity", "The primary key can never be NULL and must be unique, so every row is identifiable.", None),
  C("Referential integrity", "A foreign key value must either be NULL or exist in the parent table. Otherwise you get orphan rows.", "You cannot enrol in a course that does not exist."),
  C("Referential actions", "When a parent row is deleted or updated: RESTRICT/NO ACTION (block), CASCADE (propagate), SET NULL, SET DEFAULT.", None)],
 [V("table", "Referential integrity in action", [
   tf("Parent Course, child Enroll.", tb("Course", ["cid", "title"], [["C1", "DB"], ["C2", "OS"]]), tb("Enroll", ["sid", "cid"], [[1, "C1"], [2, "C2"]])),
   tf("INSERT Enroll(3,'C9') but C9 does not exist: rejected.", tb("Course", ["cid", "title"], [["C1", "DB"], ["C2", "OS"]]), tb("Enroll", ["sid", "cid"], [[1, "C1"], [2, "C2"], [3, "C9"]], rs={2: "error"})),
   tf("DELETE Course C2 with ON DELETE CASCADE removes dependent Enroll row.", tb("Course", ["cid", "title"], [["C1", "DB"], ["C2", "OS"]], rs={1: "remove"}), tb("Enroll", ["sid", "cid"], [[1, "C1"], [2, "C2"]], rs={1: "remove"})),
   tf("After cascade, both tables are consistent.", tb("Course", ["cid", "title"], [["C1", "DB"]]), tb("Enroll", ["sid", "cid"], [[1, "C1"]]))])],
 [EX("Constraints in DDL", "CREATE TABLE Enroll (\n  sid INT NOT NULL,\n  cid TEXT NOT NULL,\n  grade CHAR(1) CHECK (grade IN ('A','B','C','F')),\n  PRIMARY KEY (sid, cid),\n  FOREIGN KEY (cid) REFERENCES Course(cid)\n    ON DELETE CASCADE ON UPDATE CASCADE\n);")],
 ["Entity integrity: PK not NULL", "Referential integrity: FK matches a parent or is NULL", "CASCADE/SET NULL/RESTRICT define delete behaviour"]))

# 9 relational algebra computed
St = [(1, "Ann", "CS"), (2, "Bob", "EE"), (3, "Cy", "CS")]
St2 = [(3, "Cy", "CS"), (4, "Di", "ME")]
Cr = [("C1", "DB"), ("C2", "OS")]
En = [(1, "C1"), (1, "C2"), (2, "C1"), (3, "C1"), (3, "C2")]
sel = [r for r in St if r[2] == "CS"]
prj = sorted({r[2] for r in St})
uni = sorted(set(St) | set(St2))
jn = [(s[0], s[1], s[2], e[1]) for s in St for e in En if s[0] == e[0]]
# division: students who took ALL courses
divr = [s for s in {e[0] for e in En} if all((s, c[0]) in En for c in Cr)]
print("div", divr)
nm = {s[0]: s[1] for s in St}
ra = [
 tf("Relation Student.", tb("Student", ["sid", "name", "dept"], St)),
 tf("SELECT sigma dept='CS'(Student): keep rows that satisfy the condition.", tb("Student", ["sid", "name", "dept"], St, rs={i: "match" for i, r in enumerate(St) if r[2] == "CS"}, cs={(i, 2): "found" for i, r in enumerate(St) if r[2] == "CS"})),
 tf("Result of the selection.", tb("sigma dept='CS'(Student)", ["sid", "name", "dept"], sel, rs={i: "new" for i in range(len(sel))})),
 tf("PROJECT pi dept(Student): keep columns, drop duplicate rows.", tb("Student", ["sid", "name", "dept"], St, cs={(i, 2): "active" for i in range(3)})),
 tf("Result: duplicates removed (CS appears once).", tb("pi dept(Student)", ["dept"], [[d] for d in prj], rs={i: "new" for i in range(len(prj))})),
 tf("UNION Student and Student2 (same columns); duplicates merge.", tb("Student", ["sid", "name", "dept"], St, rs={2: "compare"}), tb("Student2", ["sid", "name", "dept"], St2, rs={0: "compare"})),
 tf("Union result: 4 distinct rows.", tb("Student U Student2", ["sid", "name", "dept"], uni, rs={i: "new" for i in range(len(uni))})),
 tf("NATURAL JOIN Student with Enroll on sid: pair rows with equal sid.", tb("Student", ["sid", "name", "dept"], St), tb("Enroll", ["sid", "cid"], En)),
 tf("Join result: one row per matching pair (5 rows).", tb("Student join Enroll", ["sid", "name", "dept", "cid"], jn, rs={i: "match" for i in range(len(jn))})),
 tf("DIVISION Enroll / pi cid(Course): who took ALL courses? Check each student.", tb("Enroll", ["sid", "cid"], En), tb("Course cids", ["cid"], [[c[0]] for c in Cr])),
 tf("Ann (1) has C1 and C2: qualifies. Bob (2) lacks C2. Cy (3) has both.", tb("Enroll", ["sid", "cid"], En, rs={0: "found", 1: "found", 2: "error", 3: "found", 4: "found"}), tb("Course cids", ["cid"], [[c[0]] for c in Cr])),
 tf("Division result: students 1 and 3.", tb("Enroll / Course", ["sid"], [[s] for s in sorted(divr)], rs={0: "new", 1: "new"}))]
topics.append(T("relational-algebra", S, "➗", "Relational Algebra",
 "Procedural operators on tables: select, project, union, join, division.",
 [C("Basic operators", "Select (sigma) filters rows. Project (pi) keeps columns and removes duplicates. Union, intersection and difference need the same columns. Cartesian product pairs every row with every row. Rename (rho) renames.", "Select = pick rows with a highlighter; project = pick columns."),
  C("Joins", "Theta join = product followed by a select. Equi-join uses equality. Natural join equates same-named columns and keeps one copy. Outer joins keep unmatched rows with NULLs.", None),
  C("Division", "R / S gives the values in R that are paired with EVERY row of S. Typical question: students who enrolled in all courses. Formula: pi_A(R) - pi_A((pi_A(R) x S) - R).", "Find the person who attended every meeting."),
  C("Six fundamental operators", "Select, project, union, set difference, Cartesian product, rename. Everything else (join, intersection, division) can be built from them.", None)],
 [V("table", "Select, project, union, join, division on real data", ra)],
 [EX("Algebra to SQL", "-- sigma dept='CS' (Student)\nSELECT * FROM Student WHERE dept='CS';\n-- pi dept (Student)\nSELECT DISTINCT dept FROM Student;\n-- Division: students who took all courses\nSELECT sid FROM Enroll\nGROUP BY sid\nHAVING COUNT(DISTINCT cid) = (SELECT COUNT(*) FROM Course);", [("Result of division", "sid in " + str(sorted(divr)) + " ("+", ".join(nm[s] for s in sorted(divr))+")")])],
 ["Project removes duplicates in pure algebra", "Join = product + select", "Division answers 'for all' questions"],
 ["Union needs union-compatible relations (same arity and domains)"]))

# 10 relational calculus
topics.append(T("relational-calculus", S, "∀", "Relational Calculus (Brief)",
 "A declarative alternative to algebra: describe what you want using logic.",
 [C("Tuple relational calculus (TRC)", "Form: { t | P(t) } = all tuples t for which predicate P is true. Example: { t | t in Student AND t.dept = 'CS' }.", "Algebra is a recipe; calculus is the photo of the dish."),
  C("Quantifiers", "Exists (there is some tuple) and For all. 'Students who took some course': { s | s in Student AND EXISTS e in Enroll (e.sid = s.sid) }.", None),
  C("Domain relational calculus (DRC)", "Variables range over column values instead of whole tuples: { <n> | EXISTS s, d (<s,n,d> in Student AND d='CS') }. QBE is based on DRC.", None),
  C("Safety and power", "Safe expressions return finite results. Safe TRC, safe DRC and relational algebra have equal expressive power (Codd's theorem). SQL is mostly TRC flavoured.", None)],
 [V("table", "TRC as filtering", [
   tf("{ t | t in Student AND t.dept = 'CS' }: test the predicate on each tuple.", tb("Student", ["sid", "name", "dept"], St)),
   tf("Tuples 1 and 3 make the predicate true.", tb("Student", ["sid", "name", "dept"], St, rs={0: "match", 1: "mismatch", 2: "match"}))])],
 [EX("TRC to SQL", "-- { s.name | s in Student AND EXISTS e in Enroll (e.sid = s.sid) }\nSELECT s.name FROM Student s\nWHERE EXISTS (SELECT 1 FROM Enroll e WHERE e.sid = s.sid);")],
 ["Calculus says WHAT; algebra says HOW", "Safe calculus = relational algebra in power", "SQL borrows from both"]))
save("10-basics.json", topics)
