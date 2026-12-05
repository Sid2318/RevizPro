import React from 'react';

// Landing page for the Cheatsheets section: one card per subject/area.
// `items` is the shared area metadata from App ({ id, emoji, name, tagline, color }).
export default function CheatHub({ items }) {
  return (
    <div>
      <div className="hero">
        <h1>📋 Cheatsheets</h1>
        <p className="lead">Every section's cheat sheet in one place — condensed, interview-ready notes you can print or save as PDF. Pick a subject to open its full sheet.</p>
      </div>
      <div className="grid subjects">
        {items.map((s) => (
          <a key={s.id} className="card subject-card" style={{ '--c': s.color }} href={`#/cheat/${s.id}`}>
            <div className="big-emoji">{s.emoji}</div>
            <h3>{s.name}</h3>
            <p className="muted">{s.tagline || `${s.name} cheat sheet`}</p>
            <span className="pill">📋 Cheat sheet</span>
          </a>
        ))}
      </div>
    </div>
  );
}
