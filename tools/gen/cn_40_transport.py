from cn_lib import *
S = "Transport Layer"
topics = []

# ---------- ports & multiplexing
tcols = ["Port", "Service", "Protocol"]
rows = [[20, "FTP data", "TCP"], [21, "FTP control", "TCP"], [22, "SSH", "TCP"], [25, "SMTP", "TCP"], [53, "DNS", "UDP/TCP"], [67, "DHCP server", "UDP"], [80, "HTTP", "TCP"], [110, "POP3", "TCP"], [143, "IMAP", "TCP"], [443, "HTTPS", "TCP/UDP(QUIC)"]]
ports = table("Well-known ports", [("Ports are 16-bit numbers (0-65535). 0-1023 are well-known (assigned), 1024-49151 registered, 49152-65535 dynamic/ephemeral for client sides.", [tbl("Ports", tcols, rows)])] +
              [("%s: port %s is %s." % (r[1], r[0], r[1]), [tbl("Ports", tcols, rows, {i: "found"})]) for i, r in enumerate(rows) if r[0] in (22, 53, 443)])
tbl4 = ["Client IP", "Client port", "Server IP", "Server port", "Socket pair goes to"]
mx = [("A web server at 93.184.216.34:80 serves three browser tabs. Demultiplexing uses the 4-tuple (src IP, src port, dst IP, dst port) for TCP.", [tbl("TCP demultiplexing", tbl4, [])])]
conns = [["10.0.0.5", 50001, "93.184.216.34", 80, "socket #1"], ["10.0.0.5", 50002, "93.184.216.34", 80, "socket #2"], ["10.0.0.9", 50001, "93.184.216.34", 80, "socket #3"]]
for i, c in enumerate(conns):
    mx.append(("Segment from %s:%d arrives. The 4-tuple is %s so it goes to %s. %s" % (c[0], c[1], tuple(c[:4]), c[4], "Same source port 50001 as socket #1, but a different source IP, so a different socket." if i == 2 else ""), [tbl("TCP demultiplexing", tbl4, conns[:i + 1], {i: "new"})]))
topics.append(T("ports-multiplexing", S, "🚪", "Ports and Multiplexing", "The transport layer uses port numbers to deliver data to the right process on a host (process-to-process delivery).",
 [C("Host-to-host vs process-to-process", "IP gets a packet to a host. The transport layer takes it to the right application using a 16-bit port number. An endpoint is IP:port, and a connection is identified by two endpoints.", "IP is the building address, the port is the apartment number."),
  C("Multiplexing", "Sender side: many applications hand data to the transport layer, which adds a header with source and destination ports and passes segments to IP. Demultiplexing is the reverse at the receiver.", ),
  C("Port ranges", "Well-known 0-1023 (HTTP 80, HTTPS 443, DNS 53, SSH 22). Registered 1024-49151. Ephemeral 49152-65535: the OS picks one as source port for each client connection.", ),
  C("UDP vs TCP demux", "UDP sockets are identified by (dst IP, dst port) only: all senders to that port share one socket. TCP sockets use the full 4-tuple, so a server can hold thousands of connections on port 80.")],
 [ports, table("TCP demultiplexing by 4-tuple", mx)],
 [EX("Listing sockets", "$ ss -tn\nState  Local Address:Port    Peer Address:Port\nESTAB  10.0.0.5:50001        93.184.216.34:80\nESTAB  10.0.0.5:50002        93.184.216.34:80\n\n$ ss -ltn     # listening sockets\nLISTEN 0.0.0.0:22   0.0.0.0:*", "bash", expl="Two connections to the same server port differ in the source port.")],
 ["Port = process address, 16 bits.", "TCP socket = 4-tuple, UDP socket = (dst IP, dst port).", "Clients get ephemeral ports."],
 ["Thinking a port belongs to one connection only: a server port accepts many."]))

# ---------- UDP
import struct
def csum(data):
    if len(data) % 2: data += b"\0"
    s = sum(struct.unpack("!%dH" % (len(data) // 2), data))
    while s >> 16: s = (s & 0xffff) + (s >> 16)
    return (~s) & 0xffff
payload = b"Hi!!"
src, dst = 5000, 53
length = 8 + len(payload)
# pseudo header ip 10.0.0.1 -> 10.0.0.2, proto 17
ph = bytes([10, 0, 0, 1, 10, 0, 0, 2, 0, 17]) + struct.pack("!H", length)
hdr0 = struct.pack("!HHHH", src, dst, length, 0)
ck = csum(ph + hdr0 + payload)
chk = csum(ph + struct.pack("!HHHH", src, dst, length, ck) + payload)
assert chk == 0
ucells = ["Src port 16", "Dst port 16", "Length 16", "Checksum 16", "Data"]
un = ["Source port %d (the client's ephemeral port; optional for one-way traffic)." % src, "Destination port %d (DNS)." % dst, "Length = header 8 + data %d = %d bytes." % (len(payload), length), "Checksum 0x%04x: 16-bit one's complement sum over pseudo-header (IPs, protocol, length) + UDP header + data. The receiver sums everything including the checksum and expects 0xFFFF (complement 0)." % ck, "Data: the application payload. That is the whole header: only 8 bytes."]
uf = [{"note": "The UDP header is just 4 fields of 16 bits = 8 bytes.", "cells": ucells}] + [{"note": un[i], "cells": ucells, "states": {str(i): "active"}} for i in range(5)]
usv = arr("UDP segment, step by step", uf)
udpseq = seq("UDP: no handshake, no state", ["Client", "Server"], [("Client", "Server", "datagram 1"), ("Client", "Server", "datagram 2 (lost)", True), ("Client", "Server", "datagram 3"), ("Server", "Client", "reply datagram")],
 ["The client just sends. No connection set-up, so no delay.", "Datagram 2 is lost in the network. UDP does not notice and does not retransmit.", "Datagram 3 arrives; it may even arrive before 2 (no ordering).", "A reply is an independent datagram; the application defines any protocol on top."])
topics.append(T("udp", S, "📮", "UDP", "UDP is a minimal, connectionless transport: just ports and a checksum on top of IP.",
 [C("Connectionless and best-effort", "No handshake, no ordering, no retransmission, no congestion control. Each datagram is independent and may be lost, duplicated or reordered.", "Dropping postcards in a mailbox."),
  C("Header", "8 bytes: source port, destination port, length, checksum. Compare with TCP's 20+ bytes. The checksum covers a pseudo-header with the IP addresses so misdelivered datagrams are caught (optional in IPv4, mandatory in IPv6).", ),
  C("Why use it", "Low latency (no handshake), small overhead, message boundaries kept, broadcast/multicast possible, and the app controls its own recovery. Used by DNS, DHCP, VoIP, video streaming, online games, SNMP, QUIC.", ),
  C("UDP vs TCP", "TCP: reliable, ordered byte stream, flow and congestion control, slower start. UDP: unreliable message service, fast, simple. Pick UDP when late data is useless or one request/response is enough.")],
 [usv, udpseq],
 [EX("UDP checksum in Python", "import struct\ndef checksum(data):\n    if len(data) % 2: data += b'\\0'\n    s = sum(struct.unpack('!%dH' % (len(data)//2), data))\n    while s >> 16:\n        s = (s & 0xffff) + (s >> 16)\n    return ~s & 0xffff\n\npayload = b'Hi!!'\nlength = 8 + len(payload)\npseudo = bytes([10,0,0,1, 10,0,0,2, 0,17]) + struct.pack('!H', length)\nhdr = struct.pack('!HHHH', 5000, 53, length, 0)\nprint(hex(checksum(pseudo + hdr + payload)))", "python",
     [("sum 16-bit words", "add all words, fold the carry back in"), ("complement", "result 0x%04x" % ck), ("verify", "receiver recomputes over data + checksum: result 0 means OK")]),
  EX("Python UDP echo", "import socket\ns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\ns.bind(('0.0.0.0', 9999))\nwhile True:\n    data, addr = s.recvfrom(1024)\n    s.sendto(data.upper(), addr)", "python", expl="No listen/accept: one socket receives datagrams from anyone.")],
 ["UDP header = 8 bytes.", "No reliability, ordering or congestion control.", "Used where speed beats completeness (DNS, VoIP, games, QUIC)."],
 ["Saying UDP is 'unreliable so bad': the application may add reliability itself."]))

# ---------- TCP segment
tc = ["Src port 16", "Dst port 16", "Seq 32", "Ack 32", "HLEN 4", "Flags 9", "Window 16", "Checksum 16", "Urgent 16", "Options", "Data"]
tn = ["Source port.", "Destination port.", "Sequence number: byte-stream number of the FIRST data byte in this segment (SYN/FIN consume one number).", "Acknowledgment number: next byte the sender of this segment expects (cumulative).", "Header length in 32-bit words (5 to 15 = 20 to 60 bytes).", "Flags: URG ACK PSH RST SYN FIN (plus ECN bits CWR, ECE, NS). SYN opens, FIN closes, RST aborts, ACK marks valid ack field.", "Receive window: how many bytes the sender of this segment can still buffer (flow control).", "Checksum over pseudo-header + header + data (same algorithm as UDP, mandatory).", "Urgent pointer (rarely used).", "Options: MSS, window scale, SACK permitted, timestamps.", "Data: up to MSS bytes (1460 on Ethernet = 1500 - 20 IP - 20 TCP)."]
tf = [{"note": "TCP header: 20 bytes minimum, up to 60 with options. Numbers = bit widths.", "cells": tc}] + [{"note": tn[i], "cells": tc, "states": {str(i): "active"}} for i in range(11)]
tcpv = arr("TCP header fields", tf)
# segmentation
mss = 1000; isn = 5000; total = 3500
rows_ = []; s = isn + 1; rem = total
while rem > 0:
    n = min(mss, rem); rows_.append([len(rows_) + 1, s, n, s + n]); s += n; rem -= n
sc = ["segment", "seq", "bytes", "ack expected back"]
sf = [("A 3500-byte message is cut into segments of at most MSS = 1000 bytes. Seq numbers count BYTES, starting at ISN+1 = 5001 (the SYN used 5000).", [tbl("Segments", sc, [])])]
for i in range(len(rows_)):
    r = rows_[i]
    sf.append(("Segment %d: seq=%d carries %d bytes (bytes %d..%d). The receiver will acknowledge with ack=%d, the next byte it wants." % (r[0], r[1], r[2], r[1], r[1] + r[2] - 1, r[3]), [tbl("Segments", sc, rows_[:i + 1], {i: "new"})]))
assert [r[1] for r in rows_] == [5001, 6001, 7001, 8001] and rows_[-1][2] == 500
segv = table("Byte-stream numbering", sf)
topics.append(T("tcp-segment", S, "📦", "TCP Segment and Reliable Byte Stream", "TCP gives a reliable, ordered byte stream using sequence numbers, acknowledgments and a 20-60 byte header.",
 [C("What TCP promises", "Connection-oriented, reliable, in-order, byte-stream, full duplex, with flow control and congestion control. Applications see a stream, TCP cuts it into segments.", "A phone call where nothing you say gets lost or reordered."),
  C("Sequence and ack numbers", "Sequence number = number of the first byte in the segment. Ack number = next byte expected, so it is CUMULATIVE: ack=6001 confirms every byte up to 6000.", ),
  C("Header", "Ports, seq, ack, header length, flags (SYN, ACK, FIN, RST, PSH, URG), window, checksum, urgent pointer, options. Minimum 20 bytes.", ),
  C("MSS and MTU", "MSS (Maximum Segment Size) is the largest data chunk per segment, negotiated in SYN options. On Ethernet MTU 1500 - 20 (IP) - 20 (TCP) = 1460. Total overhead per full packet is 40 bytes.")],
 [tcpv, segv],
 [EX("Segmenting a stream", "def segments(isn, total, mss):\n    seq, out = isn + 1, []\n    while total > 0:\n        n = min(mss, total)\n        out.append((seq, n, seq + n))\n        seq += n; total -= n\n    return out\n\nprint(segments(5000, 3500, 1000))\n# [(5001,1000,6001),(6001,1000,7001),(7001,1000,8001),(8001,500,8501)]", "python",
     [("seg 1", "seq 5001, 1000 bytes, ack back 6001"), ("seg 4", "seq 8001, 500 bytes, ack back 8501"), ("note", "ack = seq + length = next expected byte")])],
 ["Seq counts bytes, not segments.", "Ack = next expected byte (cumulative).", "Header 20-60 bytes; MSS 1460 on Ethernet."],
 ["Thinking ack = last byte received: it is the NEXT byte expected."]))

# ---------- handshake & teardown
hs = seq("Three-way handshake (connection open)", ["Client", "Server"], [("Client", "Server", "SYN seq=100"), ("Server", "Client", "SYN+ACK seq=300 ack=101"), ("Client", "Server", "ACK seq=101 ack=301")],
 ["The client chooses an initial sequence number (ISN=100) and sends SYN. The SYN consumes one sequence number.", "The server picks its own ISN=300, acknowledges the client's SYN (ack=101 = 100+1) and sends its own SYN in the same segment.", "The client acknowledges the server's SYN (ack=301). Both sides now know each other's ISN and that the other side can send AND receive. Data can follow (the third segment may already carry data)."],
 {0: {"Client": "CLOSED", "Server": "LISTEN"}, 1: {"Client": "SYN_SENT", "Server": "LISTEN"}, 2: {"Client": "SYN_SENT", "Server": "SYN_RCVD"}, 3: {"Client": "ESTABLISHED", "Server": "ESTABLISHED"}})
td = seq("Four-way teardown (connection close)", ["Client", "Server"], [("Client", "Server", "FIN seq=500"), ("Server", "Client", "ACK ack=501"), ("Server", "Client", "FIN seq=900"), ("Client", "Server", "ACK ack=901")],
 ["The client has no more data and sends FIN (consumes one number). It can still receive.", "The server ACKs the FIN. The connection is now half-closed: the server may keep sending.", "When the server is also done it sends its own FIN.", "The client ACKs and waits TIME_WAIT (2 x MSL, commonly 30-120 s) in case this last ACK is lost, then closes. The server closes on receiving the ACK."],
 {0: {"Client": "ESTABLISHED", "Server": "ESTABLISHED"}, 1: {"Client": "FIN_WAIT_1", "Server": "ESTABLISHED"}, 2: {"Client": "FIN_WAIT_2", "Server": "CLOSE_WAIT"}, 3: {"Client": "FIN_WAIT_2", "Server": "LAST_ACK"}, 4: {"Client": "TIME_WAIT", "Server": "CLOSED"}})
topics.append(T("tcp-connection", S, "🤝", "TCP Connection: Handshake and Teardown", "TCP opens with a three-way handshake and closes with a four-way FIN exchange.",
 [C("Why three messages", "Both sides must agree on starting sequence numbers and confirm the other can hear them. SYN, SYN+ACK, ACK is the minimum for that. Random ISNs also protect against old duplicate segments and spoofing.", "Phone: 'Can you hear me?' 'Yes, can you hear me?' 'Yes.'"),
  C("Opening", "Client sends SYN(seq=x). Server replies SYN(seq=y), ACK(x+1). Client ACKs y+1. SYN options carry MSS, window scale, SACK. The cost is 1 RTT before data (TLS adds more).", ),
  C("Closing", "Each direction is closed separately: FIN then ACK, so four segments (the middle two can merge into FIN+ACK, making three). A host that sends FIN may still receive: half-close. RST aborts immediately.", ),
  C("TIME_WAIT", "The side that closes first waits 2 x MSL so a lost final ACK can be re-sent and old segments die out. Many short connections can pile up TIME_WAIT sockets on busy servers.")],
 [hs, td],
 [EX("Observing with tcpdump", "$ tcpdump -n 'tcp port 80'\nIP 10.0.0.5.50001 > 93.184.216.34.80: Flags [S],  seq 100\nIP 93.184.216.34.80 > 10.0.0.5.50001: Flags [S.], seq 300, ack 101\nIP 10.0.0.5.50001 > 93.184.216.34.80: Flags [.],  ack 301\n...\nIP 10.0.0.5.50001 > 93.184.216.34.80: Flags [F.], seq 500, ack 900\nIP 93.184.216.34.80 > 10.0.0.5.50001: Flags [F.], seq 900, ack 501", "bash", expl="[S] = SYN, [.] = ACK, [F.] = FIN+ACK.")],
 ["Handshake: SYN, SYN+ACK, ACK; ack = seq + 1.", "Teardown: FIN, ACK, FIN, ACK; closer waits TIME_WAIT.", "SYN and FIN each use one sequence number."],
 ["Thinking data bytes are needed for ack = seq+1 after SYN: SYN itself counts as one."]))

# ---------- TCP states
nodes = [node("CLOSED", 70, 40, w=90), node("LISTEN", 70, 140, w=90), node("SYN_SENT", 250, 90, w=100), node("SYN_RCVD", 250, 190, w=100), node("ESTABLISHED", 450, 140, w=120),
         node("FIN_WAIT_1", 450, 250, w=110), node("FIN_WAIT_2", 450, 330, w=110), node("TIME_WAIT", 270, 330, w=100), node("CLOSE_WAIT", 600, 220, w=100), node("LAST_ACK", 600, 310, w=100)]
edges = [edge("CLOSED", "LISTEN", "passive open", True), edge("CLOSED", "SYN_SENT", "active open / SYN", True), edge("LISTEN", "SYN_RCVD", "rcv SYN / SYN+ACK", True), edge("SYN_SENT", "ESTABLISHED", "rcv SYN+ACK / ACK", True),
         edge("SYN_RCVD", "ESTABLISHED", "rcv ACK", True), edge("ESTABLISHED", "FIN_WAIT_1", "close / FIN", True), edge("FIN_WAIT_1", "FIN_WAIT_2", "rcv ACK", True), edge("FIN_WAIT_2", "TIME_WAIT", "rcv FIN / ACK", True),
         edge("ESTABLISHED", "CLOSE_WAIT", "rcv FIN / ACK", True), edge("CLOSE_WAIT", "LAST_ACK", "close / FIN", True), edge("LAST_ACK", "CLOSED", "rcv ACK", True), edge("TIME_WAIT", "CLOSED", "2MSL timeout", True)]
stv = diag("TCP state machine: client and server paths", nodes, edges, [
 ("The TCP state machine (simplified). Follow the active opener (client) first.",),
 ("Client: CLOSED -> SYN_SENT after sending SYN.", {"CLOSED": "visited", "SYN_SENT": "active"}, {"CLOSED-SYN_SENT": "active"}),
 ("Client: SYN+ACK received, ACK sent -> ESTABLISHED.", {"CLOSED": "visited", "SYN_SENT": "visited", "ESTABLISHED": "active"}, {"SYN_SENT-ESTABLISHED": "active"}),
 ("Server path: LISTEN (passive open) -> SYN_RCVD when a SYN arrives -> ESTABLISHED when the final ACK arrives.", {"LISTEN": "new", "SYN_RCVD": "new", "ESTABLISHED": "active"}, {"CLOSED-LISTEN": "new", "LISTEN-SYN_RCVD": "new", "SYN_RCVD-ESTABLISHED": "new"}),
 ("Active closer: ESTABLISHED -> FIN_WAIT_1 (sent FIN) -> FIN_WAIT_2 (FIN acked) -> TIME_WAIT (peer's FIN received, ACK sent) -> CLOSED after 2MSL.", {"FIN_WAIT_1": "active", "FIN_WAIT_2": "active", "TIME_WAIT": "active", "CLOSED": "done"}, {"ESTABLISHED-FIN_WAIT_1": "active", "FIN_WAIT_1-FIN_WAIT_2": "active", "FIN_WAIT_2-TIME_WAIT": "active", "TIME_WAIT-CLOSED": "active"}),
 ("Passive closer: ESTABLISHED -> CLOSE_WAIT (got FIN; the app must still call close) -> LAST_ACK (sent FIN) -> CLOSED. Many CLOSE_WAIT sockets usually mean the application forgot to close.", {"CLOSE_WAIT": "compare", "LAST_ACK": "compare", "CLOSED": "done"}, {"ESTABLISHED-CLOSE_WAIT": "compare", "CLOSE_WAIT-LAST_ACK": "compare", "LAST_ACK-CLOSED": "compare"})], (700, 380))
topics.append(T("tcp-states", S, "🔀", "TCP State Machine", "Every TCP connection is a finite state machine; the state names show up in netstat/ss and in exam questions.",
 [C("Why states", "TCP must remember where it is in the open or close protocol. Each event (application call or arriving segment) moves the connection to a new state and may send a segment.", ),
  C("Open states", "CLOSED, LISTEN (server waiting), SYN_SENT (client sent SYN), SYN_RCVD (server got SYN, sent SYN+ACK), ESTABLISHED (data transfer).", ),
  C("Close states", "Active closer: FIN_WAIT_1, FIN_WAIT_2, TIME_WAIT. Passive closer: CLOSE_WAIT, LAST_ACK. A simultaneous close goes through CLOSING. CLOSE_WAIT stuck = app bug; TIME_WAIT piles = many short connections.", ),
  C("SYN flood link", "Half-open connections sit in SYN_RCVD. A flood of spoofed SYNs fills the backlog; SYN cookies avoid keeping state until the final ACK arrives.")],
 [stv],
 [EX("Reading ss output", "$ ss -tan | awk 'NR>1{c[$1]++} END{for(s in c) print s, c[s]}'\nESTAB 124\nTIME-WAIT 311\nCLOSE-WAIT 2\nLISTEN 6", "bash", expl="311 TIME-WAIT is normal for a busy web client; a growing CLOSE-WAIT would be a leak.")],
 ["Client open: SYN_SENT -> ESTABLISHED.", "Server open: LISTEN -> SYN_RCVD -> ESTABLISHED.", "Active closer ends in TIME_WAIT; passive in CLOSE_WAIT/LAST_ACK."],
 ["Mixing up CLOSE_WAIT (passive side, app must close) and TIME_WAIT (active side, timer)."]))

# ---------- sliding window (Go-Back-N style TCP window view, simulated)
def window_sim():
    N = 4; total = 8; base = 0; nxt = 0; frames = []
    state = ["" for _ in range(total)]
    def snap(note, extra=None):
        cells = [str(i) for i in range(total)]
        st = {}
        for i in range(total):
            if i < base: st[str(i)] = "done"
            elif i < nxt: st[str(i)] = "active"
            elif i < base + N: st[str(i)] = "window"
        f = {"note": note, "cells": cells, "states": st, "pointers": {"base": base, "next": min(nxt, total - 1)} if base != nxt else {"base=next": min(base, total - 1)}, "vars": {"base (oldest unacked)": base, "nextseq": nxt, "window": N, "in flight": nxt - base}}
        frames.append(f)
    snap("Window size 4 (segments). Window = segments [base, base+4). Segments 0..3 may be sent without waiting for acks.")
    while nxt < base + N: nxt += 1
    snap("Sender transmits segments 0-3 back to back. They are 'in flight' (blue). The pipe is full, window is closed until an ack arrives.")
    base = 1; snap("ACK for segment 0 (ack=1) arrives. The window slides right by 1: segment 4 may now be sent.")
    while nxt < base + N: nxt += 1
    snap("Segment 4 is sent. Still 4 in flight.")
    base = 3; snap("A cumulative ACK for segment 2 (ack=3) arrives: segments 1 and 2 are acknowledged together. Window slides by 2.")
    while nxt < base + N: nxt += 1
    snap("Segments 5 and 6 sent.")
    base = 7; snap("Cumulative ack=7: everything up to 6 confirmed. Window now starts at 7 but only one segment is left.")
    while nxt < total: nxt += 1
    snap("Segment 7 sent.")
    base = 8; snap("Final ack=8. All data delivered, window empty.")
    return arr("Sliding window with window = 4 segments", frames)
slw = window_sim()
util = table("Link utilisation vs window size", [])
def utilrows():
    # stop-and-wait 1 segment: 1500B at 10 Mbps, RTT 40ms
    L = 1500 * 8; R = 10e6; rtt = 0.04; tt = L / R
    rows_ = []
    for w in (1, 5, 10, 34, 40):
        u = min(1, w * tt / (tt + rtt)); rows_.append([w, "%.1f%%" % (u * 100)])
    return tt, rows_
tt, ur = utilrows()
util = table("Window size and link utilisation (1500 B segments, 10 Mbps, RTT 40 ms)", [("Transmission time of one segment = 12000 bits / 10 Mbps = %.1f ms. One full cycle = 1.2 + 40 = 41.2 ms." % (tt * 1000), [tbl("Utilisation", ["window (segments)", "utilisation"], [])])] +
 [("Window %d: utilisation = min(1, %d x 1.2 / 41.2) = %s." % (r[0], r[0], r[1]), [tbl("Utilisation", ["window (segments)", "utilisation"], ur[:i + 1], {i: "new"})]) for i, r in enumerate(ur)] +
 [("Window of about 35 segments (the bandwidth-delay product = 10 Mbps x 40 ms = 400 000 bits = 33.3 segments) keeps the pipe full.", [tbl("Utilisation", ["window (segments)", "utilisation"], ur, {3: "found", 4: "found"})])])
topics.append(T("tcp-sliding-window", S, "🪟", "Sliding Window and Pipelining", "A window lets the sender keep many segments in flight instead of waiting for each ack.",
 [C("Stop-and-wait is slow", "Sending one segment per RTT wastes the link when RTT is large. Utilisation = T_transmit / (T_transmit + RTT).", ),
  C("The window", "The sender may have up to W unacknowledged bytes/segments in flight. When an ack arrives, the window slides forward and new data may be sent. This is pipelining.", "A conveyor belt that always holds W packages."),
  C("Bandwidth-delay product", "BDP = bandwidth x RTT = bits that fill the pipe. A window smaller than BDP leaves the link idle: utilisation = W x T_t / (T_t + RTT) (capped at 1).", ),
  C("TCP specifics", "TCP's window counts BYTES and is the minimum of the receiver window (flow control) and congestion window (cwnd). Acks are cumulative; receivers usually buffer out-of-order data (SACK tells the sender what was received). Window scaling option allows windows above 64 KB.")],
 [slw, util],
 [EX("Utilisation and BDP calculator", "def utilisation(w, L_bits, rate, rtt):\n    tt = L_bits / rate\n    return min(1.0, w * tt / (tt + rtt))\n\nL, R, rtt = 1500 * 8, 10e6, 0.040\nbdp = R * rtt\nprint('BDP bits', bdp, 'segments', bdp / L)\nfor w in (1, 10, 34):\n    print(w, round(utilisation(w, L, R, rtt) * 100, 1))", "python",
     [("T_t", "12000 / 10e6 = 1.2 ms"), ("w=1", "1.2/41.2 = 2.9%"), ("w=10", "29.1%"), ("w=34", "min(1, 0.99) -> 99.0%"), ("BDP", "400000 bits = 33.3 segments")])],
 ["Window = unacked data allowed in flight.", "BDP = rate x RTT.", "TCP window = min(rwnd, cwnd), counted in bytes."],
 ["Forgetting the window must be at least BDP to use full bandwidth."]))

# ---------- flow control
def flow_sim():
    rwnd_max = 4000; buf = 0; app_rate = 1000
    frames = []; msgs = []; notes = []; rwnd = rwnd_max
    return None
fc = seq("TCP flow control with the receive window (rwnd)", ["Sender", "Receiver"],
 [("Sender", "Receiver", "1000 B (seq 1)"), ("Receiver", "Sender", "ACK=1001 win=3000"), ("Sender", "Receiver", "3000 B (seq 1001)"), ("Receiver", "Sender", "ACK=4001 win=0"), ("Sender", "Receiver", "window probe 1 B", True), ("Receiver", "Sender", "ACK=4001 win=0", True), ("Receiver", "Sender", "window update win=2000"), ("Sender", "Receiver", "2000 B (seq 4001)")],
 ["Receiver buffer is 4000 B, empty. Sender sends 1000 B.", "Receiver has 3000 B of space left (the app has not read yet) and advertises win=3000.", "Sender fills the window with 3000 B.", "Buffer is full: the receiver advertises window 0. The sender must stop.", "The sender periodically sends a tiny probe so a lost window update cannot deadlock the connection (persist timer).", "Still full: window stays 0.", "The application read 2000 B, so the receiver sends a window update.", "The sender resumes and sends up to 2000 B."],
 {0: {"Receiver": "buf free 4000"}, 1: {"Receiver": "buf free 3000"}, 3: {"Receiver": "buf free 0"}, 7: {"Receiver": "buf free 2000"}})
# rwnd arithmetic table
def rcv_sim():
    size = 5000; last_rcvd = 0; last_read = 0; rows = []
    for ev, n in (("recv", 2000), ("recv", 2000), ("read", 3000), ("recv", 3000)):
        if ev == "recv": last_rcvd += n
        else: last_read += n
        rw = size - (last_rcvd - last_read)
        rows.append([ev + " %d" % n, last_rcvd, last_read, rw])
    return rows
rr = rcv_sim()
assert [r[3] for r in rr] == [3000, 1000, 4000, 1000]
rt = table("rwnd = RcvBuffer - (LastByteRcvd - LastByteRead)", [("Receiver buffer 5000 B. rwnd = RcvBuffer - (LastByteRcvd - LastByteRead).", [tbl("Receiver", ["event", "LastByteRcvd", "LastByteRead", "rwnd advertised"], [])])] +
  [("After %s: rwnd = 5000 - (%d - %d) = %d." % (r[0], r[1], r[2], r[3]), [tbl("Receiver", ["event", "LastByteRcvd", "LastByteRead", "rwnd advertised"], rr[:i + 1], {i: "new"})]) for i, r in enumerate(rr)])
topics.append(T("tcp-flow-control", S, "🚰", "TCP Flow Control", "Flow control stops a fast sender from overflowing a slow receiver's buffer using the advertised window.",
 [C("Goal", "Match the sender's speed to the RECEIVER's ability. Congestion control (next topics) matches it to the NETWORK's ability.", "Do not pour water faster than the glass can be drunk."),
  C("Receive window", "Every ACK carries a window field: free buffer space, rwnd = RcvBuffer - (LastByteRcvd - LastByteRead). The sender keeps LastByteSent - LastByteAcked <= rwnd.", ),
  C("Zero window", "When rwnd = 0 the sender stops but sends 1-byte probes (persist timer) so that a lost window update does not cause deadlock.", ),
  C("Silly window syndrome", "Tiny windows and tiny segments waste bandwidth (40 B header for 1 B data). Fixes: the receiver does not advertise a small window until it can open by min(MSS, buffer/2) (Clark), the sender waits to fill a segment (Nagle's algorithm).")],
 [fc, rt],
 [EX("Receiver window bookkeeping", "class Receiver:\n    def __init__(self, size):\n        self.size, self.rcvd, self.read = size, 0, 0\n    def on_data(self, n):\n        self.rcvd += n\n    def app_read(self, n):\n        self.read += n\n    def rwnd(self):\n        return self.size - (self.rcvd - self.read)\n\nr = Receiver(5000)\nr.on_data(2000); r.on_data(2000)\nprint(r.rwnd())   # 1000\nr.app_read(3000)\nprint(r.rwnd())   # 4000", "python", [("after 4000 received", "rwnd = 1000"), ("after app reads 3000", "rwnd = 4000"), ("sender limit", "unacked <= rwnd")])],
 ["rwnd in every ACK; sender keeps in-flight <= rwnd.", "Zero window: probe with persist timer.", "Flow control = receiver, congestion control = network."],
 ["Confusing flow control (receiver buffer) with congestion control (network)."]))

# ---------- congestion control (real simulation)
def sim_cc(variant, rounds=16, ssthresh0=16, loss_at=(9, 14), mss=1):
    """per-RTT model; loss_at = rounds where a loss event happens; Tahoe: triple dup ack -> cwnd=1; Reno: triple dup ack -> fast recovery (cwnd = ssthresh); timeout at last loss for both."""
    cwnd = 1.0; ss = ssthresh0; out = []; ev = ""
    for r in range(1, rounds + 1):
        phase = "slow start" if cwnd < ss else "congestion avoidance"
        out.append((r, cwnd, ss, phase, ev)); ev = ""
        # end of round r: events
        if r in loss_at:
            kind = "3 dup ACKs" if r == loss_at[0] else "timeout"
            ss = max(cwnd / 2, 2)
            if kind == "timeout" or variant == "tahoe": cwnd = 1.0
            else: cwnd = ss
            ev = "%s: ssthresh=%g, cwnd=%g" % (kind, ss, cwnd)
        else:
            cwnd = min(cwnd * 2, ss) if cwnd < ss else cwnd + 1
    return out
CC = {v: sim_cc(v) for v in ("tahoe", "reno")}
def cc_visual(variant):
    frames = []
    data = CC[variant]
    for r, cwnd, ss, ph, ev in data:
        frames.append({"note": "RTT %d: cwnd = %g MSS, ssthresh = %g, phase = %s. %s" % (r, cwnd, ss, ph, ev if ev else ""), "cells": [int(x[1]) if x[1] == int(x[1]) else x[1] for x in data[:r]],
                       "states": {str(i): ("remove" if data[i][4] else "active" if data[i][3] == "slow start" else "window") for i in range(r)}, "vars": {"RTT": r, "cwnd": cwnd, "ssthresh": ss, "phase": ph}})
    return arr("%s: cwnd per RTT (loss events at RTT 9 (3 dup ACKs) and 14 (timeout))" % variant.title(), frames)
ccv_tahoe, ccv_reno = cc_visual("tahoe"), cc_visual("reno")
# arrays limited <=16 cells: 16 rounds OK
# code visual AIMD
aimd_lines = ["cwnd = 1; ssthresh = 16", "for each ACK round:", "    if loss detected:", "        ssthresh = max(cwnd // 2, 2)", "        cwnd = 1          # timeout / Tahoe", "    elif cwnd < ssthresh:", "        cwnd = cwnd * 2   # slow start", "    else:", "        cwnd = cwnd + 1   # additive increase"]
cf = []; cwnd = 1; ssth = 16
cf.append({"line": 1, "note": "Start: cwnd = 1 MSS, ssthresh = 16 MSS.", "vars": {"cwnd": cwnd, "ssthresh": ssth}})
events = [None] * 6 + ["loss"] + [None] * 4
for r, e in enumerate(events, 1):
    if e:
        ssth = max(cwnd // 2, 2); cwnd = 1
        cf.append({"line": [3, 4, 5], "note": "RTT %d: loss! ssthresh = cwnd/2 = %d, cwnd restarts at 1." % (r, ssth), "vars": {"RTT": r, "cwnd": cwnd, "ssthresh": ssth}})
    elif cwnd < ssth:
        cwnd = min(cwnd * 2, ssth)
        cf.append({"line": [6, 7], "note": "RTT %d: cwnd < ssthresh: slow start doubles cwnd to %d." % (r, cwnd), "vars": {"RTT": r, "cwnd": cwnd, "ssthresh": ssth}})
    else:
        cwnd += 1
        cf.append({"line": [8, 9], "note": "RTT %d: cwnd >= ssthresh: congestion avoidance adds 1 MSS -> %d." % (r, cwnd), "vars": {"RTT": r, "cwnd": cwnd, "ssthresh": ssth}})
aimdv = codevis("Slow start, AIMD and a loss (pseudo-code trace)", aimd_lines, cf)
cmp_rows = []
for i in range(16):
    cmp_rows.append([CC["tahoe"][i][0], "%g" % CC["tahoe"][i][1], "%g" % CC["reno"][i][1]])
cmpv = table("Tahoe vs Reno cwnd (MSS)", [("Same simulation, same losses. They differ after the triple duplicate ACK at RTT 9.", [tbl("cwnd", ["RTT", "Tahoe", "Reno"], cmp_rows[:9])]),
  ("At RTT 9 both halve ssthresh. Tahoe drops cwnd to 1 and slow-starts again; Reno does fast recovery and continues from ssthresh, so it recovers much faster.", [tbl("cwnd", ["RTT", "Tahoe", "Reno"], cmp_rows[:12], {9: "mismatch", 10: "mismatch", 11: "mismatch"})]),
  ("A timeout at RTT 14 is severe: BOTH Tahoe and Reno go back to cwnd = 1.", [tbl("cwnd", ["RTT", "Tahoe", "Reno"], cmp_rows, {13: "error", 14: "error"})])])
topics.append(T("tcp-congestion-control", S, "🚦", "TCP Congestion Control", "TCP probes for bandwidth with slow start and AIMD and backs off when it sees loss (Tahoe, Reno).",
 [C("Why", "Too many senders overload routers, queues overflow, packets are dropped and retransmissions make it worse (congestion collapse). TCP has no router help, so it infers congestion from loss.", "Cars on a highway: everybody braking makes it worse; self-restraint helps."),
  C("cwnd and ssthresh", "The sender window is min(cwnd, rwnd). cwnd is in MSS units. ssthresh is the threshold between exponential and linear growth, initial value large.", ),
  C("Slow start and AIMD", "Slow start: cwnd = 1, doubles every RTT (+1 per ACK) until ssthresh. Congestion avoidance: +1 MSS per RTT (additive increase). On loss: ssthresh = cwnd/2 (multiplicative decrease). The saw-tooth gives fairness between flows.", ),
  C("Tahoe vs Reno", "3 duplicate ACKs (fast retransmit): Tahoe sets cwnd = 1 and slow-starts; Reno does fast recovery: cwnd = ssthresh (+3), stays in congestion avoidance. A timeout (stronger signal) sends both to cwnd = 1. Modern: CUBIC (Linux), BBR (model-based).")],
 [ccv_tahoe, ccv_reno, cmpv, aimdv],
 [EX("Congestion window simulator", "def simulate(variant, rounds=16, ssthresh=16, dup_at=9, timeout_at=14):\n    cwnd = 1.0\n    for r in range(1, rounds + 1):\n        print(r, cwnd, ssthresh)\n        if r in (dup_at, timeout_at):\n            ssthresh = max(cwnd / 2, 2)\n            if r == timeout_at or variant == 'tahoe':\n                cwnd = 1.0\n            else:\n                cwnd = ssthresh    # Reno fast recovery\n        elif cwnd < ssthresh:\n            cwnd = min(cwnd * 2, ssthresh)\n        else:\n            cwnd += 1", "python",
     [("RTT 1-4", "cwnd 1, 2, 4, 8 (slow start)"), ("RTT 5", "16 = ssthresh -> linear"), ("RTT 9", "cwnd = %g, 3 dup ACKs: ssthresh = %g" % (CC["tahoe"][8][1], CC["tahoe"][8][1] / 2)), ("Tahoe next", "cwnd = 1"), ("Reno next", "cwnd = %g" % CC["reno"][9][1])],
     expl="This is a per-RTT model (real TCP increases per ACK), but it reproduces the textbook curves. Output of this code produced the figures above."),
  EX("Throughput estimate", dry=[("Average window", "about 0.75 x W at loss"), ("Rate", "avg throughput = 0.75 W / RTT"), ("W = 20 segments of 1500 B, RTT 100 ms", "0.75 x 20 x 12000 / 0.1 = 1.8 Mbps")], expl="Mathis formula is similar: throughput about 1.22 x MSS / (RTT x sqrt(p)).")],
 ["Slow start doubles per RTT up to ssthresh, then +1 per RTT.", "Loss: ssthresh = cwnd/2.", "Triple dup ACK: Reno halves, Tahoe restarts at 1. Timeout: both restart at 1."],
 ["Saying slow start is slow: it is exponential; only the starting value is small."]))

# ---------- RTT & retransmission
def rtt_est(samples, alpha=0.125, beta=0.25):
    est = samples[0]; dev = samples[0] / 2; rows = [(samples[0], est, dev, est + 4 * dev)]
    first = True
    est = samples[0]; dev = samples[0] / 2; rows = []
    for i, s in enumerate(samples):
        if i == 0:
            est = s; dev = s / 2
        else:
            dev = (1 - beta) * dev + beta * abs(s - est)
            est = (1 - alpha) * est + alpha * s
        rows.append((s, est, dev, est + 4 * dev))
    return rows
smp = [100, 120, 140, 90, 300, 110]
rr_ = rtt_est(smp)
code = ["est = first_sample; dev = est / 2", "for s in samples:", "    dev = 0.75*dev + 0.25*abs(s - est)", "    est = 0.875*est + 0.125*s", "    rto = est + 4*dev"]
cf = [{"line": 1, "note": "First sample 100 ms: EstimatedRTT = 100, DevRTT = 50.", "vars": {"sample": 100, "est": 100, "dev": 50, "RTO": 300}}]
est = 100; dev = 50
for i, s in enumerate(smp[1:], 1):
    cf.append({"line": [2, 3, 4, 5], "note": "Sample %d ms. DevRTT = 0.75 x %.2f + 0.25 x |%d - %.2f| = %.2f; EstimatedRTT = 0.875 x %.2f + 0.125 x %d = %.2f; RTO = %.2f + 4 x %.2f = %.2f." % (s, rr_[i - 1][2], s, rr_[i - 1][1], rr_[i][2], rr_[i - 1][1], s, rr_[i][1], rr_[i][1], rr_[i][2], rr_[i][3]), "vars": {"sample": s, "est": round(rr_[i][1], 2), "dev": round(rr_[i][2], 2), "RTO": round(rr_[i][3], 2)}})
rttv = codevis("RTT estimation (Jacobson/Karels)", code, cf)
rt_seq = seq("Fast retransmit: three duplicate ACKs", ["Sender", "Receiver"],
 [("Sender", "Receiver", "seg 1 (seq 1000)"), ("Sender", "Receiver", "seg 2 (seq 2000) LOST", True), ("Sender", "Receiver", "seg 3 (seq 3000)"), ("Receiver", "Sender", "ACK 2000 (dup #1)"), ("Sender", "Receiver", "seg 4 (seq 4000)"), ("Receiver", "Sender", "ACK 2000 (dup #2)"), ("Sender", "Receiver", "seg 5 (seq 5000)"), ("Receiver", "Sender", "ACK 2000 (dup #3)"), ("Sender", "Receiver", "retransmit seg 2 (seq 2000)"), ("Receiver", "Sender", "ACK 6000")],
 ["Segments of 1000 B. Segment 1 arrives; the receiver acks 2000 (not shown, first ack).", "Segment 2 is lost.", "Segment 3 arrives out of order. The receiver cannot advance the cumulative ack.", "It re-sends ACK 2000: duplicate ACK 1 ('I am still waiting for 2000').", "Segment 4 is sent.", "Segment 4 arrives out of order: duplicate ACK 2.", "Segment 5 is sent.", "Duplicate ACK 3.", "Three duplicate ACKs: the sender retransmits segment 2 at once, without waiting for the timeout (fast retransmit).", "The receiver already holds 3, 4, 5, so it acks all the way: ACK 6000."])
topics.append(T("tcp-rtt-retransmission", S, "⏱️", "RTT Estimation and Retransmission", "TCP retransmits on timeout or on three duplicate ACKs; the timeout is computed from smoothed RTT measurements.",
 [C("Why estimate RTT", "Timeout too short: needless retransmissions. Too long: slow recovery. RTT varies with queues, so TCP measures it continuously.", ),
  C("EWMA", "EstimatedRTT = (1-a) x Est + a x Sample with a = 1/8. DevRTT = (1-b) x Dev + b x |Sample - Est| with b = 1/4. RTO = Est + 4 x Dev. Samples from retransmitted segments are ignored (Karn's rule).", ),
  C("Timeout and backoff", "If an ack does not arrive within RTO the segment is retransmitted and RTO is doubled (exponential backoff). cwnd is reset to 1 MSS.", ),
  C("Fast retransmit and SACK", "Three duplicate ACKs imply a segment was lost while later ones arrived: retransmit immediately. Selective ACK (SACK) lists received blocks so the sender resends only holes.")],
 [rttv, rt_seq],
 [EX("RTO calculator", "def rto_trace(samples, a=0.125, b=0.25):\n    est, dev = samples[0], samples[0] / 2\n    for i, s in enumerate(samples):\n        if i:\n            dev = (1 - b) * dev + b * abs(s - est)\n            est = (1 - a) * est + a * s\n        print(s, round(est, 2), round(dev, 2), round(est + 4 * dev, 2))\n\nrto_trace([100, 120, 140, 90, 300, 110])", "python",
     [(("sample %d" % smp[i]), "est %.2f, dev %.2f, RTO %.2f" % rr_[i][1:]) for i in range(len(smp))], expl="The 300 ms outlier raises DevRTT, so RTO grows a lot (safety margin) while EstimatedRTT moves little.")],
 ["RTO = EstRTT + 4 x DevRTT.", "Timeout doubles the RTO and resets cwnd.", "3 dup ACKs trigger fast retransmit."],
 ["Using samples from retransmitted segments (ambiguous): Karn's rule says skip them."]))

write_topics("40-transport.json", topics)
