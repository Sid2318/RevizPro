import React, { useEffect, useState } from 'react';
import { getCheatsheet } from '../api.js';

export default function Cheatsheet() {
  const [d, setD] = useState(null);
  const [err, setErr] = useState(null);
  useEffect(() => { getCheatsheet().then(setD).catch((e) => setErr(e.message)); }, []);
  if (err) return <p className="error">{err}</p>;
  if (!d) return <p className="muted">Loading…</p>;

  return (
    <div>
      <div className="row-between">
        <h1>📋 Cheat Sheet</h1>
        <button className="btn no-print" onClick={() => window.print()}>🖨️ Print / Save PDF</button>
      </div>

      <div className="callout"><b>Interview framework</b>
        <ol>{d.framework.map((f) => <li key={f}>{f.replace(/^\d\.\s*/, '')}</li>)}</ol>
      </div>

      <div className="cheat-grid">
        {d.sections.map((s) => (
          <div className="card" key={s.title}>
            <h3>{s.title}</h3>
            <table><tbody>{s.items.map(([k, v]) => <tr key={k}><th>{k}</th><td>{v}</td></tr>)}</tbody></table>
          </div>
        ))}
        <div className="card"><h3>⏱️ Latency numbers</h3>
          <table><tbody>{d.latency.map(([k, v]) => <tr key={k}><th>{k}</th><td>{v}</td></tr>)}</tbody></table></div>
        <div className="card"><h3>🔢 Powers of two</h3>
          <table><tbody>{d.powers.map(([a, b, c]) => <tr key={a}><th>{a}</th><td>{b} ≈ {c}</td></tr>)}</tbody></table></div>
        <div className="card"><h3>🟢 Availability (nines)</h3>
          <table><tbody>{d.availability.map(([k, v]) => <tr key={k}><th>{k}</th><td>{v}</td></tr>)}</tbody></table></div>
      </div>
    </div>
  );
}
