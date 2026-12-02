from cn_lib import *
S = "Fundamentals"
topics = []

# 1 network basics
nodes = [node("SW", 320, 60, "Switch", 90, 36), node("A", 120, 180, "PC A", 80, 34), node("B", 250, 180, "PC B", 80, 34),
         node("C", 390, 180, "Printer", 80, 34), node("D", 520, 180, "PC D", 80, 34)]
edges = [edge("SW", x) for x in "ABCD"]
topo = diag("Star topology: everything connects to one switch", nodes, edges, [
    ("A star topology: every device has its own cable to a central switch (typical office LAN).",),
    ("PC A sends to the printer. The switch is the only hop in the middle.", {"A": "active", "SW": "current", "C": "found"}, {"A-SW": "active", "SW-C": "active"}),
    ("If PC B's cable breaks, only PC B is cut off. The others keep working. That is the big advantage of a star.", {"B": "error", "SW": "done"}, {"SW-B": "error"}),
    ("If the switch dies, the whole LAN dies. That is the single point of failure.", {"SW": "error", "A": "dim", "B": "dim", "C": "dim", "D": "dim"}),
])
cs = diag("Client-server vs peer-to-peer", [
    node("S", 160, 50, "Server", 90, 36), node("c1", 60, 170, "Client 1", 80, 34), node("c2", 160, 170, "Client 2", 80, 34), node("c3", 260, 170, "Client 3", 80, 34),
    node("p1", 440, 60, "Peer 1", 80, 34), node("p2", 560, 60, "Peer 2", 80, 34), node("p3", 440, 170, "Peer 3", 80, 34), node("p4", 560, 170, "Peer 4", 80, 34)],
    [edge("S", "c1", directed=True), edge("S", "c2", directed=True), edge("S", "c3", directed=True),
     edge("p1", "p2"), edge("p1", "p3"), edge("p1", "p4"), edge("p2", "p3"), edge("p2", "p4"), edge("p3", "p4")],
    [("Left: client-server. Clients only talk to the always-on server. Right: P2P, every peer talks to every other peer.",),
     ("Client-server: Clients 1-3 all ask the server. Easy to manage but the server is a bottleneck.", {"S": "current", "c1": "active", "c2": "active", "c3": "active"}, {"S-c1": "active", "S-c2": "active", "S-c3": "active"}),
     ("P2P: Peer 1 downloads pieces from Peers 2, 3, 4 at once (like BitTorrent). More peers means more capacity.", {"p1": "current", "p2": "active", "p3": "active", "p4": "active"}, {"p1-p2": "active", "p1-p3": "active", "p1-p4": "active"})])
topics.append(T("network-basics", S, "🌐", "What is a Network?", "A network is a set of devices connected so they can share data; its size and shape give it a name.",
 [C("Network, node, link", "A computer network is two or more devices (nodes) joined by links (cable or radio) that exchange data using agreed rules called protocols.", "Like a road system: houses are nodes, roads are links, traffic laws are protocols."),
  C("LAN, MAN, WAN", "LAN covers a room, building or campus (meters to ~1 km, Ethernet/Wi-Fi, very fast). MAN covers a city (~10-100 km). WAN covers countries and the world (the Internet is the biggest WAN, links leased from carriers).", "LAN = your street, MAN = your city, WAN = the whole country's highways."),
  C("Topologies", "Topology is the layout. Bus: one shared cable. Ring: each device connects to two neighbours. Star: all connect to a central switch (most common now). Mesh: many direct links (full mesh needs n(n-1)/2 links). Tree: stars joined hierarchically.", "A star is like an airport hub; a mesh is like everyone having a direct flight to everyone."),
  C("Client-server vs P2P", "Client-server: servers always run and serve many clients (web, email). Peer-to-peer: every node is both client and server (BitTorrent). P2P scales well; client-server is easier to control and secure.")],
 [topo, cs],
 [EX("Links needed in a full mesh", "def mesh_links(n):\n    return n * (n - 1) // 2\n\nfor n in (4, 10, 50):\n    print(n, 'nodes ->', mesh_links(n), 'links')", "python",
     [("n=4", "4*3/2 = 6 links"), ("n=10", "10*9/2 = 45 links"), ("n=50", "50*49/2 = 1225 links")], "Full mesh grows with n squared, so it is only used for small critical cores.")],
 ["LAN < MAN < WAN by geographic size.", "Star is the dominant LAN topology; mesh is the most reliable but costly.", "Full mesh needs n(n-1)/2 links.", "Client-server = dedicated servers; P2P = equal peers."],
 ["Thinking the Internet is one network. It is a network of networks (internetwork)."]))

# 2 switching
nodes = [node("H1", 50, 150, "H1", 60, 34), node("R1", 190, 150, "R1", 60, 34), node("R2", 330, 150, "R2", 60, 34), node("R3", 470, 150, "R3", 60, 34), node("H2", 590, 150, "H2", 60, 34),
         node("R4", 330, 270, "R4", 60, 34)]
edges = [edge("H1", "R1"), edge("R1", "R2"), edge("R2", "R3"), edge("R3", "H2"), edge("R1", "R4"), edge("R4", "R3")]
circ = diag("Circuit switching: reserve a path first", nodes, edges, [
    ("H1 wants to talk to H2. Circuit switching first SETS UP a dedicated path before any data.",),
    ("Setup: a path H1-R1-R2-R3-H2 is reserved. Each link gives a dedicated slice (bandwidth) to this call.", {"H1": "active", "R1": "active", "R2": "active", "R3": "active", "H2": "active"}, {"H1-R1": "active", "R1-R2": "active", "R2-R3": "active", "R3-H2": "active"}),
    ("Data flows only on the reserved path, in order, with constant delay. R4 is idle but cannot be used by this call.", {"H1": "found", "R1": "found", "R2": "found", "R3": "found", "H2": "found", "R4": "dim"}, {"H1-R1": "done", "R1-R2": "done", "R2-R3": "done", "R3-H2": "done"}),
    ("Teardown: the call ends and the resources are released. If nobody speaks, the reserved capacity is wasted.", {"H1": "dim", "R1": "dim", "R2": "dim", "R3": "dim", "H2": "dim"}),
])
# packet switching timeline: 3 packets, 2 routers, each packet takes 1 time unit per link (store and forward)
bars = []
rows = ["Link H1-R1", "Link R1-R2", "Link R2-H2"]
for p in range(3):
    for l in range(3):
        bars.append({"row": rows[l], "start": p + l, "end": p + l + 1, "label": f"P{p+1}", "color": p})
tl_frames = [{"time": t, "note": n} for t, n in [
    (0, "Message split into 3 packets P1-P3. Each link needs 1 time unit to send one packet."),
    (1, "t=1: P1 fully received at R1 (store-and-forward: the router waits for the whole packet). P2 starts on link 1."),
    (2, "t=2: P1 is on link 2, P2 on link 1... Packets pipeline: three links work at once."),
    (3, "t=3: P1 reaches H2. P2 and P3 are behind it."),
    (4, "t=4: P2 reaches H2."),
    (5, "t=5: P3 arrives. Total 5 units = (links + packets - 1) = 3+3-1. Sending the whole 3-unit message without splitting would take 3 links x 3 units = 9.")]]
pk = timeline("Packet switching: store-and-forward pipelining", rows, bars, tl_frames, 5)
topics.append(T("switching", S, "🔀", "Switching: Circuit vs Packet", "How a network moves data from source to destination across many links: reserve a path, or send independent packets.",
 [C("Circuit switching", "A dedicated end-to-end path is set up first, kept for the whole conversation, then torn down. Constant rate and delay, no reordering. Wasteful when idle. Used by the old telephone network.", "Booking a private lane on the highway for your whole trip."),
  C("Packet switching", "Data is cut into packets, each with a header holding the destination. Routers forward each packet independently (store-and-forward). Links are shared, so use is efficient, but packets can queue, be delayed, lost or reordered. The Internet uses it.", "Posting many letters; each is routed on its own and they may arrive out of order."),
  C("Datagram vs virtual circuit", "Datagram packet switching (IP): no setup, every packet routed by its destination address. Virtual circuit (ATM, MPLS-like): a path is set up once, packets carry a short circuit ID."),
  C("Why packets win", "Statistical multiplexing: users rarely send at the same time, so sharing a 1 Mbps link lets many more than 10 users (each 100 kbps, active 10% of time) be served with very low overload probability.")],
 [circ, pk],
 [EX("Store-and-forward time for one packet over N links", "L = 12000        # bits (1500 bytes)\nR = 1_000_000    # bits per second\nN = 3            # links\n\nper_link = L / R\nprint('per link :', per_link * 1000, 'ms')\nprint('end to end:', N * per_link * 1000, 'ms (ignoring propagation)')", "python",
     [("L/R", "12000 / 1e6 = 12 ms per link"), ("N links", "3 x 12 = 36 ms end to end")], "Each router must receive the whole packet before forwarding, so delay adds up per hop. With P packets: (N + P - 1) * L/R.")],
 ["Circuit switching reserves; packet switching shares.", "Store-and-forward: a router receives a whole packet before sending it.", "Total time for P packets over N links = (N+P-1) * L/R.", "Internet = packet switching (datagram)."],
 ["Saying packet switching guarantees delivery order. It does not."]))

# 3 delays (numeric)
L, R, d, s = 12000, 10_000_000, 2_000_000, 2e8  # bits, bps, m, m/s
dtrans = L / R * 1000
dprop = d / s * 1000
dq = 3 * dtrans
dproc = 0.02
tot = dtrans + dprop + dq + dproc
frames = [
 ("Link: R=10 Mbps, length 2000 km, signal speed 2x10^8 m/s. Packet L=1500 bytes = 12000 bits. 3 packets already queued. Processing = 0.02 ms.",
  [tbl("Delay budget (ms)", ["component", "formula", "value"], [["transmission", "L/R", "?"], ["propagation", "d/s", "?"], ["queuing", "packets ahead x L/R", "?"], ["processing", "given", "?"], ["TOTAL", "sum", "?"]])]),
 ("Transmission delay = L / R = 12000 / 10,000,000 s = %.2f ms. Time to push all bits onto the wire." % dtrans,
  [tbl("Delay budget (ms)", ["component", "formula", "value"], [["transmission", "L/R", "%.2f" % dtrans], ["propagation", "d/s", "?"], ["queuing", "packets ahead x L/R", "?"], ["processing", "given", "?"], ["TOTAL", "sum", "?"]], {0: "active"})]),
 ("Propagation delay = d / s = 2,000,000 m / 2x10^8 m/s = %.2f ms. Time for a bit to travel along the wire; independent of packet size." % dprop,
  [tbl("Delay budget (ms)", ["component", "formula", "value"], [["transmission", "L/R", "%.2f" % dtrans], ["propagation", "d/s", "%.2f" % dprop], ["queuing", "packets ahead x L/R", "?"], ["processing", "given", "?"], ["TOTAL", "sum", "?"]], {1: "active"})]),
 ("Queuing delay = 3 packets x %.2f ms = %.2f ms waiting in the router buffer." % (dtrans, dq),
  [tbl("Delay budget (ms)", ["component", "formula", "value"], [["transmission", "L/R", "%.2f" % dtrans], ["propagation", "d/s", "%.2f" % dprop], ["queuing", "packets ahead x L/R", "%.2f" % dq], ["processing", "given", "?"], ["TOTAL", "sum", "?"]], {2: "active"})]),
 ("Processing delay = %.2f ms (checking header, error bits, picking the output link)." % dproc,
  [tbl("Delay budget (ms)", ["component", "formula", "value"], [["transmission", "L/R", "%.2f" % dtrans], ["propagation", "d/s", "%.2f" % dprop], ["queuing", "packets ahead x L/R", "%.2f" % dq], ["processing", "given", "%.2f" % dproc], ["TOTAL", "sum", "?"]], {3: "active"})]),
 ("Nodal delay = %.2f + %.2f + %.2f + %.2f = %.2f ms. Propagation dominates here; on a slow LAN link transmission would." % (dtrans, dprop, dq, dproc, tot),
  [tbl("Delay budget (ms)", ["component", "formula", "value"], [["transmission", "L/R", "%.2f" % dtrans], ["propagation", "d/s", "%.2f" % dprop], ["queuing", "packets ahead x L/R", "%.2f" % dq], ["processing", "given", "%.2f" % dproc], ["TOTAL", "sum", "%.2f" % tot]], {4: "found"})]),
]
dv = table("Computing the four delays step by step", frames)
seqd = seq("Transmission vs propagation on a link", ["Sender", "Receiver"],
  [("Sender", "Receiver", "first bit leaves"), ("Sender", "Receiver", "last bit leaves (after L/R)"), ("Sender", "Receiver", "first bit arrives (after d/s)", True), ("Sender", "Receiver", "last bit arrives", True)],
  ["The first bit starts onto the wire.", "Transmission delay L/R later, the last bit has been pushed onto the wire.", "Propagation delay d/s after leaving, the first bit reaches the receiver.", "The last bit arrives at transmission + propagation after the start."])
topics.append(T("delays", S, "⏱️", "Network Delays and Throughput", "Total packet delay is transmission + propagation + queuing + processing; each depends on different things.",
 [C("Transmission delay", "Time to push all bits of a packet onto the link: d_trans = L / R (packet bits / link rate). Bigger packets and slower links mean more delay.", "Pouring a bucket of water through a pipe opening: wider opening, faster pour."),
  C("Propagation delay", "Time for a bit to travel the wire: d_prop = distance / signal speed (about 2x10^8 m/s in copper/fiber, 3x10^8 in air). It does not depend on packet size or rate.", "How long the water takes to run down the pipe once poured."),
  C("Queuing and processing", "Queuing: waiting in a router buffer, depends on traffic load (varies packet to packet; unbounded when load is near 100%). Processing: header check and lookup, usually microseconds.", "Queuing is the line at the checkout; processing is the cashier scanning."),
  C("Throughput, bandwidth, RTT", "Bandwidth is the link's max rate. Throughput is the rate actually achieved end to end, limited by the slowest link (bottleneck). RTT = 2 x one-way delay. Bandwidth-delay product = rate x RTT = bits in flight on the link.")],
 [dv, seqd],
 [EX("Throughput and file transfer time", "# File 100 MB, path links: 100 Mbps, 20 Mbps, 50 Mbps\nfile_bits = 100 * 8 * 10**6\nbottleneck = min(100, 20, 50) * 10**6\nprint('throughput =', bottleneck / 1e6, 'Mbps')\nprint('time =', file_bits / bottleneck, 's')\n\n# Bandwidth-delay product for 100 Mbps, RTT 40 ms\nbdp = 100e6 * 0.040\nprint('BDP =', bdp, 'bits =', bdp / 8 / 1000, 'KB')", "python",
     [("bottleneck", "min(100,20,50) = 20 Mbps"), ("time", "800e6 bits / 20e6 = 40 s"), ("BDP", "100e6 x 0.04 = 4,000,000 bits = 500 KB")]),
  EX("Numeric: delay of 1000-byte packet", dry=[("L", "1000 bytes = 8000 bits"), ("R", "2 Mbps"), ("trans", "8000 / 2e6 = 4 ms"), ("prop", "d=500 km: 500000/2e8 = 2.5 ms"), ("total", "4 + 2.5 = 6.5 ms (no queuing)")])],
 ["d_nodal = proc + queue + trans + prop.", "Transmission = L/R; propagation = d/s.", "End-to-end throughput = the slowest link.", "BDP = bandwidth x RTT."],
 ["Mixing bits and bytes: link rates are bits per second, packet sizes usually bytes. Multiply bytes by 8.", "Confusing transmission delay with propagation delay."]))

# 4 OSI
layers = [("7 Application", "HTTP, DNS, SMTP", "Data"), ("6 Presentation", "TLS, JPEG, ASCII", "Data"), ("5 Session", "NetBIOS, RPC", "Data"), ("4 Transport", "TCP, UDP", "Segment/Datagram"),
          ("3 Network", "IP, ICMP, OSPF", "Packet"), ("2 Data Link", "Ethernet, Wi-Fi, ARP", "Frame"), ("1 Physical", "Cables, radio, bits", "Bits")]
nodes = [node("L%d" % (7 - i), 200, 30 + i * 48, l[0], 230, 38, sub=None) for i, l in enumerate(layers)]
nodes += [node("T%d" % (7 - i), 450, 30 + i * 48, l[1], 220, 38) for i, l in enumerate(layers)]
nodes += [node("P%d" % (7 - i), 590, 30 + i * 48, l[2].split("/")[0], 100, 38) for i, l in enumerate(layers)]
edges = [edge("L%d" % k, "L%d" % (k - 1)) for k in range(7, 1, -1)]
osi_frames = [("The OSI model has 7 layers. Left: layer, middle: example protocols, right: PDU (data unit name). Memory trick: All People Seem To Need Data Processing (top to bottom).",)]
notes7 = {7: "Application: network services for user programs (browsers, mail). Talks to the user.", 6: "Presentation: translation, compression, encryption (formats like JPEG, TLS).", 5: "Session: opens, manages and closes dialogues (checkpoints, resume).",
          4: "Transport: end-to-end delivery between PROCESSES using ports; reliability and flow control (TCP) or speed (UDP).", 3: "Network: logical addressing (IP) and routing across networks, host to host.",
          2: "Data Link: node-to-node delivery on one link; MAC addresses, framing, error detection.", 1: "Physical: raw bits as voltage, light or radio; cables, connectors, hubs."}
for k in range(7, 0, -1):
    osi_frames.append((notes7[k], {"L%d" % k: "active", "T%d" % k: "current", "P%d" % k: "current"}))
osi = diag("OSI 7 layers walkthrough", nodes, edges, osi_frames, (700, 380))
tcpn = [node("a", 150, 40, "Application (OSI 5-7)", 240, 44), node("t", 150, 110, "Transport (OSI 4)", 240, 44), node("i", 150, 180, "Internet (OSI 3)", 240, 44), node("n", 150, 250, "Network Access (OSI 1-2)", 240, 44),
        node("a2", 480, 40, "HTTP DNS SMTP TLS", 240, 44), node("t2", 480, 110, "TCP UDP QUIC", 240, 44), node("i2", 480, 180, "IP ICMP ARP*", 240, 44), node("n2", 480, 250, "Ethernet Wi-Fi", 240, 44)]
tcp = diag("TCP/IP model (4 layers) mapped to OSI", tcpn, [edge("a", "t"), edge("t", "i"), edge("i", "n")], [
    ("TCP/IP is the model the Internet really uses: 4 layers (some books use 5 by splitting Network Access).",),
    ("Application = OSI layers 5+6+7 merged.", {"a": "active", "a2": "current"}),
    ("Transport = OSI 4.", {"t": "active", "t2": "current"}),
    ("Internet = OSI 3 (IP).", {"i": "active", "i2": "current"}),
    ("Network Access = OSI 1+2 (link + physical).", {"n": "active", "n2": "current"})], (640, 300))
topics.append(T("osi-tcpip", S, "🧱", "OSI and TCP/IP Models", "Layered models split networking into stacked jobs so each layer can change independently.",
 [C("Why layers?", "Each layer offers a service to the one above and uses the service below. You can swap Wi-Fi for Ethernet without changing the browser. Layers make design, debugging and standards easier.", "Postal system: you write the letter; you do not care whether it goes by truck or plane."),
  C("OSI 7 layers", "Physical, Data Link, Network, Transport, Session, Presentation, Application. OSI is a reference model for teaching; it was never deployed as-is.", "Phrase: Please Do Not Throw Sausage Pizza Away (bottom to top)."),
  C("TCP/IP model", "The practical model with 4 layers: Application, Transport, Internet, Network Access. Protocols came first, the model described them.", ),
  C("Who does what", "Host-to-host (IP) vs process-to-process (ports, transport). Layers 1-3 run in every device on the path; layers 4-7 run only on the end hosts. Routers look up to layer 3, switches to layer 2.")],
 [osi, tcp],
 [EX("Which layer? quick map", dry=[("Browser fetches page", "Application (HTTP)"), ("Encrypt with TLS", "Presentation (OSI) / Application (TCP/IP)"), ("Port 443, reliable stream", "Transport (TCP)"), ("Destination 142.250.1.1", "Network (IP)"), ("MAC address, frames", "Data Link (Ethernet)"), ("Voltage on cable", "Physical")])],
 ["Memorise the 7 OSI layers and their PDUs: Data, Segment, Packet, Frame, Bits.", "TCP/IP merges OSI 5-7 and 1-2.", "Routers = layer 3, switches = layer 2, hubs = layer 1."],
 ["Putting TLS at the wrong layer: in OSI it is presentation, in TCP/IP it is application."]))

# 5 encapsulation
def enc_frame(note, cells, st=None, ptr=None):
    f = {"note": note, "cells": cells}
    if st: f["states"] = st
    if ptr: f["pointers"] = ptr
    return f
enc = arr("Encapsulation: headers added going down the stack", [
    enc_frame("Application layer produces DATA (e.g. an HTTP request).", ["DATA"], {"0": "active"}),
    enc_frame("Transport adds a TCP header (src/dst ports, seq number). Data + TCP header = SEGMENT.", ["TCP", "DATA"], {"0": "new"}),
    enc_frame("Network adds an IP header (src/dst IP, TTL). Segment + IP header = PACKET.", ["IP", "TCP", "DATA"], {"0": "new"}),
    enc_frame("Data Link adds an Ethernet header (src/dst MAC) and a trailer (FCS for error check). Result = FRAME.", ["ETH", "IP", "TCP", "DATA", "FCS"], {"0": "new", "4": "new"}),
    enc_frame("Physical layer sends the frame as BITS: 0101 1100 ... on the wire.", ["ETH", "IP", "TCP", "DATA", "FCS"], {"0": "done", "1": "done", "2": "done", "3": "done", "4": "done"}),
])
dec = arr("Decapsulation at the receiver: headers removed going up", [
    enc_frame("Frame arrives. Link layer checks the FCS and that the destination MAC is its own.", ["ETH", "IP", "TCP", "DATA", "FCS"], {"0": "active", "4": "active"}),
    enc_frame("Ethernet header and FCS stripped; the IP packet goes up.", ["IP", "TCP", "DATA"], {"0": "active"}),
    enc_frame("IP header checked (destination IP is mine) and stripped.", ["TCP", "DATA"], {"0": "active"}),
    enc_frame("TCP header used (port 80 -> web server process), then stripped.", ["DATA"], {"0": "found"}),
])
topics.append(T("encapsulation", S, "📦", "Encapsulation and Decapsulation", "Each layer wraps the data from above with its own header (and sometimes a trailer); the receiver unwraps in reverse.",
 [C("Encapsulation", "Going down, every layer adds its header to the PDU it received from above. The upper-layer PDU becomes the payload of the lower layer.", "Putting a letter in an envelope, then in a courier bag, then in a truck container."),
  C("PDU names", "Application: data/message. Transport: segment (TCP) or datagram (UDP). Network: packet. Data link: frame. Physical: bits.", ),
  C("Decapsulation", "At the destination each layer reads its own header, acts on it, removes it and passes the payload up. Only the peer layer reads a given header.", "Opening the container, then the bag, then the envelope."),
  C("Overhead", "Headers cost bytes. Ethernet 14 + 4 FCS, IPv4 20, TCP 20 = 58 bytes per frame. With 1460 bytes of data the efficiency is 1460/1518 = 96%; for a 10-byte message it is only 10/68 = 15%.")],
 [enc, dec],
 [EX("Frame size arithmetic", "payload = 1460          # bytes of application data\ntcp, ip, eth, fcs = 20, 20, 14, 4\nframe = payload + tcp + ip + eth + fcs\nprint('frame bytes:', frame)\nprint('efficiency: %.1f%%' % (100 * payload / frame))", "python",
     [("payload", "1460"), ("+TCP 20", "1480 (segment)"), ("+IP 20", "1500 (packet = Ethernet MTU)"), ("+ETH 14 +FCS 4", "1518 bytes (frame)"), ("efficiency", "1460/1518 = 96.2%")])],
 ["Down the stack: add headers. Up the stack: remove them.", "Data -> Segment -> Packet -> Frame -> Bits.", "MTU 1500 bytes is the max IP packet on Ethernet."],
 ["Thinking routers open the TCP header. They only read up to the IP header (layer 3)."]))

# 6 devices
nodes = [node("Hub", 100, 60, "Hub (L1)", 100, 34), node("h1", 40, 160, "A", 50, 30), node("h2", 100, 160, "B", 50, 30), node("h3", 160, 160, "C", 50, 30),
         node("Sw", 330, 60, "Switch (L2)", 100, 34), node("s1", 270, 160, "A", 50, 30), node("s2", 330, 160, "B", 50, 30), node("s3", 390, 160, "C", 50, 30),
         node("Rt", 540, 60, "Router (L3)", 100, 34), node("n1", 500, 160, "Net 1", 60, 30), node("n2", 580, 160, "Net 2", 60, 30)]
edges = [edge("Hub", "h1"), edge("Hub", "h2"), edge("Hub", "h3"), edge("Sw", "s1"), edge("Sw", "s2"), edge("Sw", "s3"), edge("Rt", "n1"), edge("Rt", "n2")]
dev = diag("Hub vs switch vs router: where does a frame from A go?", nodes, edges, [
    ("Three devices, three behaviours. A sends data to B in each case.",),
    ("HUB: repeats bits out of ALL other ports. C hears it too, and collisions are possible (one collision domain).", {"h1": "active", "Hub": "current", "h2": "found", "h3": "mismatch"}, {"Hub-h1": "active", "Hub-h2": "active", "Hub-h3": "active"}),
    ("SWITCH: looks at the destination MAC, sends only to B's port. C hears nothing. Each port is its own collision domain.", {"s1": "active", "Sw": "current", "s2": "found", "s3": "dim"}, {"Sw-s1": "active", "Sw-s2": "active"}),
    ("ROUTER: connects different networks; looks at the destination IP, picks the next hop. Each port is its own broadcast domain.", {"Rt": "current", "n1": "active", "n2": "found"}, {"Rt-n1": "active", "Rt-n2": "active"}),
], (640, 220))
topics.append(T("network-devices", S, "🖧", "Network Devices", "Hubs, switches, routers, gateways and firewalls each work at a different layer and make different decisions.",
 [C("Hub and repeater (Layer 1)", "A hub copies incoming bits to all other ports. It is dumb, creates one big collision domain and one broadcast domain, and is obsolete. A repeater just regenerates a weak signal.", "A megaphone: everyone hears everything."),
  C("Switch and bridge (Layer 2)", "A switch learns which MAC address lives on which port and forwards frames only where needed. Each port is a separate collision domain, but all ports share one broadcast domain (unless VLANs are used).", "A receptionist who sends a letter straight to the right desk."),
  C("Router (Layer 3)", "A router connects networks, uses IP addresses and a routing table to forward packets hop by hop. It separates broadcast domains and can do NAT and DHCP at home.", "A post office sorting hub that decides which city the parcel goes to next."),
  C("Gateway and firewall", "A gateway translates between different protocols or networks (e.g. a VoIP gateway, or the default gateway = your LAN's exit router). A firewall allows or blocks traffic by rules (IP, port, state, application) and can be hardware or software.", "A security guard at the building entrance checking a list.")],
 [dev],
 [EX("Count the domains", dry=[("10 PCs on a hub", "1 collision domain, 1 broadcast domain"), ("10 PCs on a switch", "10 collision domains, 1 broadcast domain"), ("Switch + router with 2 LANs", "collision domains = ports; 2 broadcast domains"), ("VLANs on a switch", "one broadcast domain per VLAN")])],
 ["Hub L1, switch L2, router L3.", "Switch splits collision domains; router splits broadcast domains.", "Firewall filters; gateway translates or is the exit door."],
 ["Calling a home Wi-Fi box a router only: it is router + switch + access point + DHCP + NAT + firewall."]))

write_topics("10-intro.json", topics)
