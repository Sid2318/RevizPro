const j = (r) => {
  if (!r.ok) throw new Error('Request failed: ' + r.status);
  return r.json();
};
export const getTopics = () => fetch('/api/topics').then(j);
export const getTopic = (id) => fetch('/api/topics/' + id).then(j);
export const getCheatsheet = () => fetch('/api/cheatsheet').then(j);
export const getQuiz = () => fetch('/api/quiz').then(j);
export const checkAnswer = (id, choice) =>
  fetch('/api/quiz/check', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id, choice }) }).then(j);
export const getCases = () => fetch('/api/cases').then(j);
export const getCase = (id) => fetch('/api/cases/' + id).then(j);
export const getExercises = () => fetch('/api/exercises').then(j);

// algoura subjects
export const getSubjects = () => fetch('/api/subjects').then(j);
export const getSubject = (sid) => fetch(`/api/subjects/${sid}`).then(j);
export const getSubjectTopic = (sid, tid) => fetch(`/api/subjects/${sid}/topics/${tid}`).then(j);
export const getSubjectCheat = (sid) => fetch(`/api/subjects/${sid}/cheatsheet`).then(j);
export const getSubjectQuiz = (sid) => fetch(`/api/subjects/${sid}/quiz`).then(j);
export const checkSubjectAnswer = (sid, id, choice) =>
  fetch(`/api/subjects/${sid}/quiz/check`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id, choice }) }).then(j);

// OA practice
export const getOA = () => fetch('/api/oa').then(j);
export const getOAItem = (id) => fetch('/api/oa/' + id).then(j);
