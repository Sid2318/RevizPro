import React, { useEffect, useState } from 'react';
import { getSubjectQuiz, checkSubjectAnswer } from '../api.js';

export default function SubjectQuiz({ sid, subject }) {
  const [all, setAll] = useState(null);
  const [qs, setQs] = useState(null);
  const [err, setErr] = useState(null);
  const [i, setI] = useState(0);
  const [res, setRes] = useState(null);
  const [score, setScore] = useState(0);
  const [done, setDone] = useState(false);

  useEffect(() => {
    setAll(null); setQs(null); setErr(null);
    getSubjectQuiz(sid).then(setAll).catch((e) => setErr(e.message));
  }, [sid]);

  if (err) return <p className="error">{err}</p>;
  if (!all) return <p className="muted">Loading…</p>;
  const name = subject ? subject.name : sid;
  if (!all.length) return <div><h1>📝 {name} Quiz</h1><p className="muted">No questions yet.</p></div>;

  const start = (n) => {
    const a = [...all];
    for (let k = a.length - 1; k > 0; k--) { const j = Math.floor(Math.random() * (k + 1)); [a[k], a[j]] = [a[j], a[k]]; }
    setQs(a.slice(0, n)); setI(0); setRes(null); setScore(0); setDone(false);
  };

  if (!qs) {
    return (
      <div>
        <h1>📝 {name} Quiz</h1>
        <p className="lead">{all.length} questions. Shuffled every time.</p>
        <div className="btn-row">
          <button className="btn" onClick={() => start(Math.min(10, all.length))}>Quick 10</button>
          {all.length > 25 && <button className="btn" onClick={() => start(25)}>25 questions</button>}
          <button className="btn secondary" onClick={() => start(all.length)}>All {all.length}</button>
        </div>
      </div>
    );
  }

  if (done) {
    return (
      <div className="center">
        <h1>🎉 Score: {score} / {qs.length}</h1>
        <p className="lead">{score === qs.length ? 'Perfect!' : score >= qs.length * 0.7 ? 'Great work. Review the misses.' : 'Revisit the topics and try again.'}</p>
        <button className="btn" onClick={() => setQs(null)}>Play again</button>
      </div>
    );
  }

  const q = qs[i];
  const pick = async (n) => {
    if (res) return;
    try {
      const r = await checkSubjectAnswer(sid, q.id, n);
      setRes({ ...r, choice: n });
      if (r.correct) setScore((s) => s + 1);
    } catch (e) { setErr(e.message); }
  };
  const next = () => { if (i + 1 >= qs.length) setDone(true); else { setI(i + 1); setRes(null); } };

  return (
    <div>
      <h1>📝 {name} Quiz</h1>
      <div className="progress"><div style={{ width: `${(i / qs.length) * 100}%` }} /></div>
      <p className="muted">Question {i + 1} of {qs.length} · {q.topic}</p>
      <h2 className="qtext">{q.q}</h2>
      <div className="options">
        {q.options.map((o, n) => {
          let cls = 'option';
          if (res) { if (n === res.answer) cls += ' right'; else if (n === res.choice) cls += ' wrong'; }
          return <button key={n} className={cls} onClick={() => pick(n)} disabled={!!res}>{o}</button>;
        })}
      </div>
      {res && <div className={'callout ' + (res.correct ? 'ok' : 'bad')}><b>{res.correct ? '✅ Correct!' : '❌ Not quite.'}</b> {res.explain}</div>}
      {res && <button className="btn" onClick={next}>{i + 1 >= qs.length ? 'Finish' : 'Next →'}</button>}
    </div>
  );
}
