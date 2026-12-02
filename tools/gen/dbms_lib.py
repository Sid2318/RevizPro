import json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'data', 'subjects', 'dbms')

def C(h, p, a=None):
    d = {"h": h, "p": p}
    if a: d["analogy"] = a
    return d

def T(id, section, emoji, title, summary, concepts, visuals, examples, takeaways, pitfalls=None, complexity=None):
    d = {"id": id, "section": section, "emoji": emoji, "title": title, "summary": summary,
         "concepts": concepts, "visuals": visuals, "examples": examples, "takeaways": takeaways}
    if pitfalls: d["pitfalls"] = pitfalls
    if complexity: d["complexity"] = complexity
    return d

def tb(name, cols, rows, rs=None, cs=None):
    t = {"name": name, "columns": cols, "rows": [list(r) for r in rows]}
    if rs: t["rowStates"] = {str(k): v for k, v in rs.items()}
    if cs: t["cellStates"] = {f"{r},{c}": v for (r, c), v in cs.items()}
    return t

def tf(note, *tables, **kw):
    f = {"note": note, "tables": list(tables)}
    f.update(kw)
    return f

def V(kind, title, frames, **base):
    d = {"title": title, "kind": kind}
    d.update(base)
    d["frames"] = frames
    return d

def EX(title, sql=None, dry=None, expl=None, lang="sql", problem=None, codes=None):
    d = {"title": title}
    if problem: d["problem"] = problem
    if sql: d["code"] = {"lang": lang, "text": sql}
    if codes: d["codes"] = codes
    if dry: d["dryRun"] = [{"step": a, "state": b} for a, b in dry]
    if expl: d["explanation"] = expl
    return d

def fmt_rows(cols, rows):
    return "\n".join(["| ".join(map(str, cols))] + ["| ".join(map(str, r)) for r in rows])

def save(name, topics):
    p = os.path.join(OUT, 'topics', name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(topics, f, indent=1, ensure_ascii=False)
    print('wrote', name, len(topics), 'topics')

def diagram(nodes, edges, vb=(640, 360)):
    return {"viewBox": list(vb), "nodes": nodes, "edges": edges}
