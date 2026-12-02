import React from 'react';
import { AICODING } from '../data/aicoding.js';

export default function AiCodingHome() {
  const { meta, intro, howTo, rules, challenges } = AICODING;
  return (
    <div>
      <div className="hero">
        <h1>{meta.emoji} {meta.name}</h1>
        <p className="lead">{intro}</p>
      </div>

      <h2>Challenges ({challenges.length})</h2>
      <div className="grid">
        {challenges.map((c) => (
          <a className="card topic-card" key={c.id} href={`#/ai/${c.id}`}>
            <div className="big-emoji">{c.emoji}</div>
            <h3>{c.n}. {c.title}</h3>
            <p className="muted">{c.domain}</p>
            <span className="pill">{c.stack} · {c.tests.length} tests</span>
          </a>
        ))}
      </div>

      <h2>How it works</h2>
      <ol className="takeaways">{howTo.map((s, i) => <li key={i}>{s}</li>)}</ol>

      <h2>The AI assistant's rules</h2>
      <ul className="takeaways">{rules.map((r, i) => <li key={i}>🤖 {r}</li>)}</ul>
    </div>
  );
}
