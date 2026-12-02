import { subjects, subjectIds } from '../models/subject.model.js';
import { pick, findById, HttpError } from '../utils/project.js';
import { checkAnswer } from '../services/quiz.service.js';

const subjectOr404 = (sid) => {
  const s = subjects[sid];
  if (!s) throw new HttpError(404, 'Subject not found');
  return s;
};

export const list = (req, res) =>
  res.json(subjectIds.map((id) => ({
    ...subjects[id].meta,
    topicCount: subjects[id].topics.length,
    quizCount: subjects[id].quiz.length,
  })));

export const get = (req, res, next) => {
  try {
    const s = subjectOr404(req.params.sid);
    res.json({ ...s.meta, topics: pick(s.topics, 'id', 'section', 'emoji', 'title', 'summary') });
  } catch (e) { next(e); }
};

export const getTopic = (req, res, next) => {
  try {
    const s = subjectOr404(req.params.sid);
    const t = findById(s.topics, req.params.tid);
    if (!t) throw new HttpError(404, 'Topic not found');
    res.json(t);
  } catch (e) { next(e); }
};

export const cheatsheet = (req, res, next) => {
  try {
    res.json(subjectOr404(req.params.sid).cheat);
  } catch (e) { next(e); }
};

export const quiz = (req, res, next) => {
  try {
    const s = subjectOr404(req.params.sid);
    res.json(pick(s.quiz, 'id', 'topic', 'q', 'options'));
  } catch (e) { next(e); }
};

export const check = (req, res, next) => {
  try {
    const s = subjectOr404(req.params.sid);
    const { id, choice } = req.body || {};
    res.json(checkAnswer(s.quiz, id, choice));
  } catch (e) { next(e); }
};
