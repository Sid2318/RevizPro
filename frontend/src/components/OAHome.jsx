import React from 'react';

export default function OAHome({ oa, err }) {
  if (err) return <p className="error">API error: {err}. Is the server running on port 4000?</p>;
  if (!oa) return <p className="muted">Loading…</p>;

  return (
    <div>
      <div className="hero">
        <h1>{oa.meta.emoji} {oa.meta.name}</h1>
        <p className="lead">{oa.intro}</p>
      </div>

      <h2>Mocks ({oa.mocks.length})</h2>
      <div className="grid">
        {oa.mocks.map((m) => (
          <a className="card topic-card" key={m.id} href={`#/oa/${m.id}`}>
            <div className="big-emoji">{m.emoji}</div>
            <h3>{m.n}. {m.title}</h3>
            <p className="muted">{m.domain}</p>
            <span className="pill">{m.stack} · {m.tests} tests</span>
          </a>
        ))}
      </div>

      <h2>How to practice</h2>
      <ol className="takeaways">{oa.howTo.map((s, i) => <li key={i}>{s}</li>)}</ol>

      <h2>The AI assistant's rules</h2>
      <ul className="takeaways">{oa.rules.map((r, i) => <li key={i}>🤖 {r}</li>)}</ul>
    </div>
  );
}
