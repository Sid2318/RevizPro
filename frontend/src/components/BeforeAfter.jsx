import React, { useEffect, useRef, useState } from 'react';

// Animated architecture story: cross-fades between a "before" and "after"
// topology. Autoplays by toggling phases; also controllable manually.
export default function BeforeAfter({ data }) {
  const [phase, setPhase] = useState('before');
  const [playing, setPlaying] = useState(true);
  const timer = useRef(null);

  useEffect(() => {
    if (!playing) return;
    timer.current = setInterval(() => setPhase((p) => (p === 'before' ? 'after' : 'before')), 2600);
    return () => clearInterval(timer.current);
  }, [playing]);

  const pick = (p) => { setPlaying(false); setPhase(p); };
  const side = data[phase];
  const isAfter = phase === 'after';

  return (
    <div className="ba">
      <div className="ba-head">
        <div className="ba-toggle">
          <button className={'chip ' + (!isAfter ? 'on' : '')} onClick={() => pick('before')}>Before</button>
          <span className="ba-sep">→</span>
          <button className={'chip ' + (isAfter ? 'on' : '')} onClick={() => pick('after')}>After</button>
        </div>
        <button className="btn secondary" onClick={() => setPlaying((v) => !v)}>{playing ? '⏸ Pause' : '▶ Play'}</button>
      </div>

      <div className={'ba-stage ' + (isAfter ? 'is-after' : 'is-before')}>
        <div className="ba-badge">{isAfter ? '✅ AFTER' : '⚠️ BEFORE'} · {side.title}</div>
        <div className="ba-flow" key={phase}>
          {side.nodes.map((n, i) => (
            <React.Fragment key={i}>
              <div className={'ba-node' + (n.hot ? ' hot' : '')} style={{ animationDelay: `${i * 120}ms` }}>
                <span className="ba-ico">{n.icon}</span>
                <span className="ba-lbl">{n.label}</span>
                {n.tag && <span className="ba-tag">{n.tag}</span>}
              </div>
              {i < side.nodes.length - 1 && <div className="ba-arrow" style={{ animationDelay: `${i * 120 + 60}ms` }}>→</div>}
            </React.Fragment>
          ))}
        </div>
        <p className="ba-note" key={phase + '-n'}>{side.note}</p>
      </div>
    </div>
  );
}
