import React, { useState } from 'react';

// A single request fanned across services. Each span has a start offset and a
// duration (ms); one run randomises durations so a different span becomes the
// bottleneck each time.
const SPANS = [
  { name: 'gateway', base: 6, jitter: 4, after: null },
  { name: 'auth', base: 12, jitter: 8, after: 'gateway' },
  { name: 'orders', base: 20, jitter: 15, after: 'auth' },
  { name: 'db query', base: 30, jitter: 90, after: 'orders' },
  { name: 'payments', base: 25, jitter: 20, after: 'orders' },
];
const COLORS = ['#6366f1', '#0ea5e9', '#10b981', '#f59e0b', '#ec4899'];

function build() {
  const spans = {}; const out = [];
  for (const s of SPANS) {
    const dur = Math.round(s.base + Math.random() * s.jitter);
    const start = s.after ? spans[s.after].start + Math.round(spans[s.after].dur * 0.3) : 0;
    spans[s.name] = { ...s, start, dur };
    out.push(spans[s.name]);
  }
  return out;
}

export default function Trace() {
  const [spans, setSpans] = useState(build);
  const end = Math.max(...spans.map((s) => s.start + s.dur));
  const slow = spans.reduce((a, b) => (b.dur > a.dur ? b : a));

  return (
    <div>
      <div className="btn-row">
        <button className="btn" onClick={() => setSpans(build())}>▶ Trace a new request</button>
      </div>
      <p className="muted">Each bar is a span — one service's slice of the request. The waterfall shows what ran when; the red bar is the bottleneck.</p>
      <div>
        {spans.map((s, i) => (
          <div className="tl-row" key={s.name}>
            <span className="tl-label">{s.name}</span>
            <div className="tl-track">
              <div
                className="tl-bar"
                style={{ left: `${(s.start / end) * 100}%`, width: `${(s.dur / end) * 100}%`, background: s.name === slow.name ? '#ef4444' : COLORS[i % COLORS.length] }}
              >{s.dur}ms</div>
            </div>
          </div>
        ))}
        <div className="tl-row"><span className="tl-label" /><div className="tl-axis"><span style={{ left: '0%' }}>0</span><span style={{ left: '50%' }}>{Math.round(end / 2)}ms</span><span style={{ left: '100%' }}>{end}ms</span></div></div>
      </div>
      <div className="stats">
        <div className="stat"><span>Total latency</span><b>{end} ms</b></div>
        <div className="stat"><span>Bottleneck span</span><b>{slow.name}</b></div>
        <div className="stat"><span>Bottleneck share</span><b>{Math.round((slow.dur / end) * 100)}%</b></div>
      </div>
      <p className="okc">Without tracing you only see “the request was slow.” The waterfall points straight at <b>{slow.name}</b> as where to optimise.</p>
    </div>
  );
}
