"""One-off: convert the System Design JS data files to JSON (needs `pip install json5`)."""
import json, re, sys, os
import json5
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'server', 'data')
for name in ('topics', 'quiz', 'cheatsheet'):
    src = open(os.path.join(D, name + '.js'), encoding='utf-8').read()
    src = re.sub(r'^\s*//.*$', '', src, flags=re.M)          # full-line comments
    src = re.sub(r'^\s*module\.exports\s*=\s*', '', src).rstrip().rstrip(';')
    data = json5.loads(src)
    with open(os.path.join(D, name + '.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(name, len(data))
