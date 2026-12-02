// Loads algoura subjects (dsa, os, cn, oop, dbms) from server/data/subjects/<id>/
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, 'data', 'subjects');
const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const files = (dir, test) =>
  fs.existsSync(dir) ? fs.readdirSync(dir).filter(test).sort() : [];

function loadSubject(id) {
  const dir = path.join(ROOT, id);
  const meta = readJson(path.join(dir, 'meta.json'));
  const topics = [];
  for (const f of files(path.join(dir, 'topics'), (n) => n.endsWith('.json'))) {
    try { topics.push(...readJson(path.join(dir, 'topics', f))); }
    catch (e) { console.error(`[subjects] skipping ${id}/topics/${f}: ${e.message}`); }
  }
  const quiz = [];
  for (const f of files(dir, (n) => n.startsWith('quiz') && n.endsWith('.json'))) {
    try { quiz.push(...readJson(path.join(dir, f))); }
    catch (e) { console.error(`[subjects] skipping ${id}/${f}: ${e.message}`); }
  }
  quiz.forEach((q, i) => { q.id = i + 1; });
  const cheat = { sections: [], extra: [] };
  for (const f of files(dir, (n) => n.startsWith('cheatsheet') && n.endsWith('.json'))) {
    try {
      const c = readJson(path.join(dir, f));
      cheat.sections.push(...(c.sections || []));
      cheat.extra.push(...(c.extra || []));
    } catch (e) { console.error(`[subjects] skipping ${id}/${f}: ${e.message}`); }
  }
  return { meta, topics, quiz, cheat };
}

const ids = fs.existsSync(ROOT)
  ? fs.readdirSync(ROOT).filter((d) => fs.existsSync(path.join(ROOT, d, 'meta.json')))
  : [];
const order = ['dsa', 'os', 'cn', 'oop', 'dbms'];
ids.sort((a, b) => (order.indexOf(a) + 99) % 99 - (order.indexOf(b) + 99) % 99);
const subjects = Object.fromEntries(ids.map((id) => [id, loadSubject(id)]));

module.exports = function mount(app) {
  app.get('/api/subjects', (req, res) =>
    res.json(ids.map((id) => ({ ...subjects[id].meta, topicCount: subjects[id].topics.length, quizCount: subjects[id].quiz.length })))
  );

  app.get('/api/subjects/:sid', (req, res) => {
    const s = subjects[req.params.sid];
    if (!s) return res.status(404).json({ error: 'Subject not found' });
    res.json({
      ...s.meta,
      topics: s.topics.map(({ id, section, emoji, title, summary }) => ({ id, section, emoji, title, summary })),
    });
  });

  app.get('/api/subjects/:sid/topics/:tid', (req, res) => {
    const s = subjects[req.params.sid];
    const t = s && s.topics.find((x) => x.id === req.params.tid);
    t ? res.json(t) : res.status(404).json({ error: 'Topic not found' });
  });

  app.get('/api/subjects/:sid/cheatsheet', (req, res) => {
    const s = subjects[req.params.sid];
    s ? res.json(s.cheat) : res.status(404).json({ error: 'Subject not found' });
  });

  // Quiz: answers stay on the server and are checked via POST
  app.get('/api/subjects/:sid/quiz', (req, res) => {
    const s = subjects[req.params.sid];
    if (!s) return res.status(404).json({ error: 'Subject not found' });
    res.json(s.quiz.map(({ id, topic, q, options }) => ({ id, topic, q, options })));
  });
  app.post('/api/subjects/:sid/quiz/check', (req, res) => {
    const s = subjects[req.params.sid];
    const { id, choice } = req.body || {};
    const item = s && s.quiz.find((x) => x.id === id);
    if (!item) return res.status(404).json({ error: 'Question not found' });
    res.json({ correct: item.answer === choice, answer: item.answer, explain: item.explain });
  });
};
