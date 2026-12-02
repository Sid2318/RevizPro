import React from 'react';

const CH = 7; // approx px per char

function size(n) {
  if (n.shape === 'box' || n.sub) {
    const lines = [n.label, ...(n.sub || [])];
    const maxc = Math.max(...lines.map((l) => String(l).length));
    const w = Math.max(n.w || 80, maxc * CH + 22);
    const h = n.sub ? Math.max(n.h || 38, 24 + n.sub.length * 16 + 12) : (n.h || 38);
    return { w, h, box: true };
  }
  return { w: 44, h: 44, box: false, r: 22 };
}

// point on node border in direction (dx, dy) from its centre
function border(sz, dx, dy) {
  const len = Math.hypot(dx, dy) || 1;
  const ux = dx / len, uy = dy / len;
  if (!sz.box) return { x: ux * sz.r, y: uy * sz.r };
  const t = Math.min(sz.w / 2 / (Math.abs(ux) || 1e-9), sz.h / 2 / (Math.abs(uy) || 1e-9));
  return { x: ux * t, y: uy * t };
}

export default function DiagramView({ frame, visual }) {
  const d = visual.diagram;
  const [W, H] = d.viewBox || [640, 360];
  const nodes = Object.fromEntries(d.nodes.map((n) => [n.id, { ...n, sz: size(n) }]));
  const es = frame.edgeStates || {};
  const ns = frame.states || {};
  const lb = frame.labels || {};

  return (
    <svg className="diagram" viewBox={`0 0 ${W} ${H}`} role="img">
      <defs>
        <marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#64748b" /></marker>
        <marker id="ah-on" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#fbbf24" /></marker>
      </defs>
      {(d.edges || []).map((e, i) => {
        const a = nodes[e.from], b = nodes[e.to];
        if (!a || !b) return null;
        const st = es[`${e.from}-${e.to}`] || es[`${e.to}-${e.from}`];
        const dx = b.x - a.x, dy = b.y - a.y;
        const p1 = border(a.sz, dx, dy), p2 = border(b.sz, -dx, -dy);
        const x1 = a.x + p1.x, y1 = a.y + p1.y, x2 = b.x + p2.x, y2 = b.y + p2.y;
        return (
          <g key={i} className={'edge' + (st ? ' st-' + st : '')}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} strokeDasharray={e.dashed ? '5 4' : undefined}
              markerEnd={e.directed ? (st ? 'url(#ah-on)' : 'url(#ah)') : undefined} />
            {e.label !== undefined && e.label !== '' && (
              <text x={(x1 + x2) / 2} y={(y1 + y2) / 2 - 5} className="elabel" textAnchor="middle">{String(e.label)}</text>
            )}
          </g>
        );
      })}
      {d.nodes.map((n) => {
        const { sz } = nodes[n.id];
        const st = ns[n.id];
        const cls = 'dnode' + (st ? ' st-' + st : '');
        return (
          <g key={n.id} className={cls} transform={`translate(${n.x},${n.y})`}>
            {sz.box ? (
              <rect x={-sz.w / 2} y={-sz.h / 2} width={sz.w} height={sz.h} rx="8" />
            ) : <circle r={sz.r} />}
            {n.sub ? (
              <>
                <text y={-sz.h / 2 + 17} textAnchor="middle" className="ntitle">{n.label}</text>
                <line x1={-sz.w / 2} x2={sz.w / 2} y1={-sz.h / 2 + 24} y2={-sz.h / 2 + 24} className="ndiv" />
                {n.sub.map((s, i) => <text key={i} y={-sz.h / 2 + 40 + i * 16} textAnchor="middle" className="nsub">{s}</text>)}
              </>
            ) : <text y="5" textAnchor="middle" className="ntitle">{n.label}</text>}
            {lb[n.id] !== undefined && <text y={-(sz.h / 2) - 7} textAnchor="middle" className="nlabel">{String(lb[n.id])}</text>}
          </g>
        );
      })}
    </svg>
  );
}
