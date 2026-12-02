import React, { useMemo, useState } from 'react';

const QUERIES = { system: 90, 'system design': 120, 'system design interview': 80, syntax: 60, sync: 30, sql: 70, 'sql join': 40, swift: 50, spark: 45, sort: 35, search: 85, 'search engine': 55 };

function build() {
  const root = { kids: {}, top: [] };
  Object.entries(QUERIES).forEach(([q, f]) => {
    let n = root;
    for (const ch of q) {
      n = n.kids[ch] = n.kids[ch] || { kids: {}, top: [] };
      n.top.push([q, f]);
    }
  });
  const walk = (n) => { n.top.sort((a, b) => b[1] - a[1]); n.top = n.top.slice(0, 5); Object.values(n.kids).forEach(walk); };
  walk(root);
  return root;
}

export default function Trie() {
  const root = useMemo(build, []);
  const [p, setP] = useState('sy');
  let n = root, found = true;
  for (const ch of p.toLowerCase()) { n = n.kids[ch]; if (!n) { found = false; break; } }

  return (
    <div>
      <p className="muted">Type a prefix. The trie walks one character per step and each node already stores its top 5 suggestions.</p>
      <input className="input" value={p} placeholder="type e.g. sy, sq, se" onChange={(e) => setP(e.target.value)} style={{ width: '100%', fontSize: '1.1rem' }} />
      <div className="flow">
        <div className="flow-node">root</div>
        {p.split('').map((ch, i) => <React.Fragment key={i}><div className="flow-arrow">→</div><div className="flow-node">{ch}</div></React.Fragment>)}
      </div>
      {found ? (
        <ol className="suggest">{n.top.map(([q, f]) => <li key={q}><b>{q}</b> <span className="muted">({f} searches)</span></li>)}</ol>
      ) : <p className="badc">No suggestions: the path does not exist in the trie.</p>}
      <p className="muted">Lookup cost = O(prefix length), with no subtree scan.</p>
    </div>
  );
}
