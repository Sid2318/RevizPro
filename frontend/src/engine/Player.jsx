import React, { useEffect, useMemo, useRef, useState } from 'react';
import CodePanel from './CodePanel.jsx';
import ArrayView from './ArrayView.jsx';
import GridView from './GridView.jsx';
import DiagramView from './DiagramView.jsx';
import SequenceView from './SequenceView.jsx';
import TimelineView from './TimelineView.jsx';
import TableView from './TableView.jsx';

// Fill in values omitted from a frame by copying them from the previous frame.
function resolve(frames) {
  let cells, arrays, grid, tables;
  return frames.map((f) => {
    if ('arrays' in f) { arrays = f.arrays; cells = undefined; }
    else if ('cells' in f) { cells = f.cells; arrays = undefined; }
    if ('grid' in f) grid = f.grid;
    if ('tables' in f) tables = f.tables;
    return { ...f, cells, arrays: 'cells' in f ? undefined : arrays, grid, tables };
  });
}

function Lists({ lists }) {
  if (!lists || !lists.length) return null;
  return (
    <div className="lists">
      {lists.map((l, i) => (
        <div key={i} className={'dslist ' + (l.kind || 'list')}>
          <div className="dsname">{l.name}</div>
          <div className="dsitems">
            {(l.kind === 'stack' ? [...l.items].reverse() : l.items).map((it, k) => <span key={k} className="dsitem">{String(it)}</span>)}
            {l.items.length === 0 && <span className="dsempty">empty</span>}
          </div>
        </div>
      ))}
    </div>
  );
}

export default function Player({ visual }) {
  const frames = useMemo(() => resolve(visual.frames), [visual]);
  const [i, setI] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const last = frames.length - 1;
  const timer = useRef(null);

  useEffect(() => { setI(0); setPlaying(false); }, [visual]);

  useEffect(() => {
    if (!playing) return undefined;
    timer.current = setTimeout(() => {
      if (i >= last) setPlaying(false); else setI(i + 1);
    }, 1300 / speed);
    return () => clearTimeout(timer.current);
  }, [playing, i, speed, last]);

  const f = frames[Math.min(i, last)];
  const active = f.line === undefined ? [] : Array.isArray(f.line) ? f.line : [f.line];
  const hasCode = !!(visual.code && visual.code.lines);
  const vars = f.vars ? Object.entries(f.vars) : [];

  let stage;
  switch (visual.kind) {
    case 'array': stage = <ArrayView frame={f} />; break;
    case 'grid': stage = <GridView frame={f} visual={visual} />; break;
    case 'diagram': stage = <DiagramView frame={f} visual={visual} />; break;
    case 'sequence': stage = <SequenceView frame={f} visual={visual} />; break;
    case 'timeline': stage = <TimelineView frame={f} visual={visual} />; break;
    case 'table': stage = <TableView frame={f} />; break;
    default: stage = null;
  }

  const go = (n) => { setPlaying(false); setI(Math.max(0, Math.min(last, n))); };

  return (
    <div className="player">
      <div className="player-head">
        <b>{visual.title}</b>
        <span className="muted">step {i + 1} / {frames.length}</span>
      </div>
      <div className={'player-body' + (hasCode ? ' with-code' : '')}>
        <div className="stage-col">
          {stage && <div className="stage" key={visual.kind}>{stage}</div>}
          <Lists lists={f.lists} />
          {vars.length > 0 && (
            <div className="vars">{vars.map(([k, v]) => <span key={k} className="var"><i>{k}</i> = <b>{typeof v === 'object' ? JSON.stringify(v) : String(v)}</b></span>)}</div>
          )}
          {f.out !== undefined && f.out !== '' && <pre className="out">{String(f.out)}</pre>}
        </div>
        {hasCode && <CodePanel lines={visual.code.lines} active={active} lang={visual.code.lang} />}
      </div>
      <div className="note" key={i}>{f.note}</div>
      <div className="controls">
        <button className="ctl" onClick={() => go(0)} title="Restart">⏮</button>
        <button className="ctl" onClick={() => go(i - 1)} disabled={i === 0} title="Previous">◀</button>
        <button className="ctl main" onClick={() => { if (i >= last) { setI(0); setPlaying(true); } else setPlaying(!playing); }}>{playing ? '⏸ Pause' : i >= last ? '↻ Replay' : '▶ Play'}</button>
        <button className="ctl" onClick={() => go(i + 1)} disabled={i === last} title="Next">▶</button>
        <input className="scrub" type="range" min="0" max={last} value={i} onChange={(e) => go(+e.target.value)} />
        <select className="speed" value={speed} onChange={(e) => setSpeed(+e.target.value)}>
          <option value="0.5">0.5x</option><option value="1">1x</option><option value="2">2x</option><option value="4">4x</option>
        </select>
      </div>
    </div>
  );
}
