import React, { useEffect, useState } from 'react';
import { getSubject } from '../api.js';

export function groupBySection(topics) {
  const groups = [];
  topics.forEach((t) => {
    const g = groups[groups.length - 1];
    if (g && g.name === t.section) g.items.push(t); else groups.push({ name: t.section, items: [t] });
  });
  return groups;
}

export default function SubjectHome({ subject, err }) {
  if (err) return <p className="error">{err}</p>;
  if (!subject) return <p className="muted">Loading…</p>;
  const groups = groupBySection(subject.topics);
  return (
    <div>
      <h1>{subject.emoji} {subject.name}</h1>
      <p className="lead">{subject.tagline}. {subject.topics.length} topics with animated step-by-step visualizations, code and worked examples.</p>
      <div className="btn-row">
        <a className="btn" href={`#/s/${subject.id}/quiz`}>📝 Quiz</a>
        <a className="btn secondary" href={`#/s/${subject.id}/cheatsheet`}>📋 Cheat sheet</a>
      </div>
      {subject.topics.length === 0 && <p className="muted">Content for this subject is still being added.</p>}
      {groups.map((g) => (
        <section key={g.name}>
          <h2>{g.name}</h2>
          <div className="grid">
            {g.items.map((t) => (
              <a key={t.id} className="card topic-card" href={`#/s/${subject.id}/t/${t.id}`}>
                <div className="big-emoji">{t.emoji}</div>
                <h3>{t.title}</h3>
                <p className="muted">{t.summary}</p>
              </a>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
