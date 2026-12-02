"""Helpers for OOP content generation."""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'data', 'subjects', 'oop')

def T(id, sec, emoji, title, summary, concepts, visuals, examples, takeaways, pitfalls=None, complexity=None):
    t = {'id': id, 'section': sec, 'emoji': emoji, 'title': title, 'summary': summary,
         'concepts': [dict(h=c[0], p=c[1], **({'analogy': c[2]} if len(c) > 2 else {})) for c in concepts],
         'visuals': visuals, 'examples': examples, 'takeaways': takeaways}
    if pitfalls: t['pitfalls'] = pitfalls
    if complexity: t['complexity'] = complexity
    return t

def _parse(s):
    out = {}
    for tok in (s or '').split():
        k, v = tok.rsplit(':', 1)
        out[k] = v
    return out

def D(title, nodes, edges, steps, vb=(640, 360), w=150):
    """UML-ish diagram. nodes: (id,x,y,label,[sub...]) ; edges: (from,to,label,dashed,directed)
    steps: (note, 'A:active B:new', 'A-B:active', optional {'A':'label'})"""
    ns = []
    for n in nodes:
        d = {'id': n[0], 'x': n[1], 'y': n[2], 'label': n[3], 'shape': 'box', 'w': w, 'h': 40}
        if len(n) > 4 and n[4]: d['sub'] = n[4]
        if len(n) > 5: d['w'] = n[5]
        ns.append(d)
    es = []
    for e in edges:
        d = {'from': e[0], 'to': e[1], 'directed': e[4] if len(e) > 4 else True}
        if len(e) > 2 and e[2]: d['label'] = e[2]
        if len(e) > 3 and e[3]: d['dashed'] = True
        es.append(d)
    fr = []
    for s in steps:
        f = {'note': s[0]}
        st = _parse(s[1] if len(s) > 1 else '')
        if st: f['states'] = st
        est = _parse(s[2] if len(s) > 2 else '')
        if est: f['edgeStates'] = est
        if len(s) > 3 and s[3]: f['labels'] = s[3]
        fr.append(f)
    return {'title': title, 'kind': 'diagram', 'diagram': {'viewBox': list(vb), 'nodes': ns, 'edges': es}, 'frames': fr}

def C(title, lines, steps, lang='java'):
    """Code trace. steps: (substr_or_line_int(s), vars, newout, note). Lines located by substring searched forward."""
    fr, pos, out = [], 0, ''
    for s in steps:
        key, vars_, o, note = s
        f = {'note': note}
        def find(k):
            nonlocal pos
            if isinstance(k, int): pos = k - 1; return k
            order = list(range(pos, len(lines))) + list(range(0, pos))
            for i in order:
                if k in lines[i]:
                    pos = i; return i + 1
            raise KeyError(k)
        if key is not None:
            f['line'] = [find(k) for k in key] if isinstance(key, list) else find(key)
        if vars_ is not None: f['vars'] = vars_
        if o: out += o + '\n'
        if out: f['out'] = out.rstrip('\n')
        fr.append(f)
    return {'title': title, 'kind': 'code', 'code': {'lang': lang, 'lines': lines}, 'frames': fr}

def TB(title, steps):
    """Table visual. steps: (note, [tables]) table=(name, cols, rows, rowStates dict)"""
    fr = []
    for note, tabs in steps:
        ts = []
        for t in tabs:
            d = {'name': t[0], 'columns': t[1], 'rows': t[2]}
            if len(t) > 3 and t[3]: d['rowStates'] = {str(k): v for k, v in t[3].items()}
            ts.append(d)
        fr.append({'note': note, 'tables': ts})
    return {'title': title, 'kind': 'table', 'frames': fr}

def E(title, java=None, cpp=None, py=None, explain=None, dry=None, problem=None):
    d = {'title': title}
    if problem: d['problem'] = problem
    codes = {}
    if java: codes['java'] = java
    if cpp: codes['cpp'] = cpp
    if py: codes['python'] = py
    if len(codes) == 1:
        k = list(codes)[0]; d['code'] = {'lang': k, 'text': codes[k]}
    elif codes: d['codes'] = codes
    if dry: d['dryRun'] = [{'step': a, 'state': b} for a, b in dry]
    if explain: d['explanation'] = explain
    return d

def save(name, topics):
    p = os.path.join(ROOT, 'topics', name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(topics, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(name, len(topics))
