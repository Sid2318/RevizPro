import React from 'react';

// Render text where `backtick-wrapped` spans become highlighted inline formula chips.
// Plain text (no backticks) is returned unchanged, so it is safe to use everywhere.
export function renderInline(text) {
  if (typeof text !== 'string' || !text.includes('`')) return text;
  return text
    .split('`')
    .map((seg, i) => (i % 2 === 1 ? <code className="f" key={i}>{seg}</code> : seg));
}
