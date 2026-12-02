import React, { useEffect, useRef, useState } from 'react';

// Simulates 20 seconds of time. A server event happens at ~6s, ~11s and ~16s.
const EVENTS = [6, 11, 16];
const T_MAX = 20;

function simulate(mode) {
  let requests = 0, empty = 0; const delays = [];
  if (mode === 'poll') {
    // client polls every 5 s
    for (let t = 0; t <= T_MAX; t += 5) requests++;
    EVENTS.forEach((e) => { const next = Math.ceil(e / 5) * 5; delays.push(next - e); });
    empty = requests - EVENTS.length;
  } else if (mode === 'long') {
    // one open request per event + re-request, instant delivery
    requests = EVENTS.length + 1; delays.push(...EVENTS.map(() => 0.1)); empty = 0;
  } else {
    requests = 1; delays.push(...EVENTS.map(() => 0.05)); empty = 0; // single connection
  }
  const avg = delays.reduce((a, b) => a + b, 0) / delays.length;
  return { requests, empty: Math.max(0, empty), avg };
}

const LABEL = { poll: 'Short polling (every 5 s)', long: 'Long polling', ws: 'WebSocket / SSE' };

export default function Realtime() {
  const [mode, setMode] = useState('poll');
  const [t, setT] = useState(0);
  const [running, setRunning] = useState(false);
  const timer = useRef(null);

  useEffect(() => {
    if (!running) return;
    timer.current = setInterval(() => setT((x) => { if (x >= T_MAX) { setRunning(false); return x; } return +(x + 0.25).toFixed(2); }), 125);
    return () => clearInterval(timer.current);
  }, [running]);

  const start = () => { setT(0); setRunning(true); };
  const r = simulate(mode);
  const pct = (x) => `${(x / T_MAX) * 100}%`;

  return (
    <div>
      <div className="btn-row">
        {Object.entries(LABEL).map(([k, v]) => <button key={k} className={'chip ' + (mode === k ? 'on' : '')} onClick={() => { setMode(k); setT(0); setRunning(false); }}>{v}</button>)}
        <button className="btn" onClick={start}>▶ Run 20 s simulation</button>
      </div>
      <div className="timeline">
        <div className="tl-line" />
        {mode === 'poll' && [0, 5, 10, 15, 20].map((x) => <div key={x} className={'tl-req ' + (t >= x ? 'seen' : '')} style={{ left: pct(x) }} title="client request" />)}
        {EVENTS.map((e) => <div key={e} className={'tl-event ' + (t >= e ? 'seen' : '')} style={{ left: pct(e) }} title="server event">⚡</div>)}
        <div className="tl-cursor" style={{ left: pct(t) }} />
      </div>
      <p className="muted">⚡ = new data on the server. Blue ticks = client requests (short polling only). Time: {t.toFixed(1)} s</p>
      <div className="stats">
        <div className="stat"><span>HTTP requests / 20 s</span><b>{r.requests}</b></div>
        <div className="stat"><span>Empty responses</span><b>{r.empty}</b></div>
        <div className="stat"><span>Avg delay to see update</span><b>{r.avg.toFixed(1)} s</b></div>
      </div>
    </div>
  );
}
