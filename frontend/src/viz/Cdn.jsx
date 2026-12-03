import React, { useState } from 'react';

// Origin is in Virginia. Each edge has a round-trip to the user (fast) and the
// origin fetch cost on a cache miss (slow, distance-based).
const EDGES = [
  { id: 'tok', city: '🗼 Tokyo', edgeMs: 12, originMs: 220 },
  { id: 'lon', city: '🎡 London', edgeMs: 10, originMs: 90 },
  { id: 'nyc', city: '🗽 New York', edgeMs: 8, originMs: 25 },
  { id: 'syd', city: '🦘 Sydney', edgeMs: 14, originMs: 240 },
];

export default function Cdn() {
  const [cached, setCached] = useState({});
  const [stats, setStats] = useState({ hit: 0, miss: 0 });
  const [log, setLog] = useState([]);

  const request = (e) => {
    const hit = !!cached[e.id];
    const ms = hit ? e.edgeMs : e.originMs + e.edgeMs;
    if (!hit) setCached((c) => ({ ...c, [e.id]: true }));
    setStats((s) => ({ hit: s.hit + (hit ? 1 : 0), miss: s.miss + (hit ? 0 : 1) }));
    setLog((l) => [{ city: e.city, hit, ms }, ...l].slice(0, 6));
  };
  const purge = () => { setCached({}); setLog((l) => [{ purge: true }, ...l].slice(0, 6)); };
  const total = stats.hit + stats.miss;

  return (
    <div>
      <p className="muted">Request a file from different cities. The first hit at an edge is a MISS (fetched from the Virginia origin); after that the edge serves it locally.</p>
      <div className="servers">
        {EDGES.map((e) => (
          <div key={e.id} className={'server ' + (cached[e.id] ? '' : 'down')} onClick={() => request(e)} title="Click to request">
            <div>{e.city}</div>
            <small>{cached[e.id] ? '🟢 cached · ' + e.edgeMs + ' ms' : '⚪ empty · ' + (e.originMs + e.edgeMs) + ' ms'}</small>
          </div>
        ))}
      </div>
      <div className="btn-row">
        <button className="btn secondary" onClick={purge}>Purge all edges (deploy new version)</button>
      </div>
      <div className="stats">
        <div className="stat"><span>Edge hits</span><b>{stats.hit}</b></div>
        <div className="stat"><span>Origin fetches</span><b>{stats.miss}</b></div>
        <div className="stat"><span>Hit ratio</span><b>{total ? Math.round((stats.hit / total) * 100) : 0}%</b></div>
      </div>
      <ul className="log">
        {log.map((e, i) => e.purge
          ? <li key={i}>♻️ Purged every edge — next request in each city is a MISS again</li>
          : <li key={i} className={e.hit ? 'okc' : 'badc'}>{e.city}: {e.hit ? `✅ edge HIT · ${e.ms} ms` : `❌ MISS → origin · ${e.ms} ms`}</li>)}
      </ul>
    </div>
  );
}
