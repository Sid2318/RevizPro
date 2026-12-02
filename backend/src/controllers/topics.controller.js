import { topics } from '../models/systemDesign.model.js';
import { pick, findById, HttpError } from '../utils/project.js';

export const list = (req, res) => res.json(pick(topics, 'id', 'emoji', 'title', 'tagline'));

export const get = (req, res, next) => {
  const t = findById(topics, req.params.id);
  if (!t) return next(new HttpError(404, 'Topic not found'));
  res.json(t);
};
