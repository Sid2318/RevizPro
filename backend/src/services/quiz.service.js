import { findById, HttpError } from '../utils/project.js';

/**
 * Check a submitted answer against a quiz set. Answers never leave the server
 * except through this check. Throws 404 if the question id is unknown.
 */
export function checkAnswer(items, id, choice) {
  const item = findById(items, id);
  if (!item) throw new HttpError(404, 'Question not found');
  return { correct: item.answer === choice, answer: item.answer, explain: item.explain };
}
