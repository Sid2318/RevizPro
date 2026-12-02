import json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'data', 'subjects', 'os')

def C(h, p, a=None):
    d = {"h": h, "p": p}
    if a: d["analogy"] = a
    return d

def EX(title, code=None, lang="c", dry=None, expl=None, problem=None):
    d = {"title": title}
    if problem: d["problem"] = problem
    if code: d["code"] = {"lang": lang, "text": code}
    if dry: d["dryRun"] = [{"step": s, "state": t} for s, t in dry]
    if expl: d["explanation"] = expl
    return d

def TOPIC(id, section, emoji, title, summary, concepts, visuals, examples, takeaways, pitfalls=None, complexity=None):
    d = {"id": id, "section": section, "emoji": emoji, "title": title, "summary": summary,
         "concepts": [C(*c) if isinstance(c, tuple) else c for c in concepts],
         "visuals": visuals, "examples": examples, "takeaways": takeaways}
    if pitfalls: d["pitfalls"] = pitfalls
    if complexity: d["complexity"] = complexity
    return d

def save(name, topics):
    os.makedirs(os.path.join(OUT, 'topics'), exist_ok=True)
    with open(os.path.join(OUT, 'topics', name), 'w', encoding='utf-8') as f:
        json.dump(topics, f, indent=1, ensure_ascii=False)
    print('wrote', name, len(topics), 'topics')

def N(id, x, y, label=None, shape='box', w=100, h=40, sub=None):
    d = {"id": id, "x": x, "y": y, "label": label if label is not None else id, "shape": shape, "w": w, "h": h}
    if sub: d["sub"] = sub
    return d

def E(a, b, label=None, directed=True, dashed=False):
    d = {"from": a, "to": b, "directed": directed, "dashed": dashed}
    if label: d["label"] = label
    return d

def DV(title, nodes, edges, frames, vb=(640, 360)):
    return {"title": title, "kind": "diagram", "diagram": {"viewBox": list(vb), "nodes": nodes, "edges": edges}, "frames": frames}

def SV(title, actors, msgs, notes, states=None):
    """msgs: (from,to,label[,dashed]); notes: len(msgs)+1 notes; states: optional list of dict per frame"""
    assert len(notes) == len(msgs) + 1, title
    frames = []
    for i, n in enumerate(notes):
        f = {"step": i, "note": n}
        if states and states[i]: f["states"] = states[i]
        frames.append(f)
    return {"title": title, "kind": "sequence", "actors": actors,
            "messages": [{"from": m[0], "to": m[1], "label": m[2], "dashed": (len(m) > 3 and m[3])} for m in msgs], "frames": frames}

def CV(title, lines, steps):
    """steps: (line, note, vars, out)"""
    frames = []
    for s in steps:
        line, note = s[0], s[1]
        f = {"note": note}
        if line: f["line"] = line
        if len(s) > 2 and s[2]: f["vars"] = s[2]
        if len(s) > 3 and s[3]: f["out"] = s[3]
        if len(s) > 4 and s[4]: f["lists"] = s[4]
        frames.append(f)
    return {"title": title, "kind": "code", "code": {"lang": "c", "lines": lines}, "frames": frames}

def TV(title, frames):
    return {"title": title, "kind": "table", "frames": frames}

def tab(name, cols, rows, rs=None, cs=None):
    t = {"name": name, "columns": cols, "rows": rows}
    if rs: t["rowStates"] = {str(k): v for k, v in rs.items()}
    if cs: t["cellStates"] = {k: v for k, v in cs.items()}
    return t

def GV(title, frames, rowLabels=None, colLabels=None):
    d = {"title": title, "kind": "grid", "frames": frames}
    if rowLabels: d["rowLabels"] = rowLabels
    if colLabels: d["colLabels"] = colLabels
    return d

def AV(title, frames):
    return {"title": title, "kind": "array", "frames": frames}
