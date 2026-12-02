import React from 'react';

export default function GridView({ frame, visual }) {
  const grid = frame.grid || [];
  const cols = Math.max(0, ...grid.map((r) => r.length));
  const rl = visual.rowLabels, cl = visual.colLabels;
  return (
    <div className="scroll-x">
      <table className="gridv">
        {cl && (
          <thead><tr>{rl && <th />}{Array.from({ length: cols }).map((_, c) => <th key={c}>{cl[c] ?? ''}</th>)}</tr></thead>
        )}
        <tbody>
          {grid.map((row, r) => (
            <tr key={r}>
              {rl && <th>{rl[r] ?? ''}</th>}
              {Array.from({ length: cols }).map((_, c) => {
                const st = (frame.states || {})[`${r},${c}`];
                return <td key={c} className={'gcell' + (st ? ' st-' + st : '')}>{row[c] === undefined || row[c] === null ? '' : String(row[c])}</td>;
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
