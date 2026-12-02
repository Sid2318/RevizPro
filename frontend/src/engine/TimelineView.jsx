import React from 'react';

const COLORS = ['#6366f1', '#22c55e', '#f59e0b', '#ec4899', '#06b6d4', '#a855f7', '#ef4444', '#84cc16'];

export default function TimelineView({ frame, visual }) {
  const t = frame.time ?? 0;
  const max = visual.maxTime || Math.max(1, ...visual.bars.map((b) => b.end));
  const step = max <= 30 ? 1 : max <= 60 ? 5 : 10;
  const ticks = [];
  for (let i = 0; i <= max; i += step) ticks.push(i);
  const pct = (v) => `${(v / max) * 100}%`;

  return (
    <div className="scroll-x">
      <div className="tl" style={{ minWidth: Math.min(640, Math.max(360, max * 28)) }}>
        {visual.rows.map((row) => (
          <div className="tl-row" key={row}>
            <div className="tl-label">{row}</div>
            <div className="tl-track">
              {visual.bars.filter((b) => b.row === row && t > b.start).map((b, i) => {
                const end = Math.min(b.end, t);
                return (
                  <div key={i} className="tl-bar" style={{ left: pct(b.start), width: pct(end - b.start), background: COLORS[(b.color ?? 0) % 8] }} title={`${b.label}: ${b.start}-${b.end}`}>
                    <span>{b.label}</span>
                  </div>
                );
              })}
              <div className="tl-now" style={{ left: pct(Math.min(t, max)) }} />
            </div>
          </div>
        ))}
        <div className="tl-row">
          <div className="tl-label" />
          <div className="tl-axis">
            {ticks.map((k) => <span key={k} style={{ left: pct(k) }}>{k}</span>)}
          </div>
        </div>
      </div>
    </div>
  );
}
