import React, { useEffect, useState } from 'react';
import { getTopics, getCases, getSubjects, getSubject, getOA } from './api.js';
import Topic from './components/Topic.jsx';
import Cheatsheet from './components/Cheatsheet.jsx';
import Practice from './components/Practice.jsx';
import Case from './components/Case.jsx';
import Exercises from './components/Exercises.jsx';
import SubjectHome, { groupBySection } from './components/SubjectHome.jsx';
import SubjectTopic from './components/SubjectTopic.jsx';
import SubjectQuiz from './components/SubjectQuiz.jsx';
import SubjectCheat from './components/SubjectCheat.jsx';
import AiCodingHome from './components/AiCodingHome.jsx';
import AiCodingLab from './components/AiCodingLab.jsx';
import CheatHub from './components/CheatHub.jsx';
import OAHome from './components/OAHome.jsx';
import OADetail from './components/OADetail.jsx';
import { AI_META, REPOS } from './data/repos.jsx';
import Logo from './components/Logo.jsx';

const useHash = () => {
  const [h, setH] = useState(window.location.hash || '#/');
  useEffect(() => {
    const f = () => setH(window.location.hash || '#/');
    window.addEventListener('hashchange', f);
    return () => window.removeEventListener('hashchange', f);
  }, []);
  return h.replace(/^#/, '');
};

const SD_META = { id: 'sd', emoji: '🏗️', name: 'System Design', tagline: 'Scaling, caching, databases and 10 full case studies', color: '#6366f1' };
const CHEAT_META = { id: 'cheat', emoji: '📋', name: 'Cheatsheets', tagline: 'Every section\'s cheat sheet in one place', color: '#0ea5e9' };
const OA_META = { id: 'oa', emoji: '🧑‍💻', name: 'OA Practice', tagline: 'Full-stack debugging mocks for AI-assisted assessments', color: '#14b8a6' };

export default function App() {
  const route = useHash();
  const parts = route.split('/').filter(Boolean);
  const area = parts[0] === 'sd' ? 'sd' : parts[0] === 'ai' ? 'ai' : parts[0] === 'cheat' ? 'cheat' : parts[0] === 'oa' ? 'oa' : parts[0] === 's' ? parts[1] : null; // 'sd' | 'ai' | 'cheat' | 'oa' | subject id | null (home)

  const [subjects, setSubjects] = useState([]);
  const [subject, setSubject] = useState(null); // details of the currently opened subject
  const [topics, setTopics] = useState([]);
  const [cases, setCases] = useState([]);
  const [oa, setOa] = useState(null);
  const [err, setErr] = useState(null);
  const [menu, setMenu] = useState(false);
  const [mode, setMode] = useState(() => (typeof localStorage !== 'undefined' && localStorage.getItem('theme')) || 'dark');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', mode);
    try { localStorage.setItem('theme', mode); } catch { /* ignore */ }
  }, [mode]);

  useEffect(() => {
    getSubjects().then(setSubjects).catch((e) => setErr(e.message));
    getTopics().then(setTopics).catch((e) => setErr(e.message));
    getCases().then(setCases).catch((e) => setErr(e.message));
    getOA().then(setOa).catch((e) => setErr(e.message));
  }, []);

  useEffect(() => {
    if (!area || area === 'sd' || area === 'ai' || area === 'cheat' || area === 'oa') { setSubject(null); return; }
    setSubject(null);
    getSubject(area).then(setSubject).catch((e) => setErr(e.message));
  }, [area]);

  useEffect(() => { setMenu(false); }, [route]);

  const all = [SD_META, ...subjects, AI_META, OA_META, CHEAT_META];
  const cheatItems = [SD_META, ...subjects]; // areas that have a cheat sheet
  const theme = area === 'sd' ? SD_META : area === 'ai' ? AI_META : area === 'cheat' ? CHEAT_META : area === 'oa' ? OA_META : subjects.find((s) => s.id === area);
  const accent = theme ? theme.color : '#6366f1';

  let page, side = null;
  if (area === 'sd') {
    const sub = parts[1];
    if (sub === 'learn' && parts[2]) page = <Topic id={parts[2]} topics={topics} />;
    else if (sub === 'case' && parts[2]) page = <Case id={parts[2]} cases={cases} />;
    else if (sub === 'exercises') page = <Exercises />;
    else if (sub === 'cheatsheet') page = <Cheatsheet />;
    else if (sub === 'practice') page = <Practice />;
    else page = <SDHome topics={topics} cases={cases} err={err} />;
    side = (
      <>
        <div className="nav-title">Concepts</div>
        {topics.map((t) => <a key={t.id} href={`#/sd/learn/${t.id}`} className={sub === 'learn' && parts[2] === t.id ? 'active' : ''}>{t.emoji} {t.title}</a>)}
        <div className="nav-title">Case studies</div>
        {cases.map((c) => <a key={c.id} href={`#/sd/case/${c.id}`} className={sub === 'case' && parts[2] === c.id ? 'active' : ''}>{c.emoji} {c.title}</a>)}
        <div className="nav-title">Practice</div>
        <a href="#/sd/exercises" className={sub === 'exercises' ? 'active' : ''}>🧠 Design Exercises</a>
        <a href="#/sd/practice" className={sub === 'practice' ? 'active' : ''}>📝 Quiz</a>
        <a href="#/sd/cheatsheet" className={sub === 'cheatsheet' ? 'active' : ''}>📋 Cheat Sheet</a>
      </>
    );
  } else if (area === 'ai') {
    const mid = parts[1];
    page = mid ? <AiCodingLab id={mid} /> : <AiCodingHome />;
    side = (
      <>
        <div className="nav-title">Repositories</div>
        {REPOS.map((m) => <a key={m.id} href={`#/ai/${m.id}`} className={mid === m.id ? 'active' : ''}>{m.emoji} {m.title}</a>)}
      </>
    );
  } else if (area === 'oa') {
    const mid = parts[1];
    page = mid ? <OADetail id={mid} mocks={oa ? oa.mocks : []} /> : <OAHome oa={oa} err={err} />;
    side = (
      <>
        <div className="nav-title">Mocks</div>
        {(oa ? oa.mocks : []).map((m) => <a key={m.id} href={`#/oa/${m.id}`} className={mid === m.id ? 'active' : ''}>{m.emoji} {m.title}</a>)}
      </>
    );
  } else if (area === 'cheat') {
    const id = parts[1];
    if (id === 'sd') page = <Cheatsheet />;
    else if (id) page = <SubjectCheat sid={id} subject={subjects.find((s) => s.id === id)} />;
    else page = <CheatHub items={cheatItems} />;
    side = (
      <>
        <div className="nav-title">Cheat sheets</div>
        {cheatItems.map((s) => <a key={s.id} href={`#/cheat/${s.id}`} className={id === s.id ? 'active' : ''}>{s.emoji} {s.name}</a>)}
      </>
    );
  } else if (area) {
    const sub = parts[2];
    if (sub === 't' && parts[3]) page = <SubjectTopic sid={area} tid={parts[3]} subject={subject} />;
    else if (sub === 'quiz') page = <SubjectQuiz sid={area} subject={subject} />;
    else if (sub === 'cheatsheet') page = <SubjectCheat sid={area} subject={subject} />;
    else page = <SubjectHome subject={subject} err={err} />;
    side = subject && (
      <>
        {groupBySection(subject.topics).map((g) => (
          <React.Fragment key={g.name}>
            <div className="nav-title">{g.name}</div>
            {g.items.map((t) => <a key={t.id} href={`#/s/${area}/t/${t.id}`} className={sub === 't' && parts[3] === t.id ? 'active' : ''}>{t.emoji} {t.title}</a>)}
          </React.Fragment>
        ))}
        <div className="nav-title">Practice</div>
        <a href={`#/s/${area}/quiz`} className={sub === 'quiz' ? 'active' : ''}>📝 Quiz</a>
        <a href={`#/s/${area}/cheatsheet`} className={sub === 'cheatsheet' ? 'active' : ''}>📋 Cheat Sheet</a>
      </>
    );
  } else {
    page = <Home all={all} err={err} />;
  }

  const href = (s) => (s.id === 'sd' ? '#/sd' : s.id === 'ai' ? '#/ai' : s.id === 'cheat' ? '#/cheat' : s.id === 'oa' ? '#/oa' : `#/s/${s.id}`);

  return (
    <div className="app" style={{ '--accent': accent }}>
      <header className="topbar">
        {side && <button className="burger" onClick={() => setMenu(!menu)} aria-label="Menu">☰</button>}
        <a className="brand" href="#/"><Logo size={26} /> RevizPro</a>
        <nav className="tabs">
          {all.map((s) => <a key={s.id} href={href(s)} className={'tab' + (area === s.id ? ' on' : '')} style={area === s.id ? { borderColor: s.color, color: s.color } : undefined}>{s.emoji} <span>{s.id === 'sd' ? 'System Design' : s.id === 'ai' ? 'Ai Coding' : s.id === 'cheat' ? 'Cheatsheets' : s.id === 'oa' ? 'OA Practice' : s.id.toUpperCase()}</span></a>)}
        </nav>
        <button className="theme-toggle" onClick={() => setMode(mode === 'dark' ? 'light' : 'dark')} aria-label="Toggle light/dark theme" title={mode === 'dark' ? 'Switch to light' : 'Switch to dark'}>{mode === 'dark' ? '☀️' : '🌙'}</button>
      </header>
      <div className="layout">
        {side && <aside className={'sidebar' + (menu ? ' open' : '')}>{side}</aside>}
        {menu && <div className="scrim" onClick={() => setMenu(false)} />}
        <main className="content">{page}</main>
      </div>
    </div>
  );
}

function Home({ all, err }) {
  return (
    <div>
      <div className="hero">
        <h1><Logo size={40} /> RevizPro</h1>
        <p className="lead">Learn core computer science visually: animated dry runs, interactive demos, code and worked examples, then test yourself with quizzes and cheat sheets.</p>
      </div>
      {err && <p className="error">API error: {err}. Is the server running on port 4000?</p>}
      <div className="grid subjects">
        {all.map((s) => (
          <a key={s.id} className="card subject-card" style={{ '--c': s.color }} href={s.id === 'sd' ? '#/sd' : s.id === 'ai' ? '#/ai' : s.id === 'cheat' ? '#/cheat' : s.id === 'oa' ? '#/oa' : `#/s/${s.id}`}>
            <div className="big-emoji">{s.emoji}</div>
            <h3>{s.name}</h3>
            <p className="muted">{s.tagline}</p>
            {s.topicCount !== undefined && <span className="pill">{s.topicCount} topics · {s.quizCount} quiz Qs</span>}
          </a>
        ))}
      </div>
    </div>
  );
}

function SDHome({ topics, cases, err }) {
  return (
    <div>
      <h1>🏗️ System Design</h1>
      <p className="lead">Path: <b>concepts</b> (with interactive demos) → <b>case studies</b> (full designs) → <b>exercises and quiz</b> → <b>cheat sheet</b>.</p>
      {err && <p className="error">API error: {err}</p>}
      <h2>1 · Concepts ({topics.length})</h2>
      <div className="grid">
        {topics.map((t, i) => (
          <a className="card topic-card" key={t.id} href={`#/sd/learn/${t.id}`}>
            <div className="big-emoji">{t.emoji}</div>
            <h3>{i + 1}. {t.title}</h3>
            <p className="muted">{t.tagline}</p>
          </a>
        ))}
      </div>
      <h2>2 · Case studies ({cases.length})</h2>
      <div className="grid">
        {cases.map((c, i) => (
          <a className="card topic-card" key={c.id} href={`#/sd/case/${c.id}`}>
            <div className="big-emoji">{c.emoji}</div>
            <h3>{i + 1}. {c.title}</h3>
            <p className="muted">{c.tagline}</p>
          </a>
        ))}
      </div>
      <h2>3 · Practice</h2>
      <div className="grid">
        <a className="card topic-card accent" href="#/sd/exercises"><div className="big-emoji">🧠</div><h3>Design Exercises</h3><p className="muted">Open-ended prompts with checklists</p></a>
        <a className="card topic-card accent" href="#/sd/practice"><div className="big-emoji">📝</div><h3>Practice Quiz</h3><p className="muted">57 questions across all topics</p></a>
        <a className="card topic-card accent" href="#/sd/cheatsheet"><div className="big-emoji">📋</div><h3>Cheat Sheet</h3><p className="muted">Everything on one page</p></a>
      </div>
    </div>
  );
}
