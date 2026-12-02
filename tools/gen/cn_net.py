"""Subnetting, Dijkstra, Distance Vector generators."""
from cn_lib import *
import ipaddress, heapq

def b8(x): return [int(c) for c in format(x, "08b")]

def subnet_visual(ip="192.168.10.77", pl=26):
    net = ipaddress.ip_network("%s/%d" % (ip, pl), strict=False)
    o = [int(x) for x in ip.split(".")]
    mask = [int(x) for x in str(net.netmask).split(".")]
    k = pl // 8                       # octet index holding the boundary
    if pl % 8 == 0: raise ValueError("pick a non-octet prefix")
    a, m = o[k], mask[k]
    n_ = a & m; bc = n_ | (~m & 255)
    prefix = ".".join(map(str, o[:k]))
    rl = ["IP octet %d" % (k + 1), "Mask octet %d" % (k + 1), "IP AND mask", "NOT mask", "Network OR NOT mask"]
    cl = ["128", "64", "32", "16", "8", "4", "2", "1"]
    hb = 8 - (pl - 8 * k)             # host bits within this octet
    G = lambda rows: [list(r) for r in rows]
    blank = [""] * 8
    hostst = lambda r: {"%d,%d" % (r, c): "window" for c in range(8 - hb, 8)}
    frames = []
    frames.append({"grid": [b8(a), blank, blank, blank, blank], "states": {}, "note": "Task: subnet info for %s/%d. /%d means the first %d bits are the network part. Octets 1-%d are fully network; octet %d is the one that splits, so we work in binary on it (value %d)." % (ip, pl, pl, pl, k, k + 1, a), "vars": {"address": ip, "prefix": "/%d" % pl}})
    frames.append({"grid": [b8(a), b8(m), blank, blank, blank], "states": {"1,%d" % c: "active" for c in range(8 - hb)}, "note": "Mask /%d: the first %d bits are 1s. In octet %d that is %d ones then %d zeros = %d. Full mask %s." % (pl, pl, k + 1, 8 - hb, hb, m, net.netmask), "vars": {"mask": str(net.netmask)}})
    frames.append({"grid": [b8(a), b8(m), b8(n_), blank, blank], "states": {**hostst(0), "2,0": "new"} if False else {"2,%d" % c: "new" for c in range(8)}, "note": "Network address = IP AND mask (bit by bit). Host bits are forced to 0: %d AND %d = %d." % (a, m, n_)})
    frames.append({"grid": [b8(a), b8(m), b8(n_), b8(~m & 255), blank], "states": hostst(3), "note": "NOT mask (wildcard) has 1s only in the %d host bits = %d." % (hb, ~m & 255)})
    frames.append({"grid": [b8(a), b8(m), b8(n_), b8(~m & 255), b8(bc)], "states": {"4,%d" % c: "new" for c in range(8)}, "note": "Broadcast = network OR NOT mask: all host bits set to 1 = %d." % bc})
    h = 2 ** (32 - pl) - 2
    assert str(net.network_address) == prefix + "." + str(n_) + ".0" * (3 - k) if k else True
    full = lambda v: ".".join(map(str, o[:k] + [v] + [0] * (3 - k)))
    fullb = lambda v: ".".join(map(str, o[:k] + [v] + [255] * (3 - k)))
    assert full(n_) == str(net.network_address) and fullb(bc) == str(net.broadcast_address), (full(n_), net)
    frames.append({"grid": [b8(a), b8(m), b8(n_), b8(~m & 255), b8(bc)], "states": {"2,%d" % c: "found" for c in range(8)} | {"4,%d" % c: "found" for c in range(8)},
                   "note": "Result: network %s, broadcast %s, first host %s, last host %s. Host bits = 32-%d = %d, usable hosts = 2^%d - 2 = %d." % (net.network_address, net.broadcast_address, net.network_address + 1, net.broadcast_address - 1, pl, 32 - pl, 32 - pl, h),
                   "vars": {"network": str(net.network_address), "broadcast": str(net.broadcast_address), "first": str(net.network_address + 1), "last": str(net.broadcast_address - 1), "hosts": h}})
    return grid("Subnet calculation for %s/%d in binary" % (ip, pl), frames, rl, cl), net, h

def split_visual(base="192.168.1.0/24", newpl=26):
    net = ipaddress.ip_network(base)
    subs = list(net.subnets(new_prefix=newpl))
    cols = ["Subnet", "Network", "Host range", "Broadcast"]
    rows = [[str(i + 1), str(s.network_address) + "/" + str(newpl), "%s - %s" % (s.network_address + 1, s.broadcast_address - 1), str(s.broadcast_address)] for i, s in enumerate(subs)]
    frames = [("Split %s into equal subnets. Borrow bits from the host part: /%d to /%d borrows %d bits, giving 2^%d = %d subnets, each with 2^%d - 2 = %d hosts. Block size = %d." % (base, net.prefixlen, newpl, newpl - net.prefixlen, newpl - net.prefixlen, len(subs), 32 - newpl, 2 ** (32 - newpl) - 2, 2 ** (32 - newpl)), [tbl("Subnets", cols, [])])]
    for i in range(len(subs)):
        frames.append(("Subnet %d starts at previous broadcast + 1. Network %s, broadcast %s." % (i + 1, rows[i][1], rows[i][3]), [tbl("Subnets", cols, rows[:i + 1], {i: "new"})]))
    return table("Splitting %s into /%d subnets" % (base, newpl), frames), subs

def vlsm():
    base = ipaddress.ip_network("192.168.5.0/24")
    needs = [("LAN A", 100), ("LAN B", 50), ("LAN C", 20), ("WAN link", 2)]
    cur = int(base.network_address); out = []
    for name, h in needs:
        bits = 1
        while 2 ** bits - 2 < h: bits += 1
        pl = 32 - bits
        n = ipaddress.ip_network((cur, pl))
        out.append((name, h, n))
        cur = int(n.broadcast_address) + 1
    return out

def dijkstra_visual():
    nodes_xy = {"A": (70, 180), "B": (190, 70), "C": (230, 200), "D": (420, 70), "E": (560, 190), "F": (400, 310)}
    E = [("A", "B", 7), ("A", "C", 9), ("A", "F", 14), ("B", "C", 10), ("B", "D", 15), ("C", "D", 11), ("C", "F", 2), ("D", "E", 6), ("E", "F", 9)]
    adj = {n: [] for n in nodes_xy}
    for u, v, w in E: adj[u].append((v, w)); adj[v].append((u, w))
    nodes = [node(n, x, y, n, shape="circle") for n, (x, y) in nodes_xy.items()]
    edges = [edge(u, v, w) for u, v, w in E]
    INF = 10 ** 9
    dist = {n: INF for n in nodes_xy}; dist["A"] = 0; prev = {}
    done = set(); frames = []
    def lab(): return {n: ("d=inf" if dist[n] == INF else "d=%d" % dist[n]) for n in nodes_xy}
    def fr(note, states=None, es=None, vars_=None, lists=None):
        f = {"note": note, "states": states or {}, "edgeStates": es or {}, "labels": lab()}
        v = {"dist": {k: ("inf" if d == INF else d) for k, d in dist.items()}}
        f["vars"] = {"dist " + k: ("inf" if d == INF else d) for k, d in dist.items()}
        if lists: f["lists"] = lists
        frames.append(f)
    tree = lambda: {"%s-%s" % (p, n): "found" for n, p in prev.items()}
    fr("Dijkstra from A (this is what OSPF routers do with the link-state database). All distances start at infinity except A = 0. Link costs are shown on the edges.", {"A": "current"}, None, lists=[{"name": "Priority queue", "items": ["A:0"], "kind": "queue"}])
    pq = [(0, "A")]
    while pq:
        d, u = heapq.heappop(pq)
        if u in done: continue
        done.add(u)
        st = {n: "visited" for n in done}; st[u] = "current"
        fr("Pick the unvisited node with the smallest distance: %s (d=%d). Its distance is now final." % (u, d), st, tree(), lists=[{"name": "Priority queue", "items": ["%s:%d" % (n, x) for x, n in sorted(pq) if n not in done], "kind": "queue"}])
        for v, w in adj[u]:
            if v in done: continue
            if d + w < dist[v]:
                old = dist[v]
                dist[v] = d + w; prev[v] = u; heapq.heappush(pq, (dist[v], v))
                st2 = {n: "visited" for n in done}; st2[v] = "compare"
                es = tree(); es["%s-%s" % (u, v)] = "active"
                fr("Relax edge %s-%s (cost %d): %d + %d = %d %s -> update d(%s) = %d via %s." % (u, v, w, d, w, d + w, "< inf" if old == INF else "< %d" % old, v, d + w, u), st2, es,
                   lists=[{"name": "Priority queue", "items": ["%s:%d" % (n, x) for x, n in sorted(pq) if n not in done], "kind": "queue"}])
            else:
                st2 = {n: "visited" for n in done}; st2[v] = "dim"
                fr("Relax edge %s-%s (cost %d): %d + %d = %d is not better than d(%s) = %d. Keep it." % (u, v, w, d, w, d + w, v, dist[v]), st2, tree())
    fr("All nodes final. Thick green edges form the shortest-path tree; each router builds its forwarding table from it: B via B (7), C via C (9), F via C (11), D via C (20), E via C (20).", {n: "done" for n in nodes_xy}, tree())
    return diag("Dijkstra shortest paths on a link-state map", nodes, edges, [(f["note"], f["states"], f["edgeStates"], f["labels"]) for f in frames], (640, 360)) | {"frames": frames}, dist

def dv_visual():
    INF = 99
    E = {("A", "B"): 2, ("A", "C"): 5, ("B", "C"): 1, ("B", "D"): 4, ("C", "D"): 2}
    N = ["A", "B", "C", "D"]
    cost = {}
    for (u, v), w in E.items(): cost[(u, v)] = cost[(v, u)] = w
    nb = {n: [m for m in N if (n, m) in cost] for n in N}
    D = {n: {m: (0 if m == n else (cost[(n, m)] if (n, m) in cost else INF)) for m in N} for n in N}
    nh = {n: {m: (m if (n, m) in cost else ("-" if m == n else "-")) for m in N} for n in N}
    def tables(changed=()):
        ts = []
        for n in N:
            rows = [[m, ("inf" if D[n][m] >= INF else D[n][m]), nh[n][m]] for m in N]
            cs = {"%d,1" % i: "new" for i, m in enumerate(N) if (n, m) in changed}
            ts.append(tbl("Router " + n, ["to", "cost", "next"], rows, None, cs))
        return ts
    frames = [("Distance Vector (Bellman-Ford): each router knows only its direct neighbours at first. Link costs: A-B 2, A-C 5, B-C 1, B-D 4, C-D 2. Each round, every router sends its table to neighbours and applies D(x,y) = min over neighbours v of [ c(x,v) + D(v,y) ].", tables())]
    rnd = 0
    while True:
        rnd += 1
        newD = {n: dict(D[n]) for n in N}; newnh = {n: dict(nh[n]) for n in N}; ch = []
        for x in N:
            for y in N:
                if x == y: continue
                best, bv = D[x][y], nh[x][y]
                for v in nb[x]:
                    c = cost[(x, v)] + D[v][y]
                    if c < best: best, bv = c, v
                if best < newD[x][y]:
                    newD[x][y] = best; newnh[x][y] = bv; ch.append((x, y))
        if not ch: break
        D, nh = newD, newnh
        frames.append(("Round %d: all routers exchanged vectors. Updated entries (green): %s." % (rnd, ", ".join("%s->%s" % c for c in ch)), tables(ch)))
    frames.append(("Round %d: nothing changed, so the network has converged. E.g. A reaches D at cost %d through next hop %s (A-B-C-D = 2+1+2)." % (rnd, D["A"]["D"], nh["A"]["D"]), tables()))
    assert D["A"]["D"] == 5
    return table("Distance Vector: tables converging round by round", frames)

def count_to_infinity(inf=16, rounds=7, poison=False):
    # A - B - C chain, link costs 1. C fails. cost to C: A=2 (via B), B=1 (via C) before failure.
    a, b = 2, 1
    rows = [[0, a, b, "link B-C works"]]
    frames = []
    # After failure B loses direct route, hears A's advertisement
    b = inf  # B detects its link is down
    rows_ = [["start", a, b, "B-C link just failed: B's own cost = inf"]]
    steps = []
    if poison:
        # A routes to C via B, so A tells B 'inf' (poison reverse)
        steps.append(["round 1", inf, inf, "A told B 'C = inf' (poisoned reverse), B ignores it. B tells A inf, A drops route"])
    else:
        for r in range(1, rounds + 1):
            # B adopts A's route (a + 1), then A adopts B's (b + 1) -> alternate
            nb_ = min(inf, a + 1); b = nb_
            na = min(inf, b + 1); a = na
            steps.append(["round %d" % r, a, b, "B takes A's route (%d), A takes B's route (%d)" % (b, a)])
    return rows_ + steps
