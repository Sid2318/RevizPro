import React, { useEffect, useMemo, useRef, useState } from 'react';
import { byId, REPOS } from '../data/repos.js';
import { runProject } from '../repoengine.js';
import { aiReply } from '../aiengine.js';
import CodeEditor from './CodeEditor.jsx';

const README = 'README.md';
const baseName = (p) => p.split('/').pop();

export default function AiCodingLab({ id }) {
  const project = byId(id);
  if (!project) return <p className="error">Unknown repository: {id}</p>;

  const idx = REPOS.findIndex((p) => p.id === id);
  const prev = REPOS[idx - 1], next = REPOS[idx + 1];

  const editFiles = useMemo(() => project.files.filter((f) => f.kind === 'edit'), [id]);
  const starters = useMemo(() => Object.fromEntries(editFiles.map((f) => [f.path, f.starter])), [id]);
  const fileByPath = useMemo(() => Object.fromEntries(project.files.map((f) => [f.path, f])), [id]);

  const [contents, setContents] = useState(starters);
  const firstEdit = editFiles[0]?.path;
  const [active, setActive] = useState(firstEdit);
  const [openTabs, setOpenTabs] = useState([firstEdit]);
  const [result, setResult] = useState(null);
  const [running, setRunning] = useState(false);
  const [revealed, setRevealed] = useState(false);
  const [cursor, setCursor] = useState({ line: 1, col: 1 });

  // AI chat
  const [chat, setChat] = useState([]);
  const [draft, setDraft] = useState('');
  const [greeted, setGreeted] = useState(false);
  const [hintsGiven, setHintsGiven] = useState(0);
  const chatEnd = useRef(null);

  useEffect(() => {
    setContents(starters); setActive(firstEdit); setOpenTabs([firstEdit]);
    setResult(null); setRunning(false); setRevealed(false);
    setChat([]); setDraft(''); setGreeted(false); setHintsGiven(0);
    window.scrollTo(0, 0);
  }, [id]);

  useEffect(() => { chatEnd.current?.scrollIntoView({ behavior: 'smooth' }); }, [chat]);

  const getContent = (path) => {
    if (path === README) return project.readme;
    if (path in contents) return contents[path];
    return fileByPath[path]?.content ?? '';
  };
  const getLang = (path) => (path === README ? 'md' : (fileByPath[path]?.lang || 'js'));
  const isEditable = (path) => fileByPath[path]?.kind === 'edit';
  const isDirty = (path) => isEditable(path) && contents[path] !== starters[path];

  const openFile = (path) => {
    setActive(path);
    setOpenTabs((t) => (t.includes(path) ? t : [...t, path]));
  };
  const closeTab = (e, path) => {
    e.stopPropagation();
    setOpenTabs((t) => {
      const nt = t.filter((p) => p !== path);
      if (active === path) setActive(nt[nt.length - 1] || null);
      return nt;
    });
  };
  const editActive = (v) => setContents((c) => ({ ...c, [active]: v }));

  const runTests = async () => {
    setRunning(true);
    const files = {};
    for (const f of project.files) files[f.path] = f.kind === 'edit' ? contents[f.path] : f.content;
    const r = await runProject(files, project);
    setResult(r);
    setRunning(false);
  };

  const reset = () => { setContents(starters); setResult(null); setRevealed(false); };
  const reveal = () => {
    setContents(Object.fromEntries(editFiles.map((f) => [f.path, f.solution])));
    setRevealed(true); setResult(null);
  };

  const send = (e) => {
    e?.preventDefault();
    const text = draft.trim();
    if (!text) return;
    const r = aiReply({ text, challenge: project, hintsGiven, greeted });
    setGreeted(r.greeted); setHintsGiven(r.hintsGiven);
    setChat((c) => [...c, { who: 'you', text }, { who: 'ai', text: r.reply }]);
    setDraft('');
  };

  const passed = result && !result.suiteError && result.passed === result.total;
  const statusText = running ? 'Running…'
    : !result ? 'No tests run yet'
    : result.suiteError ? 'Suite error'
    : `${result.passed}/${result.total} passing`;

  const chipLabel = (path) => {
    const l = getLang(path);
    return l === 'md' ? 'MD' : l === 'json' ? '{}' : l === 'jsx' ? 'JSX' : 'JS';
  };
  const chipClass = (path) => 'fi ' + getLang(path);

  // build a real nested folder tree from the file paths
  const tree = useMemo(() => {
    const root = { dirs: {}, dirOrder: [], files: [] };
    const hasReadme = project.files.some((f) => f.path === README);
    const paths = hasReadme ? project.files.map((f) => f.path) : [README, ...project.files.map((f) => f.path)];
    for (const p of paths) {
      const parts = p.split('/');
      let node = root;
      for (let i = 0; i < parts.length - 1; i++) {
        const d = parts[i];
        if (!node.dirs[d]) { node.dirs[d] = { dirs: {}, dirOrder: [], files: [] }; node.dirOrder.push(d); }
        node = node.dirs[d];
      }
      node.files.push(p);
    }
    return root;
  }, [id]);

  const renderNode = (node, depth) => (
    <>
      {node.dirOrder.map((d) => (
        <React.Fragment key={'d' + depth + d}>
          <div className="vs-tree-folder" style={{ paddingLeft: 0.7 + depth * 0.85 + 'rem' }}>▾ {d}</div>
          {renderNode(node.dirs[d], depth + 1)}
        </React.Fragment>
      ))}
      {node.files.map((p) => (
        <button
          key={p}
          className={'vs-tree-file' + (active === p ? ' active' : '')}
          style={{ paddingLeft: 1.4 + depth * 0.85 + 'rem' }}
          onClick={() => openFile(p)}
        >
          <span className={chipClass(p)}>{chipLabel(p)}</span>
          {baseName(p)}
          {isDirty(p) && <span className="vs-dot"> ●</span>}
          {!isEditable(p) && p !== README && <span className="vs-lock" title="read-only"> 🔒</span>}
        </button>
      ))}
    </>
  );

  return (
    <article className="lab">
      <header className="topic-head">
        <div className="big-emoji">{project.emoji}</div>
        <div>
          <h1>{project.title}</h1>
          <p className="muted">{project.description}</p>
        </div>
      </header>

      <div className="vs">
        <div className="vs-activity">
          <span className="vs-act on" title="Explorer">🗂️</span>
          <span className="vs-act" title="Search">🔍</span>
          <span className="vs-act" title="Source Control">⎇</span>
          <span className="vs-act" title="Run &amp; Debug">▶</span>
          <span className="vs-act bottom" title="Settings">⚙️</span>
        </div>

        <div className="vs-side">
          <div className="vs-side-title">Explorer</div>
          <div className="vs-tree">
            <div className="vs-tree-root">▾ {project.id.toUpperCase()}</div>
            {renderNode(tree, 0)}
          </div>
        </div>

        <div className="vs-editor">
          <div className="vs-tabs">
            <div className="vs-tabrow">
              {openTabs.map((p) => (
                <button key={p} className={'vs-tab' + (active === p ? ' active' : '')} onClick={() => setActive(p)}>
                  <span className={chipClass(p)}>{chipLabel(p)}</span>
                  {baseName(p)}{isDirty(p) && <span className="vs-dot">●</span>}
                  <span className="vs-x" onClick={(e) => closeTab(e, p)}>✕</span>
                </button>
              ))}
            </div>
            <div className="vs-toolbar">
              <button className="vs-run" onClick={runTests} disabled={running} title="Run the test suite">
                {running ? '… Running' : '▶ Run tests'}
              </button>
              <button className="vs-btn" onClick={reset} title="Reset all files">↺ Reset</button>
              <button className="vs-btn" onClick={reveal} title="Reveal solution">💡 Solution</button>
            </div>
          </div>

          <div className="vs-breadcrumb">
            {active ? <>{project.id} › {active.split('/').join(' › ')}</> : 'no file open'}
            {active && !isEditable(active) && active !== README && <span className="vs-ro"> · read-only</span>}
          </div>

          <div className="vs-code">
            {active
              ? (isEditable(active)
                  ? <CodeEditor value={getContent(active)} onChange={editActive} onCursor={setCursor} language="js" />
                  : <CodeEditor value={getContent(active)} onChange={() => {}} readOnly language={getLang(active)} />)
              : <div className="vs-note muted" style={{ padding: '1rem' }}>Open a file from the Explorer.</div>}
          </div>

          <div className="vs-panel">
            <div className="vs-panel-tabs">
              <span className="on">Terminal</span>
              <span>Problems</span>
              <span className="vs-panel-status">{statusText}</span>
            </div>
            <div className={'vs-panel-body term' + (passed ? ' all-pass' : '')}>
              <div className="term-cmd">$ npm test</div>
              {revealed && <div className="vs-note">Reference solution loaded across all files — run the suite, then Reset to try yourself.</div>}
              {running && <div className="vs-note muted">running test suite…</div>}
              {!result && !running && <div className="vs-note muted">Press ▶ Run tests to execute the suite against your code.</div>}
              {result && result.suiteError && (
                <div className="test-row fail"><span className="dot">✕</span>
                  <div><b>Suite failed to run</b><div className="tmsg">{result.suiteError}</div></div>
                </div>
              )}
              {result && !result.suiteError && (
                <>
                  {result.results.map((r, i) => (
                    <div key={i} className={'test-row ' + (r.ok ? 'pass' : 'fail')}>
                      <span className="dot">{r.ok ? '✓' : '✕'}</span>
                      <div>{r.name}{!r.ok && r.message && <div className="tmsg">{r.message}</div>}</div>
                    </div>
                  ))}
                  <div className="term-summary">
                    {passed ? `✅ Test Suites: all passing  ·  Tests: ${result.passed}/${result.total}`
                            : `❌ Tests: ${result.passed}/${result.total} passing  ·  ${result.total - result.passed} failing`}
                  </div>
                </>
              )}
            </div>
          </div>
        </div>

        <aside className="vs-chat">
          <div className="ai-head">🤖 AI assistant <span className="muted">read-only</span></div>
          <div className="ai-log">
            {chat.length === 0 && (
              <div className="ai-hint-tip">
                Start with <code>Read AI_ASSISTANT_RULES.md and follow it.</code> Then paste a failing test or ask where to look — it points to the file, never the fix.
              </div>
            )}
            {chat.map((m, i) => <div key={i} className={'bubble ' + m.who}>{m.text}</div>)}
            <div ref={chatEnd} />
          </div>
          <form className="ai-input" onSubmit={send}>
            <input value={draft} onChange={(e) => setDraft(e.target.value)} placeholder="Ask where to look…" />
            <button className="btn primary" type="submit">Send</button>
          </form>
        </aside>

        <div className="vs-status">
          <span className="vs-status-l">⎇ main</span>
          <span className={'vs-status-l' + (result && !result.suiteError ? (passed ? ' ok' : ' bad') : '')}>
            {result && !result.suiteError ? (passed ? '✓ ' : '✕ ') : ''}{statusText}
          </span>
          <span className="vs-status-sp" />
          <span className="vs-status-r">Ln {cursor.line}, Col {cursor.col}</span>
          <span className="vs-status-r">Spaces: 2</span>
          <span className="vs-status-r">{project.stack}</span>
        </div>
      </div>

      <nav className="pager">
        {prev ? <a href={`#/ai/${prev.id}`}>← {prev.title}</a> : <span />}
        {next ? <a href={`#/ai/${next.id}`}>{next.title} →</a> : <a href="#/ai">Back to all repositories →</a>}
      </nav>
    </article>
  );
}
