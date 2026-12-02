/** Return a copy of each item containing only the given keys. */
export const pick = (items, ...keys) =>
  items.map((item) => Object.fromEntries(keys.map((k) => [k, item[k]])));

/** Find an item by its `id` field, or `undefined` if absent. */
export const findById = (items, id) => items.find((x) => x.id === id);

/** Error that maps to an HTTP status (handled by the error middleware). */
export class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}
