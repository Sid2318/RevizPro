"""Shared helpers for DSA part 1 generators."""
import json, os, copy
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', 'data', 'subjects', 'dsa')

def ln(lines, s, nth=1):
    c = 0
    for i, l in enumerate(lines):
        if s in l:
            c += 1
            if c == nth: return i + 1
    raise KeyError(s)

class V:
    """Visual recorder. kind: array/grid/code/diagram/table."""
    def __init__(self, title, kind='array', lines=None, lang='python', **base):
        self.v = {'title': title, 'kind': kind}
        if lines: self.v['code'] = {'lang': lang, 'lines': lines}
        self.v.update(base)
        self.frames = []
        self.dry = []
        self.lines = lines
    def f(self, note, line=None, dry=False, **kw):
        fr = {'note': note}
        if line is not None: fr['line'] = line
        for k, val in kw.items():
            if val is None: continue
            if k == 'states': val = {str(a): b for a, b in val.items()}
            fr[k] = copy.deepcopy(val)
        self.frames.append(fr)
        if dry:
            st = kw.get('cells', kw.get('grid'))
            vs = kw.get('vars')
            txt = ''
            if st is not None: txt = str(st)
            if vs: txt += ('  ' if txt else '') + ', '.join(f'{a}={b}' for a, b in vs.items())
            self.dry.append({'step': note, 'state': txt or note})
        return fr
    def out(self):
        assert 2 <= len(self.frames) <= 60, (self.v['title'], len(self.frames))
        d = dict(self.v); d['frames'] = self.frames
        return d

def topic(id, section, emoji, title, summary, concepts, visuals, examples, takeaways, pitfalls=None, complexity=None):
    t = {'id': id, 'section': section, 'emoji': emoji, 'title': title, 'summary': summary,
         'concepts': [c if isinstance(c, dict) else dict(zip(('h', 'p', 'analogy'), c)) for c in concepts]}
    if complexity: t['complexity'] = complexity
    t['visuals'] = [v.out() if isinstance(v, V) else v for v in visuals]
    t['examples'] = examples
    t['takeaways'] = takeaways
    if pitfalls: t['pitfalls'] = pitfalls
    return t

def ex(title, py, java=None, cpp=None, dry=None, problem=None, explanation=None):
    e = {'title': title}
    if problem: e['problem'] = problem
    codes = {'python': py}
    if java: codes['java'] = java
    if cpp: codes['cpp'] = cpp
    e['codes'] = codes
    if dry: e['dryRun'] = dry
    if explanation: e['explanation'] = explanation
    return e

def write(name, data):
    p = os.path.join(ROOT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(data, f, indent=1, ensure_ascii=True)
    print('wrote', name, len(data) if isinstance(data, list) else '')

def pick(rows, n=8):
    """thin a dryRun list to at most n evenly spaced rows (keeps first/last)"""
    if len(rows) <= n: return rows
    idx = sorted({round(i * (len(rows) - 1) / (n - 1)) for i in range(n)})
    return [rows[i] for i in idx]
