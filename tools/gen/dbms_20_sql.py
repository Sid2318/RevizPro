from dbms_lib import *
import sqlite3
S = "SQL"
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
CREATE TABLE person(id INT, email TEXT);
INSERT INTO person VALUES (1,'a@x'),(2,'b@x'),(3,'a@x'),(4,'c@x'),(5,'b@x'),(6,'a@x');
""")
def q(sql):
    cur = db.execute(sql)
    cols = [d[0] for d in cur.description]
    return cols, [list(r) for r in cur.fetchall()]
def qt(name, sql, **kw):
    c, r = q(sql); return tb(name, c, r, **kw)
def allrows(t): return tb(t, *q(f"select * from {t}"))
def res(sql):
    c, r = q(sql)
    if len(r) == 1 and len(c) == 1: return str(r[0][0])
    return "; ".join("(" + ", ".join(map(str, x)) + ")" for x in r)
def emp(**kw): return qt("emp", "select id,name,dept,salary,mgr,bonus from emp", **kw)
topics = []

# 1 categories
topics.append(T("sql-categories", S, "📚", "SQL Categories: DDL, DML, DCL, TCL",
 "SQL commands fall into four families depending on what they act on.",
 [C("DDL: Data Definition", "Defines structure: CREATE, ALTER, DROP, TRUNCATE, RENAME. Usually auto-commits and cannot be rolled back in many systems.", "Building and renovating the shelves."),
  C("DML: Data Manipulation", "Changes rows: INSERT, UPDATE, DELETE (and SELECT, sometimes called DQL). Can be rolled back.", "Putting books on shelves and removing them."),
  C("DCL: Data Control", "Permissions: GRANT and REVOKE.", "Handing out and taking back library cards."),
  C("TCL: Transaction Control", "COMMIT, ROLLBACK, SAVEPOINT, SET TRANSACTION. Group DML statements into one all-or-nothing unit.", None),
  C("DELETE vs TRUNCATE vs DROP", "DELETE removes chosen rows (WHERE allowed, logged, rollback possible). TRUNCATE empties the whole table fast, keeps structure. DROP removes the table itself.", None)],
 [V("table", "DELETE vs TRUNCATE vs DROP", [
   tf("Start: table Item.", tb("Item", ["id", "name"], [[1, "pen"], [2, "ink"], [3, "pad"]])),
   tf("DELETE FROM Item WHERE id=2 removes one row.", tb("Item", ["id", "name"], [[1, "pen"], [2, "ink"], [3, "pad"]], rs={1: "remove"})),
   tf("TRUNCATE TABLE Item removes ALL rows, structure remains.", tb("Item", ["id", "name"], [], )),
   tf("DROP TABLE Item: even the empty shell is gone (nothing to show).", tb("(table no longer exists)", ["-"], []))])],
 [EX("One of each", "CREATE TABLE Item(id INT PRIMARY KEY, name TEXT);  -- DDL\nINSERT INTO Item VALUES (1,'pen');            -- DML\nGRANT SELECT ON Item TO clerk;                -- DCL\nCOMMIT;                                       -- TCL")],
 ["DDL=structure, DML=data, DCL=permissions, TCL=transactions", "TRUNCATE is DDL-like and fast; DELETE is DML"]))

# 2 select where
f = []
f.append(tf("emp table. Query: SELECT name, salary FROM emp WHERE dept='Eng' AND salary>=75 ORDER BY salary DESC LIMIT 2;", emp()))
def flag(cond): return {i: ("match" if cond(r) else "dim") for i, r in enumerate(q("select id,name,dept,salary,mgr,bonus from emp")[1])}
f.append(tf("WHERE dept='Eng': keep Engineering rows.", emp(rs=flag(lambda r: r[2] == 'Eng'))))
f.append(tf("AND salary>=75: only Ann(90) and Gus(80) survive.", emp(rs=flag(lambda r: r[2] == 'Eng' and r[3] >= 75))))
f.append(tf("ORDER BY salary DESC then LIMIT 2: sorted, take the first 2.", qt("result", "select name,salary from emp where dept='Eng' and salary>=75 order by salary desc limit 2", rs={0: "new", 1: "new"})))
topics.append(T("select-where", S, "🔎", "SELECT, WHERE, ORDER BY, LIMIT",
 "The core of querying: choose columns, filter rows, sort, and cut the output.",
 [C("SELECT and FROM", "SELECT picks columns, FROM names the table. SELECT * means all columns. DISTINCT removes duplicate result rows. AS gives an alias.", None),
  C("WHERE", "Filters rows before grouping. Operators: =, <>, <, >, BETWEEN, IN, LIKE ('A%' starts with A, '_' one character), IS NULL, AND/OR/NOT.", "A sieve that keeps only matching rows."),
  C("ORDER BY and LIMIT", "ORDER BY sorts (ASC default, DESC). LIMIT n keeps the first n rows; OFFSET m skips m rows first (used for pagination). Without ORDER BY the row order is not guaranteed.", None),
  C("Pattern matching", "LIKE '%an%' contains 'an'. In standard SQL, strings are case sensitive depending on collation.", None)],
 [V("table", "Filter, sort, limit", f)],
 [EX("Run it", "SELECT name, salary\nFROM emp\nWHERE dept = 'Eng' AND salary >= 75\nORDER BY salary DESC\nLIMIT 2;", [("Result", res("select name,salary from emp where dept='Eng' and salary>=75 order by salary desc limit 2"))]),
  EX("LIKE and IN", "SELECT name FROM emp WHERE name LIKE '%y' OR dept IN ('HR','Ops');", [("Result", res("select name from emp where name like '%y' or dept in ('HR','Ops')"))])],
 ["WHERE filters rows; ORDER BY sorts; LIMIT trims", "Always add ORDER BY with LIMIT"],
 ["Using = NULL instead of IS NULL"]))

# 3 aggregates group by
gs = ["active", "found", "compare", "swap"]
depts = ["Eng", "HR", "Ops"]
e_rows = q("select id,name,dept,salary,mgr,bonus from emp")[1]
f = [tf("Query: SELECT dept, COUNT(*), AVG(salary) FROM emp GROUP BY dept HAVING COUNT(*) >= 2;", emp()),
     tf("GROUP BY dept: rows are bucketed by department (colours show buckets).", emp(rs={i: gs[depts.index(r[2])] for i, r in enumerate(e_rows)})),]
for d in depts:
    f.append(tf(f"Aggregate bucket {d}: COUNT and AVG computed per group.", qt(f"group {d}", f"select dept,count(*) cnt,avg(salary) avg_sal from emp where dept='{d}' group by dept")))
f.append(tf("All groups before HAVING.", qt("groups", "select dept,count(*) cnt,avg(salary) avg_sal from emp group by dept", rs={2: "dim"})))
f.append(tf("HAVING COUNT(*)>=2 drops group Ops (1 row). HAVING filters groups, WHERE filters rows.", qt("final", "select dept,count(*) cnt,avg(salary) avg_sal from emp group by dept having count(*)>=2", rs={0: "new", 1: "new"})))
topics.append(T("aggregates-groupby", S, "🧮", "Aggregates, GROUP BY & HAVING",
 "Summarise many rows into one value per group.",
 [C("Aggregate functions", "COUNT, SUM, AVG, MIN, MAX collapse many rows into one. They ignore NULLs, except COUNT(*), which counts rows. COUNT(col) counts non-NULL values.", None),
  C("GROUP BY", "Splits rows into groups with equal values in the listed columns and computes aggregates per group. Every selected column must be either grouped or inside an aggregate.", "Sorting laundry into piles by colour, then counting each pile."),
  C("HAVING vs WHERE", "WHERE filters individual rows BEFORE grouping and cannot use aggregates. HAVING filters whole groups AFTER aggregation.", None),
  C("Aggregates on empty or NULL data", "SUM of no rows is NULL, COUNT of no rows is 0. AVG ignores NULLs, so AVG(bonus) differs from SUM(bonus)/COUNT(*).", None)],
 [V("table", "Grouping animation", f)],
 [EX("Per department", "SELECT dept, COUNT(*) AS cnt, AVG(salary) AS avg_sal\nFROM emp\nGROUP BY dept\nHAVING COUNT(*) >= 2;", [("Result", res("select dept,count(*),avg(salary) from emp group by dept having count(*)>=2"))]),
  EX("NULL and aggregates", "SELECT COUNT(*), COUNT(bonus), SUM(bonus), AVG(bonus) FROM emp;", [("Result", res("select count(*),count(bonus),sum(bonus),avg(bonus) from emp")), ("Why", "bonus has 4 NULLs; AVG = 23/3, not 23/7")])],
 ["WHERE before groups, HAVING after", "COUNT(*) counts rows; COUNT(col) skips NULLs"],
 ["Selecting a non-grouped column in a GROUP BY query"]))

# 4 joins
def join_visual():
    S_ = q("select * from stu")[1]; C_ = q("select * from crs")[1]
    sc, cc = ["sid", "name", "cid"], ["cid", "title"]
    T1 = lambda **k: tb("stu", sc, S_, **k); T2 = lambda **k: tb("crs", cc, C_, **k)
    out = []; frames = []
    frames.append(tf("Tables Students (stu) and Courses (crs). Student Cy has no course; course C3 has no student.", T1(), T2()))
    frames.append(tf("INNER JOIN stu ON stu.cid=crs.cid. For each student row, look for matching courses.", T1(), T2()))
    res_rows = []
    for i, s in enumerate(S_):
        m = [j for j, c in enumerate(C_) if s[2] == c[0]]
        for j in m: res_rows.append([s[0], s[1], s[2], C_[j][0], C_[j][1]])
        frames.append(tf(f"Student {s[1]}: " + (f"cid {s[2]} matches course {C_[m[0]][1]}, emit a row." if m else "cid is NULL, nothing matches; row is dropped in INNER JOIN."),
                         T1(rs={i: "active"}), T2(rs={j: "match" for j in m}),
                         tb("INNER result", ["sid", "name", "stu.cid", "crs.cid", "title"], res_rows, rs={len(res_rows) - 1: "new"} if m else None)))
    frames.append(tf("Inner join done: only matching pairs (3 rows). Cy and ML vanish.", tb("INNER JOIN", ["sid", "name", "stu.cid", "crs.cid", "title"], res_rows, rs={k: "match" for k in range(len(res_rows))})))
    c, r = q("select s.sid,s.name,s.cid,c.cid,c.title from stu s left join crs c on s.cid=c.cid")
    frames.append(tf("LEFT JOIN: keep ALL students; unmatched get NULLs on the course side.", tb("LEFT JOIN", ["sid", "name", "stu.cid", "crs.cid", "title"], r, rs={i: ("mismatch" if x[3] is None else "match") for i, x in enumerate(r)})))
    c, r = q("select s.sid,s.name,s.cid,c.cid,c.title from stu s right join crs c on s.cid=c.cid")
    frames.append(tf("RIGHT JOIN: keep ALL courses; ML has no student, so student columns are NULL.", tb("RIGHT JOIN", ["sid", "name", "stu.cid", "crs.cid", "title"], r, rs={i: ("mismatch" if x[0] is None else "match") for i, x in enumerate(r)})))
    c, r = q("select s.sid,s.name,s.cid,c.cid,c.title from stu s full join crs c on s.cid=c.cid")
    frames.append(tf("FULL JOIN: union of left and right joins. Both Cy and ML appear.", tb("FULL JOIN", ["sid", "name", "stu.cid", "crs.cid", "title"], r, rs={i: ("mismatch" if (x[0] is None or x[3] is None) else "match") for i, x in enumerate(r)})))
    c, r = q("select s.name,c.title from stu s cross join crs c")
    frames.append(tf("CROSS JOIN: every student with every course = 4 x 3 = 12 rows, no ON condition.", tb("CROSS JOIN", c, r)))
    c, r = q("select a.name as emp, b.name as boss from emp a join emp b on a.mgr=b.id")
    frames.append(tf("SELF JOIN: emp joined to itself (aliases a and b) to pair each employee with their manager.", tb("emp a JOIN emp b ON a.mgr=b.id", c, r, rs={i: "match" for i in range(len(r))})))
    return V("table", "Animated joins on Students / Courses", frames)
topics.append(T("sql-joins", S, "🤝", "All JOINs",
 "Combine rows from tables by matching columns: inner, left, right, full, cross, self.",
 [C("INNER JOIN", "Returns only pairs that satisfy the ON condition. Unmatched rows on either side disappear.", "Only couples who both said yes."),
  C("LEFT / RIGHT / FULL OUTER", "LEFT keeps every left row, filling NULLs where the right has no match. RIGHT is the mirror. FULL keeps unmatched rows from both. Use LEFT JOIN ... WHERE right.key IS NULL to find rows with no match (anti join).", None),
  C("CROSS JOIN", "Cartesian product: every left row with every right row. n x m rows. Often a bug when you forget ON.", None),
  C("SELF JOIN", "A table joined with itself using aliases, e.g. employee and manager. NATURAL JOIN and USING are shortcuts for joining on same-named columns.", None)],
 [join_visual()],
 [EX("Students and their courses", "SELECT s.name, c.title\nFROM stu s\nLEFT JOIN crs c ON s.cid = c.cid;", [("Result", res("select s.name,c.title from stu s left join crs c on s.cid=c.cid"))]),
  EX("Anti join: courses nobody takes", "SELECT c.title FROM crs c\nLEFT JOIN stu s ON s.cid = c.cid\nWHERE s.sid IS NULL;", [("Result", res("select c.title from crs c left join stu s on s.cid=c.cid where s.sid is null"))]),
  EX("Self join", "SELECT a.name AS emp, b.name AS boss\nFROM emp a JOIN emp b ON a.mgr = b.id;", [("Result", res("select a.name,b.name from emp a join emp b on a.mgr=b.id"))])],
 ["INNER = matches only; OUTER keeps unmatched with NULL", "CROSS = n x m rows", "Self join needs aliases"],
 ["Filtering the right table in WHERE turns a LEFT JOIN into an inner join; put the condition in ON"]))

# 5 subqueries
topics.append(T("subqueries", S, "🪆", "Subqueries: Correlated vs Non-correlated, EXISTS, IN",
 "A query inside a query. Correlated ones re-run for every outer row.",
 [C("Non-correlated subquery", "Independent inner query that runs once and hands its result to the outer query. Example: salary > (SELECT AVG(salary) FROM emp).", "Look up the class average once, then compare everyone."),
  C("Correlated subquery", "The inner query refers to a column of the outer row, so it conceptually runs once per outer row. Example: employees earning more than the average of THEIR OWN department.", "For each student, recompute the average of their own class."),
  C("IN vs EXISTS", "IN compares to a list of values. EXISTS only checks whether the subquery returns any row and stops at the first. NOT IN misbehaves if the list contains NULL (returns no rows); NOT EXISTS is safe.", None),
  C("Where subqueries go", "WHERE/HAVING (filter), FROM (derived table, needs alias), SELECT (scalar subquery, must return one value). ANY/ALL compare to a set.", None)],
 [V("table", "Correlated subquery, row by row", (lambda: (lambda frames: frames)([
   tf("Query: employees earning more than their department average.", emp())] + [
   tf(f"Outer row {r[1]} ({r[2]}): inner query computes AVG over dept {r[2]} = {res(f'select avg(salary) from emp where dept=chr(39)||chr(39)') if False else q('select avg(salary) from emp where dept=?'.replace('?', repr(r[2])))[1][0][0]:.1f}. {'Keep' if r[3] > q('select avg(salary) from emp where dept=' + repr(r[2]))[1][0][0] else 'Drop'} (salary {r[3]}).",
      emp(rs={i: "active"}, cs={(i, 3): ("found" if r[3] > q('select avg(salary) from emp where dept=' + repr(r[2]))[1][0][0] else "error")}))
     for i, r in enumerate(e_rows)] + [
   tf("Final answer.", qt("result", "select name,dept,salary from emp e where salary > (select avg(salary) from emp where dept=e.dept)", rs={0: "new", 1: "new", 2: "new"}))]))())],
 [EX("Correlated", "SELECT name, dept, salary\nFROM emp e\nWHERE salary > (SELECT AVG(salary) FROM emp WHERE dept = e.dept);", [("Result", res("select name,dept,salary from emp e where salary > (select avg(salary) from emp where dept=e.dept)"))]),
  EX("EXISTS", "SELECT d.dname FROM dept d\nWHERE EXISTS (SELECT 1 FROM emp e WHERE e.dept = d.dname);", [("Result", res("select d.dname from dept d where exists (select 1 from emp e where e.dept=d.dname)"))]),
  EX("NOT IN trap", "-- emp.mgr contains NULL (Ann has no manager)\nSELECT name FROM emp WHERE id NOT IN (SELECT mgr FROM emp);", [("NOT IN result", res("select name from emp where id not in (select mgr from emp)") or "(no rows!)"), ("NOT EXISTS result", res("select name from emp e where not exists (select 1 from emp x where x.mgr=e.id)"))], "NOT IN returns nothing because id <> NULL is UNKNOWN. NOT EXISTS correctly finds non-managers.")],
 ["Correlated = depends on outer row, runs per row", "Use EXISTS/NOT EXISTS over IN/NOT IN when NULLs are possible"],
 ["NOT IN with a NULL in the list returns an empty result"]))

# 6 set operations
a_sql = "select name from emp where dept='Eng'"; b_sql = "select name from emp where salary>=70"
topics.append(T("set-operations", S, "🔵", "Set Operations: UNION, INTERSECT, EXCEPT",
 "Combine whole result sets vertically.",
 [C("UNION / UNION ALL", "UNION stacks two results and removes duplicates. UNION ALL keeps duplicates and is faster (no sort/hash).", None),
  C("INTERSECT", "Rows present in both results.", "Overlap of two Venn circles."),
  C("EXCEPT / MINUS", "Rows in the first result that are not in the second. Order matters.", None),
  C("Rules", "Both queries need the same number of columns with compatible types. Column names come from the first query. ORDER BY goes once at the end.", None)],
 [V("table", "A = Engineers, B = salary>=70", [
   tf("Set A (Eng) and set B (salary >= 70).", qt("A", a_sql), qt("B", b_sql)),
   tf("UNION: all names from either, no duplicates.", qt("A UNION B", a_sql + " union " + b_sql, rs={i: "new" for i in range(len(q(a_sql + " union " + b_sql)[1]))})),
   tf("INTERSECT: names in both.", qt("A INTERSECT B", a_sql + " intersect " + b_sql, rs={i: "match" for i in range(len(q(a_sql + " intersect " + b_sql)[1]))})),
   tf("EXCEPT: in A but not in B.", qt("A EXCEPT B", a_sql + " except " + b_sql, rs={i: "remove" for i in range(len(q(a_sql + " except " + b_sql)[1]))}))])],
 [EX("UNION vs UNION ALL", f"{a_sql}\nUNION ALL\n{b_sql};", [("UNION ALL count", res(f"select count(*) from ({a_sql} union all {b_sql})")), ("UNION count", res(f"select count(*) from ({a_sql} union {b_sql})"))])],
 ["UNION removes duplicates; UNION ALL does not", "Same column count and types required"]))

# 7 window functions
wq = "select name,dept,salary, row_number() over (partition by dept order by salary desc) rn, rank() over (order by salary desc) rnk, dense_rank() over (order by salary desc) drnk from emp order by salary desc, name"
c, r = q(wq)
topics.append(T("window-functions", S, "🪟", "Window Functions",
 "Compute per-row values over a window of related rows without collapsing them.",
 [C("OVER clause", "func() OVER (PARTITION BY ... ORDER BY ...) computes a value for each row using its partition. Unlike GROUP BY, all rows stay.", "Each student keeps their own row but also sees their class rank."),
  C("ROW_NUMBER, RANK, DENSE_RANK", "ROW_NUMBER gives 1,2,3 uniquely. RANK gives ties the same number then skips (1,2,2,4). DENSE_RANK does not skip (1,2,2,3).", None),
  C("Running totals and moving windows", "SUM(x) OVER (ORDER BY d) is a running total. Frame: ROWS BETWEEN 2 PRECEDING AND CURRENT ROW gives a 3-row moving average.", None),
  C("LAG / LEAD, NTILE", "LAG(x) reads the previous row's value, LEAD the next; useful for differences. NTILE(n) splits into n buckets.", None)],
 [V("table", "Rank vs dense_rank with ties", [
   tf("Salaries sorted; two people earn 70, two earn 70 in Eng. Watch rnk vs drnk.", tb("ranked", c, r, cs={(i, 4): "active" for i in range(len(r))}, )),
   tf("RANK jumps after ties; DENSE_RANK does not. ROW_NUMBER (rn) restarts per dept.", tb("ranked", c, r, cs={(i, 5): "found" for i in range(len(r))})),
   tf("Running total of salary ordered by id.", qt("running", "select id,name,salary, sum(salary) over (order by id) running from emp", cs={(i, 3): "active" for i in range(7)}))])],
 [EX("Top earner per department", "SELECT * FROM (\n  SELECT name, dept, salary,\n    ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) AS rn\n  FROM emp) t\nWHERE rn = 1;", [("Result", res("select name,dept,salary from (select name,dept,salary,row_number() over (partition by dept order by salary desc) rn from emp) where rn=1"))]),
  EX("LAG difference", "SELECT id, salary, salary - LAG(salary) OVER (ORDER BY id) AS diff FROM emp;", [("Result", res("select id,salary,salary-lag(salary) over (order by id) from emp"))])],
 ["Window functions keep all rows", "RANK skips after ties, DENSE_RANK does not", "Running total = SUM() OVER (ORDER BY ...)"],
 ["Window functions cannot be used directly in WHERE; wrap in a subquery"]))

# 8 CTE and recursive
def rec():
    frames = [tf("Org chart: emp(id,name,mgr). Goal: all reports (direct and indirect) of Ann (id 1) with level.", qt("emp", "select id,name,mgr from emp"))]
    cur = [(1, 'Ann', 0)]; allr = list(cur)
    frames.append(tf("Anchor member: start with Ann at level 0.", tb("result so far", ["id", "name", "level"], allr, rs={0: "new"})))
    lvl = 0
    while True:
        lvl += 1
        nxt = [(r[0], r[1], lvl) for r in q("select id,name,mgr from emp")[1] if r[2] in {c[0] for c in cur}]
        if not nxt: break
        allr += nxt
        frames.append(tf(f"Recursive step {lvl}: join emp to the previous level to find their direct reports.", tb("result so far", ["id", "name", "level"], allr, rs={i: "new" for i in range(len(allr) - len(nxt), len(allr))})))
        cur = nxt
    frames.append(tf("Recursive step finds no new rows: recursion stops. UNION ALL of all steps is the result.", tb("final", ["id", "name", "level"], allr, rs={i: "done" for i in range(len(allr))})))
    chk = q("with recursive t(id,name,level) as (select id,name,0 from emp where id=1 union all select e.id,e.name,t.level+1 from emp e join t on e.mgr=t.id) select * from t")[1]
    assert sorted(map(tuple, chk)) == sorted(allr), (chk, allr)
    return V("table", "Recursive CTE iterations", frames)
topics.append(T("ctes", S, "🔁", "CTEs & Recursive CTEs",
 "WITH gives a query a named temporary result; WITH RECURSIVE walks hierarchies.",
 [C("Basic CTE", "WITH name AS (SELECT ...) SELECT ... FROM name. It makes long queries readable and lets you reuse a result in the same statement.", "Naming an intermediate step on a recipe card."),
  C("Why not subqueries?", "A CTE can be referenced several times and reads top to bottom. Many systems treat it like an inline view; some materialise it.", None),
  C("Recursive CTE", "Has an anchor member (starting rows) UNION ALL a recursive member that refers to the CTE itself. It repeats until no new rows appear. Perfect for trees: org charts, categories, bill of materials.", None),
  C("Safety", "Always make sure the recursion terminates (cycles in data loop forever). Use UNION instead of UNION ALL or a depth limit.", None)],
 [rec()],
 [EX("Recursive org chart", "WITH RECURSIVE t(id, name, level) AS (\n  SELECT id, name, 0 FROM emp WHERE id = 1\n  UNION ALL\n  SELECT e.id, e.name, t.level + 1\n  FROM emp e JOIN t ON e.mgr = t.id\n)\nSELECT * FROM t;", [("Result", res("with recursive t(id,name,level) as (select id,name,0 from emp where id=1 union all select e.id,e.name,t.level+1 from emp e join t on e.mgr=t.id) select * from t"))]),
  EX("Plain CTE", "WITH avg_s AS (SELECT dept, AVG(salary) a FROM emp GROUP BY dept)\nSELECT e.name FROM emp e JOIN avg_s USING (dept) WHERE e.salary > avg_s.a;", [("Result", res("with avg_s as (select dept, avg(salary) a from emp group by dept) select e.name from emp e join avg_s using (dept) where e.salary > avg_s.a"))])],
 ["CTE = named temporary result for one statement", "Recursive CTE = anchor + recursive member"]))

# 9 views
db.execute("create view eng_view as select id,name,salary from emp where dept='Eng'")
topics.append(T("sql-views", S, "👓", "Views",
 "A saved query that behaves like a virtual table.",
 [C("What a view is", "CREATE VIEW v AS SELECT ... stores the query, not the data. Each time you read v the query runs on the base tables.", "A window onto the data, not a copy."),
  C("Why use views", "Hide columns (security), simplify complex joins, keep old table shapes (logical data independence).", None),
  C("Updatable views", "Simple views over one table without aggregates or DISTINCT can accept INSERT/UPDATE/DELETE that pass through to the base table. WITH CHECK OPTION blocks rows leaving the view.", None),
  C("Materialized views", "Store the result physically and refresh it periodically. Fast reads, stale data possible.", None)],
 [V("table", "View follows its base table", [
   tf("View eng_view = Engineers only (id, name, salary).", emp(), qt("eng_view", "select * from eng_view")),
   tf("UPDATE emp SET salary=95 WHERE id=2; the view shows it immediately since it is a query.", emp(cs={(1, 3): "new"}), tb("eng_view", ["id", "name", "salary"], [[1, "Ann", 90], [2, "Bob", 95], [3, "Cy", 70], [7, "Gus", 80]], cs={(1, 2): "new"}))])],
 [EX("Create and use", "CREATE VIEW eng_view AS\n  SELECT id, name, salary FROM emp WHERE dept = 'Eng';\nSELECT * FROM eng_view WHERE salary > 75;", [("Result", res("select * from eng_view where salary>75"))])],
 ["View = stored query, no data copy", "Materialized view stores the result"]))

# 10 indexes in SQL, with real EXPLAIN
db.execute("create table big(id int, city text)")
db.executemany("insert into big values (?,?)", [(i, f"c{i%50}") for i in range(1000)])
p1 = q("explain query plan select * from big where city='c7'")[1][0][3]
db.execute("create index idx_city on big(city)")
p2 = q("explain query plan select * from big where city='c7'")[1][0][3]
print(p1, "|", p2)
topics.append(T("sql-indexes", S, "📇", "Indexes in SQL",
 "A separate sorted structure that lets the database jump to rows instead of scanning.",
 [C("What an index does", "An index on a column stores its values in sorted order (usually a B+ tree) with pointers to rows. Lookup costs O(log n) instead of scanning all n rows.", "The index at the back of a textbook."),
  C("Creating and choosing", "CREATE INDEX idx ON t(col). Composite index (a,b) helps WHERE a=.. and WHERE a=.. AND b=.. (leftmost prefix rule) but not WHERE b=.. alone. UNIQUE index enforces uniqueness. Primary keys are indexed automatically.", None),
  C("The cost", "Indexes take space and every INSERT/UPDATE/DELETE must update them. Index columns that are filtered, joined or sorted often, with high selectivity.", None),
  C("When indexes are ignored", "Functions on the column (WHERE UPPER(name)=..), leading wildcards (LIKE '%abc'), low selectivity (gender), and tiny tables.", None)],
 [V("code", "Reading EXPLAIN before and after an index", [
   {"note": "Table big has 1000 rows. Query without an index.", "line": 1},
   {"note": "Plan: " + p1 + ". Every row is read.", "line": 2, "out": p1},
   {"note": "Create an index on city.", "line": 3},
   {"note": "Same query again.", "line": 4},
   {"note": "Plan: " + p2 + ". The B+ tree jumps straight to matching rows.", "line": 5, "out": p2}],
   code={"lang": "sql", "lines": ["SELECT * FROM big WHERE city = 'c7';", "-- EXPLAIN: full scan of big", "CREATE INDEX idx_city ON big(city);", "SELECT * FROM big WHERE city = 'c7';", "-- EXPLAIN: index search"]})],
 [EX("Composite index", "CREATE INDEX idx_dept_sal ON emp(dept, salary);\n-- uses index:     WHERE dept='Eng' AND salary>70\n-- uses index:     WHERE dept='Eng'\n-- cannot use well: WHERE salary>70", [("Rule", "Leftmost prefix")]),
  EX("Real SQLite plan output", f"-- before: {p1}\n-- after:  {p2}", None, "Produced by running EXPLAIN QUERY PLAN in the generator.")],
 ["Index = sorted pointer structure, speeds reads, slows writes", "Composite index obeys leftmost prefix"],
 ["Wrapping an indexed column in a function disables the index"]))

# 11 triggers & stored procedures (run a real trigger)
db.executescript("""
create table acct(id int, bal int); insert into acct values (1,100);
create table audit(acct int, old int, new int);
create trigger trg after update on acct begin insert into audit values (old.id, old.bal, new.bal); end;
update acct set bal=150 where id=1; update acct set bal=120 where id=1;""")
topics.append(T("triggers-procedures", S, "⚡", "Triggers & Stored Procedures",
 "Code that lives inside the database and runs on demand or automatically.",
 [C("Stored procedure", "A named block of SQL and control flow saved in the database. You CALL it with parameters. Benefits: fewer network round trips, reuse, central security. Functions are similar but return a value usable inside queries.", "A saved macro."),
  C("Trigger", "Code that fires automatically BEFORE or AFTER INSERT, UPDATE or DELETE on a table, per row or per statement. Uses OLD and NEW row values. Great for audit logs and derived values.", "A motion-sensor light."),
  C("Use with care", "Triggers are invisible to application developers, can cascade, and slow writes. Prefer constraints when they can do the job.", None),
  C("Cursors", "A cursor walks a result row by row inside procedures. It is slow compared with set-based SQL.", None)],
 [V("table", "Audit trigger firing", [
   tf("Trigger: AFTER UPDATE ON acct, insert (old, new) into audit.", tb("acct", ["id", "bal"], [[1, 100]]), tb("audit", ["acct", "old", "new"], [])),
   tf("UPDATE acct SET bal=150: row changes, trigger fires.", tb("acct", ["id", "bal"], [[1, 150]], cs={(0, 1): "new"}), tb("audit", ["acct", "old", "new"], [[1, 100, 150]], rs={0: "new"})),
   tf("Second update fires it again.", tb("acct", ["id", "bal"], [[1, 120]], cs={(0, 1): "new"}), tb("audit", ["acct", "old", "new"], q("select * from audit")[1], rs={1: "new"}))])],
 [EX("Trigger and procedure", "CREATE TRIGGER trg AFTER UPDATE ON acct\nBEGIN\n  INSERT INTO audit VALUES (OLD.id, OLD.bal, NEW.bal);\nEND;\n\n-- MySQL style procedure\nCREATE PROCEDURE raise_pay(IN p_dept VARCHAR(20), IN pct INT)\nBEGIN\n  UPDATE emp SET salary = salary * (100 + pct) / 100 WHERE dept = p_dept;\nEND;\nCALL raise_pay('Eng', 10);", [("audit rows (really executed)", res("select * from audit"))])],
 ["Triggers fire automatically on DML events", "Procedures are called explicitly"]))

# 12 NULL
n_expr = {"NULL = NULL": "select null=null", "NULL <> 1": "select null<>1", "NULL AND 0": "select null and 0", "NULL AND 1": "select null and 1", "NULL OR 1": "select null or 1", "NULL OR 0": "select null or 0", "NOT NULL": "select not null", "1+NULL": "select 1+null"}
nrows = [[k, "NULL(UNKNOWN)" if q(v)[1][0][0] is None else q(v)[1][0][0]] for k, v in n_expr.items()]
topics.append(T("null-3vl", S, "❓", "NULL Handling & Three-Valued Logic",
 "NULL means unknown, so comparisons can be TRUE, FALSE or UNKNOWN.",
 [C("What NULL is", "NULL is not zero or an empty string. It means missing or unknown. Any arithmetic or comparison with NULL gives NULL/UNKNOWN. Even NULL = NULL is UNKNOWN; use IS NULL.", "Asking 'is your unknown number equal to my unknown number?' has no answer."),
  C("Three-valued logic", "AND: FALSE wins (UNKNOWN AND FALSE = FALSE). OR: TRUE wins (UNKNOWN OR TRUE = TRUE). NOT UNKNOWN = UNKNOWN. WHERE keeps only rows where the condition is TRUE.", None),
  C("Handling tools", "IS NULL / IS NOT NULL, COALESCE(a,b,...) returns the first non-NULL, NULLIF(a,b) returns NULL if equal, IFNULL/NVL are vendor versions.", None),
  C("Where NULLs bite", "NOT IN with NULL, COUNT(col) skipping NULLs, aggregates ignoring NULLs, ORDER BY placement (NULLS FIRST/LAST), GROUP BY puts all NULLs in one group, UNIQUE allows several NULLs in most systems.", None)],
 [V("table", "WHERE only keeps TRUE", [
   tf("bonus: Bob has NULL. Query: WHERE bonus <> 5.", emp()),
   tf("Rows with NULL bonus give UNKNOWN, so they are dropped, not kept. Only rows with a real bonus not equal to 5 remain.", emp(rs={i: ("match" if (r[5] is not None and r[5] != 5) else "mismatch") for i, r in enumerate(e_rows)}, cs={(i, 5): "error" for i, r in enumerate(e_rows) if r[5] is None})),
   tf("To include NULLs ask explicitly: bonus <> 5 OR bonus IS NULL.", emp(rs={i: ("match" if (r[5] is None or r[5] != 5) else "mismatch") for i, r in enumerate(e_rows)}))]),
  V("table", "Truth table pieces (computed by SQLite)", [tf("Expressions with NULL.", tb("results", ["expression", "result"], nrows))] + [tf("Remember: FALSE beats UNKNOWN in AND; TRUE beats UNKNOWN in OR.", tb("results", ["expression", "result"], nrows, rs={2: "found", 5: "found"}))])],
 [EX("COALESCE", "SELECT name, COALESCE(bonus, 0) AS bonus FROM emp;", [("Result", res("select name,coalesce(bonus,0) from emp"))]),
  EX("WHERE with NULL", "SELECT name FROM emp WHERE bonus <> 5;\nSELECT name FROM emp WHERE bonus <> 5 OR bonus IS NULL;", [("first", res("select name from emp where bonus<>5")), ("second", res("select name from emp where bonus<>5 or bonus is null"))])],
 ["NULL = NULL is UNKNOWN; use IS NULL", "WHERE keeps only TRUE rows", "COALESCE replaces NULLs"]))

# 13 order of execution
stages = ["FROM / JOIN", "WHERE", "GROUP BY", "HAVING", "SELECT", "DISTINCT", "ORDER BY", "LIMIT"]
nds = [{"id": f"s{i}", "x": 50 + (i % 4) * 180, "y": 90 + (i // 4) * 150, "label": s, "shape": "box", "w": 130, "h": 40} for i, s in enumerate(stages)]
eds = [{"from": f"s{i}", "to": f"s{i+1}", "directed": True} for i in range(7)]
notes = ["1. FROM and JOINs build the working row set.", "2. WHERE removes rows (no aliases or aggregates yet).", "3. GROUP BY forms groups.", "4. HAVING removes groups; aggregates allowed.", "5. SELECT computes expressions and aliases. This is why WHERE cannot use a SELECT alias.", "6. DISTINCT removes duplicate rows.", "7. ORDER BY sorts; it CAN use aliases.", "8. LIMIT/OFFSET cuts the final rows."]
fr = [{"note": notes[i], "states": {**{f"s{j}": "done" for j in range(i)}, f"s{i}": "active", **{f"s{j}": "dim" for j in range(i + 1, 8)}}} for i in range(8)]
cnt = [len(q("select * from emp")[1]), len(q("select * from emp where salary>=50")[1]), len(q("select dept from emp where salary>=50 group by dept")[1]), len(q("select dept from emp where salary>=50 group by dept having count(*)>=2")[1])]
topics.append(T("order-of-execution", S, "🧭", "SQL Order of Execution",
 "The order SQL runs differs from the order you write it.",
 [C("Written vs logical order", "You write SELECT first, but logically: FROM, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY, LIMIT.", "You write the menu's headline first, but the kitchen starts with ingredients."),
  C("Consequences", "WHERE cannot use aliases defined in SELECT or aggregates. HAVING can use aggregates. ORDER BY can use aliases. Window functions run after HAVING, inside the SELECT step.", None),
  C("Row counts shrink", "Each step reduces or reshapes rows, so filter early with WHERE rather than HAVING when possible. Optimisers may reorder physically but must give the same answer.", None)],
 [V("diagram", "The logical pipeline", fr, diagram=diagram(nds, eds, (640, 300))),
  V("table", "Rows through the pipeline", [
   tf("Query: SELECT dept, COUNT(*) c FROM emp WHERE salary>=50 GROUP BY dept HAVING COUNT(*)>=2. FROM gives all 7 rows.", emp()),
   tf(f"WHERE salary>=50 keeps {cnt[1]} rows (Fay with 40 is dropped).", emp(rs={i: ("match" if r[3] >= 50 else "remove") for i, r in enumerate(e_rows)})),
   tf("GROUP BY dept then HAVING COUNT(*)>=2 leaves groups Eng and HR.", qt("result", "select dept, count(*) c from emp where salary>=50 group by dept having count(*)>=2", rs={0: "new", 1: "new"}))])],
 [EX("Alias trap", "SELECT salary*12 AS yearly FROM emp WHERE yearly > 600;  -- error: yearly not known yet\nSELECT salary*12 AS yearly FROM emp WHERE salary*12 > 600 ORDER BY yearly;  -- ok", None, "ORDER BY runs after SELECT so it can see the alias.")],
 ["FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> DISTINCT -> ORDER BY -> LIMIT", "Aliases are visible only after SELECT"]))

# 14 interview queries
iq = [
 ("1. Nth highest salary (N=2)", "SELECT DISTINCT salary FROM emp\nORDER BY salary DESC\nLIMIT 1 OFFSET 1;", "select distinct salary from emp order by salary desc limit 1 offset 1"),
 ("2. Nth highest with DENSE_RANK", "SELECT salary FROM (\n  SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) r FROM emp\n) WHERE r = 2 GROUP BY salary;", "select salary from (select salary, dense_rank() over (order by salary desc) r from emp) where r=2 group by salary"),
 ("3. Second highest without LIMIT", "SELECT MAX(salary) FROM emp\nWHERE salary < (SELECT MAX(salary) FROM emp);", "select max(salary) from emp where salary<(select max(salary) from emp)"),
 ("4. Find duplicate emails", "SELECT email, COUNT(*) FROM person\nGROUP BY email HAVING COUNT(*) > 1;", "select email,count(*) from person group by email having count(*)>1"),
 ("5. Delete duplicates, keep lowest id", "DELETE FROM person WHERE id NOT IN (\n  SELECT MIN(id) FROM person GROUP BY email);\nSELECT * FROM person;", None),
 ("6. Employees earning more than their manager", "SELECT e.name FROM emp e JOIN emp m ON e.mgr = m.id\nWHERE e.salary > m.salary;", "select e.name from emp e join emp m on e.mgr=m.id where e.salary>m.salary"),
 ("7. Department with highest average salary", "SELECT dept FROM emp GROUP BY dept\nORDER BY AVG(salary) DESC LIMIT 1;", "select dept from emp group by dept order by avg(salary) desc limit 1"),
 ("8. Departments with no employees", "SELECT d.dname FROM dept d\nLEFT JOIN emp e ON e.dept = d.dname\nWHERE e.id IS NULL;", "select d.dname from dept d left join emp e on e.dept=d.dname where e.id is null"),
 ("9. Top 2 earners per department", "SELECT dept, name, salary FROM (\n  SELECT *, ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) rn FROM emp\n) WHERE rn <= 2;", "select dept,name,salary from (select *, row_number() over (partition by dept order by salary desc) rn from emp) where rn<=2"),
 ("10. Running total of salary", "SELECT name, salary, SUM(salary) OVER (ORDER BY id) AS running FROM emp;", "select name,salary,sum(salary) over (order by id) from emp"),
 ("11. Employee count per department incl. zero", "SELECT d.dname, COUNT(e.id) FROM dept d\nLEFT JOIN emp e ON e.dept = d.dname GROUP BY d.dname;", "select d.dname,count(e.id) from dept d left join emp e on e.dept=d.dname group by d.dname"),
 ("12. Median salary", "SELECT AVG(salary) FROM (\n  SELECT salary, ROW_NUMBER() OVER (ORDER BY salary) rn, COUNT(*) OVER () c FROM emp\n) WHERE rn IN ((c+1)/2, (c+2)/2);", "select avg(salary) from (select salary, row_number() over (order by salary) rn, count(*) over () c from emp) where rn in ((c+1)/2,(c+2)/2)"),
 ("13. Pivot with CASE: headcount by dept as columns", "SELECT SUM(CASE WHEN dept='Eng' THEN 1 ELSE 0 END) AS eng,\n       SUM(CASE WHEN dept='HR'  THEN 1 ELSE 0 END) AS hr,\n       SUM(CASE WHEN dept='Ops' THEN 1 ELSE 0 END) AS ops\nFROM emp;", "select sum(case when dept='Eng' then 1 else 0 end), sum(case when dept='HR' then 1 else 0 end), sum(case when dept='Ops' then 1 else 0 end) from emp"),
 ("14. Managers (people with at least one report)", "SELECT name FROM emp e\nWHERE EXISTS (SELECT 1 FROM emp x WHERE x.mgr = e.id);", "select name from emp e where exists (select 1 from emp x where x.mgr=e.id)"),
 ("15. Employees with salary above overall average", "SELECT name, salary FROM emp\nWHERE salary > (SELECT AVG(salary) FROM emp);", "select name,salary from emp where salary>(select avg(salary) from emp)")]
exs = []
for t, s, c_ in iq:
    if c_ is None:
        db.execute("delete from person where id not in (select min(id) from person group by email)")
        r = res("select * from person")
    else:
        r = res(c_)
    exs.append(EX(t, s, [("Result (executed)", r)]))
nth = [tf("Goal: 2nd highest salary. Start with all salaries.", qt("emp salaries", "select name,salary from emp order by salary desc")),
       tf("DISTINCT collapses ties: 90, 80, 70, 60, 50, 40.", qt("distinct salaries desc", "select distinct salary from emp order by salary desc", rs={0: "active", 1: "found"})),
       tf("OFFSET 1 skips the top salary, LIMIT 1 takes the next: 80.", qt("answer", "select distinct salary from emp order by salary desc limit 1 offset 1", rs={0: "new"}))]
dupf = [tf("Find duplicate emails. Table person.", allrows("person") if False else tb("person", ["id", "email"], [[1, 'a@x'], [2, 'b@x'], [3, 'a@x'], [4, 'c@x'], [5, 'b@x'], [6, 'a@x']])),
        tf("GROUP BY email, COUNT(*): a@x=3, b@x=2, c@x=1.", tb("groups", ["email", "cnt"], [["a@x", 3], ["b@x", 2], ["c@x", 1]], rs={0: "active", 1: "active", 2: "dim"})),
        tf("HAVING COUNT(*)>1 keeps a@x and b@x.", tb("answer", ["email", "cnt"], [["a@x", 3], ["b@x", 2]], rs={0: "new", 1: "new"}))]
topics.append(T("interview-sql", S, "🎯", "15 Classic Interview SQL Queries",
 "Nth highest salary, duplicates, top-N per group and other patterns you must know.",
 [C("Pattern: ranking", "Nth highest uses LIMIT/OFFSET, a subquery on MAX, or DENSE_RANK. Top-N per group uses ROW_NUMBER with PARTITION BY.", None),
  C("Pattern: anti join", "'Without any ...' is LEFT JOIN ... IS NULL or NOT EXISTS.", None),
  C("Pattern: group and filter", "'More than one' means GROUP BY plus HAVING COUNT(*) > 1. Duplicates are found and deleted this way.", None),
  C("Pattern: self join", "Compare a row with a related row in the same table: employee vs manager.", None)],
 [V("table", "2nd highest salary", nth), V("table", "Find duplicates", dupf)],
 exs,
 ["Learn the patterns, not the queries", "Prefer DENSE_RANK for 'Nth highest' with ties"]))
save("20-sql.json", topics)
