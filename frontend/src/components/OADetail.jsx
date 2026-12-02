import React, { useEffect, useState } from 'react';
import { getOAItem } from '../api.js';

export default function OADetail({ id, mocks = [] }) {
  const [m, setM] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    setM(null); setErr(null);
    getOAItem(id).then(setM).catch((e) => setErr(e.message));
    window.scrollTo(0, 0);
  }, [id]);

  if (err) return <p className="error">Could not load mock: {err}</p>;
  if (!m) return <p className="muted">Loading…</p>;

  const idx = mocks.findIndex((x) => x.id === id);
  const prev = mocks[idx - 1], next = mocks[idx + 1];

  return (
    <article>
      <header className="topic-head">
        <div className="big-emoji">{m.emoji}</div>
        <div>
          <h1>{m.title}</h1>
          <p className="muted">{m.domain}</p>
          <span className="pill">{m.stack}</span> <span className="pill">{m.tests} tests</span>
        </div>
      </header>

      <p className="lead">{m.description}</p>

      <div className="btn-row">
        <a className="btn" href={m.downloadUrl} target="_blank" rel="noopener noreferrer">⬇ Download this mock (zip)</a>
      </div>
      <p className="muted">
        Vendored in this repo — open the backend folder in your editor to practise:
        {' '}<code>{m.backendPath}</code>
        {m.frontendPath && <> · client (reference only): <code>{m.frontendPath}</code></>}
      </p>

      <h2>How to practice</h2>
      <ol className="takeaways">{m.howTo.map((s, i) => <li key={i}>{s}</li>)}</ol>

      <h2>The AI assistant's rules</h2>
      <ul className="takeaways">{m.rules.map((r, i) => <li key={i}>🤖 {r}</li>)}</ul>

      <nav className="pager">
        {prev ? <a href={`#/oa/${prev.id}`}>← {prev.title}</a> : <span />}
        {next ? <a href={`#/oa/${next.id}`}>{next.title} →</a> : <a href="#/oa">Back to all mocks →</a>}
      </nav>
    </article>
  );
}
