import json, os
OUT = '/mnt/c/Users/mohols/Desktop/design/server/data/subjects/dsa'

def fr(note, line=None, vars=None, out=None, lists=None, **kw):
    d = {'note': note}
    if line is not None: d['line'] = line
    if vars is not None: d['vars'] = vars
    if out is not None: d['out'] = out
    if lists is not None: d['lists'] = lists
    for k, v in kw.items():
        if v is not None: d[k] = v
    return d

def L(name, items, kind='list'):
    return {'name': name, 'items': list(items), 'kind': kind}

def C(h, p, a=None):
    d = {'h': h, 'p': p}
    if a: d['analogy'] = a
    return d

def vis(title, kind, frames, code=None, **kw):
    d = {'title': title, 'kind': kind}
    if code: d['code'] = {'lang': 'python', 'lines': code.strip('\n').split('\n')}
    d.update(kw)
    d['frames'] = frames
    return d

def ex(title, py=None, java=None, cpp=None, dry=None, problem=None, explanation=None):
    d = {'title': title}
    if problem: d['problem'] = problem
    codes = {}
    if py: codes['python'] = py.strip('\n')
    if java: codes['java'] = java.strip('\n')
    if cpp: codes['cpp'] = cpp.strip('\n')
    if codes: d['codes'] = codes
    if dry: d['dryRun'] = [{'step': str(a), 'state': str(b)} for a, b in dry]
    if explanation: d['explanation'] = explanation
    return d

def topic(id, section, emoji, title, summary, concepts, visuals, examples, takeaways, complexity=None, pitfalls=None):
    t = {'id': id, 'section': section, 'emoji': emoji, 'title': title, 'summary': summary,
         'concepts': concepts, 'visuals': visuals, 'examples': examples, 'takeaways': takeaways}
    if complexity: t['complexity'] = complexity
    if pitfalls: t['pitfalls'] = pitfalls
    return t

def write(fname, topics):
    p = os.path.join(OUT, 'topics', fname)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(topics, f, indent=1, ensure_ascii=False)
    print('wrote', p, len(topics), 'topics', sum(len(t['visuals']) for t in topics), 'visuals')

def writeroot(fname, data):
    p = os.path.join(OUT, fname)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print('wrote', p)

def tree_layout(arr, vb=(640, 360), top=40, dy=75, prefix=''):
    """arr: level-order list with None for missing. ids = prefix+str(val). returns nodes, edges, pos(dict idx->id)"""
    nodes, edges, ids = [], [], {}
    depth = 0
    n = len(arr)
    while (1 << (depth + 1)) - 1 < n: depth += 1
    for i, v in enumerate(arr):
        if v is None: continue
        d = (i + 1).bit_length() - 1
        pos = i + 1 - (1 << d)
        x = int((pos + 0.5) * vb[0] / (1 << d))
        y = top + d * dy
        nid = prefix + str(v)
        ids[i] = nid
        nodes.append({'id': nid, 'x': x, 'y': y, 'label': str(v)})
        if i > 0:
            p = (i - 1) // 2
            if p in ids: edges.append({'from': ids[p], 'to': nid})
    return nodes, edges, ids

def diagram(nodes, edges, vb=(640, 360)):
    return {'viewBox': list(vb), 'nodes': nodes, 'edges': edges}
