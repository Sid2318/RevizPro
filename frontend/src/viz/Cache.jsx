import React, { useState } from 'react';

const CAP = 4;
const KEYS = ['A', 'B', 'C', 'D', 'E', 'F'];

export default function Cache() {
  const [cache, setCache] = useState([]); // most recent last (LRU)
  const [log, setLog] = useState([]);
  const [stats, setStats] = useState({ hit: 0, miss: 0 });

  const request = (k) => {
    const hit = cache.includes(k);
    let next = cache.filter((x) => x !== k);
    let evicted = null;
    if (!hit && next.length >= CAP) evicted = next.shift();
    next.push(k);
    setCache(next);
    setStats((s) => ({ hit: s.hit + (hit ? 1 : 0), miss: s.miss + (hit ? 0 : 1) }));
    setLog((l) => [{ k, hit, evicted }, ...l].slice(0, 6));
  };
  const total = stats.hit + stats.miss;

  return (
    <div>
      <p className="muted">Cache holds {CAP} items (LRU). Request keys and watch hits, misses and evictions.</p>
      <div className="btn-row">{KEYS.map((k) => <button key={k} className="btn" onClick={() => request(k)}>GET {k}</button>)}</div>
      <div className="cache-row">
        <div className="node">📱 App</div>
        <div className="flow-arrow">→</div>
        <div className="cache-slots">
          {Array.from({ length: CAP }).map((_, i) => <div key={i} className={'slot ' + (cache[i] ? 'full' : '')}>{cache[i] || ''}</div>)}
          <small>oldest ← → newest</small>
        </div>
        <div className="flow-arrow">→</div>
        <div className="node">🗄️ DB (slow)</div>
      </div>
      <div className="stats">
        <div className="stat"><span>Hits</span><b>{stats.hit}</b></div>
        <div className="stat"><span>Misses</span><b>{stats.miss}</b></div>
        <div className="stat"><span>Hit ratio</span><b>{total ? Math.round((stats.hit / total) * 100) : 0}%</b></div>
      </div>
      <ul className="log">
        {log.map((e, i) => (
          <li key={i} className={e.hit ? 'okc' : 'badc'}>
            GET {e.k}: {e.hit ? '✅ HIT (served from cache)' : '❌ MISS → loaded from DB'}{e.evicted ? ` · evicted ${e.evicted}` : ''}
          </li>
        ))}
      </ul>
    </div>
  );
}
