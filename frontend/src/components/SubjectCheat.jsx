import React, { useEffect, useState } from 'react';
import { getSubjectCheat } from '../api.js';
import { renderInline } from '../inline.jsx';

export default function SubjectCheat({ sid, subject }) {
  const [d, setD] = useState(null);
  const [err, setErr] = useState(null);
  useEffect(() => { setD(null); getSubjectCheat(sid).then(setD).catch((e) => setErr(e.message)); }, [sid]);
  if (err) return <p className="error">{err}</p>;
  if (!d) return <p className="muted">Loading…</p>;
  return (
    <div>
      <div className="row-between">
        <h1>📋 {subject ? subject.name : sid} Cheat Sheet</h1>
        <button className="btn no-print" onClick={() => window.print()}>🖨️ Print / Save PDF</button>
      </div>
      {d.sections.length === 0 && d.extra.length === 0 && <p className="muted">No cheat sheet yet.</p>}
      <div className="cheat-grid">
        {d.sections.map((s) => (
          <div className="card" key={s.title}>
            <h3>{s.title}</h3>
            <table><tbody>{s.items.map(([k, v]) => <tr key={k}><th>{renderInline(k)}</th><td>{renderInline(v)}</td></tr>)}</tbody></table>
          </div>
        ))}
        {d.extra.map((s) => (
          <div className="card" key={s.title}>
            <h3>{s.title}</h3>
            <table><tbody>{s.rows.map((r, i) => <tr key={i}>{r.map((c, k) => (k === 0 ? <th key={k}>{renderInline(c)}</th> : <td key={k}>{renderInline(c)}</td>))}</tr>)}</tbody></table>
          </div>
        ))}
      </div>
    </div>
  );
}
