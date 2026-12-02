import { HttpError } from '../utils/project.js';

/** Turns an unmatched route into a 404 handled by the error middleware. */
export const notFound = (req, res, next) => next(new HttpError(404, 'Not found'));
