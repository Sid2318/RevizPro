import React, { useState, useEffect } from 'react';
import Flow from './Flow.jsx';
import { BANDS, TOOLS } from '../data/toolsScale.js';

// Animated box-and-arrow diagram. Re-mounting (via `key`) replays the pop
// animation; the "pulse" dot travels along the row to suggest request flow.
function AnimFlow({ nodes, play }) {
  return (
    <div className="animflow">
      <Flow nodes={nodes} />
      {play && <span className="animflow-pulse" style={{ animationDuration: `${Math.max(1.6, nodes.length * 0.5)}s` }} />}
    </div>
  );
}

function Bands() {
  const [sel, setSel] = useState(2); // default: 100–1,000 QPS
  const b = BANDS[sel];
  return (
    <section>
      <h2>1 · Traffic bands — QPS and what you use</h2>
      <p className="muted">Pick a traffic level. The architecture and the pieces you typically reach for animate in.</p>

      <div className="band-tabs">
        {BANDS.map((x, i) => (
          <button key={x.id} className={'band-tab' + (i === sel ? ' on' : '')} onClick={() => setSel(i)}>
            <span className="band-emoji">{x.emoji}</span>
            <span className="band-range">{x.range}</span>
          </button>
        ))}
      </div>

      <div className="band-panel" key={b.id}>
        <div className="band-head">
          <span className="big-emoji">{b.emoji}</span>
          <div>
            <h3>{b.range} · {b.title}</h3>
            <p className="muted">{b.summary}</p>
          </div>
        </div>

        <h4>Architecture at this scale</h4>
        <AnimFlow nodes={b.flow} play key={b.id + '-flow'} />

        <h4>What you use</h4>
        <div className="chip-row">
          {b.uses.map((u, i) => (
            <span className="chip" key={u} style={{ animationDelay: `${i * 70}ms` }}>{u}</span>
          ))}
        </div>
      </div>

      <div className="table-wrap" style={{ marginTop: '1.4rem' }}>
        <table className="cmp-table">
          <thead><tr><th>API RPS / QPS</th><th>Typical system-design thinking</th></tr></thead>
          <tbody>
            {BANDS.map((x, i) => (
              <tr key={x.id} className={i === sel ? 'row-on' : ''} onClick={() => setSel(i)} style={{ cursor: 'pointer' }}>
                <th scope="row">{x.emoji} {x.range}</th>
                <td>{x.summary}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function ToolCard({ t, onOpen }) {
  return (
    <div className="card tool-card">
      <div className="tool-head">
        <span className="big-emoji">{t.emoji}</span>
        <span className="tool-title">
          <h3>{t.name}</h3>
          <span className="muted">{t.type}</span>
        </span>
        <span className="tool-kind">{t.kind}</span>
      </div>

      <p className="tool-what">{t.what}</p>
      <p className="tool-scale"><b>⚡ Scale:</b> {t.scale}</p>

      <button className="tool-more" onClick={() => onOpen(t)}>View more →</button>
    </div>
  );
}

function ToolModal({ t, onClose }) {
  // close on Escape, and lock background scroll while open
  useEffect(() => {
    const onKey = (e) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => { document.removeEventListener('keydown', onKey); document.body.style.overflow = prev; };
  }, [onClose]);

  if (!t) return null;
  return (
    <div className="modal-overlay" onClick={onClose} role="dialog" aria-modal="true" aria-label={t.name}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose} aria-label="Close">✕</button>

        <div className="modal-head">
          <span className="big-emoji">{t.emoji}</span>
          <div>
            <h2 className="modal-title">{t.name}</h2>
            <p className="muted">{t.type} <span className="tool-kind">{t.kind}</span></p>
          </div>
        </div>

        <div className="modal-body">
          <p className="tool-what">{t.what}</p>
          <p className="tool-scale"><b>⚡ Scale:</b> {t.scale}</p>

          {t.internals && (<>
            <h4>🛠️ How it works internally</h4>
            <p className="tool-internals">{t.internals}</p>
          </>)}

          {(t.pros || t.cons) && (
            <div className="procon">
              {t.pros && (
                <div className="procon-col pro-col">
                  <h4>👍 Advantages</h4>
                  <ul>{t.pros.map((p) => <li key={p}>{p}</li>)}</ul>
                </div>
              )}
              {t.cons && (
                <div className="procon-col con-col">
                  <h4>👎 Disadvantages</h4>
                  <ul>{t.cons.map((c) => <li key={c}>{c}</li>)}</ul>
                </div>
              )}
            </div>
          )}

          <h4>🎯 What it's used for</h4>
          <ul className="tool-uses">{t.uses.map((u) => <li key={u}>{u}</li>)}</ul>

          <h4>🔗 How it fits</h4>
          <AnimFlow nodes={t.flow} play key={t.id + '-flow'} />
        </div>
      </div>
    </div>
  );
}

function Tools() {
  const kinds = [...new Set(TOOLS.map((t) => t.kind))];
  const [filter, setFilter] = useState('All');
  const [active, setActive] = useState(null);
  const shown = filter === 'All' ? TOOLS : TOOLS.filter((t) => t.kind === filter);
  return (
    <section>
      <h2>2 · Tools used in the market</h2>
      <p className="muted">The real building blocks — what each is, how much it scales, and what it's used for. Click <b>View more</b> for internals, pros &amp; cons, and a diagram.</p>

      <div className="chip-row filter-row">
        {['All', ...kinds].map((k) => (
          <button key={k} className={'chip chip-btn' + (filter === k ? ' on' : '')} onClick={() => setFilter(k)}>{k}</button>
        ))}
      </div>

      <div className="grid tool-grid">
        {shown.map((t) => <ToolCard key={t.id} t={t} onOpen={setActive} />)}
      </div>

      {active && <ToolModal t={active} onClose={() => setActive(null)} />}
    </section>
  );
}

export default function ToolsScale() {
  return (
    <article>
      <header className="topic-head">
        <div className="big-emoji">🧰</div>
        <div><h1>Tools &amp; Scale</h1><p className="muted">What to use at each traffic level, and the real tools behind it</p></div>
      </header>
      <div className="callout"><b>How to read this:</b> first size the load (QPS), then pick the pattern for that band, then choose concrete tools for each box in the diagram.</div>
      <Bands />
      <Tools />
    </article>
  );
}
