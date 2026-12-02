from cn_lib import *
import cn_crc as K, cn_arq as A
S = "Data Link Layer"
topics = []

# framing
topics.append(T("framing", S, "🧩", "Framing", "The link layer wraps packets in frames and needs a way to tell the receiver where each frame starts and ends.",
 [C("Why frame?", "The physical layer delivers a plain stream of bits. Framing cuts it into frames (header + payload + trailer) so errors, addresses and boundaries can be handled per frame.", "Like spaces and full stops that split a stream of letters into sentences."),
  C("Methods", "Fixed length (ATM cells), character count (length field; breaks if the count is corrupted), flag bytes with byte stuffing, flag bits with bit stuffing (HDLC flag 01111110), and physical-layer coding violations.", ),
  C("Byte stuffing", "If the payload contains the FLAG or ESC byte, the sender inserts an ESC before it. The receiver removes the ESC bytes again. PPP uses this.", "Escaping a quote inside a string: \\\" ."),
  C("Bit stuffing", "HDLC uses flag 01111110. After FIVE consecutive 1s in the payload the sender inserts a 0. The receiver removes a 0 that follows five 1s. So six 1s in a row can only be a flag.", )],
 [K.stuffing_visual()],
 [EX("Bit stuffing in code", "def bit_stuff(bits):\n    out, ones = '', 0\n    for b in bits:\n        out += b\n        ones = ones + 1 if b == '1' else 0\n        if ones == 5:\n            out += '0'      # stuffed bit\n            ones = 0\n    return out\n\nprint(bit_stuff('0111111011111'))", "python",
     [("input", "0111111011111"), ("after 5 ones", "011111|0 (insert 0)"), ("continue", "then 1 0 and five more ones -> insert 0"), ("result", K.bit_stuff('0111111011111'))])],
 ["Framing marks frame boundaries in a bit stream.", "Stuffing makes the delimiter unambiguous.", "Bit stuffing: insert 0 after five 1s."],
 ["Forgetting that stuffing makes the frame longer than the original payload."]))

# error detection
crcv, rem = K.crc_visual()
ckv, ck = K.checksum_visual()
pv = K.parity_visual()
topics.append(T("error-detection", S, "🔍", "Error Detection: Parity, Checksum, CRC", "Extra redundancy bits let the receiver notice that a frame was damaged in transit.",
 [C("Parity bit", "Add one bit so the number of 1s is even (even parity) or odd. Detects any odd number of flipped bits, misses even numbers. 2D parity can locate and fix a single bit.", "A teacher counting heads: the headcount must be even."),
  C("Internet checksum", "Add the data as 16-bit words with end-around carry, then take the one's complement. The receiver sums everything including the checksum and expects all ones (0xFFFF). Used in IP, TCP, UDP headers. Cheap, but weaker than CRC.", ),
  C("CRC: cyclic redundancy check", "Treat the message as a polynomial and divide it by a generator polynomial using modulo-2 (XOR) arithmetic. The remainder (n bits for a degree-n generator) is appended. If the receiver's remainder is not 0, the frame is corrupt. Ethernet uses CRC-32. Detects all burst errors up to the generator degree.", "A fingerprint of the data that is cheap to compute in hardware."),
  C("Detect vs correct", "Detection says 'something is wrong' and the frame is dropped or resent. Correction (Hamming, FEC) also repairs, but needs many more redundancy bits. Wired links use detection plus retransmission; noisy links (satellite, Wi-Fi) add correction.")],
 [crcv, ckv, pv],
 [EX("CRC in Python (modulo-2 division)", "def crc_remainder(data, gen):\n    n = len(gen) - 1\n    bits = list(map(int, data + '0' * n))\n    g = list(map(int, gen))\n    for i in range(len(data)):\n        if bits[i] == 1:\n            for k in range(len(g)):\n                bits[i + k] ^= g[k]\n    return ''.join(map(str, bits[-n:]))\n\nprint(crc_remainder('1101011011', '10011'))  # 1110", "python",
     [("data+zeros", "11010110110000"), ("remainder", rem), ("sent frame", "1101011011" + rem), ("receiver", "remainder 0000 -> OK")],
     "Generator 10011 = x^4 + x + 1. The sent frame is data followed by the 4-bit CRC."),
  EX("Even parity quick check", dry=[("1011001", "four 1s -> parity bit 0 -> 10110010"), ("1011011", "five 1s -> parity bit 1 -> 10110111"), ("received 10100010", "three 1s (odd) -> error detected"), ("received 10010010", "two bits flipped, still even -> MISSED")])],
 ["Parity detects odd-count errors only.", "CRC is the standard in link layers; checksum is used in IP/TCP/UDP.", "CRC remainder has n bits for a degree-n generator.", "Receiver remainder 0 = no error detected."],
 ["Believing CRC guarantees no error: it only makes undetected errors extremely unlikely."]))

# hamming
hv, hc = K.hamming_visual()
topics.append(T("error-correction", S, "🛠️", "Error Correction: Hamming Code", "Hamming codes add parity bits at power-of-two positions so the receiver can find and fix a single flipped bit.",
 [C("Redundancy to correct", "To fix errors you must know WHERE they are. Hamming code puts r parity bits so that 2^r >= m + r + 1 for m data bits. For 4 data bits r = 3, giving Hamming(7,4).", "Twenty questions: three yes/no checks can pinpoint one of 7 positions."),
  C("Parity positions", "Parity bits sit at positions 1, 2, 4, 8... Bit p covers every position whose binary index has bit p set. Position 3 (011) is covered by p1 and p2; position 7 (111) by p1, p2 and p4.", ),
  C("Syndrome", "The receiver recomputes each parity. The failed checks, read as a binary number, give the position of the wrong bit. Syndrome 0 means no (single) error.", ),
  C("Minimum distance", "Hamming distance = number of differing bits between two codewords. To detect d errors you need distance d+1; to correct t errors you need 2t+1. Hamming(7,4) has distance 3: corrects 1, detects 2.")],
 [hv],
 [EX("Hamming(7,4) encode and decode", "def encode(d):                       # d = [d1, d2, d3, d4]\n    c = [0] * 8                         # positions 1..7\n    c[3], c[5], c[6], c[7] = d\n    c[1] = c[3] ^ c[5] ^ c[7]\n    c[2] = c[3] ^ c[6] ^ c[7]\n    c[4] = c[5] ^ c[6] ^ c[7]\n    return c[1:]\n\ndef decode(code):\n    c = [0] + code\n    syn = 0\n    for p in (1, 2, 4):\n        s = 0\n        for q in range(1, 8):\n            if q & p: s ^= c[q]\n        if s: syn += p\n    if syn: c[syn] ^= 1                 # fix\n    return syn, [c[3], c[5], c[6], c[7]]\n\ncode = encode([1, 0, 1, 1])\nprint(code)            # [0,1,1,0,0,1,1]\ncode[5] ^= 1           # flip position 6\nprint(decode(code))    # (6, [1,0,1,1])", "python",
     [("data 1011", "d1=1 d2=0 d3=1 d4=1"), ("p1 (3,5,7)", "1^0^1 = 0"), ("p2 (3,6,7)", "1^1^1 = 1"), ("p4 (5,6,7)", "0^1^1 = 0"), ("codeword", hc), ("flip pos 6", "0110001"), ("syndrome", "p1 ok(0), p2 fail(2), p4 fail(4) -> 6")])],
 ["2^r >= m + r + 1.", "Parity at positions 1,2,4,8...", "Syndrome value = error position.", "Distance 3 corrects 1 bit error."],
 ["Counting parity positions from 0: Hamming positions start at 1."]))

# flow control / ARQ
sw = seq("Stop-and-Wait with a lost frame and a lost ACK", ["Sender", "Receiver"],
 [("Sender", "Receiver", "Frame 0"), ("Receiver", "Sender", "ACK 1"), ("Sender", "Receiver", "Frame 1 (LOST)", True), ("Sender", "Receiver", "Frame 1 (after timeout)"), ("Receiver", "Sender", "ACK 0 (LOST)", True), ("Sender", "Receiver", "Frame 1 (after timeout)"), ("Receiver", "Sender", "ACK 0")],
 ["Send frame 0 and start a timer, then WAIT.", "ACK 1 means 'got 0, send 1 next'. Timer stopped.", "Frame 1 is lost. The sender waits for an ACK that will never come.", "Timer expires: retransmit frame 1.", "The receiver got it and ACKed, but the ACK is lost.", "Timeout again: retransmit. The receiver sees sequence 1 again and knows it is a DUPLICATE (that is why 1-bit sequence numbers exist).", "Receiver discards the duplicate but re-sends ACK 0. Transfer continues."],
 {0: {"Sender": "send 0", "Receiver": "expect 0"}, 2: {"Sender": "send 1", "Receiver": "expect 1"}, 4: {"Sender": "timeout", "Receiver": "expect 0 (got 1)"}, 7: {"Sender": "send 0 next", "Receiver": "expect 0"}})
gbn = A.gbn()
srv = A.sr()
topics.append(T("flow-control", S, "🚦", "Flow Control and ARQ: Stop-and-Wait, Go-Back-N, Selective Repeat", "Sliding-window protocols keep a fast sender from overflowing a slow receiver and recover lost frames.",
 [C("Flow vs error control", "Flow control stops the sender from overwhelming the receiver. Error control (ARQ = Automatic Repeat reQuest) uses ACKs, timers and retransmission to fix lost or damaged frames. Sliding window does both.", "Reading a long text aloud: you wait for 'ok, got it' before continuing."),
  C("Stop-and-Wait", "Send one frame, wait for the ACK. Simple but slow: utilisation U = T_trans / (T_trans + 2 T_prop). On a long link the sender idles almost all the time.", ),
  C("Go-Back-N", "The sender may have up to N unACKed frames in flight. The receiver accepts only in-order frames and sends cumulative ACKs. On loss/timeout the sender goes back and resends the lost frame and ALL later ones. Receiver window = 1. Needs sequence numbers >= N+1.", ),
  C("Selective Repeat", "Receiver also has a window and buffers out-of-order frames, ACKing each one individually. Only the lost frame is resent. More efficient but more complex. Sequence number space must be >= 2N.")],
 [sw, gbn, srv],
 [EX("Window utilisation and sequence bits", dry=[("x","y")])],
 ["Stop-and-wait wastes the link; sliding window pipelines frames.", "GBN: receiver window 1, resend all after a loss. SR: receiver buffers, resend only the lost one.", "Max window: GBN = 2^n - 1, SR = 2^(n-1)."],
 ["Mixing up cumulative ACK (GBN) with individual ACK (SR)."]))
# fix the explanation numbers to be consistent
topics[-1]["examples"][0] = EX("Window utilisation and sequence bits", dry=[("T_trans = 1 ms, T_prop = 50 ms", "RTT = 100 ms, a = T_prop/T_trans = 50"), ("Stop-and-Wait", "U = 1 / (1 + 2a) = 1/101 = 0.99%"), ("Sliding window N = 51", "U = N / (1 + 2a) = 51/101 = 50.5%"), ("Full utilisation", "N >= 1 + 2a = 101 frames"), ("n-bit sequence numbers", "GBN max window = 2^n - 1; SR max window = 2^(n-1)")],
   expl="Utilisation of a sliding window = min(1, N / (1 + 2a)).")

# MAC access
alo_bars = [{"row": "Station A", "start": 0, "end": 2, "label": "A1", "color": 0}, {"row": "Station B", "start": 1, "end": 3, "label": "B1 (overlaps A1)", "color": 1},
            {"row": "Station A", "start": 5, "end": 7, "label": "A2 (after backoff)", "color": 0}, {"row": "Station B", "start": 8, "end": 10, "label": "B2 (after backoff)", "color": 1}]
alo = timeline("Pure ALOHA: send whenever you want", ["Station A", "Station B"], alo_bars,
  [{"time": t, "note": n} for t, n in [(0, "Pure ALOHA: no listening. A sends frame A1 at t=0 (frame time = 2)."), (2, "t=1..2: B started sending at t=1 while A1 was still on the air. COLLISION: both frames are garbled."), (3, "Neither gets an ACK. Each waits a random backoff before retrying."), (7, "A2 goes out cleanly at t=5-7."), (10, "B2 at t=8-10 also succeeds. Pure ALOHA max efficiency is 18.4% (1/2e); slotted ALOHA doubles it to 36.8% by forcing sends at slot starts.")]], 10)
cd = seq("CSMA/CD on a shared Ethernet bus", ["Station A", "Bus", "Station B"],
  [("Station A", "Bus", "A senses carrier: idle"), ("Station B", "Bus", "B senses carrier: idle"), ("Station A", "Bus", "A transmits"), ("Station B", "Bus", "B transmits (collision!)"), ("Bus", "Station A", "collision detected", True), ("Station A", "Bus", "JAM signal"), ("Station B", "Bus", "JAM signal"), ("Station A", "Bus", "A waits random backoff 0 slots, resends")],
  ["Listen before talking: the bus is idle.", "B also hears idle (A's signal has not reached B yet).", "A starts sending.", "B starts too before A's signal arrives. Signals overlap.", "Both keep listening while sending and notice the voltage mismatch.", "A sends a short jam so everyone knows.", "B jams as well.", "Binary exponential backoff: after k collisions wait random 0..2^k - 1 slot times (slot = 512 bit times). Retry."],
  {0: {"Station A": "ready", "Station B": "ready"}, 4: {"Station A": "COLLISION", "Station B": "COLLISION"}, 8: {"Station A": "backoff", "Station B": "backoff"}})
ca = seq("CSMA/CA with RTS/CTS (Wi-Fi)", ["Sender", "Access Point", "Other station"],
  [("Sender", "Access Point", "RTS"), ("Access Point", "Sender", "CTS"), ("Access Point", "Other station", "CTS (NAV: stay quiet)", True), ("Sender", "Access Point", "DATA"), ("Access Point", "Sender", "ACK")],
  ["Wi-Fi cannot detect collisions while sending, so it AVOIDS them. After DIFS idle time and a random backoff, the sender asks to send (RTS).", "The AP grants the medium with CTS.", "Other stations hear the CTS and set their NAV timer: they stay silent for the transfer (solves the hidden-terminal problem).", "Now the data goes through collision-free.", "Every frame must be ACKed: a missing ACK means a collision or loss, so retry with a bigger backoff window."])
topics.append(T("mac-protocols", S, "📡", "MAC and Access Protocols: ALOHA, CSMA/CD, CSMA/CA", "When many stations share one medium, a Medium Access Control protocol decides who may transmit when.",
 [C("The problem", "On a shared channel two simultaneous senders collide and both frames are lost. MAC protocols are either random access (ALOHA, CSMA), controlled access (polling, token passing) or channelisation (TDMA, FDMA).", "A group call where everyone may talk."),
  C("ALOHA", "Pure ALOHA: send any time; collision if frames overlap (vulnerable time 2T), efficiency max 18.4% at G = 0.5, S = G e^(-2G). Slotted ALOHA: send only at slot boundaries (vulnerable time T), max 36.8%, S = G e^(-G).", ),
  C("CSMA and CSMA/CD", "Carrier Sense Multiple Access: listen first. CSMA/CD (classic Ethernet) also listens WHILE sending, stops on collision, sends jam and backs off exponentially. A frame must last at least 2 x propagation time, so min Ethernet frame = 64 bytes. Not needed in full-duplex switched Ethernet.", "Polite conversation: wait for silence; if two start together, both stop and retry later."),
  C("CSMA/CA", "Wireless cannot hear collisions while sending (own signal drowns others). Wi-Fi avoids them: wait for idle + random backoff, optional RTS/CTS, and every frame is ACKed.", )],
 [alo, cd, ca],
 [EX("Numeric: minimum frame size for CSMA/CD", "# 10 Mbps Ethernet, max cable round-trip time (slot) = 51.2 microseconds\nrate = 10_000_000\nslot = 51.2e-6\nmin_bits = rate * slot\nprint(min_bits, 'bits =', min_bits / 8, 'bytes')   # 512 bits = 64 bytes\n\n# Slotted ALOHA efficiency at G = 1\nimport math\nprint(1 * math.exp(-1))   # 0.368", "python",
     [("rule", "Tx time >= 2 x propagation, so a sender is still sending when a collision echo returns"), ("calc", "10e6 x 51.2e-6 = 512 bits"), ("answer", "64 bytes")])],
 ["Pure ALOHA 18.4%, slotted ALOHA 36.8%.", "CSMA/CD: wired, detect collisions, min frame 64 B. CSMA/CA: wireless, avoid collisions, uses ACK/RTS/CTS.", "Backoff after k collisions: random in 0..2^k - 1 slots."],
 ["Using CSMA/CD for Wi-Fi: wireless nodes cannot sense a collision while transmitting."]))

# ethernet + MAC address
fields = ["Preamble", "SFD", "Dest MAC", "Src MAC", "Type", "Payload", "FCS"]
sizes = [7, 1, 6, 6, 2, "46-1500", 4]
ef = []
ef.append({"note": "An Ethernet II frame. Cells show field names; the pointer marks the field being explained.", "cells": fields, "states": {}})
expl = ["Preamble (7 bytes of 10101010): lets the receiver synchronise its clock.", "SFD (1 byte 10101011): 'Start Frame Delimiter', marks where the real frame begins.", "Destination MAC (6 bytes): who should accept this frame. FF:FF:FF:FF:FF:FF = broadcast.", "Source MAC (6 bytes): sender's hardware address.", "Type (2 bytes): which upper protocol is inside. 0x0800 = IPv4, 0x0806 = ARP, 0x86DD = IPv6. (Values <= 1500 mean length in old 802.3.)", "Payload (46 to 1500 bytes): the IP packet. Padded to 46 if shorter, so the frame is at least 64 bytes. 1500 = MTU.", "FCS (4 bytes): CRC-32 over dest MAC...payload. Bad CRC means the frame is dropped."]
for i, e in enumerate(expl):
    ef.append({"note": e + " [%s bytes]" % sizes[i], "cells": fields, "states": {str(i): "active"}, "pointers": {"here": i}})
ethv = arr("Anatomy of an Ethernet frame", ef)
mac_ex = EX("MAC address structure", "mac = 'A4:5E:60:C1:22:9F'\nfirst = int(mac.split(':')[0], 16)\nprint('multicast bit:', first & 1)     # 0 = unicast\nprint('locally administered:', (first >> 1) & 1)\nprint('OUI (vendor):', mac[:8])", "python",
   [("A4", "binary 1010 0100: bit0 = 0 unicast, bit1 = 0 globally unique"), ("OUI", "A4:5E:60 identifies the manufacturer"), ("Device part", "C1:22:9F assigned by the manufacturer"), ("Broadcast", "FF:FF:FF:FF:FF:FF")])
topics.append(T("ethernet-mac", S, "🏷️", "Ethernet Frame and MAC Addresses", "Ethernet is the dominant wired LAN technology; its frames carry 48-bit MAC addresses.",
 [C("MAC address", "A 48-bit hardware address written as six hex pairs (A4:5E:60:C1:22:9F). First 3 bytes = OUI (vendor), last 3 = device serial. It is flat (no location info), works only on the local link and is rewritten at every router hop, unlike an IP address.", "MAC is like your name (stays with you); IP is like your postal address (changes with where you live)."),
  C("Frame layout", "Preamble 7 B, SFD 1 B, Dest 6 B, Src 6 B, Type 2 B, Payload 46-1500 B, FCS 4 B. Without preamble/SFD the min frame is 64 B and the max is 1518 B.", ),
  C("Unicast, multicast, broadcast", "Unicast: one device. Multicast: group (first byte's lowest bit = 1, e.g. 01:00:5E... for IPv4 multicast). Broadcast: FF:FF:FF:FF:FF:FF, every device on the LAN accepts it.", ),
  C("Speeds and duplex", "Ethernet variants: 10BASE-T, 100BASE-TX, 1000BASE-T (Gigabit), 10 GbE and above over twisted pair or fibre. Switched full-duplex Ethernet has no collisions, so CSMA/CD is effectively unused.")],
 [ethv], [mac_ex],
 ["Ethernet frame: 14-byte header + payload + 4-byte FCS.", "Min frame 64 B, MTU 1500 B.", "MAC = 48 bits, local scope; broadcast = FF:FF:FF:FF:FF:FF."],
 ["Thinking MAC addresses are used across the Internet. They change at every hop."]))

# ARP
arp = seq("ARP: find the MAC for an IP on the same LAN", ["Host A (10.0.0.5)", "Switch", "Host B (10.0.0.9)"],
  [("Host A (10.0.0.5)", "Switch", "ARP request: who has 10.0.0.9? (dst FF:FF:FF:FF:FF:FF)"), ("Switch", "Host B (10.0.0.9)", "broadcast flooded to all ports"), ("Host B (10.0.0.9)", "Switch", "ARP reply: 10.0.0.9 is at 00:B2 (unicast)"), ("Switch", "Host A (10.0.0.5)", "reply forwarded"), ("Host A (10.0.0.5)", "Host B (10.0.0.9)", "IP packet in frame dst MAC 00:B2")],
  ["A knows B's IP but needs B's MAC to build the Ethernet frame. A broadcasts an ARP request on the LAN.", "The switch floods the broadcast. Every host receives it; only B recognises its own IP.", "B replies directly (unicast) with its MAC, and also caches A's mapping.", "The reply reaches A.", "A stores 10.0.0.9 -> 00:B2 in its ARP cache (typically ~minutes) and sends the real frame."],
  {0: {"Host A (10.0.0.5)": "ARP cache empty"}, 5: {"Host A (10.0.0.5)": "cache: .9 -> 00:B2"}})
topics.append(T("arp", S, "📖", "ARP: Address Resolution Protocol", "ARP maps a known IP address to the unknown MAC address on the same local network.",
 [C("The need", "IP addresses are logical; Ethernet needs a MAC address to deliver a frame. For a destination on the same subnet, a host ARPs for the destination. For other subnets it ARPs for the default gateway's MAC.", "You know a colleague's name (IP) but not which desk (MAC) - you shout the name across the room."),
  C("Request and reply", "Request is a broadcast: 'Who has IP X? Tell IP Y.' Reply is unicast to the asker. Messages ride directly in Ethernet frames (Type 0x0806), not in IP.", ),
  C("ARP cache", "Each host keeps an IP-to-MAC table with a timeout. `arp -a` shows it. Gratuitous ARP announces your own mapping (used on IP change or failover).", ),
  C("Weakness", "ARP has no authentication: anyone can answer. This enables ARP spoofing (poisoning) for man-in-the-middle attacks. Defences: Dynamic ARP Inspection, static entries, port security.")],
 [arp],
 [EX("Reading the ARP cache", "$ arp -a\n? (192.168.1.1) at 3c:52:82:aa:10:01 [ether] on eth0\n? (192.168.1.20) at b8:27:eb:9d:44:12 [ether] on eth0\n\n$ ip neigh\n192.168.1.1 dev eth0 lladdr 3c:52:82:aa:10:01 REACHABLE", "bash", expl="Each line is one learned IP-to-MAC mapping on this host.")],
 ["ARP: broadcast request, unicast reply.", "Different subnet: ARP for the gateway, not the final host.", "ARP is unauthenticated, so spoofable."],
 ["Thinking ARP crosses routers: broadcasts stay inside one LAN."]))

# switch learning (simulated)
hosts = {"A": 1, "B": 2, "C": 3, "D": 4}
mac = {"A": "AA", "B": "BB", "C": "CC", "D": "DD"}
table_ = {}
log = [("A", "B"), ("B", "A"), ("C", "A"), ("A", "C"), ("D", "BC")]
frames = []
def mt(): return tbl("MAC table", ["MAC", "Port"], [[m, p] for m, p in table_.items()] or [["(empty)", "-"]])
frames.append(("Switch with ports 1-4 holds hosts A,B,C,D (MACs AA,BB,CC,DD). The MAC table starts empty and is built by watching source addresses.", [mt(), tbl("Last frame", ["src", "dst", "action"], [["-", "-", "-"]])]))
for s, d in log:
    p = hosts[s]
    isnew = mac[s] not in table_
    table_[mac[s]] = p
    if d == "BC": 
        action = "dst unknown/broadcast -> FLOOD all ports except %d" % p
    elif mac[d] in table_:
        action = "dst known on port %d -> FORWARD only there" % table_[mac[d]] if table_[mac[d]] != p else "same port -> FILTER (drop)"
    else:
        action = "dst unknown -> FLOOD ports except %d" % p
    note = "Frame %s -> %s arrives on port %d. LEARN: %s lives on port %d%s. Then FORWARD: %s." % (s, "broadcast" if d == "BC" else d, p, mac[s], p, " (new entry)" if isnew else " (refresh)", action)
    rows = [[mac[s], mac[d] if d != "BC" else "FF (bcast)", action]]
    rs = {i: "new" for i, (m, _) in enumerate(table_.items()) if m == mac[s]}
    frames.append((note, [tbl("MAC table", ["MAC", "Port"], [[m, p_] for m, p_ in table_.items()], rs), tbl("Last frame", ["src", "dst", "action"], rows)]))
swl = table("Switch learning: the MAC table fills itself", frames)
topics.append(T("switch-learning", S, "🧠", "Switch Learning (MAC Table)", "A switch learns which MAC lives behind which port by reading source addresses, then forwards smartly.",
 [C("Learn", "For every incoming frame, the switch records source MAC -> arrival port in its MAC (CAM) table. Entries age out (default 300 s).", "A receptionist noting which door each visitor came through."),
  C("Forward / filter / flood", "If the destination MAC is in the table: forward to that port only (or filter if it is on the same port). If unknown, broadcast or multicast: flood out of every port except the incoming one.", ),
  C("Self-learning", "No configuration needed (transparent bridge). Loops would cause broadcast storms, so switches run Spanning Tree Protocol (STP) to block redundant links.", ),
  C("Why better than a hub", "After learning, traffic is private per port, collision domains are per port, and many conversations run in parallel at full speed.")],
 [swl],
 [EX("Switch logic in pseudo-code", "def on_frame(frame, in_port):\n    table[frame.src] = (in_port, now())        # learn\n    if frame.dst == BROADCAST or frame.dst not in table:\n        for p in ports:\n            if p != in_port: send(p, frame)    # flood\n    elif table[frame.dst].port != in_port:\n        send(table[frame.dst].port, frame)     # forward\n    # else: same segment, drop (filter)", "python")],
 ["Learn from the SOURCE address, forward by the DESTINATION address.", "Unknown or broadcast = flood.", "STP prevents loops."],
 ["Thinking the switch reads IP addresses: a Layer-2 switch only uses MACs."]))

# VLAN
vn = [node("SW1", 160, 100, "Switch 1", 100, 34), node("SW2", 480, 100, "Switch 2", 100, 34),
      node("a1", 60, 220, "A1 VLAN10", 90, 30), node("a2", 170, 220, "B1 VLAN20", 90, 30), node("b1", 440, 220, "A2 VLAN10", 90, 30), node("b2", 550, 220, "B2 VLAN20", 90, 30)]
ve = [edge("SW1", "SW2", "trunk (802.1Q)"), edge("SW1", "a1"), edge("SW1", "a2"), edge("SW2", "b1"), edge("SW2", "b2")]
vl = diag("Two VLANs across two switches", vn, ve, [
    ("VLANs split one physical LAN into several logical LANs. VLAN 10 (sales) and VLAN 20 (eng) share the switches.",),
    ("A1 broadcasts. Only VLAN 10 ports receive it: A2 gets it, B1 and B2 do not.", {"a1": "active", "SW1": "current", "SW2": "current", "b1": "found", "a2": "dim", "b2": "dim"}, {"SW1-a1": "active", "SW1-SW2": "active", "SW2-b1": "active"}),
    ("The trunk link carries both VLANs; frames get a 4-byte 802.1Q tag (VLAN ID) while on the trunk and lose it on access ports.", {"SW1": "current", "SW2": "current"}, {"SW1-SW2": "active"}),
    ("To talk between VLAN 10 and VLAN 20 you need a router (or a Layer-3 switch): 'router on a stick'.", {"a1": "active", "a2": "found"}, {}),
], (640, 280))
tag = arr("802.1Q tag inserted in the Ethernet frame", [
    {"note": "Normal frame.", "cells": ["Dst MAC", "Src MAC", "Type", "Payload", "FCS"]},
    {"note": "On a trunk, a 4-byte tag is inserted after Src MAC: TPID 0x8100 (2 B) + priority 3 bits + DEI 1 bit + VLAN ID 12 bits.", "cells": ["Dst MAC", "Src MAC", "802.1Q TAG", "Type", "Payload", "FCS"], "states": {"2": "new"}},
    {"note": "12-bit VLAN ID gives 4094 usable VLANs (0 and 4095 are reserved). FCS is recomputed.", "cells": ["Dst MAC", "Src MAC", "802.1Q TAG", "Type", "Payload", "FCS"], "states": {"2": "active", "5": "new"}}])
topics.append(T("vlans", S, "🧱", "VLANs", "A VLAN is a logical LAN carved out of physical switches, giving separate broadcast domains without separate hardware.",
 [C("Idea", "Group ports (or MACs) into VLANs by function (sales, engineering, guests), not by location. Each VLAN is its own broadcast domain and usually its own IP subnet.", "One building, separate private floors enforced by the elevator."),
  C("Access vs trunk ports", "Access port: belongs to one VLAN, frames are untagged. Trunk port: carries many VLANs between switches, frames carry an 802.1Q tag with the VLAN ID.", ),
  C("Benefits", "Security (isolate departments), less broadcast traffic, flexible moves without rewiring, easier management.", ),
  C("Inter-VLAN routing", "Different VLANs cannot talk at Layer 2. A router (router-on-a-stick with sub-interfaces) or Layer-3 switch (SVIs) routes between them.", )],
 [vl, tag],
 [EX("Cisco-style VLAN config (example)", "Switch(config)# vlan 10\nSwitch(config-vlan)# name SALES\nSwitch(config)# interface fa0/1\nSwitch(config-if)# switchport mode access\nSwitch(config-if)# switchport access vlan 10\nSwitch(config)# interface gi0/1\nSwitch(config-if)# switchport mode trunk", "text")],
 ["VLAN = broadcast domain.", "Trunk uses 802.1Q tag (12-bit ID).", "Routing needed between VLANs."],
 ["Expecting VLANs to give security by themselves: misconfigured trunks allow VLAN hopping."]))

write_topics("20-link.json", topics)
