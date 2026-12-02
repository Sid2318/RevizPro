import React from 'react';

const ROW = 46, TOP = 70;

export default function SequenceView({ frame, visual }) {
  const actors = visual.actors, msgs = visual.messages;
  const W = Math.max(520, actors.length * 190);
  const H = TOP + msgs.length * ROW + 30;
  const x = (a) => (W / actors.length) * (actors.indexOf(a) + 0.5);
  const step = frame.step || 0;
  const st = frame.states || {};

  return (
    <div className="scroll-x">
      <svg className="seq" viewBox={`0 0 ${W} ${H}`} style={{ minWidth: Math.min(W, 520) }}>
        <defs>
          <marker id="sah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#94a3b8" /></marker>
          <marker id="sah-on" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#fbbf24" /></marker>
        </defs>
        {actors.map((a) => (
          <g key={a}>
            <rect x={x(a) - 62} y="8" width="124" height="30" rx="8" className="actor" />
            <text x={x(a)} y="28" textAnchor="middle" className="actor-t">{a}</text>
            {st[a] && <text x={x(a)} y="54" textAnchor="middle" className="actor-state">{st[a]}</text>}
            <line x1={x(a)} x2={x(a)} y1="60" y2={H - 10} className="life" />
          </g>
        ))}
        {msgs.map((m, i) => {
          const shown = i < step, cur = i === step - 1;
          const y = TOP + 16 + i * ROW;
          const self = m.from === m.to;
          const x1 = x(m.from), x2 = x(m.to);
          const cls = 'smsg' + (shown ? ' shown' : '') + (cur ? ' cur' : '') + (m.dashed ? ' dashed' : '');
          const mk = cur ? 'url(#sah-on)' : 'url(#sah)';
          return (
            <g key={i} className={cls}>
              {self ? (
                <path d={`M${x1} ${y - 8} h38 v22 h-38`} fill="none" markerEnd={mk} />
              ) : (
                <line x1={x1} y1={y} x2={x2} y2={y} markerEnd={mk} />
              )}
              <text x={self ? x1 + 46 : (x1 + x2) / 2} y={self ? y + 4 : y - 7} textAnchor={self ? 'start' : 'middle'}>{m.label}</text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
