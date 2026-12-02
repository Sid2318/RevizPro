import React, { useEffect, useState } from 'react';
import { getExercises } from '../api.js';

const FRAMEWORK = ['Clarify requirements and scope', 'Estimate scale (QPS, storage)', 'High-level design and APIs', 'Deep dive on 1-2 components', 'Bottlenecks, trade-offs, failures'];

export default function Exercises() {
  const [list, setList] = useState(null);
  const [err, setErr] = useState(null);
  const [open, setOpen] = useState(null);
  const [checked, setChecked] = useState(() => {
    try { return JSON.parse(localStorage.getItem('sdl-checks') || '{}'); } catch { return {}; }
  });
  const [notes, setNotes] = useState(() => {
    try { return JSON.parse(localStorage.getItem('sdl-notes') || '{}'); } catch { return {}; }
  });
  const [hints, setHints] = useState({});

  useEffect(() => { getExercises().then(setList).catch((e) => setErr(e.message)); }, []);
  useEffect(() => { localStorage.setItem('sdl-checks', JSON.stringify(checked)); }, [checked]);
  useEffect(() => { localStorage.setItem('sdl-notes', JSON.stringify(notes)); }, [notes]);

  if (err) return <p className="error">{err}</p>;
  if (!list) return <p className="muted">Loading…</p>;

  const key = (id, item) => id + '::' + item;
  const toggle = (id, item) => setChecked((c) => ({ ...c, [key(id, item)]: !c[key(id, item)] }));

  return (
    <div>
      <h1>🧠 Design Exercises</h1>
      <p className="lead">Pick a prompt, design it on paper or in the notes box, then tick the checklist honestly. Progress is saved in your browser.</p>
      <div className="callout"><b>Use this flow:</b> <ol>{FRAMEWORK.map((f) => <li key={f}>{f}</li>)}</ol></div>

      {list.map((ex) => {
        const done = ex.checklist.filter((c) => checked[key(ex.id, c)]).length;
        const isOpen = open === ex.id;
        return (
          <div className="card exercise" key={ex.id}>
            <div className="row-between" onClick={() => setOpen(isOpen ? null : ex.id)} style={{ cursor: 'pointer' }}>
              <div>
                <h3>{ex.title} <span className={'level ' + ex.level.toLowerCase()}>{ex.level}</span></h3>
                <p className="muted">{ex.prompt}</p>
              </div>
              <div className="muted">{done}/{ex.checklist.length} {isOpen ? '▲' : '▼'}</div>
            </div>
            {isOpen && (
              <div>
                <textarea className="notes" placeholder="Write your design here: requirements, estimates, components, trade-offs…" value={notes[ex.id] || ''} onChange={(e) => setNotes({ ...notes, [ex.id]: e.target.value })} />
                <h4>Self-check</h4>
                {ex.checklist.map((c) => (
                  <label className="check" key={c}><input type="checkbox" checked={!!checked[key(ex.id, c)]} onChange={() => toggle(ex.id, c)} /> {c}</label>
                ))}
                <div className="btn-row">
                  <button className="btn secondary" onClick={() => setHints({ ...hints, [ex.id]: !hints[ex.id] })}>{hints[ex.id] ? 'Hide hints' : 'Show hints'}</button>
                </div>
                {hints[ex.id] && <ul>{ex.hints.map((h) => <li key={h}>💡 {h}</li>)}</ul>}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
