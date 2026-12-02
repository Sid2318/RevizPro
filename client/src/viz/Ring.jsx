import React, { useState } from 'react';
import { toDeg, hashStr } from '../hash.js';

const COLORS = ['#ef4444', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#14b8a6'];
const KEYS = ['user:1', 'user:2', 'user:3', 'user:4', 'user:5', 'user:6', 'user:7', 'user:8', 'user:9', 'user:10', 'user:11', 'user:12'];
const R = 110, C = 150;
const pos = (deg, r = R) => ({ x: C + r * Math.sin((deg * Math.PI) / 180), y: C - r * Math.cos((deg * Math.PI) / 180) });

// owner = first node clockwise (>= key degree), wrapping around
function owner(deg, points) {
  const sorted = [...points].sort((a, b) => a.deg - b.deg);
  return sorted.find((p) => p.deg >= deg) || sorted[0];
}

export default function Ring() {
  const [nodes, setNodes] = useState(['S1', 'S2', 'S3']);
  const [vnodes, setVnodes] = useState(1);
  const [before, setBefore] = useState(null);
  const [prevN, setPrevN] = useState(null);

  const points = nodes.flatMap((s) => Array.from({ length: vnodes }, (_, v) => ({ s, deg: toDeg(s + '#' + v) })));
  const assign = Object.fromEntries(KEYS.map((k) => [k, points.length ? owner(toDeg(k), points).s : null]));
  const color = (s) => COLORS[parseInt(s.slice(1), 10) % COLORS.length];
  const counts = Object.fromEntries(nodes.map((s) => [s, KEYS.filter((k) => assign[k] === s).length]));
  const moved = before ? KEYS.filter((k) => before[k] !== assign[k]).length : null;

  const addNode = () => { if (nodes.length >= 7) return; const id = Math.max(0, ...nodes.map((s) => +s.slice(1))) + 1; setBefore(assign); setPrevN(nodes.length); setNodes([...nodes, 'S' + id]); };
  const removeNode = (s) => { if (nodes.length <= 1) return; setBefore(assign); setPrevN(nodes.length); setNodes(nodes.filter((x) => x !== s)); };
  // what modulo hashing would have moved, for comparison
  const modMoved = before ? KEYS.filter((k) => hashStr(k) % prevN !== hashStr(k) % nodes.length).length : null;

  return (
    <div className="ring-wrap">
      <svg viewBox="0 0 300 300" width="300" height="300">
        <circle cx={C} cy={C} r={R} fill="none" stroke="#cbd5e1" strokeWidth="3" />
        {points.map((p, i) => { const q = pos(p.deg); return <circle key={i} cx={q.x} cy={q.y} r="11" fill={color(p.s)} stroke="#fff" strokeWidth="2"><title>{p.s}</title></circle>; })}
        {points.map((p, i) => { const q = pos(p.deg); return <text key={'t' + i} x={q.x} y={q.y + 4} fontSize="10" fill="#fff" textAnchor="middle" fontWeight="bold">{p.s}</text>; })}
        {KEYS.map((k) => { const q = pos(toDeg(k), R - 22); return <circle key={k} cx={q.x} cy={q.y} r="5" fill={color(assign[k] || 'S0')} opacity="0.85"><title>{k} → {assign[k]}</title></circle>; })}
        <text x={C} y={C - 4} textAnchor="middle" fontSize="12" fill="#64748b">Hash ring</text>
        <text x={C} y={C + 12} textAnchor="middle" fontSize="10" fill="#94a3b8">key → next node clockwise</text>
      </svg>
      <div className="ring-side">
        <div className="btn-row">
          <button className="btn" onClick={addNode}>+ Add server</button>
          <button className={'chip ' + (vnodes === 1 ? 'on' : '')} onClick={() => setVnodes(1)}>1 point/server</button>
          <button className={'chip ' + (vnodes === 8 ? 'on' : '')} onClick={() => setVnodes(8)}>8 virtual nodes</button>
        </div>
        <p className="muted">Big circles = servers, small dots = 12 keys coloured by owner. Remove a server by clicking it below.</p>
        <div className="chips">
          {nodes.map((s) => <button key={s} className="tag btn-tag" style={{ background: color(s) }} onClick={() => removeNode(s)} title="Click to remove">{s}: {counts[s]} keys ✕</button>)}
        </div>
        {moved !== null && (
          <div className="callout ok">After the last change, <b>{moved}</b> of {KEYS.length} keys moved. Plain <code>hash % N</code> would have moved about <b>{modMoved}</b>.</div>
        )}
      </div>
    </div>
  );
}
