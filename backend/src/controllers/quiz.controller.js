import { quiz } from '../models/systemDesign.model.js';
import { pick } from '../utils/project.js';
import { checkAnswer } from '../services/quiz.service.js';

export const list = (req, res) => res.json(pick(quiz, 'id', 'topic', 'q', 'options'));


export const check = (req, res, next) => {
  try {
    const { id, choice } = req.body || {};
    res.json(checkAnswer(quiz, id, choice));
  } catch (e) {
    next(e);
  }
};
