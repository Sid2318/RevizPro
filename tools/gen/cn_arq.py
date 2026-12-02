"""Go-Back-N and Selective Repeat simulators producing sequence visuals."""
from cn_lib import *

def gbn(total=6, N=3, lose={2}):
    msgs, notes, states = [], [], {}
    base = nxt = 0; expected = 0; lost_done = set()
    def st():
        return {"Sender": "base=%d next=%d" % (base, nxt), "Receiver": "expect=%d" % expected}
    def add(m, note):
        msgs.append(m); notes.append(note); states[len(msgs)] = st()
    rounds = 0
    resend_from = None
    while base < total and rounds < 12:
        rounds += 1
        sent = []
        if resend_from is not None:
            seqs = list(range(base, nxt)); note_pre = "TIMEOUT for frame %d: Go-Back-N resends frame %d and everything after it." % (base, base)
            resend_from = None
            first = True
            for s in seqs:
                lost = s in lose and s not in lost_done
                if lost: lost_done.add(s)
                nm = "Frame %d" % s
                add(("Sender", "Receiver", nm + (" (LOST)" if lost else ""), lost), (note_pre if first else "Resend frame %d." % s) + (" This copy is lost in the network." if lost else ""))
                first = False
                sent.append((s, lost))
        else:
            while nxt < total and nxt < base + N:
                s = nxt; lost = s in lose and s not in lost_done
                if lost: lost_done.add(s)
                nxt += 1
                add(("Sender", "Receiver", "Frame %d" % s + (" (LOST)" if lost else ""), lost), "Window allows sending frame %d (window size %d)." % (s, N) + (" It is lost in the network." if lost else ""))
                sent.append((s, lost))
        acks = []
        for s, lost in sent:
            if lost: continue
            if s == expected:
                expected += 1
                add(("Receiver", "Sender", "ACK %d" % s), "Frame %d is in order: deliver it, send cumulative ACK %d." % (s, s)); acks.append(s)
            else:
                add(("Receiver", "Sender", "ACK %d" % (expected - 1) if expected else "ACK -", True),
                    "Frame %d arrived out of order (expected %d): DISCARD it and repeat the last ACK." % (s, expected)); acks.append(expected - 1)
        old = base
        for a in acks:
            if a >= base: base = a + 1
        if base < nxt and nxt >= min(total, base + N):
            resend_from = base
    return seq("Go-Back-N (window %d), frame %s lost" % (N, sorted(lose)), ["Sender", "Receiver"], msgs, notes, states,
               intro="Go-Back-N: sender may have up to %d unacked frames; receiver only accepts the next in-order frame." % N)

def sr(total=5, N=3, lose={1}):
    msgs, notes, states = [], [], {}
    base = nxt = 0; got = set(); delivered = 0; acked = set(); lost_done = set()
    def st():
        return {"Sender": "base=%d next=%d" % (base, nxt), "Receiver": "delivered<%d buf=%s" % (delivered, sorted(x for x in got if x >= delivered))}
    def add(m, note):
        msgs.append(m); notes.append(note); states[len(msgs)] = st()
    resend = []
    rounds = 0
    while base < total and rounds < 10:
        rounds += 1
        sent = []
        if resend:
            for s in resend:
                lost = s in lose and s not in lost_done
                if lost: lost_done.add(s)
                add(("Sender", "Receiver", "Frame %d (resend)" % s + (" LOST" if lost else ""), lost), "TIMEOUT for frame %d: Selective Repeat resends ONLY frame %d." % (s, s))
                sent.append((s, lost))
            resend = []
        else:
            while nxt < total and nxt < base + N:
                s = nxt; lost = s in lose and s not in lost_done
                if lost: lost_done.add(s)
                nxt += 1
                add(("Sender", "Receiver", "Frame %d" % s + (" (LOST)" if lost else ""), lost), "Send frame %d." % s + (" It is lost." if lost else ""))
                sent.append((s, lost))
        newacks = []
        for s, lost in sent:
            if lost: continue
            inorder = (s == delivered)
            got.add(s)
            while delivered in got: delivered += 1
            add(("Receiver", "Sender", "ACK %d" % s), ("Frame %d arrived in order and is delivered (everything up to %d now delivered). " % (s, delivered - 1) if inorder else "Frame %d arrived out of order: BUFFER it (do not discard). " % s) + "Individual ACK %d." % s)
            newacks.append(s)
        for a in newacks: acked.add(a)
        while base in acked: base += 1
        holes = [s for s in range(base, nxt) if s not in acked]
        if holes and not newacks or (holes and rounds > 1 and False):
            resend = holes[:1]
        elif holes and newacks:
            # more sends possible in next round, hole will time out later
            if nxt >= min(total, base + N): resend = holes[:1]
    return seq("Selective Repeat (window %d), frame %s lost" % (N, sorted(lose)), ["Sender", "Receiver"], msgs, notes, states,
               intro="Selective Repeat: receiver buffers out-of-order frames and ACKs each one individually.")

if __name__ == "__main__":
    for v in (gbn(), sr()):
        print(v["title"])
        for m, f in zip([None] + v["messages"], v["frames"]):
            print("  ", f["step"], m and (m["from"], m["label"]), f["note"][:80])
