from cn_lib import *
import hashlib, hmac, math
topics = []
S = "Network Security"

# ---------- symmetric
def caesar(t, k): return "".join(chr((ord(c) - 65 + k) % 26 + 65) for c in t)
plain = "HELLO"; k = 3
enc = caesar(plain, k); assert caesar(enc, -k) == plain
cf = [{"note": "Caesar cipher: shift each letter by the key k = 3. It is the simplest symmetric cipher (same key encrypts and decrypts) and trivially broken: only 25 keys.", "cells": list(plain)}]
for i in range(5):
    cf.append({"note": "%s (%d) + 3 = %d -> %s." % (plain[i], ord(plain[i]) - 65, ord(plain[i]) - 65 + 3, enc[i]), "cells": list(enc[:i + 1]) + list(plain[i + 1:]), "states": {str(i): "new"}})
cf.append({"note": "Ciphertext %s. Decryption uses the SAME key backwards (shift by -3). Real ciphers like AES use the same principle (shared secret) but with strong substitution/permutation rounds." % enc, "cells": list(enc), "states": {str(i): "found" for i in range(5)}})
xorf = [{"note": "XOR stream idea: ciphertext = plaintext XOR keystream; XOR again with the same keystream gives the plaintext back. Stream ciphers (ChaCha20) generate the keystream from the key.", "cells": [format(ord(c), "08b") for c in "Hi"]}]
ks = [0b10110010, 0b01101100]
ct = [ord(c) ^ x for c, x in zip("Hi", ks)]
xorf.append({"note": "Keystream bytes: %s" % ", ".join(format(x, "08b") for x in ks), "cells": [format(x, "08b") for x in ks]})
xorf.append({"note": "XOR them: ciphertext = %s." % ", ".join(format(x, "08b") for x in ct), "cells": [format(x, "08b") for x in ct], "states": {"0": "new", "1": "new"}})
assert [c ^ x for c, x in zip(ct, ks)] == [ord("H"), ord("i")]
xorf.append({"note": "XOR the ciphertext with the same keystream again: 'H' and 'i' come back. Reusing a keystream is fatal (two-time pad).", "cells": [format(c ^ x, "08b") for c, x in zip(ct, ks)], "states": {"0": "found", "1": "found"}})
topics.append(T("symmetric-crypto", S, "🗝️", "Symmetric Encryption", "Symmetric ciphers use one shared secret key for both encryption and decryption; they are fast and used for bulk data.",
 [C("Security goals (CIA)", "Confidentiality (only intended readers), Integrity (no undetected change), Availability (service stays up). Plus authentication and non-repudiation.", ),
  C("Symmetric idea", "Sender and receiver share a secret key K. C = E(K, P), P = D(K, C). Fast (AES runs at many Gbps in hardware). Problem: how do the two parties share K safely? (key distribution)", "A padlock with copies of the same key."),
  C("Block and stream ciphers", "AES: 128-bit blocks, keys of 128/192/256 bits. DES (56-bit key) is broken; 3DES is obsolete. Stream ciphers (ChaCha20) XOR a keystream. A block cipher needs a MODE: ECB leaks patterns (never use), CBC chains blocks with an IV, GCM/CTR give authenticated encryption.", ),
  C("Key count", "n people who all want private channels need n(n-1)/2 keys: 10 people = 45, 1000 people = 499,500. This is why asymmetric cryptography exists.")],
 [arr("Caesar cipher HELLO with key 3", cf), arr("XOR keystream encryption", xorf)],
 [EX("AES-GCM and key counting", "from cryptography.hazmat.primitives.ciphers.aead import AESGCM\nimport os\nkey = AESGCM.generate_key(bit_length=256)\nnonce = os.urandom(12)          # never reuse with the same key\nct = AESGCM(key).encrypt(nonce, b'attack at dawn', b'header')\nprint(AESGCM(key).decrypt(nonce, ct, b'header'))\n\nn = 1000\nprint(n * (n - 1) // 2)   # 499500 keys for full mesh", "python",
     [("Caesar", "HELLO -> %s" % enc), ("keys for 10 users", "10 x 9 / 2 = 45"), ("keys for 1000 users", "499500")])],
 ["Same key encrypts and decrypts; fast.", "AES is the standard; never ECB; prefer GCM.", "Key distribution is the problem: n(n-1)/2 keys."],
 ["Reusing a nonce/IV or keystream with the same key."]))

# ---------- RSA and DH (real code)
def egcd(a, b):
    if b == 0: return a, 1, 0
    g, x, y = egcd(b, a % b); return g, y, x - (a // b) * y
p, q = 61, 53; n = p * q; phi = (p - 1) * (q - 1); e = 17
d = pow(e, -1, phi); m = 65
c = pow(m, e, n); assert pow(c, d, n) == m
assert (n, phi, d, c) == (3233, 3120, 2753, 2790)
rsa_lines = ["p, q = 61, 53", "n = p * q", "phi = (p-1) * (q-1)", "e = 17", "d = inverse of e mod phi", "c = m ** e % n", "m2 = c ** d % n"]
rf = [{"line": 1, "note": "Pick two secret primes p = 61 and q = 53 (real ones have 1024+ bits each).", "vars": {"p": p, "q": q}},
      {"line": 2, "note": "n = p x q = 3233 is the modulus, part of the public key.", "vars": {"n": n}},
      {"line": 3, "note": "phi = 60 x 52 = 3120. It is only computable if you know p and q: that is why factoring n is the attack.", "vars": {"phi": phi}},
      {"line": 4, "note": "Choose public exponent e = 17 (coprime with phi). PUBLIC KEY = (e=17, n=3233).", "vars": {"e": e}},
      {"line": 5, "note": "d = e^-1 mod phi: 17 x 2753 = 46801 = 15 x 3120 + 1. PRIVATE KEY = (d=2753, n).", "vars": {"d": d}},
      {"line": 6, "note": "Encrypt message m = 65 with the public key: c = 65^17 mod 3233 = %d." % c, "vars": {"m": m, "c": c}},
      {"line": 7, "note": "Decrypt with the private key: c^2753 mod 3233 = 65. Only the holder of d can do this.", "vars": {"c": c, "m2": pow(c, d, n)}, "out": "65"}]
assert 17 * 2753 % 3120 == 1
# DH
P, G = 23, 5; a_, b_ = 6, 15
A = pow(G, a_, P); B = pow(G, b_, P); sa = pow(B, a_, P); sb = pow(A, b_, P); assert sa == sb == 2 and (A, B) == (8, 19)
dh = seq("Diffie-Hellman key exchange (p=23, g=5)", ["Alice", "Bob"],
 [("Alice", "Bob", "p=23, g=5, A = 5^6 mod 23 = %d" % A), ("Bob", "Alice", "B = 5^15 mod 23 = %d" % B)],
 ["Alice picks a secret a = 6 and sends A = g^a mod p = 8. An eavesdropper sees p, g, A.", "Bob picks secret b = 15 and sends B = g^b mod p = 19. Alice computes B^a = 19^6 mod 23 = 2; Bob computes A^b = 8^15 mod 23 = 2. Same shared secret 2 without ever sending it. Recovering a from A is the discrete log problem."],
 {0: {"Alice": "secret a=6", "Bob": "secret b=15"}, 2: {"Alice": "K = 19^6 mod 23 = 2", "Bob": "K = 8^15 mod 23 = 2"}})
topics.append(T("asymmetric-crypto", S, "🔑", "Asymmetric Cryptography: RSA and Diffie-Hellman", "A key PAIR (public, private) solves key distribution: anyone can encrypt for you, only you can decrypt.",
 [C("Key pair", "Public key: shared with everybody. Private key: kept secret. What one key does, only the other can undo. Encrypt with the receiver's public key -> only the receiver (private key) can read. Sign with your private key -> anyone can verify with your public key.", "A mailbox: anyone can drop letters in, only the owner has the key to open it."),
  C("RSA", "Based on the difficulty of factoring n = p x q. Public (e, n), private (d, n) with e x d = 1 mod phi(n). Encrypt c = m^e mod n, decrypt m = c^d mod n. Real keys: 2048-4096 bits. Slow, so used only for small data like session keys and signatures.", ),
  C("Diffie-Hellman", "Two parties agree on a shared secret over a public channel using modular exponentiation. Does not authenticate: a man-in-the-middle can sit between, so it is combined with certificates/signatures. ECDH does the same with elliptic curves and shorter keys.", ),
  C("Hybrid", "Real protocols (TLS, SSH, PGP) use asymmetric crypto to authenticate and agree on a session key, then switch to symmetric encryption for the data.")],
 [codevis("Toy RSA with p=61, q=53", rsa_lines, rf), dh],
 [EX("Toy RSA and DH in Python", "p, q = 61, 53\nn, phi = p * q, (p - 1) * (q - 1)\ne = 17\nd = pow(e, -1, phi)       # 2753\nc = pow(65, e, n)         # 2790\nprint(pow(c, d, n))       # 65\n\nP, g, a, b = 23, 5, 6, 15\nA, B = pow(g, a, P), pow(g, b, P)\nprint(pow(B, a, P), pow(A, b, P))   # 2 2", "python",
     [("n, phi", "3233, 3120"), ("d", "2753"), ("cipher of 65", str(c)), ("DH A, B", "8, 19"), ("shared", "2")])],
 ["Public encrypts/verifies, private decrypts/signs.", "RSA security = factoring; DH = discrete log.", "Hybrid: asymmetric for keys, symmetric for data."],
 ["Thinking RSA encrypts bulk data: it is far too slow (and needs padding such as OAEP)."]))

# ---------- hash, MAC, signatures
msgs = ["hello", "hello!", "Hello"]
hrows = [[m, hashlib.sha256(m.encode()).hexdigest()[:16] + "..."] for m in msgs]
hv = table("SHA-256: tiny change, completely different hash", [("A hash function maps any input to a fixed-size digest (SHA-256 = 256 bits).", [tbl("SHA-256", ["input", "digest (first 8 bytes)"], [])])] +
  [("Input '%s' -> %s. Adding or changing one character changes about half the output bits (avalanche effect)." % (hrows[i][0], hrows[i][1]), [tbl("SHA-256", ["input", "digest (first 8 bytes)"], hrows[:i + 1], {i: "new"})]) for i in range(3)])
sig = seq("Digital signature", ["Alice", "Bob"],
 [("Alice", "Bob", "message M + Sig = Sign_priv(Hash(M))"), ("Bob", "Alice", "(verify) Hash(M) == Decrypt_pub(Sig)?", True)],
 ["Alice hashes M, then signs the digest with HER PRIVATE key and sends both.", "Bob hashes M himself and uses Alice's PUBLIC key to open the signature. If the digests match, M is unmodified (integrity), Alice sent it (authentication) and she cannot deny it (non-repudiation)."])
key = b"secret"; mm = b"pay 100 to Bob"
tag = hmac.new(key, mm, hashlib.sha256).hexdigest()[:16]
topics.append(T("hash-signatures", S, "✍️", "Hashes, MACs and Digital Signatures", "Hashes fingerprint data; MACs and signatures add proof of who created it and that it was not changed.",
 [C("Hash properties", "Deterministic, fast, fixed-size output, one-way (preimage resistance), collision resistant, avalanche effect. SHA-256 and SHA-3 are safe; MD5 and SHA-1 are broken for security use. Uses: integrity checks, password storage (with salt and slow hashes: bcrypt, Argon2), blockchains.", "A fingerprint of a document."),
  C("MAC / HMAC", "Hash plus a shared secret key: tag = HMAC(K, M). Proves integrity and that someone with K made it. Cannot prove WHICH of the two key holders did it.", ),
  C("Digital signature", "Hash the message and encrypt the digest with the private key. Anyone verifies with the public key. Gives integrity, authentication and non-repudiation. Certificates are signatures of a CA over a public key.", ),
  C("Putting it together", "TLS record = encrypt + MAC/AEAD (confidentiality + integrity). Software updates = signature (authenticity). Passwords = salted slow hash (never stored in clear).")],
 [hv, sig],
 [EX("hashlib and hmac", "import hashlib, hmac\nprint(hashlib.sha256(b'hello').hexdigest())\ntag = hmac.new(b'secret', b'pay 100 to Bob', hashlib.sha256).hexdigest()\nprint(tag[:16])   # %s\nprint(hmac.compare_digest(tag, tag))" % tag, "python", [("sha256('hello')", hrows[0][1]), ("HMAC tag", tag + "...")])],
 ["Hash = fingerprint, one-way.", "HMAC = hash + shared key; signature = hash + private key.", "Signature gives non-repudiation, HMAC does not."],
 ["Using plain MD5/SHA-1 or an unsalted fast hash for passwords."]))

# ---------- firewalls (real rule matching)
rules = [("allow", "tcp", "any", 80, "web in"), ("allow", "tcp", "10.0.0.0/8", 22, "ssh from inside"), ("deny", "tcp", "any", 23, "no telnet"), ("deny", "any", "any", "any", "default deny")]
import ipaddress
def match(rule, proto, src, port):
    a, pr, s, pt, _ = rule
    return (pr in ("any", proto)) and (s == "any" or ipaddress.ip_address(src) in ipaddress.ip_network(s)) and (pt in ("any", port))
pk = [("tcp", "203.0.113.9", 80), ("tcp", "203.0.113.9", 22), ("tcp", "10.1.2.3", 22), ("udp", "198.51.100.7", 53)]
fcols = ["#", "action", "proto", "source", "dst port", "comment"]
frows = [[i + 1, *r] for i, r in enumerate(rules)]
ff = [("A packet filter checks rules TOP TO BOTTOM; the first match wins. Last rule = default policy.", [tbl("Rules", fcols, frows)])]
for pr, src, port in pk:
    hit = next(i for i, r in enumerate(rules) if match(r, pr, src, port))
    ff.append(("Packet %s from %s to port %s -> first match is rule %d (%s): %s." % (pr, src, port, hit + 1, rules[hit][4], rules[hit][0].upper()), [tbl("Rules", fcols, frows, {hit: "found" if rules[hit][0] == "allow" else "error"})]))
assert [next(i for i, r in enumerate(rules) if match(r, *p)) for p in pk] == [0, 3, 1, 3]
types = table("Firewall types", [("Types by depth of inspection.", [tbl("Firewalls", ["Type", "Looks at", "Remembers state?"], [["Packet filter", "IP, port, flags", "no"]], {0: "active"})]),
  ("A stateful firewall tracks connections: replies to allowed outbound connections are let in automatically.", [tbl("Firewalls", ["Type", "Looks at", "Remembers state?"], [["Packet filter", "IP, port, flags", "no"], ["Stateful", "connection table (TCP state)", "yes"]], {1: "active"})]),
  ("Application / proxy / next-gen firewalls understand protocols (HTTP, TLS SNI), users and malware signatures.", [tbl("Firewalls", ["Type", "Looks at", "Remembers state?"], [["Packet filter", "IP, port, flags", "no"], ["Stateful", "connection table (TCP state)", "yes"], ["Application / NGFW / WAF", "layer 7 content", "yes"]], {2: "active"})])])
topics.append(T("firewalls", S, "🧱", "Firewalls", "A firewall enforces which traffic may cross a network boundary, using ordered rules.",
 [C("Role", "Sits between networks of different trust (Internet / LAN / DMZ) and allows or blocks traffic by policy. Best practice: default deny, allow only what is needed.", "A security guard with a guest list."),
  C("Packet filter", "Checks each packet against rules on source/destination IP, protocol, ports, flags. Stateless, fast, simple. First matching rule decides, so order matters.", ),
  C("Stateful and application level", "Stateful firewalls remember connections (a table like NAT): returning packets of an allowed connection pass without extra rules. Application firewalls/WAFs inspect HTTP and similar protocols; proxies terminate and re-create connections.", ),
  C("DMZ and IDS/IPS", "A DMZ network holds public servers (web, mail) between two firewalls so a hacked server cannot reach the inner LAN. IDS detects attacks and alerts; IPS also blocks them.")],
 [table("Rule matching, top to bottom", ff), types],
 [EX("Linux iptables ruleset", "iptables -P INPUT DROP                              # default deny\niptables -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT\niptables -A INPUT -p tcp --dport 80  -j ACCEPT\niptables -A INPUT -p tcp -s 10.0.0.0/8 --dport 22 -j ACCEPT\niptables -A INPUT -p tcp --dport 23 -j DROP", "bash", expl="Rule order matters: the first match wins."),
  EX("Rule matcher", "import ipaddress\ndef match(rule, proto, src, port):\n    a, pr, s, pt = rule\n    return (pr in ('any', proto) and\n            (s == 'any' or ipaddress.ip_address(src) in ipaddress.ip_network(s)) and\n            pt in ('any', port))\n# first rule that matches decides", "python")],
 ["Default deny, first match wins.", "Stateful firewalls track connections.", "DMZ isolates public servers."],
 ["Putting a broad allow rule above a specific deny."]))

# ---------- VPN
vpn = seq("IPsec/OpenVPN-style tunnel", ["Laptop (home)", "VPN Gateway", "Office server 10.0.0.5"],
 [("Laptop (home)", "VPN Gateway", "key exchange + authentication (IKE / TLS)"), ("Laptop (home)", "VPN Gateway", "outer IP: laptop -> gateway | ENCRYPTED{ inner IP: 10.8.0.2 -> 10.0.0.5 | data }"), ("VPN Gateway", "Office server 10.0.0.5", "decrypted inner packet 10.8.0.2 -> 10.0.0.5"), ("Office server 10.0.0.5", "VPN Gateway", "reply 10.0.0.5 -> 10.8.0.2"), ("VPN Gateway", "Laptop (home)", "outer IP: gateway -> laptop | ENCRYPTED{ reply }")],
 ["The client and gateway authenticate each other (certificates, pre-shared key or user login) and agree on session keys.", "Every packet to the office network is encapsulated: the WHOLE original packet is encrypted and put inside a new packet addressed to the gateway. The Internet sees only laptop <-> gateway.", "The gateway decrypts and forwards the inner packet into the private network.", "The server replies to the VPN address of the laptop.", "The gateway encrypts and tunnels the reply back."],
 {0: {"Laptop (home)": "no tunnel"}, 1: {"Laptop (home)": "tunnel up"}})
topics.append(T("vpn", S, "🕳️", "VPN and IPsec", "A VPN builds an encrypted tunnel across an untrusted network so remote hosts behave as if on the private LAN.",
 [C("What it is", "Virtual Private Network: encapsulate and encrypt packets between two endpoints. Types: remote access (laptop to company) and site-to-site (office to office gateways).", "An armoured pipe through a public street."),
  C("IPsec", "Network-layer VPN suite. AH = integrity + authentication only; ESP = encryption + integrity (the one used). Transport mode protects only the payload (host-to-host); tunnel mode wraps the whole original packet in a new IP header (gateway-to-gateway). IKE negotiates keys and Security Associations (SA).", ),
  C("Other VPNs", "TLS-based (OpenVPN, SSL VPN), WireGuard (modern, small, UDP), SSH tunnels. They work at higher layers or as virtual interfaces, but follow the same encapsulate + encrypt idea.", ),
  C("What it does not do", "It protects traffic between you and the VPN gateway, not beyond it, and it moves your trust to the VPN operator. It adds overhead (extra header, lower effective MTU).")],
 [vpn],
 [EX("WireGuard config (client)", "[Interface]\nPrivateKey = <client-private-key>\nAddress = 10.8.0.2/24\n\n[Peer]\nPublicKey = <gateway-public-key>\nEndpoint = vpn.example.com:51820\nAllowedIPs = 10.0.0.0/24   # only office traffic goes through the tunnel", "text")],
 ["VPN = tunnel + encryption + authentication.", "IPsec ESP tunnel mode wraps the entire packet.", "Overhead lowers MTU."],
 ["Thinking a VPN makes you anonymous: it relocates trust, it does not remove it."]))

# ---------- attacks
def syn_flood():
    backlog = 5; rows = []; q = []
    ev = [("legit A SYN", "A"), ("legit B SYN", "B"), ("spoofed SYN x1", "x1"), ("spoofed SYN x2", "x2"), ("spoofed SYN x3", "x3"), ("legit C SYN", "C"), ("spoofed SYN x4", "x4")]
    for name, who in ev:
        if len(q) < backlog:
            q.append(who); res = "queued (SYN_RCVD)"
        else: res = "DROPPED, backlog full"
        rows.append((name, list(q), res))
    return rows
sf = syn_flood()
assert sf[-1][2].startswith("DROPPED") and sf[5][2].startswith("DROPPED") and sf[4][2].startswith("queued")
syn_t = table("SYN flood against a backlog of 5 half-open connections", [("The server keeps each half-open connection (SYN_RCVD) until the final ACK arrives or it times out (about 60 s). Backlog size = 5 in this toy model.", [tbl("Backlog", ["slot", "client"], [])])] +
  [("%s -> %s. Spoofed sources never reply with an ACK, so their slots stay occupied (legitimate client C is turned away)." % (nm, res), [tbl("Backlog", ["slot", "client"], [[i + 1, w] for i, w in enumerate(q)], {i: "error" for i, w in enumerate(q) if w.startswith("x")} | ({len(q) - 1: "found"} if "queued" in res and not q[-1].startswith("x") else {}))]) for nm, q, res in sf])
at = [["Eavesdropping / sniffing", "read traffic on shared medium or Wi-Fi", "encryption (TLS, VPN)"], ["ARP spoofing / MITM", "attacker answers ARP, sits in the middle", "dynamic ARP inspection, TLS"], ["IP spoofing", "forged source address", "ingress filtering, authentication"], ["DoS / DDoS", "exhaust bandwidth or resources (SYN flood, UDP/DNS amplification)", "rate limiting, SYN cookies, CDN/scrubbing"], ["DNS cache poisoning", "fake answers in resolver cache", "DNSSEC, random ports and IDs"], ["Phishing / social engineering", "trick the user", "training, MFA, SPF/DKIM/DMARC"], ["Malware / ransomware", "malicious software", "patching, backups, endpoint protection"], ["SQL injection / XSS", "untrusted input becomes code", "parameterised queries, output escaping, CSP"], ["Password attacks", "brute force, credential stuffing", "hashing+salt, MFA, lockout"]]
atv = table("Common attacks and defences", [("Attacks map to the layers they abuse.", [tbl("Attacks", ["Attack", "How", "Defence"], [])])] + [("%s: %s. Defence: %s." % (r[0], r[1], r[2]), [tbl("Attacks", ["Attack", "How", "Defence"], at[:i + 1], {i: "error"})]) for i, r in enumerate(at)])
amp = seq("Reflection/amplification DDoS (DNS)", ["Attacker (botnet)", "Open DNS resolver", "Victim"],
 [("Attacker (botnet)", "Open DNS resolver", "small query, source IP = VICTIM (60 B)"), ("Open DNS resolver", "Victim", "huge answer (about 3000 B)")],
 ["The attacker spoofs the victim's address and sends a tiny query to many open resolvers.", "Each resolver sends a large answer to the victim: amplification factor about 3000/60 = 50x. The victim is flooded by traffic it never requested, and the attacker's own bandwidth is hidden."])
topics.append(T("network-attacks", S, "🦠", "Common Network Attacks and Defences", "Know the typical attacks on each layer and the standard countermeasures.",
 [C("Attack classes", "Passive (eavesdropping, traffic analysis) vs active (modification, replay, impersonation, denial of service). Always ask which of confidentiality, integrity, availability is hit.", ),
  C("DoS and DDoS", "SYN flood fills the TCP backlog; defence SYN cookies. Volumetric floods and reflection/amplification (DNS, NTP, memcached) saturate links; defence rate limiting, scrubbing, CDNs, anycast.", ),
  C("Spoofing and MITM", "ARP spoofing, DNS poisoning, rogue Wi-Fi, IP spoofing put an attacker in the path. TLS with valid certificates, DNSSEC and ingress filtering reduce the risk.", ),
  C("Application attacks", "SQL injection, XSS, CSRF, session hijacking. Defence is in the code: validate input, parameterised queries, HttpOnly/SameSite cookies, CSP.", ),
  C("Defence in depth", "Layer firewalls, IDS/IPS, patching, least privilege, strong authentication (MFA), encryption everywhere, monitoring and backups.")],
 [syn_t, amp, atv],
 [EX("SQL injection and its fix", "# vulnerable\nquery = \"SELECT * FROM users WHERE name = '\" + name + \"'\"\n# name = \"x' OR '1'='1\" returns every row\n\n# safe: parameterised\ncur.execute('SELECT * FROM users WHERE name = ?', (name,))", "python"),
  EX("Amplification factor", dry=[("query 60 B, answer 3000 B", "factor 50"), ("botnet sends 100 Mbps of queries", "victim receives about 5 Gbps")])],
 ["SYN flood: half-open backlog; fix SYN cookies.", "Amplification = small spoofed request, large reply to victim.", "Use TLS, MFA, patching, least privilege, defence in depth."],
 ["Believing a firewall alone is enough."]))

# ---------- sockets
sk = seq("TCP socket API call sequence", ["Client", "Server"],
 [("Server", "Client", "socket(), bind(port), listen(): server waits", True), ("Client", "Server", "socket(), connect() -> SYN"), ("Server", "Client", "accept() returns a NEW connected socket (SYN+ACK, ACK)"), ("Client", "Server", "send(b'GET /')"), ("Server", "Client", "recv() then send(b'200 OK')"), ("Client", "Server", "close() -> FIN"), ("Server", "Client", "recv() returns b'' then close()")],
 ["The server creates a socket, binds it to a port and starts listening (state LISTEN). Nothing is on the wire yet.", "The client creates a socket and connect() starts the three-way handshake.", "accept() blocks until a connection is complete and returns a NEW socket for that client; the listening socket keeps listening.", "send() writes bytes into the stream.", "recv() reads bytes; TCP gives a STREAM, so one send may arrive as several recv() calls (or two sends as one): the app must frame messages.", "close() sends FIN.", "recv() returning empty bytes means the peer closed; the server closes too."],
 {0: {"Server": "CLOSED"}, 1: {"Server": "LISTEN"}, 3: {"Client": "ESTABLISHED", "Server": "ESTABLISHED"}})
srv_lines = ["import socket", "srv = socket.socket(AF_INET, SOCK_STREAM)", "srv.bind(('0.0.0.0', 8080))", "srv.listen(5)", "while True:", "    conn, addr = srv.accept()", "    data = conn.recv(1024)", "    conn.sendall(data.upper())", "    conn.close()"]
cf = [{"line": 2, "note": "Create a TCP socket (SOCK_STREAM). No address yet.", "vars": {"state": "created"}},
      {"line": 3, "note": "bind: attach the socket to local IP 0.0.0.0 (all interfaces) and port 8080.", "vars": {"local": "0.0.0.0:8080"}},
      {"line": 4, "note": "listen: switch to LISTEN state; the kernel completes handshakes and queues up to 5 pending connections.", "vars": {"state": "LISTEN", "backlog": 5}},
      {"line": [5, 6], "note": "accept blocks. A client connects from 10.0.0.5:51000; accept returns a new socket conn.", "vars": {"addr": "10.0.0.5:51000", "state": "ESTABLISHED"}},
      {"line": 7, "note": "recv reads up to 1024 bytes: b'hello'.", "vars": {"data": "b'hello'"}},
      {"line": 8, "note": "sendall writes the reply b'HELLO'.", "vars": {"sent": "b'HELLO'"}, "out": "HELLO sent"},
      {"line": 9, "note": "close the client's socket (FIN) and loop back to accept(). One client at a time: use threads, select/epoll or asyncio for many.", "vars": {"state": "CLOSED conn; srv still LISTEN"}}]
topics.append(T("socket-programming", "Socket Programming", "🔌", "Socket Programming Basics", "A socket is the programming interface to TCP/UDP: bind, listen, accept, connect, send, recv.",
 [C("What a socket is", "An OS endpoint identified by IP + port + protocol. Programs use the Berkeley sockets API (same functions in C, Python, Java). Types: SOCK_STREAM = TCP, SOCK_DGRAM = UDP.", ),
  C("TCP server and client", "Server: socket, bind, listen, accept (returns a new socket per client), recv/send, close. Client: socket, connect, send/recv, close. connect() triggers the handshake.", ),
  C("UDP", "No connection: server socket + bind, then recvfrom() gives data and sender address, sendto() replies. Client just calls sendto(). No listen/accept.", ),
  C("Practical points", "TCP is a byte stream, so define message boundaries (length prefix or delimiter). recv/accept block; for many clients use threads, select/poll/epoll or asyncio. Convert integers with network byte order (big-endian): struct.pack('!I', n). Use SO_REUSEADDR to restart quickly.")],
 [sk, codevis("Python TCP server, line by line", srv_lines, cf)],
 [EX("TCP client and length-prefixed messages", "import socket, struct\ns = socket.create_connection(('127.0.0.1', 8080))\nmsg = b'hello'\ns.sendall(struct.pack('!I', len(msg)) + msg)   # 4-byte length, big-endian\nprint(s.recv(1024))\ns.close()\n\ndef recv_exact(sock, n):\n    buf = b''\n    while len(buf) < n:\n        chunk = sock.recv(n - len(buf))\n        if not chunk: raise EOFError\n        buf += chunk\n    return buf", "python", expl="recv may return fewer bytes than asked, so loop until n bytes arrived."),
  EX("Threaded echo server", "import socket, threading\ndef handle(conn):\n    with conn:\n        while (d := conn.recv(1024)):\n            conn.sendall(d)\nsrv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\nsrv.bind(('', 9000)); srv.listen()\nwhile True:\n    c, _ = srv.accept()\n    threading.Thread(target=handle, args=(c,), daemon=True).start()", "python")],
 ["Server: socket, bind, listen, accept. Client: socket, connect.", "accept returns a new socket; TCP = stream, UDP = datagram.", "recv may return partial data: frame your messages."],
 ["Assuming one send equals one recv."]))

write_topics("60-security.json", topics)
