"""CRC, Hamming, checksum, parity, byte-stuffing frame generators (imported by cn_20_link.py)."""
from cn_lib import *

def crc_visual(data="1101011011", gen="10011"):
    n = len(gen) - 1
    D = [int(c) for c in data]; G = [int(c) for c in gen]
    bits = D + [0] * n
    L = len(bits)
    frames = []
    def fr(note, bits, win=None, new=None, ptr=None, extra=None):
        st = {}
        for k in range(L): st[str(k)] = "dim" if (win is None and False) else None
        st = {}
        if win is not None:
            for k in range(win, win + n + 1): st[str(k)] = "window"
        for k in (new or []): st[str(k)] = "new"
        a1 = {"name": "dividend", "cells": list(bits), "states": st, "pointers": ({"start": ptr} if ptr is not None else {})}
        gst = {str(k): "window" for k in range(n + 1)} if win is not None else {}
        a2 = {"name": "divisor", "cells": list(G), "states": gst, "pointers": {}}
        f = {"note": note, "arrays": [a1, a2]}
        if extra: f["vars"] = extra
        frames.append(f)
    fr("Message %s, generator %s (degree %d). Step 1: append %d zeros to the message." % (data, gen, n, n), bits)
    i = 0; step = 0
    while True:
        while i < len(D) and bits[i] == 0: i += 1
        if i >= len(D): break
        step += 1
        fr("Step %d: leading bit at position %d is 1, so line the divisor up under bits %d..%d." % (step + 1, i, i, i + n), bits, win=i, ptr=i)
        old = list(bits)
        for k in range(n + 1): bits[i + k] ^= G[k]
        changed = [i + k for k in range(n + 1)]
        fr("XOR (same bits -> 0, different -> 1). Leading bit becomes 0, window result: %s." % "".join(str(b) for b in bits[i:i + n + 1]), bits, win=i, new=changed, ptr=i)
        i += 1
    rem = bits[len(D):]
    remstr = "".join(map(str, rem))
    st = {str(k): "found" for k in range(len(D), L)}
    frames.append({"note": "No more leading 1s in the message part. The last %d bits are the remainder (CRC) = %s." % (n, remstr),
                   "arrays": [{"name": "dividend", "cells": list(bits), "states": st, "pointers": {}}, {"name": "divisor", "cells": list(G), "states": {}, "pointers": {}}], "vars": {"CRC": remstr}})
    tx = D + rem
    # receiver check
    b2 = list(tx); i = 0
    while True:
        while i < len(D) and b2[i] == 0: i += 1
        if i >= len(D): break
        for k in range(n + 1): b2[i + k] ^= G[k]
        i += 1
    ok = not any(b2)
    frames.append({"note": "Transmit data + CRC = %s. The receiver divides the whole thing by the same generator. Remainder %s -> %s." % ("".join(map(str, tx)), "".join(map(str, b2[len(D):])), "no error detected" if ok else "ERROR"),
                   "arrays": [{"name": "sent frame", "cells": tx, "states": {str(k): ("found" if k >= len(D) else "done") for k in range(len(tx))}, "pointers": {}},
                              {"name": "receiver remainder", "cells": b2[len(D):], "states": {str(k): "found" for k in range(n)}, "pointers": {}}]})
    # corrupt one bit
    bad = list(tx); bad[3] ^= 1
    b3 = list(bad); i = 0
    while True:
        while i < len(D) and b3[i] == 0: i += 1
        if i >= len(D): break
        for k in range(n + 1): b3[i + k] ^= G[k]
        i += 1
    frames.append({"note": "Now flip bit 3 in transit. The receiver's remainder is %s (non-zero), so the frame is discarded." % "".join(map(str, b3[len(D):])),
                   "arrays": [{"name": "received (bit 3 flipped)", "cells": bad, "states": {"3": "error"}, "pointers": {}},
                              {"name": "receiver remainder", "cells": b3[len(D):], "states": {str(k): "error" for k in range(n)}, "pointers": {}}]})
    assert ok and any(b3)
    return arr("CRC division dry run (modulo-2)", frames), remstr

def hamming_visual(data="1011", flip=6):
    d = [int(c) for c in data]
    cw = [0] * 8  # 1-indexed
    dpos = [3, 5, 6, 7]
    for p, b in zip(dpos, d): cw[p] = b
    labels = ["p1", "p2", "d1", "p4", "d2", "d3", "d4"]
    def cells(): return [cw[i] for i in range(1, 8)]
    frames = []
    def fr(note, st=None, ptr=None, vars=None):
        f = {"note": note, "cells": cells(), "states": st or {}, "pointers": ptr or {}}
        arrs = [{"name": "bit position 1..7", "cells": cells(), "states": st or {}, "pointers": ptr or {}},
                {"name": "role", "cells": labels, "states": {}, "pointers": {}}]
        g = {"note": note, "arrays": arrs}
        if vars: g["vars"] = vars
        frames.append(g)
    fr("Hamming(7,4): positions 1,2,4 (powers of 2) are parity bits; 3,5,6,7 hold data. Put data %s into positions 3,5,6,7." % data,
       {str(p - 1): "active" for p in dpos})
    groups = {1: [3, 5, 7], 2: [3, 6, 7], 4: [5, 6, 7]}
    for p in (1, 2, 4):
        s = 0
        for q in groups[p]: s ^= cw[q]
        cw[p] = s
        fr("Parity p%d covers positions %s (those with bit %d set in their binary index). XOR of data bits = %d, so p%d = %d (even parity)." % (p, groups[p], p, s, p, s),
           {**{str(q - 1): "window" for q in groups[p]}, str(p - 1): "new"}, vars={"p%d" % p: s})
    code = cells()
    fr("Codeword = %s. Total 7 bits, 3 of them redundancy." % "".join(map(str, code)), {str(i): "done" for i in range(7)})
    cw[flip] ^= 1
    fr("Noise flips the bit at position %d." % flip, {str(flip - 1): "error"})
    syn = 0
    for p in (1, 2, 4):
        s = 0
        for q in range(1, 8):
            if q & p: s ^= cw[q]
        fr("Receiver recomputes check %d over positions %s: XOR = %d (%s)." % (p, [q for q in range(1, 8) if q & p], s, "OK" if s == 0 else "FAIL"),
           {str(q - 1): "window" for q in range(1, 8) if q & p}, vars={"check%d" % p: s})
        if s: syn += p
    fr("Syndrome = failed checks as binary = %d. That number IS the position of the wrong bit." % syn, {str(syn - 1): "error"}, vars={"syndrome": syn})
    cw[syn] ^= 1
    fr("Flip bit %d back. Recovered codeword %s; data bits (3,5,6,7) = %s." % (syn, "".join(map(str, cells())), "".join(str(cw[p]) for p in dpos)),
       {str(syn - 1): "found"}, vars={"data": "".join(str(cw[p]) for p in dpos)})
    assert cells() == code and syn == flip
    return arrays_vis("Hamming(7,4): encode, corrupt, locate, correct", frames), "".join(map(str, code))

def arrays_vis(title, frames):
    return {"title": title, "kind": "array", "frames": frames}

def checksum_visual():
    words = [0x4500, 0x0073, 0xA1B2, 0x4000, 0xC0A8]
    frames = []
    def fr(note, cells, st, sumv, carry=None):
        f = {"note": note, "cells": cells, "states": st, "vars": {"running_sum": "0x%X" % sumv}}
        frames.append(f)
    hexs = ["%04X" % w for w in words]
    fr("Internet checksum: split data into 16-bit words (shown in hex) and add them with end-around carry.", hexs, {}, 0)
    s = 0
    for i, w in enumerate(words):
        s += w
        note = "Add word %d (0x%04X): sum = 0x%X." % (i, w, s)
        if s > 0xFFFF:
            s = (s & 0xFFFF) + (s >> 16)
            note += " Carry out of 16 bits -> wrap it around: sum = 0x%04X." % s
        fr(note, hexs, {str(i): "active"}, s)
    ck = (~s) & 0xFFFF
    fr("One's complement of the sum (flip every bit): 0x%04X ^ 0xFFFF = 0x%04X. This is the checksum placed in the header." % (s, ck), hexs + ["%04X" % ck], {"5": "found"}, s)
    t = (s + ck) & 0xFFFF
    fr("Receiver adds all words INCLUDING the checksum: 0x%04X + 0x%04X = 0xFFFF (all ones) -> accepted." % (s, ck), hexs + ["%04X" % ck], {"5": "found"}, s + ck)
    assert s + ck == 0xFFFF
    return arr("Internet checksum dry run", frames), ck

def parity_visual():
    rows = [[1, 0, 1, 1, 0, 0, 1], [0, 1, 1, 0, 1, 0, 0], [1, 1, 0, 0, 1, 1, 0], [0, 0, 1, 0, 0, 1, 1]]
    g = [r + [sum(r) % 2] for r in rows]
    colp = [sum(g[r][c] for r in range(4)) % 2 for c in range(8)]
    g.append(colp)
    clean = [list(r) for r in g]
    frames = [{"grid": [r[:7] + ["?"] for r in rows] + [["?"] * 8], "note": "2D even parity. Data: 4 rows of 7 bits. We add a parity bit per row and a parity row per column (even number of 1s).", "states": {}}]
    st = {"%d,7" % r: "new" for r in range(4)}
    frames.append({"grid": [g[r][:7] + [g[r][7]] for r in range(4)] + [["?"] * 8], "states": st, "note": "Row parity bits (last column): each row gets a bit making its count of 1s even."})
    st = {"4,%d" % c: "new" for c in range(8)}
    frames.append({"grid": clean, "states": st, "note": "Column parity bits (last row). The corner is the parity of parities."})
    bad = [list(r) for r in clean]; bad[2][4] ^= 1
    frames.append({"grid": bad, "states": {"2,4": "error"}, "note": "A single bit flips in transit (row 2, column 4)."})
    rp = [r for r in range(5) if sum(bad[r]) % 2]; cp = [c for c in range(8) if sum(bad[r][c] for r in range(5)) % 2]
    frames.append({"grid": bad, "states": {**{"%d,%d" % (rp[0], c): "compare" for c in range(8)}, **{"%d,%d" % (r, cp[0]): "compare" for r in range(5)}}, "note": "Receiver finds row %d and column %d with odd parity. Their intersection is the bad bit." % (rp[0], cp[0])})
    assert rp == [2] and cp == [4]
    frames.append({"grid": clean, "states": {"2,4": "found"}, "note": "Flip it back: single-bit errors are corrected. Two flipped bits in a row/column can only be detected."})
    return grid("2D parity: detect and locate a single-bit error", frames, None, None)

def stuffing_visual():
    FLAG, ESC = "F", "E"
    data = ["A", "F", "B", "E", "C"]
    out = []
    frames = []
    frames.append({"cells": list(data), "note": "Byte stuffing. FLAG byte = F marks frame start/end, ESC = E. Payload A F B E C contains both special bytes!", "states": {"1": "error", "3": "error"}})
    for i, ch in enumerate(data):
        if ch in (FLAG, ESC):
            out += [ESC, ch]
            note = "Payload byte %d is '%s' (looks like control). Insert ESC before it." % (i, ch)
        else:
            out.append(ch)
            note = "Payload byte %d is '%s' (ordinary). Copy it." % (i, ch)
        frames.append({"arrays": [{"name": "payload", "cells": list(data), "states": {str(i): "active"}, "pointers": {"i": i}}, {"name": "stuffed", "cells": list(out), "states": {str(len(out) - 1): "new"}, "pointers": {}}], "note": note})
    full = [FLAG] + out + [FLAG]
    frames.append({"arrays": [{"name": "frame on wire", "cells": full, "states": {"0": "found", str(len(full) - 1): "found"}, "pointers": {}}], "note": "Add FLAG at both ends. The receiver treats F as a delimiter only when NOT preceded by E, then removes the ESC bytes."})
    return {"title": "Byte stuffing step by step", "kind": "array", "frames": frames}

def bit_stuff(s):
    out = ""; ones = 0
    for ch in s:
        out += ch
        if ch == "1":
            ones += 1
            if ones == 5: out += "0"; ones = 0
        else: ones = 0
    return out
