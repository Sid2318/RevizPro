from cn_lib import *
import ipaddress, json, os, math

def crc_rem(data, gen):
    d = list(map(int, data)) + [0] * (len(gen) - 1); g = list(map(int, gen))
    for i in range(len(data)):
        if d[i]:
            for j in range(len(g)): d[i + j] ^= g[j]
    return "".join(map(str, d[-(len(gen) - 1):]))

qs = []
def add(*a):
    qs.append(Q(*a, i=len(qs)))

# ---- Fundamentals
tt = 1500 * 8 / 10e6 * 1000; pp = 2000e3 / 2e8 * 1000
add("Delays", "A 1500-byte packet is sent on a 10 Mbps link that is 2000 km long (signal speed 2 x 10^8 m/s). What are the transmission and propagation delays?", "1.2 ms and 10 ms", ["12 ms and 1 ms", "1.2 ms and 100 ms", "0.12 ms and 10 ms"], "Transmission = 12000 bits / 10^7 bps = %.1f ms. Propagation = 2x10^6 m / 2x10^8 m/s = %.0f ms." % (tt, pp))
sf = 3 * (1000 * 8 / 1e6) * 1000
add("Switching", "A 1000-byte packet crosses 3 links in series, each 1 Mbps, store-and-forward, ignoring propagation and queuing. End-to-end delay?", "24 ms", ["8 ms", "16 ms", "32 ms"], "Each hop needs L/R = 8000/10^6 = 8 ms, and the packet is fully received before forwarding: 3 x 8 = %d ms." % sf)
add("Switching", "Which statement about packet switching versus circuit switching is TRUE?", "Packet switching shares links statistically, so it supports more users with bursty traffic", ["Circuit switching needs no set-up phase", "Packet switching reserves bandwidth for each call", "Circuit switching has variable per-packet delay"], "Packet switching multiplexes statistically and has queuing delay; circuit switching reserves capacity after a set-up phase.")
add("OSI and TCP/IP", "Which layer of the TCP/IP model is responsible for process-to-process delivery?", "Transport", ["Network (Internet)", "Link", "Application"], "IP delivers host to host; the transport layer uses ports to reach the right process.")
add("OSI and TCP/IP", "In the OSI model, which layer handles encryption/compression and data representation?", "Presentation", ["Session", "Transport", "Data link"], "Presentation (layer 6) deals with syntax, encryption and compression; in TCP/IP it is part of the application layer.")
add("Encapsulation", "The unit of data at the data link layer is called a", "Frame", ["Segment", "Packet", "Bit stream"], "Link layer: frame; network: packet/datagram; transport: segment (TCP) or datagram (UDP).")
add("Network Devices", "A device that forwards frames using MAC addresses and creates a separate collision domain per port is a", "Switch", ["Hub", "Repeater", "Router"], "Hubs and repeaters share one collision domain; routers work at layer 3 and separate broadcast domains.")
add("Network Devices", "Which device separates broadcast domains (without VLANs)?", "Router", ["Switch", "Hub", "Bridge"], "Broadcasts are not forwarded by routers; switches, hubs and bridges flood them.")
# ---- Data link
d, g = "1101011011", "10011"; r = crc_rem(d, g)
add("Error Detection", "Compute the CRC for data 1101011011 with generator 10011 (x^4+x+1). The 4-bit remainder appended is", r, [x for x in ["0000", "1110", "1001", "0101", "0111"] if x != r][:3], "Append 4 zeros, divide by 10011 using XOR (mod-2); remainder = %s (verified by code). Transmitted word: %s%s." % (r, d, r))
assert crc_rem(d + r, g) == "0000"
add("Error Detection", "A CRC with a generator of degree r (r check bits) can detect all burst errors of length", "up to r bits", ["up to r/2 bits", "up to 2r bits", "of any length"], "Burst errors of length <= r are always detected; longer bursts are detected with probability 1 - 2^-r (approx).")
add("Error Detection", "Even parity is added to the data 1011001. Which is the transmitted 8-bit word?", "10110010", ["10110011", "01011001", "11011001"], "1011001 has four 1s (even already), so the parity bit is 0.")
add("Error Detection", "What is the 16-bit one's-complement checksum idea used by IP, TCP and UDP?", "Add all 16-bit words with carry wrap-around, then complement the sum", ["XOR all bytes", "Polynomial division by a generator", "Count the number of 1 bits"], "The receiver sums everything including the checksum; the result must be all ones.")
k = 0
while 2 ** k < 11 + k + 1: k += 1
add("Error Correction", "How many parity (check) bits does a Hamming code need for 11 data bits?", str(k), [str(x) for x in (3, 5, 6)], "Need 2^r >= m + r + 1: 2^%d = %d >= 11 + %d + 1 = %d." % (k, 2 ** k, k, 11 + k + 1))
add("Error Correction", "The minimum Hamming distance of a code is 5. How many errors can it detect and correct (max)?", "detect 4, correct 2", ["detect 5, correct 2", "detect 2, correct 4", "detect 4, correct 4"], "Detect d-1 = 4 errors; correct floor((d-1)/2) = 2.")
add("Flow Control", "With a k-bit sequence number, the maximum sender window of Go-Back-N is", "2^k - 1", ["2^k", "2^(k-1)", "k"], "GBN window <= 2^k - 1; Selective Repeat window <= 2^(k-1).")
add("Flow Control", "With 3-bit sequence numbers, the maximum sender window in Selective Repeat is", str(2 ** 2), ["7", "8", "2"], "SR needs sender window + receiver window <= 2^k, so each is 2^(k-1) = 4.")
Lb = 1000 * 8; R = 1e6; prop = 0.05; tt_ = Lb / R; util = tt_ / (tt_ + 2 * prop)
add("Flow Control", "Stop-and-wait: frame 1000 bytes, link 1 Mbps, one-way propagation 50 ms. What is the link utilisation (ignore ack size)?", "%.1f%%" % (util * 100), ["50%", "8%", "0.8%"], "T_t = 8 ms, cycle = 8 + 2 x 50 = 108 ms. U = 8/108 = %.1f%%." % (util * 100))
w = math.ceil((tt_ + 2 * prop) / tt_)
add("Flow Control", "For the same link (T_t = 8 ms, RTT = 100 ms), what window size is needed in a sliding-window protocol for 100% utilisation?", str(w), ["8", "13", "100"], "W >= 1 + 2 x T_p/T_t = 1 + 100/8 = 13.5, so %d frames." % w)
add("MAC Protocols", "The maximum efficiency of pure ALOHA and slotted ALOHA are respectively", "18.4% and 36.8%", ["36.8% and 18.4%", "50% and 100%", "18.4% and 50%"], "Pure: G e^(-2G) max 1/(2e); slotted: G e^(-G) max 1/e.")
Bw = 10e6; Tp = 25.6e-6; minf = 2 * Tp * Bw / 8
add("MAC Protocols", "In CSMA/CD on a 10 Mbps LAN with a round-trip propagation time of 51.2 microseconds, the minimum frame size is", "64 bytes", ["32 bytes", "128 bytes", "512 bytes"], "Frame time must be >= RTT: 10^7 x 51.2x10^-6 = 512 bits = %d bytes." % int(minf * 1))
add("MAC Protocols", "After the 3rd collision, an Ethernet station chooses K at random from", "0 .. 7", ["0 .. 3", "0 .. 2", "0 .. 15"], "Binary exponential backoff: after n collisions K is in 0..2^n - 1; n=3 gives 0..7.")
add("Ethernet", "What is the minimum Ethernet frame size (header + payload + FCS) and the maximum payload (MTU)?", "64 bytes and 1500 bytes", ["46 bytes and 1500 bytes", "64 bytes and 1518 bytes", "72 bytes and 1500 bytes"], "Min frame 64 B (so min payload 46 B, padded); max payload 1500 B; max frame 1518 B.")
add("ARP", "ARP is used to", "map a known IP address to a MAC address on the local network", ["map a MAC address to a domain name", "assign IP addresses automatically", "find the route to a remote network"], "ARP request is a broadcast, reply is unicast; it works inside one broadcast domain.")
add("Switching Basics", "When a switch receives a frame whose destination MAC is not in its table, it", "floods it out of all ports except the incoming one", ["drops it", "sends it back on the incoming port", "sends it to the router"], "Unknown unicast is flooded; the source MAC is learned from the incoming port.")
add("VLANs", "The 802.1Q tag inserted in a frame carries a VLAN ID of how many bits?", "12 bits (4094 usable VLANs)", ["8 bits", "16 bits", "10 bits (1022 VLANs)"], "802.1Q: 4-byte tag with 12-bit VID, 0 and 4095 reserved.")
# ---- Network
def sub(ip, pl):
    n = ipaddress.ip_network("%s/%d" % (ip, pl), strict=False); return n
n1 = sub("192.168.10.77", 26)
add("CIDR and Subnetting", "What are the network and broadcast addresses of 192.168.10.77/26?", "%s and %s" % (n1.network_address, n1.broadcast_address), ["192.168.10.0 and 192.168.10.63", "192.168.10.64 and 192.168.10.255", "192.168.10.77 and 192.168.10.127"], "Block size 64: 77 lies in 64..127. Network .64, broadcast .127, hosts .65-.126 (62).")
n2 = sub("172.16.35.200", 20)
add("CIDR and Subnetting", "What is the network address of 172.16.35.200/20?", str(n2.network_address), ["172.16.32.1", "172.16.35.0", "172.16.48.0"], "Third octet 35 in blocks of 16: 32. Network %s, broadcast %s." % (n2.network_address, n2.broadcast_address))
assert str(n2.network_address) == "172.16.32.0" and str(n2.broadcast_address) == "172.16.47.255"
add("CIDR and Subnetting", "How many usable host addresses does a /27 network have?", str(2 ** 5 - 2), ["32", "62", "27"], "32 - 27 = 5 host bits; 2^5 - 2 = 30.")
add("CIDR and Subnetting", "A department needs 500 hosts. What is the longest prefix (smallest block) that fits?", "/23", ["/24", "/22", "/25"], "2^9 - 2 = 510 >= 500 needs 9 host bits, prefix 32 - 9 = 23. /24 gives only 254.")
s = ipaddress.ip_network("192.168.0.0/24"), ipaddress.ip_network("192.168.1.0/24")
sm = list(ipaddress.collapse_addresses(s))
add("CIDR and Subnetting", "Summarise 192.168.0.0/24 and 192.168.1.0/24 into one route.", str(sm[0]), ["192.168.0.0/25", "192.168.0.0/22", "192.168.1.0/23"], "Adjacent, aligned blocks merge by dropping one prefix bit: %s." % sm[0])
add("IPv4 Addressing", "Which of these is a private IPv4 address?", "172.31.4.9", ["172.32.4.9", "192.169.1.1", "11.0.0.1"], "Private: 10/8, 172.16.0.0-172.31.255.255 (172.16/12), 192.168/16.")
add("IPv4 Addressing", "Class B addresses have a first octet in the range", "128 - 191", ["1 - 126", "192 - 223", "224 - 239"], "A 1-126, B 128-191, C 192-223, D 224-239 multicast, E 240-255.")
add("IPv6", "The IPv6 address 2001:0db8:0000:0000:0000:ff00:0042:8329 is shortened to", str(ipaddress.ip_address("2001:0db8:0000:0000:0000:ff00:0042:8329")), ["2001:db8:0:0::ff00:42:8329", "2001:db8::ff00::8329", "2001:db8:ff00:42:8329"], "Drop leading zeros and replace ONE run of zero groups with ::.")
add("IPv6", "Which statement about IPv6 is FALSE?", "Routers fragment oversized packets", ["There is no broadcast", "NDP replaces ARP", "The header has a fixed 40-byte length"], "In IPv6 only the source fragments (after Path MTU Discovery); routers do not.")
per = (1500 - 20) // 8 * 8; last = 3980 - 2 * per
add("IP Fragmentation", "A 4000-byte IP datagram (20-byte header) passes a link with MTU 1500. What are the offset field and MF flag of the LAST fragment?", "offset 370, MF = 0", ["offset 2960, MF = 0", "offset 370, MF = 1", "offset 185, MF = 0"], "Data per fragment = 1480; the last starts at 2960 bytes: 2960/8 = 370. It carries %d bytes of data and has MF = 0." % last)
add("IP Fragmentation", "What does a router do when TTL reaches 0?", "Drops the packet and sends ICMP Time Exceeded to the source", ["Forwards it with TTL reset", "Fragments it", "Sends it back to the previous router only"], "This prevents loops and powers traceroute.")
add("NAT", "In PAT (NAT overload), how does the router distinguish replies for different internal hosts sharing one public IP?", "By the translated port number in its NAT table", ["By the MAC address", "By the TTL value", "By the DNS name"], "Each connection gets a unique public port; the table maps it back to private IP:port.")
add("DHCP", "The correct order of DHCP messages is", "Discover, Offer, Request, Acknowledge", ["Request, Offer, Discover, Acknowledge", "Offer, Discover, Acknowledge, Request", "Discover, Request, Offer, Acknowledge"], "DORA over UDP 67/68; first two are broadcast because the client has no IP.")
add("ICMP", "Traceroute discovers routers on the path by sending packets with increasing", "TTL values", ["packet sizes", "port numbers", "sequence numbers"], "Each router that reduces TTL to 0 reports itself with ICMP Time Exceeded.")
add("Routing", "Distance-vector routing (RIP) is limited to a maximum hop count of", "15", ["16", "255", "100"], "RIP treats 16 as infinity. This bounds count-to-infinity.")
add("Link-State and OSPF", "Dijkstra's algorithm, as used in OSPF, runs on", "the complete topology each router learns by flooding LSAs", ["only neighbour distance vectors", "the AS-path of BGP", "the routing table of the default gateway"], "Link-state routers each hold the whole map and compute shortest paths.")
add("BGP", "BGP is classified as a", "path-vector protocol running over TCP port 179", ["distance-vector protocol over UDP", "link-state protocol over IP", "path-vector protocol over UDP 520"], "BGP uses AS paths and policy to choose routes between autonomous systems.")
# ---- Transport
add("Ports and Multiplexing", "A TCP connection is uniquely identified by", "source IP, source port, destination IP, destination port", ["destination IP and port only", "source port and destination port", "MAC addresses"], "UDP sockets use only destination IP and port; TCP uses the full 4-tuple.")
add("UDP", "The UDP header is how many bytes, and which of these fields is NOT in it?", "8 bytes; sequence number", ["20 bytes; sequence number", "8 bytes; checksum", "8 bytes; length"], "UDP header: source port, destination port, length, checksum (4 x 2 bytes).")
add("TCP Segment", "A TCP segment with seq = 5001 carries 1000 bytes of data. The ACK number sent by the receiver is", "6001", ["6000", "5002", "1000"], "Ack = next expected byte = 5001 + 1000.")
add("TCP Connection", "In a three-way handshake the client sends SYN with seq = 100. The server replies with", "SYN+ACK with ack = 101", ["ACK with ack = 100", "SYN+ACK with ack = 100", "ACK with ack = 101 only"], "The SYN consumes one sequence number, so ack = 101.")
add("TCP Connection", "Which TCP state does the side that closes first end in, before CLOSED?", "TIME_WAIT", ["CLOSE_WAIT", "LAST_ACK", "FIN_WAIT_1"], "TIME_WAIT lasts 2 x MSL so the final ACK can be re-sent and old segments expire.")
add("TCP States", "A server shows thousands of sockets stuck in CLOSE_WAIT. The most likely cause is", "the application is not closing sockets after the peer closed", ["a SYN flood", "network congestion", "clock skew"], "CLOSE_WAIT means the peer's FIN was acknowledged but the local app has not called close().")
add("TCP Sliding Window", "Link 10 Mbps, RTT 40 ms, segment 1500 bytes. About how many segments must be in flight to fill the pipe (BDP)?", "34", ["4", "12", "400"], "BDP = 10^7 x 0.04 = 400,000 bits = 33.3 segments of 12,000 bits, so 34.")
add("TCP Flow Control", "The receiver has a 5000-byte buffer, LastByteRcvd = 4000 and LastByteRead = 3000. The advertised window is", "4000", ["1000", "5000", "2000"], "rwnd = RcvBuffer - (LastByteRcvd - LastByteRead) = 5000 - 1000.")
add("TCP Flow Control", "Why does a sender with a zero receive window keep sending 1-byte probes?", "A lost window-update ACK would otherwise deadlock the connection", ["To measure bandwidth", "To keep NAT mappings", "To trigger slow start"], "The persist timer ensures the sender learns when the window reopens.")
# congestion
add("TCP Congestion Control", "A TCP Reno connection has cwnd = 20 MSS when 3 duplicate ACKs arrive. What are ssthresh and cwnd afterwards (ignoring the +3 inflation)?", "ssthresh = 10, cwnd = 10", ["ssthresh = 10, cwnd = 1", "ssthresh = 20, cwnd = 10", "ssthresh = 5, cwnd = 5"], "Reno fast recovery halves cwnd and stays in congestion avoidance. Tahoe would set cwnd = 1.")
add("TCP Congestion Control", "A timeout occurs when cwnd = 16 MSS. For both Tahoe and Reno, the new ssthresh and cwnd are", "8 and 1", ["8 and 8", "16 and 1", "1 and 8"], "A timeout is a severe signal: ssthresh = cwnd/2, cwnd = 1, and slow start restarts.")
seq_ = []; c = 1
for _ in range(5): seq_.append(c); c = min(c * 2, 16)
add("TCP Congestion Control", "Slow start with ssthresh = 16, starting at cwnd = 1 MSS. What is cwnd at the start of RTT 1, 2, 3, 4, 5?", ", ".join(map(str, seq_)), ["1, 2, 3, 4, 5", "1, 2, 4, 8, 12", "2, 4, 8, 16, 32"], "cwnd doubles each RTT until it reaches ssthresh (16), then grows by 1 per RTT.")
add("TCP Congestion Control", "AIMD stands for", "additive increase, multiplicative decrease", ["adaptive increase, multiple delay", "additive increase, minimum delay", "automatic increase, mean decrease"], "+1 MSS per RTT, halve on loss. It converges to a fair share between competing flows.")
est = 100; dev = 50
for s_ in [120]:
    dev = 0.75 * dev + 0.25 * abs(s_ - est); est = 0.875 * est + 0.125 * s_
rto = est + 4 * dev
add("RTT and Retransmission", "EstimatedRTT = 100 ms, DevRTT = 50 ms. A new sample of 120 ms arrives (alpha = 1/8, beta = 1/4). The new RTO (EstimatedRTT + 4 x DevRTT) is", "%.2f ms" % rto, ["300 ms", "%.2f ms" % (est + 4 * 50), "120 ms"], "Dev = 0.75 x 50 + 0.25 x |120 - 100| = %.2f; Est = 0.875 x 100 + 0.125 x 120 = %.1f; RTO = %.2f." % (dev, est, rto))
add("RTT and Retransmission", "TCP's fast retransmit is triggered by", "three duplicate ACKs", ["a zero window", "an RST segment", "a FIN timeout"], "Duplicate ACKs imply later segments arrived while one was lost, so retransmit without waiting for RTO.")
# ---- Application
add("HTTP Basics", "Which HTTP method is idempotent but NOT safe?", "PUT", ["GET", "POST", "HEAD"], "PUT changes state but repeating it has the same effect. GET/HEAD are safe; POST is neither.")
add("HTTP Basics", "HTTP status 304 means", "Not Modified: the cached copy is still valid", ["Moved Permanently", "Not Found", "Service Unavailable"], "It answers a conditional GET (If-None-Match / If-Modified-Since) without a body.")
add("HTTP Basics", "A page has 1 HTML file and 4 images, RTT = 50 ms, transmission time ignored. Non-persistent HTTP, serial requests: total time?", "500 ms", ["250 ms", "300 ms", "550 ms"], "Each object needs 2 RTT (TCP + request): 5 x 2 x 50 = 500 ms.")
add("HTTP Versions", "What problem does HTTP/3 (QUIC) solve compared with HTTP/2?", "TCP-level head-of-line blocking", ["Lack of header compression", "Text-based parsing", "No multiplexing"], "QUIC streams are independent over UDP, so one lost packet does not stall all streams.")
add("HTTP Caching", "Cache-Control: no-store means", "the response must not be stored by any cache", ["the cache may store it but must revalidate", "cache for one hour", "only private caches may store it"], "no-cache = store but revalidate; no-store = never store.")
add("DNS", "In iterative DNS resolution of www.example.com, what does a root server return?", "A referral to the .com TLD servers", ["The IP address of www.example.com", "The mail server", "The authoritative servers of example.com"], "Root servers only know TLD servers; TLD refers to the authoritative server.")
add("DNS", "Which DNS record type maps an alias to a canonical name?", "CNAME", ["A", "MX", "PTR"], "A = IPv4, MX = mail exchanger, PTR = reverse lookup.")
add("DNS", "RTT to resolver 10 ms, root 30 ms, TLD 40 ms, authoritative 50 ms. Cold-cache lookup time?", "130 ms", ["90 ms", "50 ms", "120 ms"], "10 + 30 + 40 + 50 = 130 ms.")
add("Email", "Which protocol is used to RETRIEVE email and leave it synchronised on the server?", "IMAP", ["SMTP", "POP3", "FTP"], "SMTP pushes mail; POP3 downloads (and usually deletes); IMAP keeps it on the server.")
add("FTP", "FTP uses which pair of connections?", "Control on TCP 21 and data on TCP 20 or a negotiated port", ["Only TCP 21", "UDP 69 and UDP 21", "TCP 22 and TCP 21"], "Separate control and data connections: FTP sends control out of band.")
add("TLS and HTTPS", "How many round trips does a TLS 1.3 full handshake need before encrypted application data can be sent by the client?", "1 RTT", ["2 RTT", "3 RTT", "0 RTT always"], "TLS 1.2 needs 2 RTT; TLS 1.3 needs 1 (0-RTT only for resumed sessions).")
add("TLS and HTTPS", "In HTTPS, what is the asymmetric cryptography mainly used for?", "Authenticating the server and agreeing on the session key", ["Encrypting every web page", "Compressing data", "Hashing passwords"], "Bulk data uses fast symmetric ciphers such as AES-GCM.")
add("CDN", "A CDN edge cache has latency 20 ms for hits and 140 ms for misses. With a 90% hit ratio the average latency is", "32 ms", ["20 ms", "26 ms", "50 ms"], "0.9 x 20 + 0.1 x 140 = 18 + 14 = 32 ms.")
# ---- Security
P, g_, a, b = 23, 5, 6, 15
K = pow(pow(g_, b, P), a, P)
add("Asymmetric Cryptography", "Diffie-Hellman with p = 23, g = 5, Alice's secret a = 6, Bob's secret b = 15. The shared secret is", str(K), ["8", "19", "5"], "A = 5^6 mod 23 = 8, B = 5^15 mod 23 = 19, K = 19^6 mod 23 = 8^15 mod 23 = 2.")
cph = pow(65, 17, 3233)
add("Asymmetric Cryptography", "Toy RSA with p = 61, q = 53, e = 17 (n = 3233). Encrypting m = 65 gives c =", str(cph), ["65", "3233", "2753"], "c = 65^17 mod 3233 = %d; the private exponent d = 2753 recovers 65." % cph)
add("Symmetric Cryptography", "How many symmetric keys are needed so that each pair among 100 people can talk privately?", str(100 * 99 // 2), ["100", "200", "9900"], "n(n-1)/2 = 4950. Public-key cryptography needs only 100 key pairs.")
add("Hashes and Signatures", "A digital signature is created by", "encrypting the message hash with the sender's private key", ["encrypting the message with the receiver's public key", "hashing the message with a shared secret", "encrypting the hash with the receiver's private key"], "Anyone can verify using the sender's public key: integrity, authentication, non-repudiation.")
add("Firewalls", "A stateful firewall differs from a stateless packet filter because it", "tracks connection state so replies to allowed connections pass automatically", ["inspects only the MAC address", "works only at layer 7", "cannot filter by port"], "It keeps a connection table (like NAT) and checks TCP state.")
add("VPN", "IPsec ESP in tunnel mode", "encrypts and encapsulates the entire original IP packet in a new IP packet", ["encrypts only the TCP payload", "only authenticates, no encryption", "works only between hosts"], "Tunnel mode is used by gateways; transport mode protects just the payload.")
add("Network Attacks", "A SYN flood exhausts which server resource?", "The backlog of half-open (SYN_RCVD) connections", ["The DNS cache", "The ARP table", "Disk space"], "SYN cookies defend by not storing state until the final ACK.")
add("Network Attacks", "A DNS reflection attack works because", "the attacker spoofs the victim's source IP in small queries that trigger large replies", ["DNS uses TCP", "resolvers have weak passwords", "root servers are overloaded"], "UDP lacks source validation; responses are much larger than queries (amplification).")
add("Socket Programming", "In a TCP server, what does accept() return?", "A new socket connected to the client, while the listening socket keeps listening", ["The listening socket itself", "The client's IP only", "A UDP socket"], "One listening socket, one new connected socket per client.")
add("Socket Programming", "A client calls send() twice with 100 bytes each. The server's single recv(1024) may return", "any number of bytes from 1 to 200, since TCP is a byte stream", ["exactly 100 bytes", "exactly 200 bytes", "always two messages"], "TCP has no message boundaries; applications must frame messages with length prefixes or delimiters.")
add("Socket Programming", "Which socket type and call pair is used for a UDP receiver?", "SOCK_DGRAM with bind() and recvfrom()", ["SOCK_STREAM with listen() and accept()", "SOCK_DGRAM with connect() and accept()", "SOCK_STREAM with recvfrom()"], "UDP has no listen/accept; recvfrom also returns the sender's address.")

assert len(qs) >= 45, len(qs)
for q in qs:
    assert len(q["options"]) == 4 and len(set(q["options"])) == 4 and 0 <= q["answer"] < 4, q
p = os.path.join(ROOT, "quiz-1.json")
json.dump(qs, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("quiz", len(qs))

cheat = {"sections": [
 {"title": "Delays and Basics", "items": [["Transmission delay", "L / R (bits / bps)"], ["Propagation delay", "d / s (about 2x10^8 m/s in cable)"], ["Store-and-forward, N links", "N x L/R (+ propagation)"], ["Utilisation (stop-and-wait)", "T_t / (T_t + 2 T_p)"], ["Window for 100% use", "1 + 2 T_p / T_t"], ["TCP/IP layers", "Application, Transport, Internet, Link"]]},
 {"title": "Data Link", "items": [["CRC", "append r zeros, mod-2 divide by generator, remainder = check bits"], ["Hamming", "2^r >= m + r + 1; parity at powers of 2"], ["Min distance d", "detect d-1, correct (d-1)/2"], ["GBN / SR window", "2^k - 1 / 2^(k-1)"], ["Pure / slotted ALOHA", "18.4% / 36.8%"], ["CSMA/CD min frame", "2 x T_p x bandwidth (64 B on 10 Mbps Ethernet)"], ["Ethernet", "64-1518 B frame, MTU 1500, backoff K in 0..2^n-1"], ["Switch", "learns source MAC, floods unknown, 1 collision domain per port"]]},
 {"title": "Network Layer", "items": [["Usable hosts", "2^h - 2"], ["Block size", "256 - mask octet"], ["Network", "IP AND mask; broadcast = host bits 1"], ["Private ranges", "10/8, 172.16/12, 192.168/16"], ["Fragment offset", "bytes/8; data per fragment = floor((MTU-20)/8) x 8"], ["ICMP", "echo 8/0, time exceeded 11, unreachable 3"], ["DHCP", "Discover, Offer, Request, Ack (UDP 67/68)"], ["RIP / OSPF / BGP", "distance vector (max 15) / link state (Dijkstra) / path vector (TCP 179)"], ["IPv6", "128 bit, no broadcast, no router fragmentation, NDP"]]},
 {"title": "Transport", "items": [["UDP header", "8 bytes: ports, length, checksum"], ["TCP header", "20-60 bytes, seq counts bytes, ack = next expected"], ["Handshake", "SYN, SYN+ACK, ACK; ack = seq+1"], ["Teardown", "FIN, ACK, FIN, ACK; TIME_WAIT = 2 MSL"], ["BDP", "bandwidth x RTT"], ["rwnd", "RcvBuffer - (LastByteRcvd - LastByteRead)"], ["Slow start / CA", "double per RTT / +1 MSS per RTT"], ["3 dup ACK", "Tahoe cwnd=1; Reno cwnd=ssthresh=cwnd/2"], ["Timeout", "ssthresh=cwnd/2, cwnd=1 (both)"], ["RTO", "Est + 4 Dev; Est = 7/8 Est + 1/8 S; Dev = 3/4 Dev + 1/4 |S-Est|"]]},
 {"title": "Application", "items": [["HTTP methods", "GET/HEAD/OPTIONS safe; GET/PUT/DELETE idempotent"], ["Status", "2xx ok, 3xx redirect, 4xx client, 5xx server; 304 not modified"], ["HTTP/2 vs /3", "multiplexing over TCP / QUIC over UDP"], ["DNS", "UDP 53; root -> TLD -> authoritative; A, AAAA, CNAME, MX, NS, PTR"], ["Email", "SMTP push (25/587), POP3 110, IMAP 143"], ["FTP", "control 21, data 20; passive mode"], ["TLS 1.3", "1 RTT; asymmetric for key exchange, symmetric for data"], ["Ports", "SSH 22, HTTP 80, HTTPS 443, DNS 53, DHCP 67/68"]]},
 {"title": "Security and Sockets", "items": [["Symmetric", "AES, same key; n(n-1)/2 keys"], ["Asymmetric", "RSA (factoring), DH (discrete log); public encrypts, private signs"], ["Hash / HMAC / signature", "fingerprint / hash+shared key / hash+private key"], ["Firewall", "ordered rules, first match, default deny, stateful tracks connections"], ["VPN", "tunnel + encryption; IPsec ESP, tunnel vs transport"], ["Attacks", "SYN flood, amplification DDoS, ARP/DNS spoofing, SQLi, XSS"], ["TCP socket calls", "server: socket, bind, listen, accept; client: socket, connect"], ["UDP socket calls", "sendto / recvfrom, no connection"]]}],
 "extra": [{"title": "Subnet masks", "rows": [["/24", "255.255.255.0 : 254 hosts"], ["/25", "255.255.255.128 : 126"], ["/26", "255.255.255.192 : 62"], ["/27", "255.255.255.224 : 30"], ["/28", "255.255.255.240 : 14"], ["/29", "255.255.255.248 : 6"], ["/30", "255.255.255.252 : 2"]]},
  {"title": "Well-known ports", "rows": [["20/21", "FTP data/control"], ["22", "SSH / SFTP"], ["25", "SMTP"], ["53", "DNS"], ["67/68", "DHCP"], ["80", "HTTP"], ["110", "POP3"], ["143", "IMAP"], ["179", "BGP"], ["443", "HTTPS / QUIC"]]},
  {"title": "Protocol numbers", "rows": [["1", "ICMP"], ["6", "TCP"], ["17", "UDP"], ["89", "OSPF"], ["50", "IPsec ESP"]]}]}
json.dump(cheat, open(os.path.join(ROOT, "cheatsheet-1.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("cheat ok")
