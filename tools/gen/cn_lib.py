import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'data', 'subjects', 'cn')

def C(h, p, a=None):
    d = {"h": h, "p": p}
    if a: d["analogy"] = a
    return d

def T(id, section, emoji, title, summary, concepts, visuals, examples, takeaways, pitfalls=None, complexity=None):
    t = {"id": id, "section": section, "emoji": emoji, "title": title, "summary": summary,
         "concepts": concepts, "visuals": visuals, "examples": examples, "takeaways": takeaways}
    if pitfalls: t["pitfalls"] = pitfalls
    if complexity: t["complexity"] = complexity
    return t

def EX(title, code=None, lang="text", dry=None, expl=None, problem=None):
    e = {"title": title}
    if problem: e["problem"] = problem
    if code: e["code"] = {"lang": lang, "text": code}
    if dry: e["dryRun"] = [{"step": s, "state": st} for s, st in dry]
    if expl: e["explanation"] = expl
    return e

def seq(title, actors, msgs, notes, states=None, intro="Start: nothing has been sent yet."):
    """msgs: (from,to,label[,dashed]); notes: one per message; states: {step:{actor:state}} carried forward."""
    messages = []
    for m in msgs:
        d = {"from": m[0], "to": m[1], "label": m[2]}
        if len(m) > 3 and m[3]: d["dashed"] = True
        messages.append(d)
    frames = []
    cur = {}
    for i in range(len(msgs) + 1):
        if states and i in states: cur = states[i]
        f = {"step": i, "note": intro if i == 0 else notes[i - 1]}
        if cur: f["vars"] = dict(cur)
        frames.append(f)
    return {"title": title, "kind": "sequence", "actors": actors, "messages": messages, "frames": frames}

def node(id, x, y, label=None, w=90, h=36, shape="box", sub=None):
    n = {"id": id, "x": x, "y": y, "label": label or id, "shape": shape}
    if shape == "box": n["w"] = w; n["h"] = h
    if sub: n["sub"] = sub
    return n

def edge(a, b, label=None, directed=False, dashed=False):
    e = {"from": a, "to": b}
    if label is not None: e["label"] = str(label)
    if directed: e["directed"] = True
    if dashed: e["dashed"] = True
    return e

def diag(title, nodes, edges, frames, vb=(640, 360)):
    """frames: (note, states, edgeStates, labels) tuples (last two optional)"""
    fr = []
    for f in frames:
        d = {"note": f[0]}
        if len(f) > 1 and f[1]: d["states"] = f[1]
        if len(f) > 2 and f[2]: d["edgeStates"] = f[2]
        if len(f) > 3 and f[3]: d["labels"] = f[3]
        fr.append(d)
    return {"title": title, "kind": "diagram", "diagram": {"viewBox": list(vb), "nodes": nodes, "edges": edges}, "frames": fr}

def table(title, frames):
    """frames: (note, [tables])"""
    return {"title": title, "kind": "table", "frames": [{"note": n, "tables": t} for n, t in frames]}

def tbl(name, columns, rows, rowStates=None, cellStates=None):
    d = {"name": name, "columns": columns, "rows": rows}
    if rowStates: d["rowStates"] = {str(k): v for k, v in rowStates.items()}
    if cellStates: d["cellStates"] = {k: v for k, v in cellStates.items()}
    return d

def arr(title, frames, code=None):
    """frames: dicts with note + cells/states/pointers/arrays/vars/out"""
    v = {"title": title, "kind": "array", "frames": frames}
    if code: v["code"] = {"lang": "python", "lines": code}
    return v

def grid(title, frames, rowLabels=None, colLabels=None):
    v = {"title": title, "kind": "grid", "frames": frames}
    if rowLabels: v["rowLabels"] = rowLabels
    if colLabels: v["colLabels"] = colLabels
    return v

def codevis(title, lines, frames, lang="python"):
    return {"title": title, "kind": "code", "code": {"lang": lang, "lines": lines}, "frames": frames}

def timeline(title, rows, bars, frames, maxTime=None):
    v = {"title": title, "kind": "timeline", "rows": rows, "bars": bars, "frames": frames}
    if maxTime: v["maxTime"] = maxTime
    return v

def write_topics(fname, topics):
    p = os.path.join(ROOT, 'topics', fname)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(topics, f, indent=1, ensure_ascii=False)
    print('wrote', p, len(topics), 'topics')

def Q(topic, q, correct, wrong, explain, i=0):
    opts = list(wrong); pos = i % 4
    opts.insert(pos, correct)
    return {"topic": topic, "q": q, "options": opts, "answer": pos, "explain": explain}
