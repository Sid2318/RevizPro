import React, { useEffect, useState } from 'react';
import { getSubjectTopic } from '../api.js';
import Player from '../engine/Player.jsx';
import { highlight } from '../engine/CodePanel.jsx';
import { renderInline } from '../inline.jsx';

function CodeBlock({ codes }) {
  const langs = Object.keys(codes);
  const [lang, setLang] = useState(langs[0]);
  const [copied, setCopied] = useState(false);
  const text = codes[lang] ?? codes[langs[0]];
  const copy = () => {
    navigator.clipboard && navigator.clipboard.writeText(text).then(() => { setCopied(true); setTimeout(() => setCopied(false), 1200); });
  };
  return (
    <div className="codeblock">
      <div className="cb-bar">
        <div className="cb-tabs">
          {langs.map((l) => <button key={l} className={l === lang ? 'on' : ''} onClick={() => setLang(l)}>{l}</button>)}
        </div>
        <button className="cb-copy" onClick={copy}>{copied ? '✓ copied' : 'copy'}</button>
      </div>
      <pre>{text.split('\n').map((l, i) => <div key={i} className="cl"><span className="ln">{i + 1}</span><code>{highlight(l) || ' '}</code></div>)}</pre>
    </div>
  );
}

export default function SubjectTopic({ sid, tid, subject }) {
  const [t, setT] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    setT(null); setErr(null);
    getSubjectTopic(sid, tid).then(setT).catch((e) => setErr(e.message));
    window.scrollTo(0, 0);
  }, [sid, tid]);

  if (err) return <p className="error">Could not load topic: {err}</p>;
  if (!t) return <p className="muted">Loading…</p>;

  const list = subject ? subject.topics : [];
  const idx = list.findIndex((x) => x.id === tid);
  const prev = list[idx - 1], next = list[idx + 1];
  const base = `#/s/${sid}`;

  return (
    <article>
      <div className="crumbs"><a href={base}>{subject ? subject.name : sid}</a> › {t.section}</div>
      <header className="topic-head">
        <div className="big-emoji">{t.emoji}</div>
        <div><h1>{t.title}</h1><p className="muted">{t.summary}</p></div>
      </header>

      {t.complexity && (
        <div className="badges">
          {t.complexity.time && <span className="badge">⏱ Time <b>{t.complexity.time}</b></span>}
          {t.complexity.space && <span className="badge">💾 Space <b>{t.complexity.space}</b></span>}
          {t.complexity.notes && <span className="badge note-b">{t.complexity.notes}</span>}
        </div>
      )}

      <h2>1 · Concepts</h2>
      <div className="grid">
        {t.concepts.map((c) => (
          <div className="card" key={c.h}>
            <h3>{c.h}</h3>
            <p>{renderInline(c.p)}</p>
            {c.analogy && <p className="analogy">💡 {renderInline(c.analogy)}</p>}
          </div>
        ))}
      </div>

      {t.visuals && t.visuals.length > 0 && <h2>2 · Visualize it</h2>}
      {(t.visuals || []).map((v, i) => <Player key={t.id + i} visual={v} />)}

      <h2>{t.visuals && t.visuals.length ? '3' : '2'} · Worked examples</h2>
      {t.examples.map((e, i) => (
        <section className="example" key={i}>
          <h3>{e.title}</h3>
          {e.problem && <p className="muted"><b>Problem:</b> {e.problem}</p>}
          {(e.codes || e.code) && <CodeBlock codes={e.codes || { [e.code.lang]: e.code.text }} />}
          {e.dryRun && (
            <>
              <h4>Dry run</h4>
              <div className="scroll-x">
                <table className="datat dry">
                  <thead><tr><th>Step</th><th>State</th></tr></thead>
                  <tbody>{e.dryRun.map((r, k) => <tr key={k}><td>{r.step}</td><td>{r.state}</td></tr>)}</tbody>
                </table>
              </div>
            </>
          )}
          {e.explanation && <p>{e.explanation}</p>}
        </section>
      ))}

      <h2>Key takeaways</h2>
      <ul className="takeaways">{t.takeaways.map((k) => <li key={k}>✅ {renderInline(k)}</li>)}</ul>
      {t.pitfalls && t.pitfalls.length > 0 && (
        <>
          <h2>Common pitfalls</h2>
          <ul className="takeaways">{t.pitfalls.map((k) => <li key={k}>⚠️ {k}</li>)}</ul>
        </>
      )}

      {t.problems && t.problems.length > 0 && (
        <>
          <h2>Practice problems</h2>
          <p className="muted">Where this pattern shows up. Problem and link are shown — click a card to reveal the approach and C++ solution.</p>
          {t.problems.map((p, i) => (
            <div className="problem" key={i}>
              <div className="problem-head">
                <span className="pnum">{i + 1}</span>
                <a className="ptitle" href={p.link} target="_blank" rel="noopener noreferrer">{p.title} ↗</a>
                {p.difficulty && <span className={'plevel ' + p.difficulty.toLowerCase()}>{p.difficulty}</span>}
              </div>
              {p.statement && <p className="pstatement">{p.statement}</p>}
              <details className="psol">
                <summary>Show approach &amp; C++ solution</summary>
                <div className="problem-body">
                  {p.why && <p className="pwhy"><b>Why this approach is best:</b> {p.why}</p>}
                  {p.approach && p.approach.length > 0 && (
                    <>
                      <h4>How to solve</h4>
                      <ol className="papproach">{p.approach.map((s, k) => <li key={k}>{s}</li>)}</ol>
                    </>
                  )}
                  <h4>C++ solution</h4>
                  <CodeBlock codes={{ cpp: p.code }} />
                  {p.complexity && (
                    <div className="badges">
                      {p.complexity.time && <span className="badge">⏱ Time <b>{p.complexity.time}</b></span>}
                      {p.complexity.space && <span className="badge">💾 Space <b>{p.complexity.space}</b></span>}
                    </div>
                  )}
                </div>
              </details>
            </div>
          ))}
        </>
      )}

      <nav className="pager">
        {prev ? <a href={`${base}/t/${prev.id}`}>← {prev.title}</a> : <span />}
        {next ? <a href={`${base}/t/${next.id}`}>{next.title} →</a> : <a href={`${base}/quiz`}>Take the quiz →</a>}
      </nav>
    </article>
  );
}
