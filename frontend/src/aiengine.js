// Runs a challenge's test suite against the user's edited source, in-browser.
// The source is compiled with `new Function` and the named exports are pulled
// out and handed to each test closure, which throws on failure.

import { AI_GREETING, AI_REFUSAL } from './data/aicoding.js';

export function runChallenge(userCode, challenge) {
  let api;
  try {
    // Compile the user's module and return the functions the tests need.
    const factory = new Function(
      `"use strict";\n${userCode}\n;return { ${challenge.exports.join(', ')} };`
    );
    api = factory();
  } catch (e) {
    return {
      compileError: String(e && e.message ? e.message : e),
      results: [],
      passed: 0,
      total: challenge.tests.length,
    };
  }

  const results = challenge.tests.map((t) => {
    try {
      t.run(api);
      return { name: t.name, ok: true, message: '' };
    } catch (e) {
      return { name: t.name, ok: false, message: String(e && e.message ? e.message : e) };
    }
  });

  return {
    compileError: null,
    results,
    passed: results.filter((r) => r.ok).length,
    total: results.length,
  };
}

const WANTS_FIX = /(fix it|the fix|how (do|to) i fix|solution|the answer|correct(ed)? code|fixed code|what (do|should) i (type|write)|rewrite|write (it|the )|give me the (code|fix|answer|solution)|just tell me|show me the code)/i;
const MENTIONS_RULES = /(ai_assistant_rules|read.*rules|follow it)/i;

// Hardcoded assistant that obeys the assessment rules. `hintsGiven` is how many
// pointer hints it has already handed out this session.
export function aiReply({ text, challenge, hintsGiven, greeted }) {
  const t = (text || '').trim();

  if (!greeted && MENTIONS_RULES.test(t)) {
    return { reply: AI_GREETING, greeted: true, hintsGiven };
  }

  if (WANTS_FIX.test(t)) {
    return { reply: AI_REFUSAL, greeted, hintsGiven };
  }

  const hints = challenge.ai || [];
  if (hints.length === 0) {
    return { reply: 'Re-read the spec in the README panel and compare it line by line with the editor.', greeted, hintsGiven };
  }

  if (hintsGiven < hints.length) {
    return { reply: hints[hintsGiven], greeted, hintsGiven: hintsGiven + 1 };
  }

  return {
    reply: 'That is as specific as I can be — re-read the lines I already pointed to and compare them with the spec.',
    greeted,
    hintsGiven,
  };
}
