import React, { useEffect, useMemo, useRef, useState } from 'react';
import { byId, CHALLENGES } from '../data/aicoding.js';
import { runChallenge, aiReply } from '../aiengine.js';

export default function AiCodingLab({ id }) {
  const challenge = byId(id);
  if (!challenge) return <p className="error">Unknown challenge: {id}</p>;

  const idx = CHALLENGES.findIndex((c) => c.id === id);
  const prev = CHALLENGES[idx - 1], next = CHALLENGES[idx + 1];

  const [code, setCode] = useState(challenge.starter);
  const [tab, setTab] = useState('code'); // code | readme
  const [result, setResult] = useState(null);
  const [revealed, setRevealed] = useState(false);

  // AI chat state
  const [chat, setChat] = useState([]);
  const [draft, setDraft] = useState('');
  const [greeted, setGreeted] = useState(false);
  const [hintsGiven, setHintsGiven] = useState(0);
  const chatEnd = useRef(null);

  // Reset everything when the challenge changes.
  useEffect(() => {
    setCode(challenge.starter); setTab('code'); setResult(null); setRevealed(false);
    setChat([]); setDraft(''); setGreeted(false); setHintsGiven(0);
    window.scrollTo(0, 0);
  }, [id]);

  useEffect(() => { chatEnd.current?.scrollIntoView({ behavior: 'smooth' }); }, [chat]);

  const run = () => setResult(runChallenge(code, challenge));
  const reset = () => { setCode(challenge.starter); setResult(null); setRevealed(false); };
  const reveal = () => { setCode(challenge.solution); setRevealed(true); setResult(null); };

  const onEditorKey = (e) => {
    if (e.key === 'Tab') {
      e.preventDefault();
      const el = e.target, s = el.selectionStart, en = el.selectionEnd;
      const nv = code.slice(0, s) + '  ' + code.slice(en);
      setCode(nv);
      requestAnimationFrame(() => { el.selectionStart = el.selectionEnd = s + 2; });
    }
  };

  const send = (e) => {
    e?.preventDefault();
    const text = draft.trim();
    if (!text) return;
    const r = aiReply({ text, challenge, hintsGiven, greeted });
    setGreeted(r.greeted); setHintsGiven(r.hintsGiven);
    setChat((c) => [...c, { who: 'you', text }, { who: 'ai', text: r.reply }]);
    setDraft('');
  };

  const passed = result && !result.compileError && result.passed === result.total;

  return (
    <article className="lab">
      <header className="topic-head">
        <div className="big-emoji">{challenge.emoji}</div>
        <div>
          <h1>{challenge.n}. {challenge.title}</h1>
          <p className="muted">{challenge.domain}</p>
          <span className="pill">{challenge.stack}</span>{' '}
          <span className="pill">{challenge.tests.length} tests</span>{' '}
          <span className="pill mono">{challenge.file}</span>
        </div>
      </header>

      <p className="lead">{challenge.description}</p>

      <div className="lab-grid">
        {/* LEFT: editor + tests */}
        <section className="lab-main">
          <div className="lab-tabs">
            <button className={tab === 'code' ? 'on' : ''} onClick={() => setTab('code')}>📝 {challenge.file}</button>
            <button className={tab === 'readme' ? 'on' : ''} onClick={() => setTab('readme')}>📄 README / spec</button>
          </div>

          {tab === 'code' ? (
            <textarea
              className="editor"
              spellCheck={false}
              value={code}
              onChange={(e) => setCode(e.target.value)}
              onKeyDown={onEditorKey}
            />
          ) : (
            <pre className="readme-pane">{challenge.readme}</pre>
          )}

          <div className="btn-row">
            <button className="btn primary" onClick={run}>▶ Run tests</button>
            <button className="btn" onClick={reset}>↺ Reset code</button>
            <button className="btn ghost" onClick={reveal}>💡 Reveal solution</button>
          </div>

          {revealed && <p className="muted">Showing the reference solution — compare it with your attempt, then Reset to try again.</p>}

          {result && (
            <div className={'test-panel' + (passed ? ' all-pass' : '')}>
              {result.compileError ? (
                <div className="test-row fail">
                  <span className="dot">✕</span>
                  <div><b>Your code didn't run</b><div className="tmsg">{result.compileError}</div></div>
                </div>
              ) : (
                <>
                  <div className="test-summary">
                    {passed ? '✅ All tests passed' : `❌ ${result.passed}/${result.total} passing`}
                  </div>
                  {result.results.map((r, i) => (
                    <div key={i} className={'test-row ' + (r.ok ? 'pass' : 'fail')}>
                      <span className="dot">{r.ok ? '✓' : '✕'}</span>
                      <div>
                        {r.name}
                        {!r.ok && r.message && <div className="tmsg">{r.message}</div>}
                      </div>
                    </div>
                  ))}
                </>
              )}
            </div>
          )}
        </section>

        {/* RIGHT: AI assistant */}
        <aside className="lab-ai">
          <div className="ai-head">🤖 AI assistant <span className="muted">read-only helper</span></div>
          <div className="ai-log">
            {chat.length === 0 && (
              <div className="ai-hint-tip">
                Tip: start with <code>Read AI_ASSISTANT_RULES.md and follow it.</code> The assistant points you to the bug by file:line — it won't write the fix.
              </div>
            )}
            {chat.map((m, i) => (
              <div key={i} className={'bubble ' + m.who}>{m.text}</div>
            ))}
            <div ref={chatEnd} />
          </div>
          <form className="ai-input" onSubmit={send}>
            <input
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              placeholder="Ask where to look…"
            />
            <button className="btn primary" type="submit">Send</button>
          </form>
        </aside>
      </div>

      <nav className="pager">
        {prev ? <a href={`#/ai/${prev.id}`}>← {prev.title}</a> : <span />}
        {next ? <a href={`#/ai/${next.id}`}>{next.title} →</a> : <a href="#/ai">Back to all challenges →</a>}
      </nav>
    </article>
  );
}
