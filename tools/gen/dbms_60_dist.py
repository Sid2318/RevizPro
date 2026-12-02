from dbms_lib import *
import inspect, itertools, hashlib, bisect, collections

topics = []
S = "Distributed & NoSQL"

def src(*fns):
    return "\n\n".join(inspect.getsource(f).rstrip() for f in fns)

# ------------------------------------------------------------ CAP
class Replica:
    def __init__(self, name): self.name = name; self.data = {"x": (0, "old")}   # key -> (version, value)
def write(replicas, reachable, key, val, mode, ver):
    """mode 'CP': need a majority; 'AP': accept on whatever is reachable"""
    if mode == "CP" and len(reachable) <= len(replicas) // 2:
        return False
    for r in reachable: r.data[key] = (ver, val)
    return True
def read(reachable, key): return max(r.data[key] for r in reachable)
def run_cap(mode):
    reps = [Replica("R1"), Replica("R2"), Replica("R3")]
    snap = lambda: [[r.name, r.data["x"][0], r.data["x"][1]] for r in reps]
    fr = [(f"[{mode}] Three replicas hold x = old (version 0). All reachable.", snap(), {})]
    fr.append((f"A network PARTITION splits {{R1}} from {{R2, R3}}. A client that can reach only R1 writes x = new.", snap(), {0: "active"}))
    ok = write(reps, reps[:1], "x", "new", mode, 1)
    if mode == "CP":
        fr.append(("CP system: R1 is in the minority (1 of 3), so it cannot get a quorum and REJECTS the write. Consistency kept; availability lost for this client.", snap(), {0: "error"}))
        got = read(reps[1:], "x")
        fr.append((f"Clients on the majority side read x = {got[1]} (version {got[0]}) and agree with everyone: consistent.", snap(), {1: "match", 2: "match"}))
    else:
        fr.append(("AP system: R1 ACCEPTS the write (stays available) even though it cannot tell the other replicas.", snap(), {0: "new"}))
        got = read(reps[1:], "x")
        fr.append((f"A client on the other side reads x = {got[1]}: STALE. Replicas disagree, so consistency is lost during the partition.", snap(), {0: "new", 1: "error", 2: "error"}))
        for r in reps[1:]: r.data["x"] = reps[0].data["x"]
        fr.append(("Partition heals: replicas exchange versions and converge (higher version wins: eventual consistency).", snap(), {0: "found", 1: "found", 2: "found"}))
    return fr, ok
cpf, okcp = run_cap("CP"); apf, okap = run_cap("AP")
assert not okcp and okap
capv = lambda title, fr: V("table", title, [tf(n, tb("replicas", ["replica", "version of x", "value of x"], rows, rs=hl)) for n, rows, hl in fr])
CAPN = [{"id": "C", "x": 320, "y": 50, "label": "Consistency", "shape": "box", "w": 150, "h": 40}, {"id": "A", "x": 130, "y": 220, "label": "Availability", "shape": "box", "w": 150, "h": 40}, {"id": "P", "x": 510, "y": 220, "label": "Partition tolerance", "shape": "box", "w": 170, "h": 40}]
CAPE = [{"from": "C", "to": "A", "label": "CA"}, {"from": "C", "to": "P", "label": "CP"}, {"from": "A", "to": "P", "label": "AP"}]
capd = V("diagram", "CAP triangle: pick two (but P is not optional on a network)", [
 {"note": "Consistency: every read sees the latest write. Availability: every request to a live node gets a (non-error) answer. Partition tolerance: the system keeps working when messages between nodes are lost.", "states": {}},
 {"note": "CA: consistent and available, but only if the network never partitions: effectively a single-node or single-datacentre database (a classic RDBMS).", "states": {"C": "found", "A": "found", "P": "dim"}, "edgeStates": {"C-A": "active"}},
 {"note": "CP: during a partition refuse some requests to stay consistent. Examples: HBase, MongoDB (default), ZooKeeper, Spanner-style systems.", "states": {"C": "found", "P": "found", "A": "dim"}, "edgeStates": {"C-P": "active"}},
 {"note": "AP: during a partition keep answering, possibly with stale data, and reconcile later. Examples: Cassandra, DynamoDB, Riak, CouchDB.", "states": {"A": "found", "P": "found", "C": "dim"}, "edgeStates": {"A-P": "active"}}], diagram=diagram(CAPN, CAPE, (640, 280)))
topics.append(T("cap-theorem", S, "🔺", "CAP Theorem & Consistency Models",
 "In a distributed database, when the network splits you must choose between consistency and availability.",
 [C("The three properties", "Consistency (linearizable: all nodes see the same, latest data), Availability (every request to a non-failed node receives a response), Partition tolerance (the system continues despite dropped or delayed messages between nodes).", None),
  C("The theorem", "A distributed system cannot guarantee all three at once. Since partitions do happen on real networks, the real choice is CP vs AP when a partition occurs. When there is no partition you can have both C and A (PACELC adds: else choose latency vs consistency).", None),
  C("CAP consistency is not ACID consistency", "In CAP, C means all replicas show the same value (linearizability). In ACID, C means constraints are preserved. Different concepts.", None),
  C("Consistency models", "Strong (linearizable): behaves like one copy. Eventual: replicas converge if writes stop. Between them: read-your-writes, monotonic reads, causal consistency. BASE (Basically Available, Soft state, Eventually consistent) is the AP counterpart of ACID.", None)],
 [capd, capv("CP behaviour during a partition", cpf), capv("AP behaviour during a partition", apf)],
 [EX("Quorum write or reject", src(write, read), [("CP write on minority side", "rejected"), ("AP write on minority side", "accepted, replicas diverge until healed")], "CP needs a majority; AP accepts anything reachable and reconciles later.", lang="python")],
 ["P is mandatory; the real trade is C vs A during a partition", "CP: reject requests; AP: serve possibly stale data", "BASE vs ACID", "PACELC: else latency vs consistency"],
 ["Saying a system is 'CA' in a distributed setting: a partition forces the choice"]))

# ------------------------------------------------------------ replication + quorum
def quorum_miss(N, W, R):
    """count how many (write set, read set) pairs fail to overlap"""
    bad = 0; tot = 0
    for ws in itertools.combinations(range(N), W):
        for rs in itertools.combinations(range(N), R):
            tot += 1
            if not set(ws) & set(rs): bad += 1
    return bad, tot
QN = 5
qf = []
vers = [1] * QN
def qa(note, states=None, ptr=None): qf.append({"note": note, "cells": [f"v{v}" for v in vers], "states": states or {}, "pointers": ptr or {}})
qa("N=5 replicas all hold version v1. Choose W=3 (write quorum) and R=3 (read quorum): R + W = 6 > N = 5.")
for i in (0, 1, 3): vers[i] = 2
qa("A write of v2 is acknowledged by replicas 0, 1 and 3 (W=3 acks, write succeeds). Replicas 2 and 4 have not received it yet (slow or down).", {"0": "new", "1": "new", "3": "new", "2": "dim", "4": "dim"})
rs_ = [1, 2, 4]
qa("A read contacts R=3 replicas: 1, 2 and 4. It sees v2, v1, v1.", {str(i): "compare" for i in rs_})
qa(f"The read returns the NEWEST version v{max(vers[i] for i in rs_)}. Because any 3-set and any 3-set out of 5 must overlap, at least one read replica has the latest write.", {"1": "found", "2": "dim", "4": "dim"})
qa("Read repair: the coordinator writes v2 back to stale replicas 2 and 4 so they converge.", {"2": "new", "4": "new"})
vers[2] = vers[4] = 2
qa("All replicas now hold v2.", {str(i): "done" for i in range(QN)})
qt = lambda n: tb("does every read quorum overlap every write quorum? (N=5)", ["W", "R", "R+W>N", "non-overlapping pairs", "of total pairs"], [[w, r, "yes" if w + r > 5 else "no", *quorum_miss(5, w, r)] for w, r in [(3, 3), (2, 2), (1, 5), (5, 1)][:n]])
qv = V("table", "Overlap check by brute force", [tf(f"W={w}, R={r}: " + ("always overlap" if w + r > 5 else "some pairs miss each other: stale reads possible") + ".", qt(i + 1)) for i, (w, r) in enumerate([(3, 3), (2, 2), (1, 5), (5, 1)])])
LAG = [("t0", "balance=100", "balance=100", "balance=100"), ("t1", "UPDATE balance=70 committed", "balance=100", "balance=100"), ("t2", "balance=70", "balance=70 (applied)", "balance=100 (lag)"), ("t3", "balance=70", "balance=70", "balance=70")]
lagv = V("table", "Leader-follower replication with lag (async)", [tf(["All three copies equal.", "Client writes to the LEADER; it commits locally and acknowledges at once (asynchronous).", "The log reaches follower 1; follower 2 is still behind: a read from follower 2 returns the OLD balance (replication lag).", "Follower 2 catches up: eventual consistency."][i], tb("replicas", ["time", "leader", "follower 1", "follower 2"], LAG[:i + 1], rs={i: "active"})) for i in range(4)])
topics.append(T("replication-quorum", S, "🪞", "Replication & Quorums",
 "Keep several copies of the data for fault tolerance and read scaling, and decide how many must agree.",
 [C("Why replicate", "Availability (survive node loss), durability, lower read latency (copy near the user) and read throughput. The cost is keeping copies consistent.", None),
  C("Leader-follower (primary-backup)", "All writes go to the leader, which ships its log to followers. Synchronous replication waits for followers (no data loss, slower); asynchronous does not (fast, but a leader crash can lose acknowledged writes and followers lag). Semi-synchronous waits for one follower.", None),
  C("Multi-leader and leaderless", "Multi-leader: several nodes accept writes, conflicts must be resolved (last-write-wins, vector clocks, CRDTs). Leaderless (Dynamo, Cassandra): the client writes to W replicas and reads from R replicas.", None),
  C("Quorum rule", "With N replicas, write to W and read from R. If R + W > N then every read set overlaps every write set, so a read sees the latest acknowledged write. Common: N=3, W=2, R=2. W=N, R=1 favours reads; W=1, R=N favours writes.", "Two committees of 3 chosen from 5 people always share a member."),
  C("Repair", "Read repair fixes stale replicas during reads; anti-entropy (Merkle trees) compares replicas in the background; hinted handoff stores writes for a down node.", None)],
 [lagv, V("array", "Quorum N=5, W=3, R=3", qf), qv],
 [EX("Quorum overlap", src(quorum_miss) + "\n\nprint(quorum_miss(5, 3, 3), quorum_miss(5, 2, 2))", [("W=3,R=3", str(quorum_miss(5, 3, 3))), ("W=2,R=2", str(quorum_miss(5, 2, 2))), ("meaning", "(non-overlapping pairs, total pairs)")], lang="python")],
 ["R + W > N guarantees reads see the newest acknowledged write", "Sync replication = safer, slower; async = faster, may lose data", "Replication lag means stale reads from followers"],
 ["Assuming a follower read is always current"]))

# ------------------------------------------------------------ sharding & consistent hashing
def h(x, mod=2 ** 32): return int(hashlib.md5(str(x).encode()).hexdigest(), 16) % mod
def mod_shard(key, n): return h(key) % n
def ring_build(nodes, vnodes=20):
    return sorted((h(f"{n}#{v}"), n) for n in nodes for v in range(vnodes))
def ring_lookup(ring, key):
    i = bisect.bisect(ring, (h(key), "")) % len(ring)
    return ring[i][1]
KEYS = [f"user{i}" for i in range(1000)]
m3 = {k: mod_shard(k, 3) for k in KEYS}; m4 = {k: mod_shard(k, 4) for k in KEYS}
moved_mod = sum(m3[k] != m4[k] for k in KEYS)
r3 = ring_build(["S0", "S1", "S2"]); r4 = ring_build(["S0", "S1", "S2", "S3"])
c3 = {k: ring_lookup(r3, k) for k in KEYS}; c4 = {k: ring_lookup(r4, k) for k in KEYS}
moved_ch = sum(c3[k] != c4[k] for k in KEYS)
cnt3 = collections.Counter(c3.values()); cnt4 = collections.Counter(c4.values())
shf = [tf("1000 keys are spread over 3 shards. We add a 4th shard. How many keys must move?", tb("keys per shard", ["scheme", "shards", "keys per shard"], [["hash mod N", 3, ", ".join(str(sum(1 for k in KEYS if m3[k] == s)) for s in range(3))]])),
       tf(f"hash(key) mod N with N=4: most keys change shard. {moved_mod} of 1000 keys move ({moved_mod/10:.0f}%).", tb("keys per shard", ["scheme", "shards", "keys per shard"], [["hash mod N", 3, ", ".join(str(sum(1 for k in KEYS if m3[k] == s)) for s in range(3))], ["hash mod N", 4, ", ".join(str(sum(1 for k in KEYS if m4[k] == s)) for s in range(4))]], rs={1: "error"}), tb("keys moved", ["scheme", "moved", "percent"], [["hash mod N", moved_mod, f"{moved_mod/10:.0f}%"]], rs={0: "error"})),
       tf(f"Consistent hashing (ring with 20 virtual nodes per shard): a new shard takes over only the ring segments next to its points. {moved_ch} of 1000 keys move ({moved_ch/10:.0f}%), close to the ideal 1/4.", tb("keys per shard", ["scheme", "shards", "keys per shard"], [["consistent", 3, ", ".join(str(cnt3[f'S{i}']) for i in range(3))], ["consistent", 4, ", ".join(str(cnt4[f'S{i}']) for i in range(4))]], rs={1: "found"}), tb("keys moved", ["scheme", "moved", "percent"], [["hash mod N", moved_mod, f"{moved_mod/10:.0f}%"], ["consistent hashing", moved_ch, f"{moved_ch/10:.0f}%"]], rs={0: "error", 1: "found"}))]
assert moved_ch < moved_mod / 2
topics.append(T("sharding", S, "🧩", "Sharding & Partitioning",
 "Split a table across machines so no single node holds or serves everything.",
 [C("Horizontal vs vertical", "Horizontal partitioning (sharding) splits ROWS across nodes by a shard key. Vertical partitioning splits COLUMNS (e.g. hot columns apart from large blobs). Replication copies the same data; sharding divides it. Real systems do both.", None),
  C("Strategies", "Range: shard by key ranges (good for range scans, risk of hot spots such as increasing timestamps). Hash: shard = hash(key) mod N (even spread, no range scans). Directory/lookup: a table maps keys to shards (flexible, extra hop). Consistent hashing: nodes and keys on a ring; a key belongs to the next node clockwise; adding a node moves only about 1/N of the keys.", "Seats on a round table: a new guest only displaces his neighbour."),
  C("Choosing a shard key", "High cardinality, even access, and the key used in most queries so a query hits one shard. A bad key (country, boolean) creates hot shards.", None),
  C("Costs", "Cross-shard joins and transactions are expensive (they need 2PC or are not supported), secondary indexes become global or per-shard, and re-sharding is operationally heavy.", None)],
 [V("table", "Adding a shard: hash mod N vs consistent hashing", shf)],
 [EX("Consistent hash ring", src(mod_shard, ring_build, ring_lookup), [("keys moved when going 3 -> 4 shards: mod N", f"{moved_mod}/1000"), ("consistent hashing", f"{moved_ch}/1000")], "md5 gives a stable hash. Virtual nodes smooth the load.", lang="python")],
 ["Sharding splits rows, replication copies rows", "Hash gives even spread, range gives scans", "Consistent hashing moves only about 1/N of the keys on resize", "Pick a shard key that spreads load and matches queries"],
 ["Plain hash mod N reshuffles most keys when N changes"]))

# ------------------------------------------------------------ 2PC
def two_pc(votes, coord_crash=False):
    """returns list of (from, to, label, states_after, note)"""
    P = list(votes); ev = []
    st = {"Coordinator": "INIT", **{p: "INIT" for p in P}}
    def add(f, t, lab, note, dashed=False, **upd):
        st.update(upd); ev.append((f, t, lab, dict(st), note, dashed))
    st["Coordinator"] = "WAIT"
    for p in P: add("Coordinator", p, "PREPARE", f"Phase 1: coordinator asks {p} to prepare (log it can commit).", Coordinator="WAIT")
    for p in P:
        if votes[p]: add(p, "Coordinator", "VOTE-YES", f"{p} force-writes <prepared> to its log and votes YES. From now it must wait for the decision: it cannot abort alone.", **{p: "READY"})
        else: add(p, "Coordinator", "VOTE-NO", f"{p} cannot commit and votes NO. It may abort right away.", **{p: "ABORT"})
    decision = "COMMIT" if all(votes.values()) else "ABORT"
    if coord_crash:
        st["Coordinator"] = "CRASHED"
        ev.append(("Coordinator", "Coordinator", "", dict(st), "The coordinator CRASHES after collecting votes but before sending the decision. Participants in READY can neither commit nor abort: they are BLOCKED holding locks until it recovers.", False))
        return ev, "BLOCKED"
    st["Coordinator"] = decision
    for p in P:
        if votes[p] or decision == "COMMIT": add("Coordinator", p, decision, f"Phase 2: coordinator logs the decision {decision} and sends it to {p}.", **{p: decision if decision == "COMMIT" else "ABORT"})
    for p in P:
        if votes[p] or decision == "COMMIT": add(p, "Coordinator", "ACK", f"{p} applies the decision, releases locks and acknowledges.", True, **{p: "COMMITTED" if decision == "COMMIT" else "ABORTED"})
    return ev, decision
def seq_visual(title, votes, crash=False):
    ev, dec = two_pc(votes, crash)
    actors = ["Coordinator"] + list(votes)
    msgs = [{"from": f, "to": t, "label": lab, "dashed": d} for f, t, lab, st, note, d in ev if lab]
    frames = [{"note": "Two-phase commit: all participants commit or all abort. The coordinator drives two phases.", "step": 0, "states": {a: "INIT" for a in actors}}]
    n = 0
    for f, t, lab, st, note, d in ev:
        if lab: n += 1
        frames.append({"note": note, "step": n, "states": dict(st)})
    return V("sequence", title, frames, actors=actors, messages=msgs), dec
sv1, d1 = seq_visual("2PC: all vote YES -> COMMIT", {"P1": True, "P2": True})
sv2, d2 = seq_visual("2PC: one votes NO -> ABORT", {"P1": True, "P2": False})
sv3, d3 = seq_visual("2PC: coordinator crash -> participants block", {"P1": True, "P2": True}, True)
assert (d1, d2, d3) == ("COMMIT", "ABORT", "BLOCKED")
topics.append(T("two-phase-commit", S, "🤝", "Distributed Commit: Two-Phase Commit",
 "How several databases agree to commit or abort one transaction together.",
 [C("The problem", "A distributed transaction touches several nodes (say two banks). Atomicity requires that either all commit or all abort, even if messages are lost or nodes crash.", None),
  C("Phase 1: prepare (voting)", "The coordinator sends PREPARE. Each participant that can commit forces a <prepared> record to its log and replies VOTE-YES (it is now in the READY state and has promised to commit if told to); otherwise it aborts and replies VOTE-NO.", None),
  C("Phase 2: decision", "If all voted YES the coordinator logs COMMIT and sends it; otherwise it logs ABORT and sends ABORT. Participants apply it and ACK. The coordinator's log write of the decision is the commit point.", None),
  C("Failures and blocking", "If a participant crashes, recovery looks at its log: prepared without decision means ask the coordinator. If the coordinator crashes after votes, READY participants block until it returns: 2PC is a blocking protocol. Three-phase commit (adds a pre-commit state) avoids blocking if there are no partitions; Paxos Commit and Raft-based systems avoid the single coordinator.", None),
  C("Cost and alternatives", "Two round trips plus forced log writes, and locks held for the whole time. Microservices often use Sagas instead: a chain of local transactions with compensating actions (eventual consistency).", None)],
 [sv1, sv2, sv3],
 [EX("Coordinator logic", '''def coordinator(participants):
    votes = [p.prepare() for p in participants]      # phase 1
    decision = 'COMMIT' if all(votes) else 'ABORT'
    log.force(decision)                              # commit point
    for p in participants:                           # phase 2
        p.finish(decision)
    return decision''', [("votes yes,yes", d1), ("votes yes,no", d2), ("coordinator crash after votes", d3)], "Message counts for n participants: 4n in the commit case (PREPARE, VOTE, DECISION, ACK).", lang="python")],
 ["All commit or all abort", "Participant that voted YES must wait for the decision", "Coordinator's logged decision is the commit point", "2PC can block; Sagas and consensus protocols are alternatives"],
 ["Participants that voted YES cannot unilaterally abort"]))

# ------------------------------------------------------------ NoSQL
def friends_of_friends(graph, who):
    seen = {who} | set(graph[who]); out = set()
    for f in graph[who]:
        for ff in graph[f]:
            if ff not in seen: out.add(ff)
    return sorted(out)
G = {"Ann": ["Bob", "Cy"], "Bob": ["Ann", "Di"], "Cy": ["Ann", "Di", "Eve"], "Di": ["Bob", "Cy"], "Eve": ["Cy"]}
fof = friends_of_friends(G, "Ann")
MODELS = [
 ("Key-value (Redis, DynamoDB): opaque value found by key. Fastest and simplest; query only by key.", tb("key -> value", ["key", "value"], [["user:1", "{\"name\":\"Ann\",\"city\":\"Pune\"}"], ["session:9f", "user:1"], ["cart:1", "[101, 205]"]])),
 ("Document (MongoDB, Couchbase): self-describing JSON documents, nested data, queries on fields, flexible schema. One document can hold what would be several joined rows.", tb("collection users", ["_id", "document"], [[1, "{name:Ann, city:Pune, orders:[{id:7,amt:50},{id:9,amt:20}]}"], [2, "{name:Bob, city:Goa}"]])),
 ("Wide-column (Cassandra, HBase): rows keyed by partition key, with sparse column families sorted by clustering key. Built for huge write-heavy, time-series data.", tb("table events (partition: sensor)", ["sensor", "ts (clustering)", "temp", "hum"], [["s1", "10:00", 21, "-"], ["s1", "10:01", 22, 40], ["s2", "10:00", 19, "-"]])),
 ("Graph (Neo4j): nodes and edges with properties; traversals such as friends-of-friends are natural and fast, where relational needs repeated self-joins.", tb("edges", ["from", "to", "type"], [[a, b, "FRIEND"] for a in ["Ann"] for b in G[a]] + [["Bob", "Di", "FRIEND"], ["Cy", "Di", "FRIEND"]]))]
nsv = V("table", "Four NoSQL data models for the same user data", [tf(n, t) for n, t in MODELS])
acidbase = V("table", "ACID vs BASE", [
 tf("ACID (relational): strong guarantees, typically one node or tightly coupled cluster.", tb("ACID", ["property", "meaning"], [["Atomicity", "all or nothing"], ["Consistency", "constraints hold"], ["Isolation", "as if serial"], ["Durability", "survives crashes"]])),
 tf("BASE (many NoSQL stores): favour availability and scale.", tb("BASE", ["property", "meaning"], [["Basically Available", "answers even during failures"], ["Soft state", "state may change without input while replicas sync"], ["Eventually consistent", "replicas converge if writes stop"]]))])
topics.append(T("nosql", S, "🧠", "NoSQL Types & When to Use Them",
 "Key-value, document, wide-column and graph stores trade SQL features for scale and flexibility.",
 [C("Why NoSQL", "Huge scale-out (shard automatically), flexible schemas, high write throughput and low latency for specific access patterns. They often relax joins, multi-row transactions and strong consistency (BASE, usually AP in CAP terms).", None),
  C("Four families", "Key-value: Redis, DynamoDB, Riak. Document: MongoDB, CouchDB. Wide-column: Cassandra, HBase, Bigtable. Graph: Neo4j, JanusGraph. Each is optimised for one query shape.", None),
  C("Data modelling differs", "Relational: normalise, then write queries. NoSQL: start from the queries and denormalise (embed or duplicate) so each query reads one place. Joins move into application code or are avoided.", None),
  C("Choosing", "SQL: structured data, ad-hoc queries, strong transactions (banking, ERP). Key-value: caches, sessions. Document: catalogues, content, evolving schemas. Wide-column: time series, logs, IoT. Graph: social networks, recommendation, fraud detection. Many real systems use several (polyglot persistence). NewSQL (Spanner, CockroachDB) tries to give SQL + ACID + scale.", None)],
 [nsv, acidbase],
 [EX("A graph query is a traversal", src(friends_of_friends) + f"\n\nG = {G}\nprint(friends_of_friends(G, 'Ann'))", [("friends of Ann", ", ".join(G["Ann"])), ("friends-of-friends of Ann (not already friends)", ", ".join(fof))], "In SQL this is a self-join of the friend table; in a graph database it is a native two-hop traversal.", lang="python"),
  EX("Same data, relational vs document", "-- relational: 2 tables + join\nSELECT u.name, o.amt FROM users u JOIN orders o ON o.uid = u.id WHERE u.id = 1;\n\n// document (MongoDB): one read, orders embedded\ndb.users.findOne({_id: 1}, {name: 1, orders: 1})", None, "Embedding speeds reads of the whole aggregate but duplicates data if orders are also needed elsewhere.", lang="text")],
 ["Four families: key-value, document, wide-column, graph", "BASE: basically available, soft state, eventually consistent", "Model data around queries; denormalise", "SQL is still right for transactional, relational workloads"],
 ["Choosing NoSQL just because it is fashionable, then needing joins and transactions"]))

save("60-distributed.json", topics)
