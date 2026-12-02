import React from 'react';

function Row({ name, cells = [], states = {}, pointers = {} }) {
  const byIdx = {};
  Object.entries(pointers || {}).forEach(([label, idx]) => {
    if (idx >= 0) (byIdx[idx] = byIdx[idx] || []).push(label);
  });
  return (
    <div className="arr-block">
      {name && <div className="arr-name">{name}</div>}
      <div className="arr-row">
        {cells.map((v, i) => {
          const st = states[String(i)];
          return (
            <div className="arr-col" key={i}>
              <div className={'cell' + (st ? ' st-' + st : '')}>{String(v)}</div>
              <div className="cell-idx">{i}</div>
              <div className="ptrs">
                {(byIdx[i] || []).map((l) => <span key={l} className="ptr">▲<small>{l}</small></span>)}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default function ArrayView({ frame }) {
  const arrays = frame.arrays || [{ name: '', cells: frame.cells, states: frame.states, pointers: frame.pointers }];
  return <div className="arr-wrap">{arrays.map((a, i) => <Row key={i} {...a} />)}</div>;
}
