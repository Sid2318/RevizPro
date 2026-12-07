import React from 'react';
import { AI_META, INTRO, HOW_TO, RULES, REPOS } from '../data/repos.jsx';

export default function AiCodingHome() {
  return (
    <div>
      <div className="hero">
        <h1>{AI_META.emoji} {AI_META.name}</h1>
        <p className="lead">{INTRO}</p>
      </div>

      <h2>Repositories ({REPOS.length})</h2>
      <div className="grid">
        {REPOS.map((p) => (
          <a className="card topic-card" key={p.id} href={`#/ai/${p.id}`}>
            <div className="big-emoji">{p.emoji}</div>
            <h3>{p.n}. {p.title}</h3>
            <p className="muted">{p.domain}</p>
            <span className="pill">{p.stack} · {p.bugCount} bugs · {p.tests.length} test files</span>
          </a>
        ))}
      </div>

      <h2>How it works</h2>
      <ol className="takeaways">{HOW_TO.map((s, i) => <li key={i}>{s}</li>)}</ol>

      <h2>The AI assistant's rules</h2>
      <ul className="takeaways">{RULES.map((r, i) => <li key={i}>🤖 {r}</li>)}</ul>
    </div>
  );
}
