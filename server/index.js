const express = require('express');
const cors = require('cors');
const path = require('path');
// Content: core concepts (JS) + extra concept lessons, case studies, exercises (JSON)
const topics = [...require('./data/topics'), ...require('./data/concepts.json')];
const cases = require('./data/cases.json');
const exercises = require('./data/exercises.json');
const cheatsheet = require('./data/cheatsheet');
cheatsheet.sections = [...cheatsheet.sections, ...require('./data/cheatsheet2.json').sections];
const baseQuiz = require('./data/quiz');
const quiz = [
  ...baseQuiz,
  ...require('./data/quiz2.json').map((q, i) => ({ ...q, id: baseQuiz.length + i + 1 })),
];

const app = express();
app.use(cors());
app.use(express.json());

app.get('/api/topics', (req, res) =>
  res.json(topics.map(({ id, emoji, title, tagline }) => ({ id, emoji, title, tagline })))
);
app.get('/api/topics/:id', (req, res) => {
  const t = topics.find((x) => x.id === req.params.id);
  t ? res.json(t) : res.status(404).json({ error: 'Topic not found' });
});
app.get('/api/cases', (req, res) =>
  res.json(cases.map(({ id, emoji, title, tagline }) => ({ id, emoji, title, tagline })))
);
app.get('/api/cases/:id', (req, res) => {
  const c = cases.find((x) => x.id === req.params.id);
  c ? res.json(c) : res.status(404).json({ error: 'Case study not found' });
});
app.get('/api/exercises', (req, res) => res.json(exercises));
app.get('/api/cheatsheet', (req, res) => res.json(cheatsheet));

// Quiz: answers are NOT sent to the client; checked via POST.
app.get('/api/quiz', (req, res) =>
  res.json(quiz.map(({ id, topic, q, options }) => ({ id, topic, q, options })))
);
app.post('/api/quiz/check', (req, res) => {
  const { id, choice } = req.body || {};
  const item = quiz.find((x) => x.id === id);
  if (!item) return res.status(404).json({ error: 'Question not found' });
  res.json({ correct: item.answer === choice, answer: item.answer, explain: item.explain });
});

require('./subjects')(app);

// Serve the built React app in production
const dist = path.join(__dirname, '..', 'client', 'dist');
app.use(express.static(dist));
app.get(/^\/(?!api).*/, (req, res, next) =>
  res.sendFile(path.join(dist, 'index.html'), (err) => err && next())
);

const PORT = process.env.PORT || 4000;
app.listen(PORT, () => console.log(`API running on http://localhost:${PORT}`));
