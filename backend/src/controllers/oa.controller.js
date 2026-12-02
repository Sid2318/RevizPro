import { oa } from '../models/oa.model.js';
import { pick, findById, HttpError } from '../utils/project.js';

export const list = (req, res) =>
  res.json({
    meta: oa.meta,
    intro: oa.intro ?? '',
    howTo: oa.howTo,
    rules: oa.rules,
    mocks: pick(oa.mocks, 'id', 'n', 'emoji', 'title', 'domain', 'stack', 'tests'),
  });

export const get = (req, res, next) => {
  const m = findById(oa.mocks, req.params.mid);
  if (!m) return next(new HttpError(404, 'Mock not found'));
  res.json({ ...m, howTo: oa.howTo, rules: oa.rules });
};
