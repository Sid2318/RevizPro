import json, os, copy
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'data', 'subjects', 'dsa')

def write_topics(fname, topics):
    d = os.path.join(OUT, 'topics'); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, fname), 'w', encoding='utf-8') as f:
        json.dump(topics, f, indent=1, ensure_ascii=True)
    print('wrote', fname, len(topics), 'topics')

def write_root(fname, data):
    with open(os.path.join(OUT, fname), 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=1, ensure_ascii=True)
    print('wrote', fname)

def C(h, p, analogy=None):
    d = {'h': h, 'p': p}
    if analogy: d['analogy'] = analogy
    return d

def T(id, section, emoji, title, summary, concepts, visuals, examples, takeaways, pitfalls=None, complexity=None):
    t = {'id': id, 'section': section, 'emoji': emoji, 'title': title, 'summary': summary,
         'concepts': concepts}
    if complexity: t['complexity'] = complexity
    t.update({'visuals': visuals, 'examples': examples, 'takeaways': takeaways})
    if pitfalls: t['pitfalls'] = pitfalls
    return t

def X(title, codes=None, dry=None, problem=None, expl=None):
    e = {'title': title}
    if problem: e['problem'] = problem
    if codes:
        e['codes'] = codes
    if dry: e['dryRun'] = [{'step': a, 'state': b} for a, b in dry]
    if expl: e['explanation'] = expl
    return e

def code(lines, lang='python'):
    if isinstance(lines, str): lines = lines.split('\n')
    return {'lang': lang, 'lines': lines}

def V(title, kind, frames, **kw):
    v = {'title': title, 'kind': kind}
    v.update(kw); v['frames'] = frames
    return v

def st(**kw):
    return {k.replace('_', ','): v for k, v in kw.items()}

def S(d):
    return {f'{a},{b}' if isinstance(a, int) else a: v for (a, b), v in d.items()} if d and isinstance(next(iter(d)), tuple) else d

def fr(note, line=None, vars=None, **kw):
    f = {'note': note}
    if line is not None: f['line'] = line
    if vars is not None: f['vars'] = vars
    f.update(kw)
    return f

def gstates(d):
    """d: {(r,c): state} -> {'r,c': state}"""
    return {f'{r},{c}': s for (r, c), s in d.items()}

def istates(d):
    return {str(k): v for k, v in d.items()}
