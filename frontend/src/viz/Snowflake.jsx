import React, { useState } from 'react';

const EPOCH = 1288834974657; // Twitter epoch

export default function Snowflake() {
  const [dc, setDc] = useState(3);
  const [machine, setMachine] = useState(7);
  const [seq, setSeq] = useState(0);
  const [ts, setTs] = useState(Date.now());

  const make = () => {
    const t = BigInt(ts - EPOCH);
    return (t << 22n) | (BigInt(dc) << 17n) | (BigInt(machine) << 12n) | BigInt(seq);
  };
  const id = make();
  const bin = (n, w) => n.toString(2).padStart(w, '0');
  const parts = [
    ['sign', '0', 1, '#94a3b8'],
    ['timestamp (41)', bin(ts - EPOCH, 41), 41, '#3b82f6'],
    ['datacenter (5)', bin(dc, 5), 5, '#10b981'],
    ['machine (5)', bin(machine, 5), 5, '#f59e0b'],
    ['sequence (12)', bin(seq, 12), 12, '#ef4444'],
  ];

  return (
    <div>
      <p className="muted">64-bit ID = timestamp | datacenter | machine | sequence. Change the fields and watch the ID change.</p>
      <div className="snow">{parts.map(([n, b, w, c]) => <div key={n} className="snow-part" style={{ background: c, flexGrow: w }} title={n}><small>{n}</small><code>{b}</code></div>)}</div>
      <label className="slider"><span>Datacenter: <b>{dc}</b></span><input type="range" min="0" max="31" value={dc} onChange={(e) => setDc(+e.target.value)} /></label>
      <label className="slider"><span>Machine: <b>{machine}</b></span><input type="range" min="0" max="31" value={machine} onChange={(e) => setMachine(+e.target.value)} /></label>
      <label className="slider"><span>Sequence (same millisecond counter): <b>{seq}</b></span><input type="range" min="0" max="4095" value={seq} onChange={(e) => setSeq(+e.target.value)} /></label>
      <div className="btn-row">
        <button className="btn" onClick={() => setTs(Date.now())}>Use current time</button>
        <button className="btn secondary" onClick={() => setTs(ts + 1)}>+1 ms</button>
        <button className="btn secondary" onClick={() => setTs(ts + 86400000)}>+1 day</button>
      </div>
      <div className="stats">
        <div className="stat"><span>Generated ID</span><b>{id.toString()}</b></div>
        <div className="stat"><span>Max IDs / ms / machine</span><b>4,096</b></div>
        <div className="stat"><span>Time range</span><b>~69 years</b></div>
      </div>
    </div>
  );
}
