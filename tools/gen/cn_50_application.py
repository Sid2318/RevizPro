from cn_lib import *
S = "Application Layer"
topics = []

# ---------- app layer overview & client-server
topics.append(T("app-layer-models", S, "🧩", "Application Layer Models", "Application protocols define message formats and rules between processes; they run over TCP or UDP.",
 [C("What the layer does", "Application protocols (HTTP, DNS, SMTP, FTP) define message types, syntax, semantics and rules for when to send. The app uses a transport service through sockets.", ),
  C("Client-server vs P2P", "Client-server: an always-on server with a fixed address serves many clients (web). Peer-to-peer: peers are both clients and servers, scale by themselves, but are harder to manage (BitTorrent).", "Restaurant vs potluck."),
  C("What apps need from transport", "Reliability, throughput, timing, security. Web, email and file transfer need reliable TCP. Voice, games and DNS queries prefer UDP's low delay. TLS adds security on top of TCP.", ),
  C("Stateless vs stateful", "HTTP servers keep no memory between requests (stateless), which makes them scale. State is added with cookies. FTP keeps session state.")],
 [table("Which transport for which protocol?", [("Each application protocol picks the transport that fits its needs.", [tbl("Protocols", ["Protocol", "Port", "Transport", "Why"], [])])] +
   [("%s uses %s: %s." % (r[0], r[2], r[3]), [tbl("Protocols", ["Protocol", "Port", "Transport", "Why"], R[:i + 1], {i: "new"})]) for R in [[["HTTP/1.1, HTTP/2", 80, "TCP", "needs reliable ordered delivery"], ["HTTPS", 443, "TCP + TLS", "reliable plus encryption"], ["HTTP/3", 443, "UDP (QUIC)", "avoids TCP head-of-line blocking"], ["DNS", 53, "UDP (TCP for big answers)", "one small request/response, low delay"], ["SMTP", 25, "TCP", "mail must not be lost"], ["DHCP", "67/68", "UDP", "client has no IP yet, broadcast"], ["RTP/VoIP", "dynamic", "UDP", "late packets are useless"]]] for i, r in enumerate(R)])],
 [EX("Choosing a transport in code", "import socket\ntcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   # reliable stream: HTTP, SMTP\nudp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)    # datagrams: DNS, VoIP", "python")],
 ["Applications use TCP for reliability, UDP for speed.", "Client-server is centralised, P2P is distributed.", "HTTP is stateless."],
 ["Thinking applications are the programs: the protocol is the part inside the layer."]))

# ---------- HTTP basics
http = seq("HTTP/1.1 request and response", ["Browser", "Web Server"],
 [("Browser", "Web Server", "GET /index.html HTTP/1.1 | Host: example.com"), ("Web Server", "Browser", "200 OK | Content-Type: text/html | body"), ("Browser", "Web Server", "GET /logo.png HTTP/1.1 (same connection)"), ("Web Server", "Browser", "200 OK | image/png")],
 ["The request line has method, path and version; headers follow; Host is mandatory in 1.1.", "Status line: version, code, reason; then headers and the body.", "Persistent connection: the same TCP connection is reused for the next request (default in 1.1).", "The second object arrives; no new handshake was needed."],
 {0: {"Browser": "TCP connected"}})
mrows = [["GET", "read a resource", "yes", "yes"], ["HEAD", "like GET without body", "yes", "yes"], ["POST", "send data / create", "no", "no"], ["PUT", "replace a resource", "no", "yes"], ["PATCH", "partial update", "no", "no"], ["DELETE", "remove", "no", "yes"], ["OPTIONS", "list allowed methods", "yes", "yes"]]
mc = ["Method", "Purpose", "Safe", "Idempotent"]
mv = table("HTTP methods", [("Safe = does not change server state. Idempotent = repeating gives the same result as doing it once.", [tbl("Methods", mc, mrows)])] + [("%s: %s. Safe=%s, idempotent=%s." % (r[0], r[1], r[2], r[3]), [tbl("Methods", mc, mrows, {i: "found"})]) for i, r in enumerate(mrows) if r[0] in ("GET", "POST", "PUT")])
sc_rows = [["1xx", "Informational", "100 Continue, 101 Switching Protocols"], ["2xx", "Success", "200 OK, 201 Created, 204 No Content"], ["3xx", "Redirection", "301 Moved Permanently, 302 Found, 304 Not Modified"], ["4xx", "Client error", "400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 429 Too Many Requests"], ["5xx", "Server error", "500 Internal Server Error, 502 Bad Gateway, 503 Service Unavailable"]]
sv = table("Status code classes", [("The first digit of the status code gives the class.", [tbl("Status", ["Class", "Meaning", "Examples"], sc_rows)])] + [("%s: %s." % (r[0], r[1]), [tbl("Status", ["Class", "Meaning", "Examples"], sc_rows, {i: "active"})]) for i, r in enumerate(sc_rows)])
ck = seq("Cookies add state to stateless HTTP", ["Browser", "Server"],
 [("Browser", "Server", "POST /login user=ann&pw=***"), ("Server", "Browser", "200 OK | Set-Cookie: sid=abc123; HttpOnly; Secure"), ("Browser", "Server", "GET /cart | Cookie: sid=abc123"), ("Server", "Browser", "200 OK (Ann's cart)")],
 ["The user logs in.", "The server creates a session record keyed by a random id and sends it as a cookie.", "The browser attaches the cookie to every later request to that site.", "The server looks up the session and knows it is Ann. The state lives on the server; the cookie is only the key."],
 {0: {"Server": "no sessions"}, 2: {"Server": "sessions: abc123=Ann"}})
topics.append(T("http-basics", S, "🌐", "HTTP Basics: Methods, Status Codes, Cookies", "HTTP is the request/response protocol of the web: text messages over TCP port 80 (443 with TLS).",
 [C("Request and response", "Request: method + URL + version, headers, optional body. Response: version + status code + reason, headers, optional body. HTTP is stateless: each request stands alone.", "Ordering at a counter: each order is independent."),
  C("Methods", "GET reads, POST submits, PUT replaces, PATCH changes part, DELETE removes, HEAD gets headers only, OPTIONS asks what is allowed. GET/HEAD/OPTIONS are safe; GET/PUT/DELETE are idempotent.", ),
  C("Status codes", "2xx success, 3xx redirect, 4xx client error, 5xx server error. Remember 200, 301, 302, 304, 400, 401, 403, 404, 500, 502, 503.", ),
  C("Cookies and headers", "Set-Cookie in a response makes the browser send Cookie in later requests: sessions, login, tracking. Attributes: Secure, HttpOnly, SameSite, Max-Age. Other key headers: Host, User-Agent, Content-Type, Content-Length, Authorization.", ),
  C("Persistent connections", "HTTP/1.0 opened one TCP connection per object. HTTP/1.1 keeps it open (keep-alive) and allows pipelining, saving handshakes. Non-persistent time per object = 2 RTT + transmit; persistent saves 1 RTT per object.")],
 [http, mv, sv, ck],
 [EX("Raw HTTP exchange", "GET /index.html HTTP/1.1\nHost: example.com\nAccept: text/html\n\nHTTP/1.1 200 OK\nContent-Type: text/html; charset=utf-8\nContent-Length: 1256\nSet-Cookie: sid=abc123; HttpOnly\n\n<html>...", "text", expl="Blank line separates headers from the body."),
  EX("Python request", "import http.client\nc = http.client.HTTPSConnection('example.com')\nc.request('GET', '/')\nr = c.getresponse()\nprint(r.status, r.reason)\nprint(r.getheader('Content-Type'))", "python"),
  EX("Page load time (RTT arithmetic)", dry=[("Page: 1 HTML + 5 images, RTT = 50 ms, ignore transmit time", ""), ("Non-persistent, no parallel", "6 objects x 2 RTT = 12 RTT = 600 ms"), ("Persistent, no pipelining", "1 handshake RTT + 6 x 1 RTT... = 7 RTT = 350 ms"), ("Persistent with pipelining", "about 3 RTT = 150 ms")])],
 ["HTTP is stateless; cookies add sessions.", "GET safe+idempotent, POST neither, PUT idempotent.", "Status: 2xx ok, 3xx redirect, 4xx client, 5xx server."],
 ["Using GET for actions that change data."]))

# ---------- HTTP versions
hv = [["Feature", "HTTP/1.1", "HTTP/2", "HTTP/3"], ["Transport", "TCP", "TCP", "QUIC over UDP"], ["Format", "text", "binary frames", "binary frames"], ["Requests per connection", "serial (pipelining rarely used)", "multiplexed streams", "multiplexed streams"], ["Head-of-line blocking", "HTTP level", "TCP level", "none across streams"], ["Header compression", "no", "HPACK", "QPACK"], ["Encryption", "optional", "practically TLS", "always (TLS 1.3 built-in)"], ["Handshake", "TCP + TLS (2-3 RTT)", "TCP + TLS", "1 RTT, 0-RTT resume"]]
hvt = table("HTTP versions compared", [("Row by row: how HTTP evolved to cut latency.", [tbl("HTTP", hv[0], hv[1:])])] + [("%s: 1.1 = %s; 2 = %s; 3 = %s." % (hv[i][0], hv[i][1], hv[i][2], hv[i][3]), [tbl("HTTP", hv[0], hv[1:], {i - 1: "found"})]) for i in range(1, len(hv))])
# HOL timeline
tl = timeline("Three objects: HTTP/1.1 serial vs HTTP/2 multiplexed (bar = time on the wire)", ["HTTP/1.1 conn", "HTTP/2 conn"],
 [{"row": "HTTP/1.1 conn", "start": 0, "end": 4, "label": "big.js", "color": 0}, {"row": "HTTP/1.1 conn", "start": 4, "end": 5, "label": "a.css", "color": 1}, {"row": "HTTP/1.1 conn", "start": 5, "end": 6, "label": "b.png", "color": 2},
  {"row": "HTTP/2 conn", "start": 0, "end": 1, "label": "js", "color": 0}, {"row": "HTTP/2 conn", "start": 1, "end": 2, "label": "css", "color": 1}, {"row": "HTTP/2 conn", "start": 2, "end": 3, "label": "png", "color": 2}, {"row": "HTTP/2 conn", "start": 3, "end": 4, "label": "js", "color": 0}, {"row": "HTTP/2 conn", "start": 4, "end": 5, "label": "js", "color": 0}, {"row": "HTTP/2 conn", "start": 5, "end": 6, "label": "js", "color": 0}],
 [{"time": t, "note": n} for t, n in [(0, "On one HTTP/1.1 connection responses come in order: the small CSS and PNG must wait behind big.js (head-of-line blocking)."), (4, "At t=4 big.js is finished; only now does a.css start."), (6, "HTTP/1.1 finished all three at t=6, but the small files were delayed."), (3, "HTTP/2 interleaves frames from several streams on one connection: the small css and png complete at t=2 and t=3."), (6, "Total bytes are the same, but small resources arrive early, so the page renders sooner. (TCP loss still stalls ALL streams: HTTP/3 fixes this with QUIC.)")]], 6)
qs = seq("QUIC (HTTP/3) connection set-up vs TCP+TLS", ["Client", "Server"],
 [("Client", "Server", "QUIC Initial + TLS ClientHello"), ("Server", "Client", "Initial + Handshake (ServerHello, cert, finished)"), ("Client", "Server", "Handshake finished + HTTP/3 request")],
 ["QUIC runs over UDP and merges transport and TLS 1.3 handshakes into the first flight.", "The server answers with its keys and certificate in one round trip.", "After only 1 RTT the client sends the first request. TCP + TLS 1.2 would need 3 RTT (TCP 1, TLS 2) before the request, TCP + TLS 1.3 needs 2. With a resumed session QUIC can send data in the first flight (0-RTT)."])
topics.append(T("http-versions", S, "🚀", "HTTP/1.1, HTTP/2 and HTTP/3", "Each HTTP version cut latency further: persistent connections, multiplexing, and finally QUIC over UDP.",
 [C("HTTP/1.1 problems", "One request at a time per connection (head-of-line blocking at the HTTP level), so browsers open ~6 parallel connections. Verbose repeated headers. Text parsing.", ),
  C("HTTP/2", "Binary framing, many streams multiplexed over ONE TCP connection, header compression (HPACK), server push (rarely used now), stream priorities. But a single lost TCP segment stalls all streams (TCP head-of-line blocking).", ),
  C("HTTP/3", "Runs over QUIC, built on UDP: streams are independent in the transport, so loss on one stream does not block others. TLS 1.3 is built in (1-RTT, 0-RTT resumption). Connection IDs let a phone keep its connection when it changes Wi-Fi to 4G.", ),
  C("Which to use", "Servers negotiate with ALPN in TLS (h2, h3) or the Alt-Svc header. HTTP semantics (methods, status codes, headers) are the same in all versions; only the wire format and transport differ.")],
 [hvt, tl, qs],
 [EX("Checking the version", "$ curl -sI --http2 https://example.com | head -1\nHTTP/2 200\n$ curl -sI --http3 https://example.com | head -1\nHTTP/3 200", "bash")],
 ["HTTP/2 = multiplexing over one TCP connection.", "HTTP/3 = QUIC over UDP, no TCP HOL blocking.", "Same semantics, different transport and framing."],
 ["Saying HTTP/2 removes all head-of-line blocking: only HTTP-level, TCP-level remains."]))

# ---------- caching (decision code)
def cache_decision(age, max_age, etag_match):
    if age < max_age: return "serve from cache (fresh), no network"
    return ("revalidate: 304 Not Modified, reuse cache" if etag_match else "revalidate: 200 OK with new body, replace cache")
lines = ["def get(url, now):", "    entry = cache.get(url)", "    if entry and now - entry.time < entry.max_age:", "        return entry.body            # fresh: no request", "    req = conditional_request(url, entry.etag)   # If-None-Match", "    resp = send(req)", "    if resp.status == 304:", "        entry.time = now; return entry.body", "    cache[url] = resp; return resp.body"]
scen = [("t=0, empty cache", "miss: fetch full response (200, ETag \"v1\", max-age 60)", [2, 5, 6, 9], {"cached": "no", "age": 0}),
        ("t=30 s", "age 30 < 60: fresh, served from cache", [3, 4], {"cached": "v1", "age": 30}),
        ("t=90 s, file unchanged", "stale: send If-None-Match: \"v1\"; server answers 304 (no body), cache is refreshed", [5, 6, 7, 8], {"cached": "v1", "age": 90}),
        ("t=200 s, file changed", "stale: validator \"v1\" mismatches; server sends 200 with new body and ETag \"v2\"", [5, 6, 9], {"cached": "v1", "age": 110})]
assert cache_decision(30, 60, True).startswith("serve") and cache_decision(90, 60, True).startswith("revalidate: 304")
cf = [{"line": l, "note": "%s: %s." % (a, b), "vars": v} for a, b, l, v in scen]
cachev = codevis("Browser cache decision (Cache-Control: max-age=60, ETag)", lines, cf)
cs = seq("Conditional GET", ["Browser", "Server"], [("Browser", "Server", "GET /app.js | If-None-Match: \"v1\""), ("Server", "Browser", "304 Not Modified (no body)")], ["Cached copy is stale, so the browser asks if it is still valid, sending its validator.", "The ETag matches: the server sends only headers. The body bytes are saved, but the RTT is still paid."])
topics.append(T("http-caching", S, "🗄️", "HTTP Caching and Proxies", "Caches reuse earlier responses to save latency and bandwidth; validators let a stale copy be checked cheaply.",
 [C("Why cache", "Most resources do not change between requests. Reusing them removes network delay and server load. Caches live in the browser, in proxies, and in CDNs.", ),
  C("Freshness", "Cache-Control: max-age=N (seconds) says how long a response is fresh; no-store forbids caching, no-cache means always revalidate, public/private say who may store it. Older: Expires.", ),
  C("Validation", "When stale, the cache sends a conditional GET with If-None-Match (ETag) or If-Modified-Since. If unchanged the server answers 304 Not Modified with no body.", ),
  C("Proxies", "A forward proxy sits near clients (company, school) and caches shared content. A reverse proxy sits in front of servers (load balancing, TLS termination, caching). Effective delay with hit rate h: h x d_cache + (1-h) x d_origin.")],
 [cachev, cs],
 [EX("Cache headers", "HTTP/1.1 200 OK\nCache-Control: public, max-age=3600\nETag: \"v1\"\nLast-Modified: Mon, 02 Jun 2025 10:00:00 GMT\n\n(later, after expiry)\nGET /app.js\nIf-None-Match: \"v1\"\n-> 304 Not Modified", "text"),
  EX("Hit-rate arithmetic", dry=[("cache delay 5 ms, origin delay 100 ms, hit rate 0.6", ""), ("average", "0.6 x 5 + 0.4 x 100 = 43 ms"), ("hit rate 0.9", "0.9 x 5 + 0.1 x 100 = 14.5 ms")])],
 ["max-age = freshness; ETag + 304 = validation.", "no-store forbids caching, no-cache = revalidate.", "Reverse proxy fronts servers; forward proxy fronts clients."],
 ["Confusing no-cache (may store, must revalidate) with no-store (never store)."]))

# ---------- DNS
def dns_sim():
    zone = {"root": {"com": "TLD .com"}, "tld": {"example.com": "ns1.example.com"}, "auth": {"www.example.com": "93.184.216.34"}}
    steps = []
    steps.append(("Resolver", "Root", "www.example.com A?"))
    steps.append(("Root", "Resolver", "Ask .com TLD server (referral)"))
    steps.append(("Resolver", ".com TLD", "www.example.com A?"))
    steps.append((".com TLD", "Resolver", "Ask ns1.example.com (referral)"))
    steps.append(("Resolver", "Authoritative", "www.example.com A?"))
    steps.append(("Authoritative", "Resolver", "A 93.184.216.34 TTL 300"))
    return steps
ds = dns_sim()
dns_iter = seq("Iterative resolution of www.example.com", ["Stub (PC)", "Resolver", "Root", ".com TLD", "Authoritative"],
 [("Stub (PC)", "Resolver", "www.example.com A? (recursive)")] + [(("Resolver" if a == "Resolver" else a), ("Resolver" if b == "Resolver" else b), l) for a, b, l in ds] + [("Resolver", "Stub (PC)", "93.184.216.34")],
 ["The PC (stub resolver) asks its configured recursive resolver and waits for the final answer.", "The resolver asks a root server (it knows the 13 root server addresses).", "Root does not know the name but refers the resolver to the .com servers.", "The resolver asks the .com TLD server.", "TLD refers to the authoritative name server of example.com.", "The resolver asks the authoritative server.", "It answers with the A record and TTL 300: the resolver caches it for 300 s.", "The resolver returns the address to the PC. The next query for this name within 300 s is answered from cache."],
 {0: {"Resolver": "cache empty"}, 7: {"Resolver": "cached 300 s"}})
rr_rows = [["A", "name -> IPv4", "example.com A 93.184.216.34"], ["AAAA", "name -> IPv6", "example.com AAAA 2606:2800::1"], ["CNAME", "alias -> canonical name", "www CNAME example.com"], ["MX", "mail server (with priority)", "example.com MX 10 mail.example.com"], ["NS", "authoritative server", "example.com NS ns1.example.com"], ["PTR", "IP -> name (reverse)", "34.216.184.93.in-addr.arpa PTR ..."], ["TXT", "free text (SPF, verification)", "\"v=spf1 include:...\""]]
rv = table("DNS record types", [("A zone file is a list of resource records (name, type, TTL, value).", [tbl("Records", ["Type", "Meaning", "Example"], rr_rows)])] + [("%s: %s." % (r[0], r[1]), [tbl("Records", ["Type", "Meaning", "Example"], rr_rows, {i: "found"})]) for i, r in enumerate(rr_rows) if r[0] in ("A", "CNAME", "MX")])
topics.append(T("dns", S, "📖", "DNS", "The Domain Name System translates names like www.example.com into IP addresses with a distributed, cached hierarchy.",
 [C("Why DNS", "People remember names, routers need IP addresses. DNS is a distributed database: no single server holds everything, which gives scale and robustness. It runs on UDP port 53 (TCP for large answers and zone transfers).", "The Internet's phone book, split by region."),
  C("Hierarchy", "Root (.) -> TLD (.com, .org, .in) -> authoritative servers of the domain (example.com) -> hostnames (www). A name is read right to left. There are 13 root server identities (A-M) with hundreds of anycast instances.", ),
  C("Resolution", "A stub resolver in the OS asks a recursive resolver (ISP, 8.8.8.8). The recursive resolver walks the hierarchy iteratively using referrals, caches every answer for its TTL, and returns the result.", ),
  C("Records", "A, AAAA, CNAME, MX, NS, PTR, TXT, SOA. TTL controls cache life: long TTL = fewer lookups but slow changes.", ),
  C("Security and performance", "Caching makes most lookups fast. Attacks: cache poisoning, DDoS on DNS. DNSSEC adds signatures; DoH/DoT encrypt queries. Query time = RTTs to each server contacted (0 if cached).")],
 [dns_iter, rv],
 [EX("Lookups with dig / Python", "$ dig +short www.example.com A\n93.184.216.34\n$ dig example.com MX +short\n10 mail.example.com.\n$ dig +trace www.example.com    # shows root -> TLD -> authoritative\n\nimport socket\nprint(socket.gethostbyname('www.example.com'))", "bash"),
  EX("DNS lookup time", dry=[("RTT to resolver 10 ms, root 30 ms, TLD 40 ms, auth 50 ms", ""), ("Cold cache", "10 + 30 + 40 + 50 = 130 ms"), ("TLD servers cached", "10 + 50 = 60 ms"), ("Name cached", "10 ms (stub to resolver only)")])],
 ["DNS = hierarchical, distributed, cached; UDP/TCP 53.", "Resolver iterates root -> TLD -> authoritative.", "TTL controls caching."],
 ["Thinking the root servers know every domain: they only refer to TLD servers."]))

# ---------- email
em = seq("Sending and reading an email", ["Alice's MUA", "Alice's server", "Bob's server", "Bob's MUA"],
 [("Alice's MUA", "Alice's server", "SMTP: submit message (587)"), ("Alice's server", "Bob's server", "SMTP: deliver (port 25)"), ("Bob's MUA", "Bob's server", "IMAP/POP3: fetch mail"), ("Bob's server", "Bob's MUA", "message / mailbox")],
 ["SMTP is a PUSH protocol: the mail client hands the message to its own outgoing server.", "Alice's server finds Bob's server through an MX lookup and pushes the message with SMTP over TCP 25.", "Bob later PULLS the mail with IMAP (stays on server, synced) or POP3 (download).", "The message is shown in Bob's mail client."])
smtp = seq("SMTP dialogue", ["Client", "SMTP Server"],
 [("SMTP Server", "Client", "220 mail.bob.com ready"), ("Client", "SMTP Server", "HELO alice.com"), ("SMTP Server", "Client", "250 Hello"), ("Client", "SMTP Server", "MAIL FROM:<a@alice.com>"), ("SMTP Server", "Client", "250 OK"), ("Client", "SMTP Server", "RCPT TO:<b@bob.com>"), ("SMTP Server", "Client", "250 OK"), ("Client", "SMTP Server", "DATA"), ("SMTP Server", "Client", "354 End with <CRLF>.<CRLF>"), ("Client", "SMTP Server", "Subject: Hi ... body ... ."), ("SMTP Server", "Client", "250 Queued"), ("Client", "SMTP Server", "QUIT")],
 ["After the TCP connection the server greets.", "The client introduces itself.", "Server acknowledges.", "Envelope sender.", "OK.", "Envelope recipient.", "OK.", "Client asks to send the message content.", "Server says go ahead; a line with only '.' ends the data.", "Headers, blank line, body, then a line with a single dot.", "Server accepted the message for delivery.", "Client closes the session."])
pc = table("POP3 vs IMAP", [("Both are used to READ mail (SMTP only sends).", [tbl("Protocols", ["Feature", "POP3 (110/995)", "IMAP (143/993)"], [])]),
 ("Where mail lives.", [tbl("Protocols", ["Feature", "POP3 (110/995)", "IMAP (143/993)"], [["Mail storage", "downloaded, usually deleted from server", "stays on server"]], {0: "new"})]),
 ("Multiple devices.", [tbl("Protocols", ["Feature", "POP3 (110/995)", "IMAP (143/993)"], [["Mail storage", "downloaded, usually deleted from server", "stays on server"], ["Multiple devices", "poor", "synchronised"]], {1: "new"})]),
 ("Folders and search.", [tbl("Protocols", ["Feature", "POP3 (110/995)", "IMAP (143/993)"], [["Mail storage", "downloaded, usually deleted from server", "stays on server"], ["Multiple devices", "poor", "synchronised"], ["Folders / server search", "no", "yes"], ["Offline use", "good", "needs cache"]], {2: "new", 3: "new"})])])
topics.append(T("email", S, "✉️", "Email: SMTP, POP3, IMAP", "SMTP pushes mail between servers; POP3 and IMAP let users pull it from their mailbox.",
 [C("Components", "User agents (Outlook, Gmail app), mail servers with mailboxes and outgoing queues, and SMTP between servers.", ),
  C("SMTP", "Text protocol on TCP 25 (server to server), 587 submission, 465 SMTPS. Commands: HELO/EHLO, MAIL FROM, RCPT TO, DATA, QUIT. Replies are 3-digit codes (2xx ok, 3xx continue, 4xx temporary fail, 5xx permanent fail). Push protocol; the sender's server connects directly to the recipient's server found via the MX record.", ),
  C("POP3 and IMAP", "POP3 (TCP 110, 995 secure): download and delete, simple, single device. IMAP (TCP 143, 993 secure): mail stays on the server, folders and flags sync across devices.", ),
  C("MIME and security", "SMTP bodies are 7-bit ASCII; MIME encodes attachments (base64) and types. Spam/phishing defences: SPF, DKIM, DMARC, STARTTLS.")],
 [em, smtp, pc],
 [EX("Talking SMTP by hand (Python)", "import smtplib\nfrom email.message import EmailMessage\nm = EmailMessage()\nm['From'] = 'a@alice.com'; m['To'] = 'b@bob.com'; m['Subject'] = 'Hi'\nm.set_content('Hello Bob')\nwith smtplib.SMTP('mail.bob.com', 587) as s:\n    s.starttls()\n    s.send_message(m)", "python")],
 ["SMTP sends (push), POP3/IMAP read (pull).", "IMAP keeps mail on server; POP3 downloads.", "MX records locate the recipient's server."],
 ["Saying SMTP is used to read mail."]))

# ---------- FTP
ftp = seq("FTP: control connection and data connection (active mode)", ["Client", "FTP Server"],
 [("Client", "FTP Server", "control: connect to port 21"), ("Client", "FTP Server", "USER ann / PASS ***"), ("Client", "FTP Server", "PORT 10,0,0,5,200,10 (client listens)"), ("Client", "FTP Server", "RETR file.txt"), ("FTP Server", "Client", "data: server port 20 connects back to client"), ("FTP Server", "Client", "file bytes, then data connection closes"), ("FTP Server", "Client", "226 Transfer complete")],
 ["FTP uses a persistent control connection on TCP 21 for commands.", "Authentication is sent in clear text (use FTPS/SFTP instead).", "In active mode the client tells the server which IP:port to connect to. 200*256+10 = 51210.", "The client requests a file.", "The server opens the DATA connection from port 20 to the client port. (Firewalls and NAT dislike this.)", "The file travels on the data connection, which closes after every file.", "The control connection reports the result and stays open."])
topics.append(T("ftp", S, "📁", "FTP", "FTP transfers files using two TCP connections: control (port 21) and data (port 20 or dynamic).",
 [C("Out-of-band control", "FTP separates control (commands and replies on port 21, stays open) from data (one new connection per file). Control info is 'out of band'; HTTP, in contrast, is in-band.", ),
  C("Active vs passive", "Active: the SERVER connects to the client's data port (from port 20). Fails through client NAT/firewalls. Passive (PASV): the CLIENT opens the data connection to a port the server announces; this is the default today.", ),
  C("Commands", "USER, PASS, LIST, RETR (download), STOR (upload), CWD, PWD, QUIT. Replies like HTTP: 220 ready, 230 logged in, 226 transfer done, 550 file unavailable.", ),
  C("Alternatives", "FTP is stateful and sends passwords in clear text. FTPS = FTP over TLS. SFTP (SSH File Transfer) is a different protocol over SSH port 22. TFTP is a tiny UDP version (port 69).")],
 [ftp],
 [EX("FTP session", "$ ftp ftp.example.com\n220 Welcome\nName: ann\n331 Password required\n230 Login ok\nftp> get notes.txt\n200 PORT command successful\n150 Opening data connection\n226 Transfer complete\nftp> bye\n221 Goodbye", "bash")],
 ["Two connections: control 21 + data 20/ephemeral.", "Passive mode is firewall friendly.", "Plain FTP is insecure: use SFTP/FTPS."],
 ["Thinking SFTP is FTP over TLS: that is FTPS."]))

# ---------- TLS / HTTPS
tls = seq("TLS 1.3 handshake (simplified)", ["Client", "Server"],
 [("Client", "Server", "ClientHello (versions, ciphers, key share, SNI)"), ("Server", "Client", "ServerHello (chosen cipher, key share)"), ("Server", "Client", "Certificate + CertificateVerify + Finished"), ("Client", "Server", "Finished (client verified the certificate)"), ("Client", "Server", "Application data (encrypted HTTP request)"), ("Server", "Client", "Application data (encrypted response)")],
 ["The client offers supported cipher suites and sends its half of a Diffie-Hellman key exchange. SNI says which host name it wants.", "The server picks the cipher and returns its DH half. Both sides can now compute the same shared secret and derive session keys; everything after this is encrypted.", "The server proves its identity with its certificate (signed by a CA that the browser trusts) and signs the handshake with its private key.", "The client validates the certificate chain, name and dates, checks the signature and confirms the handshake. 1 RTT in total.", "From now on HTTP travels inside TLS with fast symmetric encryption (AES-GCM or ChaCha20).", "The server's response is encrypted too. TLS 1.2 needed 2 RTT for the handshake."],
 {0: {"Client": "no keys"}, 2: {"Client": "session keys derived", "Server": "session keys derived"}})
chain = diag("Certificate chain of trust", [node("Root", 320, 40, "Root CA (in browser store)", w=200), node("Inter", 320, 140, "Intermediate CA", w=200), node("Site", 320, 240, "www.example.com certificate", w=240)], [edge("Root", "Inter", "signs", True), edge("Inter", "Site", "signs", True)],
 [("The browser trusts a small set of root CAs preinstalled in the OS or browser.", {"Root": "found"}), ("A root CA signs intermediate CA certificates (so the root key can stay offline).", {"Root": "found", "Inter": "active"}, {"Root-Inter": "active"}), ("The intermediate signs the site's certificate, which holds its name, public key, validity and issuer.", {"Root": "found", "Inter": "found", "Site": "active"}, {"Root-Inter": "found", "Inter-Site": "active"}), ("The browser verifies each signature up to a trusted root, checks that the host name matches and the dates are valid, and that the certificate is not revoked (OCSP/CRL). Any failure shows a warning.", {"Root": "found", "Inter": "found", "Site": "found"}, {"Root-Inter": "found", "Inter-Site": "found"})], (640, 300))
topics.append(T("tls-https", S, "🔒", "TLS and HTTPS", "TLS gives confidentiality, integrity and server authentication on top of TCP; HTTPS is HTTP inside TLS.",
 [C("Goals", "Confidentiality (encryption), integrity (MAC/AEAD: tampering is detected), authentication (the certificate proves the server's identity). HTTPS = HTTP over TLS on port 443.", "A sealed, signed envelope inside an armoured van."),
  C("Handshake", "Agree on version and cipher suite, run an (EC)Diffie-Hellman key exchange to get a shared secret, authenticate the server with a certificate, derive symmetric session keys. Asymmetric crypto is used only here; bulk data uses fast symmetric crypto.", ),
  C("Certificates", "An X.509 certificate binds a public key to a name and is signed by a Certificate Authority. Browsers trust root CAs; verification follows the chain. Let's Encrypt gives free certificates.", ),
  C("Versions and cost", "TLS 1.3 (2018): 1-RTT handshake, forward secrecy always, removes weak ciphers. TLS 1.2 needs 2 RTT. Total time before the first HTTP request: TCP 1 RTT + TLS 1.3 1 RTT = 2 RTT.", ),
  C("Forward secrecy", "Session keys come from ephemeral DH values that are thrown away, so a later theft of the server's private key cannot decrypt recorded traffic.")],
 [tls, chain],
 [EX("Inspect a TLS connection", "$ openssl s_client -connect example.com:443 -servername example.com </dev/null | head\nCONNECTED(00000003)\nProtocol  : TLSv1.3\nCipher    : TLS_AES_256_GCM_SHA384\nVerification: OK\n\nimport ssl, socket\nctx = ssl.create_default_context()\nwith ctx.wrap_socket(socket.create_connection(('example.com', 443)), server_hostname='example.com') as s:\n    print(s.version(), s.cipher())", "bash"),
  EX("Time to first byte", dry=[("RTT = 50 ms", ""), ("HTTP over TCP", "1 RTT handshake + 1 RTT request = 100 ms"), ("HTTPS, TLS 1.2", "TCP 1 + TLS 2 + request 1 = 4 RTT = 200 ms"), ("HTTPS, TLS 1.3", "TCP 1 + TLS 1 + request 1 = 3 RTT = 150 ms"), ("HTTP/3 (QUIC)", "1 + 1 = 2 RTT = 100 ms")])],
 ["HTTPS = HTTP + TLS (port 443).", "Asymmetric for key exchange/authentication, symmetric for data.", "Certificate chain ends at a trusted root CA."],
 ["Thinking HTTPS hides which site you visit: SNI and IP address are visible unless ECH is used."]))

# ---------- CDN
rows = []
def cdn_latency(hit):
    return (20 if hit else 20 + 120)
cdn = seq("CDN: cache hit vs miss", ["User", "Edge server (CDN)", "Origin server"],
 [("User", "Edge server (CDN)", "GET /video.mp4"), ("Edge server (CDN)", "Origin server", "GET /video.mp4 (cache miss)"), ("Origin server", "Edge server (CDN)", "200 + file (Cache-Control: max-age)"), ("Edge server (CDN)", "User", "200 + file (cached now)"), ("User", "Edge server (CDN)", "second user: GET /video.mp4"), ("Edge server (CDN)", "User", "200 + file (cache hit)")],
 ["DNS (CNAME to the CDN) or anycast sent the user to the nearest edge server. The request arrives there.", "The edge has no copy, so it fetches from the origin (slow, far).", "The origin sends the file and caching headers.", "The edge stores it and serves the first user.", "Next user nearby asks for the same file.", "Served directly from the edge: fast, and the origin is not touched."],
 {0: {"Edge server (CDN)": "empty"}, 4: {"Edge server (CDN)": "has video.mp4"}})
cv = table("Average latency with a CDN (edge 20 ms, origin path 140 ms)", [("Average latency = hit x 20 + (1 - hit) x 140. The cache hit ratio is what matters.", [tbl("CDN", ["hit ratio", "average latency (ms)"], [])])] +
  [("Hit ratio %d%%: average = %d%% x 20 + %d%% x 140 = %.0f ms." % (h, h, 100 - h, h / 100 * 20 + (1 - h / 100) * 140), [tbl("CDN", ["hit ratio", "average latency (ms)"], [[("%d%%" % x), "%.0f" % (x / 100 * 20 + (1 - x / 100) * 140)] for x in (0, 50, 90, 99)[:i + 1]], {i: "new"})]) for i, h in enumerate((0, 50, 90, 99))])
topics.append(T("cdn", S, "🛰️", "CDN Basics", "A Content Delivery Network caches content on servers near users to cut latency and offload the origin.",
 [C("Problem", "One distant origin server means high RTT, congestion and a single point of failure. Popular content is requested millions of times.", ),
  C("Idea", "Replicate content on edge servers in many cities (Akamai, Cloudflare, CloudFront). Users are directed to a nearby edge by DNS (CNAME + geo-aware answers) or by anycast routing.", "Neighbourhood branches of a library instead of one central one."),
  C("Behaviour", "Pull CDN: the edge fetches from the origin on the first miss and caches according to Cache-Control. Push CDN: the owner uploads content in advance. Cache invalidation and TTLs control freshness.", ),
  C("Benefits", "Lower latency, higher throughput, load off the origin, protection against DDoS (absorbed at the edge), TLS termination near the user.")],
 [cdn, cv],
 [EX("Seeing a CDN", "$ dig +short www.example-cdn-site.com\nwww.example-cdn-site.com.cdn.cloudflare.net.\n104.18.20.1\n$ curl -sI https://www.example-cdn-site.com | grep -i -E 'cf-cache-status|age'\ncf-cache-status: HIT\nage: 312", "bash", expl="CNAME to the CDN domain, and a HIT with an age header show the answer came from an edge cache.")],
 ["CDN = edge caches near users, reached via DNS or anycast.", "Pull CDN fills on first miss.", "Average latency depends on hit ratio."],
 ["Thinking a CDN only matters for video: it also helps images, scripts and APIs."]))

write_topics("50-application.json", topics)
