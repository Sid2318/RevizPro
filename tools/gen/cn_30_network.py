from cn_lib import *
import cn_net as N, ipaddress
S = "Network Layer"
topics = []

# IPv4 addressing and classes
cls_rows = [["A", "0xxxxxxx", "1 - 126", "255.0.0.0 (/8)", "126", "16,777,214"], ["B", "10xxxxxx", "128 - 191", "255.255.0.0 (/16)", "16,384", "65,534"], ["C", "110xxxxx", "192 - 223", "255.255.255.0 (/24)", "2,097,152", "254"],
            ["D", "1110xxxx", "224 - 239", "multicast", "-", "-"], ["E", "1111xxxx", "240 - 255", "reserved", "-", "-"]]
def klass(ip):
    f = int(ip.split(".")[0])
    return 0 if f < 128 else 1 if f < 192 else 2 if f < 224 else 3 if f < 240 else 4
cols = ["Class", "First bits", "First octet", "Default mask", "Networks", "Hosts/net"]
frs = [("IPv4 address = 32 bits, written as 4 decimal octets. The first bits tell the (old) class. Look at the FIRST OCTET of an address to find its class.", [tbl("Classful addressing", cols, cls_rows)])]
for ip in ["10.4.7.9", "172.16.5.1", "192.168.1.20", "224.0.0.5"]:
    k = klass(ip)
    frs.append(("%s: first octet %s -> Class %s." % (ip, ip.split(".")[0], "ABCDE"[k]), [tbl("Classful addressing", cols, cls_rows, {k: "found"})]))
frs.append(("Special ranges. Private (not routed on the Internet): 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16. Loopback: 127.0.0.0/8 (127.0.0.1 = this machine). APIPA: 169.254.0.0/16 (no DHCP answer).", [tbl("Special ranges", ["Range", "Use"], [["10.0.0.0/8", "private"], ["172.16.0.0 - 172.31.255.255", "private"], ["192.168.0.0/16", "private"], ["127.0.0.0/8", "loopback"], ["169.254.0.0/16", "link-local (APIPA)"], ["255.255.255.255", "limited broadcast"]], {0: "active", 1: "active", 2: "active"})]))
topics.append(T("ipv4-addressing", S, "🏠", "IPv4 Addressing and Classes", "An IPv4 address is a 32-bit number identifying an interface; it splits into a network part and a host part.",
 [C("Structure", "32 bits written as four decimal octets (192.168.1.20). Each octet is 0-255. The address has a network ID (which network) and a host ID (which device in it). Total space 2^32 = about 4.3 billion.", "Phone number: area code (network) + local number (host)."),
  C("Classful addressing", "Class A starts with bit 0 (1-126, /8), B starts with 10 (128-191, /16), C starts with 110 (192-223, /24), D (224-239) is multicast, E (240-255) is reserved. Replaced by CIDR in 1993 because classes wasted addresses.", ),
  C("Special addresses", "Network address (host bits all 0) names the network. Broadcast address (host bits all 1) reaches everyone in it. 127.0.0.1 is loopback. Private ranges (RFC 1918) are reusable inside LANs and need NAT to reach the Internet.", ),
  C("Interfaces, not hosts", "An IP belongs to a network interface, so a router with 3 ports has 3 addresses. Addresses are assigned by IANA -> RIRs -> ISPs; inside a LAN by DHCP or by hand.")],
 [table("Classes and special ranges", frs)],
 [EX("Python: classify an address", "import ipaddress\nfor s in ['10.4.7.9', '172.20.1.1', '8.8.8.8', '127.0.0.1']:\n    ip = ipaddress.ip_address(s)\n    print(s, 'private' if ip.is_private else 'public', 'loopback' if ip.is_loopback else '')", "python",
     [("10.4.7.9", "private (class A range)"), ("172.20.1.1", "private (172.16/12)"), ("8.8.8.8", "public"), ("127.0.0.1", "private-looking + loopback")])],
 ["Class A /8, B /16, C /24 by first octet.", "Private: 10/8, 172.16/12, 192.168/16.", "Network address = host bits 0, broadcast = host bits 1."],
 ["Forgetting 172.16-172.31 is private but 172.32.x.x is public."]))

# CIDR and subnetting
sv, net, h = N.subnet_visual("192.168.10.77", 26)
splv, subs = N.split_visual("192.168.1.0/24", 26)
vl = N.vlsm()
masks = []
for pl in range(24, 31):
    m = str(ipaddress.ip_network("0.0.0.0/%d" % pl).netmask)
    masks.append("/%d = %s: block %d, hosts %d" % (pl, m, 2 ** (32 - pl), 2 ** (32 - pl) - 2))
topics.append(T("cidr-subnetting", S, "✂️", "CIDR and Subnetting", "CIDR notation (a.b.c.d/n) lets the network part be any length; subnetting splits a network into smaller ones.",
 [C("CIDR notation", "Classless Inter-Domain Routing writes the network part length after a slash: 192.168.10.77/26 means the first 26 bits are the network. The subnet mask is those 26 ones followed by zeros: 255.255.255.192.", "A zip code of flexible length: the longer the prefix, the smaller the area."),
  C("Subnet formulas", "Host bits h = 32 - n. Usable hosts = 2^h - 2 (minus network and broadcast). Subnets from borrowing b bits = 2^b. Block size = 256 - mask octet (e.g. 256 - 192 = 64).", ),
  C("The 3-step recipe", "1) Write the mask. 2) Network = IP AND mask. 3) Broadcast = network with all host bits 1. First host = network + 1, last host = broadcast - 1.", ),
  C("VLSM and summarisation", "VLSM gives each subnet a size that fits (largest first). Route summarisation merges adjacent prefixes into one shorter prefix: 192.168.0.0/24 + 192.168.1.0/24 = 192.168.0.0/23. This keeps routing tables small.")],
 [sv, splv],
 [EX("Subnetting with Python", "import ipaddress\nn = ipaddress.ip_network('192.168.10.77/26', strict=False)\nprint('network  ', n.network_address)\nprint('broadcast', n.broadcast_address)\nprint('mask     ', n.netmask)\nprint('hosts    ', n.num_addresses - 2)\nprint('range    ', n.network_address + 1, '-', n.broadcast_address - 1)", "python",
     [("mask /26", "255.255.255.192"), ("77 in binary", "01001101"), ("AND 11000000", "01000000 = 64 -> network 192.168.10.64"), ("OR 00111111", "01111111 = 127 -> broadcast 192.168.10.127"), ("range", "192.168.10.65 - 192.168.10.126 (62 hosts)")]),
  EX("VLSM plan for 192.168.5.0/24", dry=[(name + " (%d hosts)" % hh, "%s  (block %d, %d usable)" % (n, n.num_addresses, n.num_addresses - 2)) for name, hh, n in vl], expl="Allocate the biggest requirement first so blocks stay aligned. Quick table: " + "; ".join(masks)),
  EX("Same-subnet test", dry=[("A = 192.168.10.70/26, B = 192.168.10.130/26", "A network 10.64, B network 10.128"), ("Different networks", "traffic must go through a router"), ("A = ...70, C = ...100", "both network 10.64 -> same subnet, direct delivery")])],
 ["Hosts = 2^h - 2.", "Block size = 256 - mask octet.", "Network = IP AND mask.", "Summarise by shortening the prefix."],
 ["Forgetting to subtract 2 for network and broadcast.", "/31 point-to-point links (RFC 3021) are an exception that use both addresses."]))

# IPv6
import ipaddress as ip_
full = "2001:0db8:0000:0000:0000:ff00:0042:8329"
groups = full.split(":")
f = [{"note": "IPv6 = 128 bits = 8 groups of 4 hex digits, written 2001:0db8:0000:0000:0000:ff00:0042:8329. That is long, so there are two shortening rules.", "cells": groups}]
g2 = [g.lstrip("0") or "0" for g in groups]
f.append({"note": "Rule 1: drop leading zeros in each group (0db8 -> db8, 0042 -> 42, 0000 -> 0).", "cells": g2, "states": {"1": "new", "6": "new", "2": "new", "3": "new", "4": "new"}})
f.append({"note": "Rule 2: replace ONE longest run of all-zero groups with '::' (here groups 3-5). Only once per address, or it would be ambiguous.", "cells": g2, "states": {"2": "remove", "3": "remove", "4": "remove"}})
comp = str(ip_.ip_address(full)); assert comp == "2001:db8::ff00:42:8329"
f.append({"note": "Result: %s. The reverse (expansion) fills the :: with enough zero groups to reach 8 groups." % comp, "cells": ["2001", "db8", "::", "ff00", "42", "8329"], "states": {"2": "found"}})
v6 = arr("Compressing an IPv6 address", f)
v6t = table("IPv6 address types", [("Types you must know. The first bits (prefix) tell the type.", [tbl("IPv6 types", ["Type", "Prefix", "Example", "Meaning"], [["Global unicast", "2000::/3", "2001:db8::1", "public, routable"], ["Link-local", "fe80::/10", "fe80::1", "this link only, auto-configured"], ["Unique local", "fc00::/7", "fd12:3456::1", "private (like 10/8)"], ["Multicast", "ff00::/8", "ff02::1", "all nodes on link (replaces broadcast)"], ["Loopback", "::1/128", "::1", "this host"]])]),
  ("There is no broadcast in IPv6: multicast and anycast are used. ARP is replaced by Neighbor Discovery (NDP, over ICMPv6).", [tbl("IPv6 types", ["Type", "Prefix", "Example", "Meaning"], [["Global unicast", "2000::/3", "2001:db8::1", "public, routable"], ["Link-local", "fe80::/10", "fe80::1", "this link only, auto-configured"], ["Unique local", "fc00::/7", "fd12:3456::1", "private (like 10/8)"], ["Multicast", "ff00::/8", "ff02::1", "all nodes on link (replaces broadcast)"], ["Loopback", "::1/128", "::1", "this host"]], {3: "found"})])])
topics.append(T("ipv6", S, "🔢", "IPv6 Basics", "IPv6 uses 128-bit addresses to fix IPv4 exhaustion and simplifies the packet header.",
 [C("Why IPv6", "IPv4 has about 4.3 billion addresses and they ran out. IPv6 has 2^128 (about 3.4 x 10^38). Every device can have a public address, so NAT is no longer needed.", "Going from 5-digit to 40-digit phone numbers."),
  C("Address format", "8 groups of 16 bits in hex, separated by colons. Leading zeros can be dropped and one run of zero groups becomes '::'. The usual split is a 64-bit network prefix + 64-bit interface ID.", ),
  C("Better header", "Fixed 40-byte header, no checksum, no fragmentation by routers (only the source fragments, using PMTU discovery), extension headers for options. Fields: version, traffic class, flow label, payload length, next header, hop limit, source, destination.", ),
  C("Autoconfiguration and transition", "SLAAC: a host builds its own address from the router's prefix (via ICMPv6 Router Advertisement) plus its interface ID, no DHCP needed. NDP replaces ARP. Transition: dual stack (both), tunnelling (6in4), translation (NAT64).")],
 [v6, v6t],
 [EX("Python IPv6 helper", "import ipaddress\na = ipaddress.ip_address('2001:0db8:0000:0000:0000:ff00:0042:8329')\nprint(a.compressed)   # 2001:db8::ff00:42:8329\nprint(a.exploded)\nn = ipaddress.ip_network('2001:db8:abcd::/48')\nprint(n.num_addresses)  # 2**80", "python",
     [("space", "2^128 = 3.4e38 addresses"), ("/64 subnet", "2^64 hosts per LAN"), ("compressed", comp)])],
 ["128-bit, 8 groups of hex, :: once.", "No broadcast, no ARP (NDP), no router fragmentation.", "fe80::/10 = link-local, 2000::/3 = global."],
 ["Using :: twice in one address."]))

# IP header & fragmentation
hdr = ["Ver 4", "IHL 4", "ToS 8", "Total Len 16", "ID 16", "Flags 3", "Frag Offset 13", "TTL 8", "Protocol 8", "Checksum 16", "Src IP 32", "Dst IP 32"]
hn = ["Version: 4 for IPv4.", "Header length in 32-bit words (min 5 = 20 bytes).", "Type of service / DSCP: priority marking.", "Total length of header + data in bytes (max 65535).", "Identification: same value in all fragments of one datagram.", "Flags: bit DF (don't fragment) and MF (more fragments).", "Fragment offset: position of this fragment's data in units of 8 bytes.", "TTL: decremented at each router; at 0 the packet is dropped and ICMP Time Exceeded is sent.", "Protocol of the payload: 1 = ICMP, 6 = TCP, 17 = UDP.", "Header checksum, recomputed at every hop because TTL changes.", "Source IP address.", "Destination IP address."]
hf = [{"note": "The IPv4 header: 20 bytes minimum (160 bits). Numbers show bit widths.", "cells": hdr}] + [{"note": hn[i], "cells": hdr, "states": {str(i): "active"}} for i in range(12)]
hv = arr("IPv4 header fields", hf)
# fragmentation
total, mtu, hl = 4000, 1500, 20
data = total - hl
per = (mtu - hl) // 8 * 8
frs_ = []; off = 0; rows = []
while data > 0:
    size = min(per, data); mf = 1 if data > size else 0
    rows.append(["Frag %d" % (len(rows) + 1), size + hl, size, off // 8, mf]); data -= size; off += size
fcols = ["fragment", "total length", "data bytes", "offset (x8)", "MF"]
ft = [("A 4000-byte datagram (20-byte header + 3980 data) must cross a link with MTU 1500. Each fragment can carry at most 1500 - 20 = 1480 data bytes, and 1480 is divisible by 8 (offsets are counted in 8-byte units).", [tbl("Fragments", fcols, [])])]
for i in range(len(rows)):
    r = rows[i]
    ft.append(("Fragment %d: carries %d data bytes starting at byte %d, so offset = %d/8 = %d, MF = %d%s. Total length = %d + 20 = %d." % (i + 1, r[2], r[3] * 8, r[3] * 8, r[3], r[4], " (last fragment)" if r[4] == 0 else "", r[2], r[1]), [tbl("Fragments", fcols, rows[:i + 1], {i: "new"})]))
ft.append(("The destination reassembles using ID (same), offset and MF. If any fragment is lost, the WHOLE datagram is discarded, which is why fragmentation is avoided (Path MTU Discovery uses the DF bit).", [tbl("Fragments", fcols, rows, {0: "found", 1: "found", 2: "found"})]))
assert [r[2] for r in rows] == [1480, 1480, 1020] and [r[3] for r in rows] == [0, 185, 370]
topics.append(T("ip-header-fragmentation", S, "📨", "IP Header and Fragmentation", "The IPv4 header carries addressing and delivery controls; fragmentation splits packets that exceed a link's MTU.",
 [C("What the header does", "20-byte fixed part: version, header length, total length, ID/flags/offset (fragmentation), TTL (loop protection), protocol (who gets the payload), header checksum, source and destination IP. Options can extend it up to 60 bytes.", ),
  C("TTL", "Starts at e.g. 64 or 128. Every router subtracts 1. At 0 the packet is dropped and an ICMP Time Exceeded message goes back. This stops routing loops and powers traceroute.", "A letter that expires after 64 post offices."),
  C("MTU and fragmentation", "MTU = largest packet a link can carry (Ethernet 1500). A bigger packet is fragmented: all fragments share the ID, offset says where each belongs, MF=1 on all but the last. Only the destination reassembles.", ),
  C("Fragment arithmetic", "Data per fragment = floor((MTU - header)/8) x 8. Offset (in 8-byte units) = bytes before this fragment / 8. Last fragment has MF = 0.")],
 [hv, table("Fragmenting a 4000-byte datagram (MTU 1500)", ft)],
 [EX("Fragment calculator", "def fragment(total, mtu, hdr=20):\n    data = total - hdr\n    per = (mtu - hdr) // 8 * 8\n    off, out = 0, []\n    while data > 0:\n        size = min(per, data)\n        mf = 1 if data > size else 0\n        out.append((size + hdr, off // 8, mf))\n        data -= size; off += size\n    return out\n\nprint(fragment(4000, 1500))", "python",
     [("frag 1", "len 1500, offset 0, MF=1"), ("frag 2", "len 1500, offset 185, MF=1"), ("frag 3", "len 1040, offset 370, MF=0"), ("check", "1480 + 1480 + 1020 = 3980 data bytes")])],
 ["Offset is in 8-byte units.", "MF=1 on all but the last fragment.", "Routers fragment; only the destination reassembles.", "TTL kills loops."],
 ["Computing offset in bytes instead of 8-byte units."]))

# NAT
nat = seq("NAT/PAT: many private hosts share one public IP", ["PC 192.168.1.10", "NAT Router", "Server 93.184.216.34"],
 [("PC 192.168.1.10", "NAT Router", "src 192.168.1.10:5000 -> dst 93.184.216.34:80"), ("NAT Router", "Server 93.184.216.34", "src 203.0.113.5:61001 -> dst 93.184.216.34:80"), ("Server 93.184.216.34", "NAT Router", "src 93.184.216.34:80 -> dst 203.0.113.5:61001"), ("NAT Router", "PC 192.168.1.10", "src 93.184.216.34:80 -> dst 192.168.1.10:5000")],
 ["The PC uses its private address and an ephemeral source port 5000.", "The router REWRITES the source to its public IP and a unique port 61001 and stores the mapping 192.168.1.10:5000 <-> 203.0.113.5:61001 in the NAT table.", "The server sees only the public address and replies to it.", "The router looks up port 61001 in its table, rewrites the destination back to 192.168.1.10:5000 and forwards it inside."],
 {0: {"NAT Router": "table empty"}, 2: {"NAT Router": "5000 <-> 61001"}})
natt = table("NAT translation table fills as hosts connect", [
 ("Two PCs behind one public IP both use source port 5000. PAT keeps them apart by choosing different public ports.", [tbl("NAT table", ["private IP:port", "public IP:port", "destination"], [])]),
 ("PC1 opens a connection to a web server.", [tbl("NAT table", ["private IP:port", "public IP:port", "destination"], [["192.168.1.10:5000", "203.0.113.5:61001", "93.184.216.34:80"]], {0: "new"})]),
 ("PC2 uses the same private port 5000, but gets public port 61002. This is Port Address Translation.", [tbl("NAT table", ["private IP:port", "public IP:port", "destination"], [["192.168.1.10:5000", "203.0.113.5:61001", "93.184.216.34:80"], ["192.168.1.11:5000", "203.0.113.5:61002", "93.184.216.34:80"]], {1: "new"})]),
 ("A reply to 203.0.113.5:61002 matches row 2 and goes to PC2 only. An unsolicited packet matching no row is dropped, which is why NAT acts like a basic firewall.", [tbl("NAT table", ["private IP:port", "public IP:port", "destination"], [["192.168.1.10:5000", "203.0.113.5:61001", "93.184.216.34:80"], ["192.168.1.11:5000", "203.0.113.5:61002", "93.184.216.34:80"]], {1: "found"})])])
topics.append(T("nat-pat", S, "🔁", "NAT and PAT", "Network Address Translation lets many private hosts share one public IPv4 address by rewriting headers at the router.",
 [C("Why NAT", "IPv4 addresses are scarce. Homes and companies use private ranges inside and one (or a few) public addresses outside. The NAT router translates in both directions.", "A company switchboard: many internal extensions, one public phone number."),
  C("Types", "Static NAT: one private to one public (for servers). Dynamic NAT: pool of public IPs. PAT / NAT overload (most common): many private hosts to ONE public IP, told apart by port number.", ),
  C("How PAT works", "Outgoing packet: rewrite source IP:port to public IP:unique port and remember it in the NAT table. Incoming: look up destination port, rewrite back. Checksums are recomputed.", ),
  C("Drawbacks", "Breaks end-to-end addressing, hard for inbound connections (needs port forwarding or hole punching), problems for P2P/VoIP, adds state in the router. IPv6 removes the need.")],
 [nat, natt],
 [EX("Port forwarding rule (Linux iptables)", "# masquerade outgoing traffic (PAT)\niptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE\n\n# forward public port 8080 to a private web server\niptables -t nat -A PREROUTING -p tcp --dport 8080 -j DNAT --to-destination 192.168.1.50:80", "bash", expl="DNAT rewrites the destination for inbound traffic; MASQUERADE is source NAT with the router's current address.")],
 ["PAT = NAT with ports, one public IP for many hosts.", "Mapping is created by outbound traffic.", "Inbound needs port forwarding."],
 ["Treating NAT as a real security feature: it is a side effect, not a firewall policy."]))

# DHCP
dh = seq("DHCP DORA: Discover, Offer, Request, Acknowledge", ["Client", "DHCP Server"],
 [("Client", "DHCP Server", "DISCOVER (src 0.0.0.0, dst 255.255.255.255)"), ("DHCP Server", "Client", "OFFER (IP 192.168.1.50, lease 8h)"), ("Client", "DHCP Server", "REQUEST (I accept 192.168.1.50)"), ("DHCP Server", "Client", "ACK (mask, gateway, DNS, lease)")],
 ["A new client has no IP. It broadcasts DISCOVER from 0.0.0.0 (UDP: client port 68, server port 67): 'Is there a DHCP server?'", "The server picks a free address and OFFERs it with the lease time. (Several servers may offer.)", "The client broadcasts a REQUEST for one offer, so other servers know theirs was declined.", "The server confirms with ACK and sends the settings: subnet mask, default gateway, DNS servers, lease time. The client can now use the address."],
 {0: {"Client": "INIT (no IP)"}, 4: {"Client": "BOUND 192.168.1.50"}})
topics.append(T("dhcp", S, "🎫", "DHCP", "DHCP automatically gives a host its IP address, mask, gateway and DNS server.",
 [C("Why DHCP", "Typing addresses by hand does not scale and causes conflicts. A DHCP server leases addresses from a pool and hands out the whole configuration.", "A hotel front desk giving each guest a room number for the length of the stay."),
  C("DORA", "Discover (broadcast), Offer, Request (broadcast), Acknowledge. Runs over UDP ports 67 (server) and 68 (client). Broadcasts are used because the client has no address yet.", ),
  C("Lease and renewal", "Addresses are leased for a time. At 50% (T1) the client unicasts a renewal to the same server, at 87.5% (T2) it broadcasts to any server. If the lease expires the client must start over.", ),
  C("Relay agents", "Broadcasts do not cross routers. A DHCP relay agent on the router forwards requests to a central server, so one server can serve many subnets.")],
 [dh],
 [EX("Inspecting DHCP info", "$ ip addr show eth0 | grep inet\n    inet 192.168.1.50/24 brd 192.168.1.255 scope global dynamic eth0\n$ ip route | grep default\ndefault via 192.168.1.1 dev eth0\n$ cat /etc/resolv.conf\nnameserver 192.168.1.1", "bash", expl="'dynamic' marks a DHCP lease; the gateway and DNS server also came from the ACK.")],
 ["DORA = Discover, Offer, Request, Ack.", "UDP 67/68, uses broadcast.", "Gives IP + mask + gateway + DNS + lease."],
 ["Thinking the offer already assigns the address: the ACK does."]))

# ICMP
ping = seq("ping and traceroute with TTL", ["Source", "Router 1", "Router 2", "Destination"],
 [("Source", "Destination", "traceroute probe TTL=1"), ("Router 1", "Source", "ICMP Time Exceeded (from R1)", True), ("Source", "Destination", "probe TTL=2"), ("Router 2", "Source", "ICMP Time Exceeded (from R2)", True), ("Source", "Destination", "probe TTL=3"), ("Destination", "Source", "ICMP Port Unreachable / Echo Reply", True)],
 ["Traceroute sends the first probe with TTL=1. It goes toward the destination but Router 1 will use up the TTL.", "Router 1 decrements TTL to 0, drops the packet and tells the source with ICMP Time Exceeded. The source learns hop 1 = Router 1 and measures the time.", "Next probe with TTL=2 passes Router 1 (TTL becomes 1).", "Router 2 drops it at TTL 0 and reports. Hop 2 found.", "TTL=3 survives both routers and reaches the destination.", "The destination answers (Port Unreachable for UDP probes, or Echo Reply for ICMP probes). Done: the path is R1, R2, destination."])
topics.append(T("icmp", S, "📣", "ICMP, Ping and Traceroute", "ICMP is IP's error and diagnostics companion; ping and traceroute are built on it.",
 [C("What ICMP is", "Internet Control Message Protocol runs directly inside IP (protocol 1). It reports problems (destination unreachable, time exceeded, redirect) and supports queries (echo request/reply). It does not carry user data.", "The postal service's 'return to sender' notes."),
  C("Ping", "Sends ICMP Echo Request (type 8) and waits for Echo Reply (type 0). It reports the round-trip time (RTT) and packet loss, proving connectivity at layer 3.", ),
  C("Traceroute", "Sends probes with TTL 1, 2, 3... Each router that drops a probe returns ICMP Time Exceeded (type 11), revealing the path hop by hop. Linux sends UDP probes, Windows tracert uses ICMP echo.", ),
  C("Common types", "0 Echo Reply, 3 Destination Unreachable (codes: net, host, port, fragmentation needed), 5 Redirect, 8 Echo Request, 11 Time Exceeded.")],
 [ping],
 [EX("Ping and traceroute output", "$ ping -c 3 example.com\nPING example.com (93.184.216.34) 56(84) bytes of data.\n64 bytes from 93.184.216.34: icmp_seq=1 ttl=56 time=11.9 ms\n64 bytes from 93.184.216.34: icmp_seq=2 ttl=56 time=12.1 ms\n64 bytes from 93.184.216.34: icmp_seq=3 ttl=56 time=11.8 ms\n--- 3 packets transmitted, 3 received, 0% packet loss ---\n\n$ traceroute example.com\n 1  192.168.1.1   1.2 ms\n 2  10.20.0.1     6.8 ms\n 3  93.184.216.34 11.9 ms", "bash", expl="ttl=56 is the remaining TTL; starting from 64 the packet crossed 8 routers.")],
 ["ICMP reports errors; it is not for data.", "Ping = echo request/reply.", "Traceroute = increasing TTL + Time Exceeded replies."],
 ["Concluding a host is down because ping fails: firewalls often block ICMP."]))

# Routing basics (LPM)
rt = [("192.168.1.0/24", "eth0", "connected"), ("10.0.0.0/8", "10.1.1.2", "static"), ("10.5.0.0/16", "10.1.1.3", "OSPF"), ("10.5.5.0/24", "10.1.1.4", "OSPF"), ("0.0.0.0/0", "203.0.113.1", "default")]
rcols = ["Destination", "Next hop", "Source"]
rows = [list(r) for r in rt]
fr_ = [("A router forwards each packet by looking up its destination IP in the routing table. The rule is LONGEST PREFIX MATCH: of all matching routes, the most specific (longest prefix) wins.", [tbl("Routing table", rcols, rows)])]
for dst in ["10.5.5.9", "10.5.7.1", "10.9.9.9", "8.8.8.8", "192.168.1.77"]:
    m = [(i, ipaddress.ip_network(r[0])) for i, r in enumerate(rt) if ipaddress.ip_address(dst) in ipaddress.ip_network(r[0])]
    i, n = max(m, key=lambda x: x[1].prefixlen)
    fr_.append(("Packet to %s matches %s. Longest is %s -> next hop %s." % (dst, ", ".join(str(x[1]) for x in m), n, rt[i][1]), [tbl("Routing table", rcols, rows, {j: ("found" if j == i else "dim") for j, _ in enumerate(rt)})]))
topics.append(T("routing-basics", S, "🧭", "Routing Basics: Static vs Dynamic", "Routing decides the path packets take; routers fill their tables by hand (static) or by talking to each other (dynamic).",
 [C("Forwarding vs routing", "Forwarding = moving ONE packet to the right output port using the table (fast, data plane). Routing = building the table (control plane).", "Forwarding is following the road sign; routing is drawing the map."),
  C("Static routing", "An admin types each route. Zero overhead, predictable, secure, but does not adapt to failures and does not scale. Good for stub networks and the default route (0.0.0.0/0).", ),
  C("Dynamic routing", "Routers exchange information and recompute paths when links change. Interior protocols (IGP) inside one organisation: RIP (distance vector), OSPF (link state), EIGRP. Exterior (EGP) between organisations: BGP.", ),
  C("Longest prefix match", "Several table entries can match one destination. The router picks the one with the longest prefix. The default route 0.0.0.0/0 matches everything but loses to any specific route. Ties between protocols are decided by administrative distance (static 1, OSPF 110, RIP 120).")],
 [table("Longest prefix match lookups", fr_)],
 [EX("Static route configuration", "# Linux\nip route add 10.5.0.0/16 via 10.1.1.3\nip route add default via 203.0.113.1\nip route show\n\n# Cisco\nip route 10.5.0.0 255.255.0.0 10.1.1.3", "bash")],
 ["Longest prefix wins.", "Static = manual; dynamic = protocols (RIP, OSPF, BGP).", "IGP inside an AS, EGP (BGP) between ASes."],
 ["Thinking the shortest-path route always wins: prefix length is checked first."]))

# Distance vector
dvv = N.dv_visual()
inf = 16
frm = [("Count-to-infinity: line A - B - C with link costs 1. A reaches C via B (cost 2), B reaches C directly (cost 1). Now the B-C link FAILS.", [tbl("Cost to C", ["round", "A's cost", "B's cost", "what happens"], [["before", 2, 1, "normal"]])])]
rows = [["before", 2, 1, "normal"]]
res = N.count_to_infinity(inf, 7)
for r in res:
    rows.append(r)
    frm.append((r[3] + ". Neither knows the other's route goes THROUGH itself, so the cost keeps growing by 2 each round." if r[0] != "start" else r[3] + ", but A still advertises 'C = 2'.", [tbl("Cost to C", ["round", "A's cost", "B's cost", "what happens"], [list(x) for x in rows], {len(rows) - 1: "error"})]))
frm.append(("It only stops at 'infinity' (16 in RIP), after many rounds. Fixes: split horizon (do not advertise a route back to the neighbour you learned it from), poison reverse (advertise it back as 16), hold-down timers, triggered updates. With poison reverse A tells B 'C = 16', so B never uses A and the failure is known immediately.", [tbl("Cost to C", ["round", "A's cost", "B's cost", "what happens"], [list(x) for x in rows] + [["poison reverse", 16, 16, "both know C is unreachable at once"]], {len(rows): "found"})]))
topics.append(T("distance-vector", S, "📊", "Distance Vector Routing (Bellman-Ford, RIP)", "Each router shares its distance table with neighbours and picks the cheapest next hop; simple but slow to react to bad news.",
 [C("Idea", "Every router keeps a vector of (destination, cost, next hop). Periodically it sends the vector to direct neighbours. Bellman-Ford update: D(x,y) = min over neighbours v of [ c(x,v) + D(v,y) ].", "Asking your friends 'how far is the station?' and trusting their answers plus the distance to the friend."),
  C("RIP", "Uses hop count as the metric, max 15 (16 = unreachable), updates every 30 s, UDP port 520. Slow convergence and small diameter, but trivial to configure.", ),
  C("Count-to-infinity", "Good news travels fast, bad news slowly: after a failure, two routers can keep telling each other about a route through the dead link, counting up until infinity.", ),
  C("Fixes", "Split horizon, poison reverse, hold-down timers, triggered updates, and a low infinity value (16).")],
 [dvv, table("Count-to-infinity problem", frm)],
 [EX("Bellman-Ford step in Python", "INF = 99\ncost = {('A','B'):2,('A','C'):5,('B','C'):1,('B','D'):4,('C','D'):2}\ncost.update({(v,u):w for (u,v),w in list(cost.items())})\nnodes = 'ABCD'\nD = {x:{y:(0 if x==y else cost.get((x,y),INF)) for y in nodes} for x in nodes}\nchanged = True\nwhile changed:\n    changed = False\n    for x in nodes:\n        for y in nodes:\n            for v in nodes:\n                if (x,v) in cost and cost[(x,v)] + D[v][y] < D[x][y]:\n                    D[x][y] = cost[(x,v)] + D[v][y]; changed = True\nprint(D['A'])   # {'A':0,'B':2,'C':3,'D':5}", "python",
     [("init", "A knows B=2, C=5, D=inf"), ("round 1", "A via B to C: 2+1 = 3 < 5"), ("round 2", "A via C to D: 3+2 = 5 (learned from B/C)"), ("final", "A: B=2, C=3, D=5")])],
 ["Distance vector = share the whole table with neighbours only.", "RIP: hop count, max 15, UDP 520.", "Count-to-infinity fixed by split horizon, poison reverse."],
 ["Thinking routers know the whole topology: that is link state."]))

# link state
dj, dist_ = N.dijkstra_visual()
topics.append(T("link-state-ospf", S, "🗺️", "Link State Routing and OSPF (Dijkstra)", "Each router floods its links to everyone, builds the full map, and runs Dijkstra to find shortest paths.",
 [C("Idea", "Each router learns its neighbours and link costs (Hello packets), floods this Link State Advertisement (LSA) to ALL routers, and so every router holds the same link-state database (the whole map). Then it computes shortest paths locally.", "Everyone gets the same city map and plans their own route."),
  C("Dijkstra", "Start at the source with distance 0. Repeatedly pick the unvisited node with the smallest tentative distance, mark it final and relax its edges: if d(u)+w < d(v) update d(v). Complexity O(E log V) with a priority queue.", ),
  C("OSPF", "Open Shortest Path First: IGP using link state, cost based on bandwidth, runs directly over IP (protocol 89), supports areas (area 0 backbone) to limit flooding, elects a Designated Router on broadcast networks, converges fast.", ),
  C("Compare with DV", "Link state: full map, fast convergence, more CPU/memory, no count-to-infinity. Distance vector: neighbours only, less memory, slow convergence, count-to-infinity.")],
 [dj],
 [EX("Dijkstra in Python", "import heapq\ndef dijkstra(adj, src):\n    dist = {n: float('inf') for n in adj}\n    dist[src] = 0\n    pq = [(0, src)]\n    while pq:\n        d, u = heapq.heappop(pq)\n        if d > dist[u]: continue\n        for v, w in adj[u]:\n            if d + w < dist[v]:\n                dist[v] = d + w\n                heapq.heappush(pq, (dist[v], v))\n    return dist\n# result from A: B=7, C=9, F=11, D=20, E=20", "python",
     [("start", "A=0, others inf"), ("pick A", "B=7, C=9, F=14"), ("pick B (7)", "C stays 9 (7+10=17), D=22"), ("pick C (9)", "F = 9+2 = 11, D = 9+11 = 20"), ("pick F (11)", "E = 11+9 = 20"), ("final", str({k: dist_[k] for k in sorted(dist_)}))])],
 ["Link state = flood LSAs, run Dijkstra.", "OSPF: cost from bandwidth, areas, protocol 89.", "Faster convergence than RIP."],
 ["Dijkstra needs non-negative link costs."]))

# BGP
an = [node("AS1", 90, 180, "AS 100", 90, 40, sub=["ISP A"]), node("AS2", 270, 80, "AS 200", 90, 40, sub=["ISP B"]), node("AS3", 270, 280, "AS 300", 90, 40, sub=["ISP C"]), node("AS4", 470, 180, "AS 400", 90, 40, sub=["Customer"]), node("AS5", 590, 300, "AS 500", 80, 40)]
ae = [edge("AS1", "AS2", directed=False), edge("AS1", "AS3"), edge("AS2", "AS4"), edge("AS3", "AS4"), edge("AS4", "AS5")]
bgp = diag("BGP path-vector: choosing a route to prefix 198.51.100.0/24", an, ae, [
    ("Each AS is an independently run network with a number (ASN). AS 400 owns prefix 198.51.100.0/24 and wants the world to reach it.",),
    ("AS 400 announces the prefix to neighbours AS 200 and AS 300 with AS_PATH = [400].", {"AS4": "current", "AS2": "active", "AS3": "active"}, {"AS2-AS4": "active", "AS3-AS4": "active"}, {"AS4": "path [400]"}),
    ("AS 200 and AS 300 prepend their own ASN and pass it on to AS 100: it hears [200 400] and [300 400].", {"AS2": "current", "AS3": "current", "AS1": "active"}, {"AS1-AS2": "active", "AS1-AS3": "active"}, {"AS1": "2 paths", "AS2": "[200 400]", "AS3": "[300 400]"}),
    ("AS 100 picks ONE best route. Policy first (highest LOCAL_PREF: customer > peer > provider), then shortest AS_PATH, then lowest MED, then lowest router ID. Both are length 2 here, so policy/tie-breakers decide: say it picks via AS 200.", {"AS1": "found", "AS2": "found", "AS4": "found"}, {"AS1-AS2": "found", "AS2-AS4": "found"}, {"AS1": "best [200 400]"}),
    ("Loop prevention: a router rejects any route whose AS_PATH already contains its own ASN. If the link AS2-AS4 fails, a withdrawal is sent and AS 100 switches to [300 400].", {"AS2": "error", "AS1": "visited", "AS3": "found"}, {"AS2-AS4": "error", "AS1-AS3": "found", "AS3-AS4": "found"}, {"AS1": "now [300 400]"}),
], (680, 340))
topics.append(T("bgp-as", S, "🌍", "BGP and Autonomous Systems", "BGP is the routing protocol of the Internet: it exchanges reachability between autonomous systems using policy, not just shortest path.",
 [C("Autonomous system", "An AS is a group of networks under one administrative control with a common routing policy, identified by an AS number (ASN). Examples: ISPs, universities, big companies. Inside an AS use an IGP (OSPF); between ASes use BGP.", "Each country has its own road rules; BGP is the treaty between countries."),
  C("Path-vector", "A BGP route to a prefix lists the AS_PATH it crossed. Routers prepend their ASN when forwarding. The path doubles as loop protection and as a coarse distance measure.", ),
  C("eBGP, iBGP, policy", "eBGP runs between ASes, iBGP between routers inside one AS to spread external routes. Business relationships (customer pays provider, peers swap traffic freely) drive policy through attributes like LOCAL_PREF, AS_PATH, MED.", ),
  C("Facts", "TCP port 179, incremental updates (announce and withdraw), slow convergence (minutes), very large tables (about 1M prefixes). Mistakes or attacks (route leaks, prefix hijacks) can misdirect traffic: RPKI helps.")],
 [bgp],
 [EX("A BGP route as seen by a router", "Network            Next Hop     LocPrf  AS Path\n*> 198.51.100.0/24  10.0.0.2       200   200 400 i\n*  198.51.100.0/24  10.0.1.2       100   300 400 i", "text", expl="'*>' marks the selected best path (higher LocPrf 200 wins before AS-path length is compared).")],
 ["BGP = path-vector EGP over TCP 179.", "Policy beats shortest path.", "AS_PATH prevents loops."],
 ["Thinking BGP picks the fastest path: it picks the policy-preferred one."]))

write_topics("30-network.json", topics)
