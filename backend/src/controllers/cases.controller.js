import { cases } from '../models/systemDesign.model.js';
import { pick, findById, HttpError } from '../utils/project.js';

export const list = (req, res) => res.json(pick(cases, 'id', 'emoji', 'title', 'tagline'));

export const get = (req, res, next) => {
  const c = findById(cases, req.params.id);
  if (!c) return next(new HttpError(404, 'Case study not found'));
  res.json(c);
};
