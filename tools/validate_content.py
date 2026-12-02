#!/usr/bin/env python3
"""Validate Study Material subject content.  Usage: python3 tools/validate_content.py <subject|all>"""
import json, glob, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'server', 'data', 'subjects')
STATES = set('active compare swap found done dim pivot window visited match mismatch error current new remove'.split())
KINDS = {'array', 'grid', 'diagram', 'sequence', 'timeline', 'table', 'code'}
LANGS = {'python', 'java', 'cpp', 'c', 'js', 'sql', 'bash', 'text'}
errs, warns = [], []

def E(where, msg): errs.append(f'{where}: {msg}')
def W(where, msg): warns.append(f'{where}: {msg}')

def load(path):
    try:
        with open(path, encoding='utf-8') as f: return json.load(f)
    except Exception as e:
        E(path, f'invalid JSON: {e}'); return None

def check_states(w, st, valid_keys=None):
    if st is None: return
    if not isinstance(st, dict): return E(w, 'states must be an object')
    for k, v in st.items():
        if v not in STATES: E(w, f'unknown state "{v}" (allowed: {sorted(STATES)})')
        if valid_keys is not None and k not in valid_keys: E(w, f'state key "{k}" is not valid here')

def check_frame_common(w, fr, vis):
    if not isinstance(fr, dict): return E(w, 'frame must be object')
    if not isinstance(fr.get('note'), str) or not fr['note'].strip(): E(w, 'frame needs a non-empty "note"')
    if 'line' in fr:
        n = len(vis.get('code', {}).get('lines', []))
        ls = fr['line'] if isinstance(fr['line'], list) else [fr['line']]
        if n == 0: E(w, '"line" used but visual has no code.lines')
        for l in ls:
            if not isinstance(l, int) or l < 1 or l > n: E(w, f'line {l} out of range 1..{n}')
    if 'vars' in fr and not isinstance(fr['vars'], dict): E(w, 'vars must be object')
    if 'lists' in fr:
        if not isinstance(fr['lists'], list): E(w, 'lists must be array')
        else:
            for L in fr['lists']:
                if not isinstance(L, dict) or 'name' not in L or not isinstance(L.get('items'), list): E(w, 'each list needs name + items[]')

def check_visual(w, vis):
    if not isinstance(vis, dict): return E(w, 'visual must be object')
    k = vis.get('kind')
    if k not in KINDS: return E(w, f'bad kind {k}')
    if not vis.get('title'): E(w, 'visual needs title')
    fr = vis.get('frames')
    if not isinstance(fr, list) or not (2 <= len(fr) <= 80): return E(w, f'frames must be a list of 2..80 (got {len(fr) if isinstance(fr, list) else fr})')
    code = vis.get('code')
    if code is not None and (not isinstance(code.get('lines'), list) or not all(isinstance(x, str) for x in code['lines'])): E(w, 'code.lines must be list of strings')
    if k == 'code' and not code: E(w, 'kind=code needs code')
    prev_cells = prev_grid = prev_arrays = prev_tables = None
    nodes = edges = None
    if k == 'diagram':
        d = vis.get('diagram') or {}
        nodes = {n.get('id') for n in d.get('nodes', [])}
        if not nodes: E(w, 'diagram.nodes missing')
        edges = set()
        vb = d.get('viewBox', [640, 360])
        for n in d.get('nodes', []):
            if not (0 <= n.get('x', -1) <= vb[0] and 0 <= n.get('y', -1) <= vb[1]): E(w, f'node {n.get("id")} outside viewBox')
        for e in d.get('edges', []):
            if e.get('from') not in nodes or e.get('to') not in nodes: E(w, f'edge references unknown node: {e}')
            edges.add(f"{e.get('from')}-{e.get('to')}"); edges.add(f"{e.get('to')}-{e.get('from')}")
    if k == 'sequence':
        actors, msgs = vis.get('actors', []), vis.get('messages', [])
        if len(actors) < 2: E(w, 'sequence needs >=2 actors')
        for m in msgs:
            if m.get('from') not in actors or m.get('to') not in actors: E(w, f'message with unknown actor: {m}')
    if k == 'timeline':
        rows = vis.get('rows', [])
        if not rows or not vis.get('bars'): E(w, 'timeline needs rows and bars')
        for b in vis.get('bars', []):
            if b.get('row') not in rows or not isinstance(b.get('start'), (int, float)) or not isinstance(b.get('end'), (int, float)) or b['end'] < b['start']: E(w, f'bad bar {b}')
    for i, f in enumerate(fr):
        fw = f'{w} frame {i}'
        check_frame_common(fw, f, vis)
        if not isinstance(f, dict): continue
        if k == 'array':
            if 'arrays' in f: prev_arrays = f['arrays']
            elif 'cells' in f: prev_cells = f['cells']
            arrays = prev_arrays if 'arrays' in f or (prev_arrays and 'cells' not in f and prev_cells is None) else None
            if arrays:
                for a in arrays:
                    c = a.get('cells')
                    if not isinstance(c, list): E(fw, 'arrays[].cells missing'); continue
                    if len(c) > 20: W(fw, 'array longer than 20 cells')
                    check_states(fw, a.get('states'), {str(x) for x in range(len(c))})
                    for lab, idx in (a.get('pointers') or {}).items():
                        if not isinstance(idx, int) or idx < -1 or idx > len(c): E(fw, f'pointer {lab}={idx} out of range')
            else:
                if prev_cells is None: E(fw, 'array frame needs cells (or arrays)'); continue
                c = prev_cells
                if len(c) > 20: W(fw, 'array longer than 20 cells')
                check_states(fw, f.get('states'), {str(x) for x in range(len(c))})
                for lab, idx in (f.get('pointers') or {}).items():
                    if not isinstance(idx, int) or idx < -1 or idx > len(c): E(fw, f'pointer {lab}={idx} out of range')
        elif k == 'grid':
            if 'grid' in f: prev_grid = f['grid']
            if not prev_grid or not all(isinstance(r, list) for r in prev_grid): E(fw, 'grid frame needs grid (2D)'); continue
            R, C = len(prev_grid), max(len(r) for r in prev_grid)
            if R > 14 or C > 14: W(fw, 'grid larger than 14x14')
            valid = {f'{r},{c}' for r in range(R) for c in range(C)}
            check_states(fw, f.get('states'), valid)
        elif k == 'diagram':
            check_states(fw, f.get('states'), nodes)
            check_states(fw, f.get('edgeStates'), edges)
            for lk in (f.get('labels') or {}):
                if lk not in nodes: E(fw, f'label for unknown node {lk}')
        elif k == 'sequence':
            n = f.get('step')
            if not isinstance(n, int) or n < 0 or n > len(vis.get('messages', [])): E(fw, 'sequence frame needs step 0..len(messages)')
            st = f.get('states') or {}
            for ak in st:
                if ak not in vis.get('actors', []): E(fw, f'state for unknown actor {ak}')
        elif k == 'timeline':
            if not isinstance(f.get('time'), (int, float)): E(fw, 'timeline frame needs numeric time')
        elif k == 'table':
            if 'tables' in f: prev_tables = f['tables']
            if not prev_tables: E(fw, 'table frame needs tables'); continue
            for t in prev_tables:
                if not isinstance(t.get('columns'), list) or not isinstance(t.get('rows'), list): E(fw, 'table needs columns + rows'); continue
                for r in t['rows']:
                    if len(r) != len(t['columns']): E(fw, f'row length {len(r)} != columns {len(t["columns"])}')
                if t is f.get('tables', [None])[0:0] : pass
                check_states(fw, t.get('rowStates'), {str(x) for x in range(len(t['rows']))})
                check_states(fw, t.get('cellStates'), {f'{r},{c}' for r in range(len(t['rows'])) for c in range(len(t['columns']))})

def check_example(w, ex):
    if not isinstance(ex, dict) or not ex.get('title'): return E(w, 'example needs title')
    codes = []
    if 'code' in ex: codes.append(ex['code'])
    if 'codes' in ex:
        if not isinstance(ex['codes'], dict): E(w, 'codes must be object lang->text')
        else:
            for lg, tx in ex['codes'].items():
                if lg not in LANGS: E(w, f'unknown lang {lg}')
                if not isinstance(tx, str): E(w, 'codes values must be strings')
    for c in codes:
        if not isinstance(c, dict) or not isinstance(c.get('text'), str) or c.get('lang') not in LANGS: E(w, f'code needs lang in {sorted(LANGS)} and text')
    if 'dryRun' in ex:
        for r in ex['dryRun']:
            if not isinstance(r, dict) or 'step' not in r or 'state' not in r: E(w, 'dryRun rows need step + state')
    if not any(k in ex for k in ('code', 'codes', 'dryRun', 'explanation')): E(w, 'example is empty')

def check_topic(w, t, seen):
    for key in ('id', 'section', 'emoji', 'title', 'summary'):
        if not isinstance(t.get(key), str) or not t[key]: E(w, f'missing "{key}"')
    if t.get('id') in seen: E(w, f'duplicate id {t.get("id")}')
    seen.add(t.get('id'))
    cs = t.get('concepts')
    if not isinstance(cs, list) or len(cs) < 3: E(w, 'need >= 3 concepts')
    else:
        for c in cs:
            if not c.get('h') or not c.get('p'): E(w, 'concept needs h and p')
    vs = t.get('visuals') or []
    if not vs: W(w, 'no visuals')
    for i, v in enumerate(vs): check_visual(f'{w} visual[{i}] "{v.get("title") if isinstance(v, dict) else ""}"', v)
    ex = t.get('examples') or []
    if not ex: E(w, 'need >= 1 example')
    for i, e in enumerate(ex): check_example(f'{w} example[{i}]', e)
    if not t.get('takeaways'): E(w, 'need takeaways')

def validate(sub):
    base = os.path.join(ROOT, sub)
    if not os.path.isdir(base): return E(sub, 'no such subject folder')
    if not os.path.exists(os.path.join(base, 'meta.json')): E(sub, 'meta.json missing')
    seen, ntopics, nvis, nq = set(), 0, 0, 0
    last_section, closed = None, set()
    for p in sorted(glob.glob(os.path.join(base, 'topics', '*.json'))):
        d = load(p)
        if d is None: continue
        if not isinstance(d, list): E(p, 'must be an array of topics'); continue
        for t in d:
            w = f'{sub}/{os.path.basename(p)}:{t.get("id")}'
            check_topic(w, t, seen)
            ntopics += 1; nvis += len(t.get('visuals') or [])
            sec = t.get('section')
            if sec != last_section:
                if sec in closed: W(w, f'section "{sec}" is split (not adjacent)')
                closed.add(last_section); last_section = sec
    for p in sorted(glob.glob(os.path.join(base, 'quiz*.json'))):
        d = load(p)
        if d is None: continue
        for i, q in enumerate(d):
            w = f'{p}#{i}'
            if not q.get('q') or not isinstance(q.get('options'), list) or len(q['options']) != 4: E(w, 'need q + exactly 4 options')
            elif not isinstance(q.get('answer'), int) or not 0 <= q['answer'] < 4: E(w, 'answer must be 0..3')
            if not q.get('explain'): E(w, 'need explain')
            nq += 1
    for p in sorted(glob.glob(os.path.join(base, 'cheatsheet*.json'))):
        d = load(p)
        if d is None: continue
        for s in d.get('sections', []):
            if not s.get('title') or not all(isinstance(x, list) and len(x) == 2 for x in s.get('items', [])): E(p, f'bad section {s.get("title")}')
    print(f'[{sub}] topics={ntopics} visuals={nvis} quiz={nq}')

if __name__ == '__main__':
    subs = sys.argv[1:] or ['all']
    if subs == ['all']: subs = sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)))
    for s in subs: validate(s)
    for x in warns[:40]: print('WARN', x)
    for x in errs[:80]: print('ERROR', x)
    if errs: print(f'FAILED: {len(errs)} error(s)'); sys.exit(1)
    print('OK')
