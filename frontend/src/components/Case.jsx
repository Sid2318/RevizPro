import React, { useEffect, useState } from 'react';
import { getCase } from '../api.js';
import Flow from './Flow.jsx';
import Base62 from '../viz/Base62.jsx';
import Snowflake from '../viz/Snowflake.jsx';
import Trie from '../viz/Trie.jsx';

const VIZ = { base62: Base62, snowflake: Snowflake, trie: Trie };

export default function Case({ id, cases }) {
  const [c, setC] = useState(null);
  const [err, setErr] = useState(null);
  const [active, setActive] = useState(0);

  useEffect(() => {
    setC(null); setErr(null); setActive(0);
    getCase(id).then(setC).catch((e) => setErr(e.message));
    window.scrollTo(0, 0);
  }, [id]);

  if (err) return <p className="error">Could not load case study: {err}</p>;
  if (!c) return <p className="muted">Loading…</p>;

  const Viz = VIZ[c.viz];
  const idx = cases.findIndex((x) => x.id === id);
  const prev = cases[idx - 1], next = cases[idx + 1];
  const step = c.steps[active];

  return (
    <article>
      <header className="topic-head">
        <div className="big-emoji">{c.emoji}</div>
        <div><h1>{c.title}</h1><p className="muted">{c.tagline}</p></div>
      </header>

      <h2>1 · Requirements</h2>
      <div className="grid">
        <div className="card"><h3>Functional</h3><ul>{c.requirements.functional.map((r) => <li key={r}>{r}</li>)}</ul></div>
        <div className="card"><h3>Non-functional</h3><ul>{c.requirements.nonfunctional.map((r) => <li key={r}>{r}</li>)}</ul></div>
      </div>

      <h2>2 · Back-of-envelope estimation</h2>
      <ul className="takeaways">{c.estimation.map((e) => <li key={e}>🧮 {e}</li>)}</ul>

      <h2>3 · Design, step by step</h2>
      <div className="stepper">
        <div className="step-tabs">
          {c.steps.map((s, i) => (
            <button key={s.h} className={'step-tab ' + (i === active ? 'on' : i < active ? 'done' : '')} onClick={() => setActive(i)}>{s.h}</button>
          ))}
        </div>
        <div className="step-body" key={active}>
          <h3>{step.h}</h3>
          <p>{step.p}</p>
          {step.flow && <Flow nodes={step.flow} />}
          <div className="btn-row">
            <button className="btn secondary" disabled={active === 0} onClick={() => setActive(active - 1)}>← Back</button>
            <button className="btn" disabled={active === c.steps.length - 1} onClick={() => setActive(active + 1)}>Next step →</button>
          </div>
        </div>
      </div>

      {Viz && (<><h2>Try it yourself</h2><div className="viz-box"><Viz /></div></>)}

      <h2>4 · Deep dive</h2>
      <div className="grid">
        {c.deepDive.map((d) => <div className="card" key={d.h}><h3>{d.h}</h3><p>{d.p}</p></div>)}
      </div>

      <h2>5 · Trade-offs</h2>
      <ul className="takeaways">{c.tradeoffs.map((t) => <li key={t}>⚖️ {t}</li>)}</ul>

      <h2>Follow-up questions to practise</h2>
      <ul className="takeaways">{c.followups.map((t) => <li key={t}>❓ {t}</li>)}</ul>

      <nav className="pager">
        {prev ? <a href={`#/sd/case/${prev.id}`}>← {prev.title}</a> : <span />}
        {next ? <a href={`#/sd/case/${next.id}`}>{next.title} →</a> : <a href="#/sd/exercises">Try design exercises →</a>}
      </nav>
    </article>
  );
}
