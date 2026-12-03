import React, { useState } from 'react';

// Sorted table keyed by id. A full scan walks row by row; a B-tree index
// binary-searches, so it touches only ~log2(n) rows.
const ROWS = Array.from({ length: 32 }, (_, i) => i + 1);

export default function IndexScan() {
  const [target, setTarget] = useState(null);
  const [scan, setScan] = useState([]);     // rows a full scan reads
  const [probe, setProbe] = useState([]);   // rows the index probes

  const run = () => {
    const t = ROWS[Math.floor(Math.random() * ROWS.length)];
    setTarget(t);
    // full scan: read from the top until found
    const idx = ROWS.indexOf(t);
    setScan(ROWS.slice(0, idx + 1));
    // index: binary search path
    let lo = 0, hi = ROWS.length - 1; const path = [];
    while (lo <= hi) { const mid = (lo + hi) >> 1; path.push(ROWS[mid]); if (ROWS[mid] === t) break; if (ROWS[mid] < t) lo = mid + 1; else hi = mid - 1; }
    setProbe(path);
  };

  const cellClass = (r) => {
    if (r === target) return 'slot full hit';
    if (probe.includes(r)) return 'slot full';
    if (scan.includes(r)) return 'slot scan';
    return 'slot';
  };

  return (
    <div>
      <p className="muted">A sorted table of 32 rows. Run a lookup and compare how many rows each strategy must read.</p>
      <div className="btn-row">
        <button className="btn" onClick={run}>Look up a random id</button>
      </div>
      <div className="idx-grid">
        {ROWS.map((r) => <div key={r} className={cellClass(r)} title={'id ' + r}>{r}</div>)}
      </div>
      <p className="muted"><span className="sw sw-scan" /> full-scan reads · <span className="sw sw-probe" /> index probes · <span className="sw sw-hit" /> match</p>
      {target && (
        <div className="stats">
          <div className="stat"><span>Looking up</span><b>#{target}</b></div>
          <div className="stat"><span>Full scan reads</span><b>{scan.length}</b></div>
          <div className="stat"><span>B-tree index reads</span><b>{probe.length}</b></div>
        </div>
      )}
      {target && <p className="okc">The index touches ≈ log₂(32) = 5 rows at most, no matter where the row sits — that is the win for reads (at the cost of slower writes and extra space).</p>}
    </div>
  );
}
