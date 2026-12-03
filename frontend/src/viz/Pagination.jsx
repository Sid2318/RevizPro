import React, { useState } from 'react';

const PAGE = 4;
const START = Array.from({ length: 16 }, (_, i) => 16 - i); // ids 16..1, newest first

export default function Pagination() {
  const [mode, setMode] = useState('offset');
  const [all, setAll] = useState(START);
  const [pages, setPages] = useState([]);   // array of {ids:[]}
  const [nextId, setNextId] = useState(17);

  // flatten everything already shown to detect duplicates / gaps
  const shown = pages.flatMap((p) => p.ids);

  const loadNext = () => {
    let slice;
    if (mode === 'offset') {
      const off = pages.length * PAGE;
      slice = all.slice(off, off + PAGE);
    } else {
      const lastId = shown.length ? shown[shown.length - 1] : Infinity;
      slice = all.filter((id) => id < lastId).slice(0, PAGE);
    }
    if (slice.length) setPages((p) => [...p, { ids: slice }]);
  };

  const insert = () => { setAll((a) => [nextId, ...a]); setNextId((n) => n + 1); };
  const reset = () => { setAll(START); setPages([]); setNextId(17); };
  const switchMode = (m) => { setMode(m); setPages([]); };

  const dupes = new Set();
  const seenOnce = new Set();
  shown.forEach((id) => { if (seenOnce.has(id)) dupes.add(id); else seenOnce.add(id); });

  return (
    <div>
      <div className="btn-row">
        <button className={'chip ' + (mode === 'offset' ? 'on' : '')} onClick={() => switchMode('offset')}>Offset (?page=N)</button>
        <button className={'chip ' + (mode === 'cursor' ? 'on' : '')} onClick={() => switchMode('cursor')}>Cursor (?after=id)</button>
      </div>
      <p className="muted">Load pages of {PAGE}. Then click “New item arrives” and load the next page. Offset pagination re-shows an item (everything shifts down by one); cursor pagination stays stable because it remembers the last id.</p>
      <div className="btn-row">
        <button className="btn" onClick={loadNext}>Load next page →</button>
        <button className="btn danger" onClick={insert}>＋ New item arrives (id {nextId})</button>
        <button className="btn secondary" onClick={reset}>Reset</button>
      </div>
      <div className="pg-pages">
        {pages.map((p, i) => (
          <div key={i} className="pg-page">
            <small className="muted">{mode === 'offset' ? `page=${i + 1}` : i === 0 ? 'first page' : `after=${pages[i - 1].ids[pages[i - 1].ids.length - 1]}`}</small>
            <div className="btn-row">
              {p.ids.map((id) => <span key={id} className={'chip ' + (dupes.has(id) ? 'bad' : 'on')}>#{id}{dupes.has(id) ? ' ↺' : ''}</span>)}
            </div>
          </div>
        ))}
        {!pages.length && <p className="muted">No pages loaded yet.</p>}
      </div>
      {dupes.size > 0
        ? <p className="badc">⚠️ Duplicate delivered: item{dupes.size > 1 ? 's' : ''} {[...dupes].map((d) => '#' + d).join(', ')} appeared on two pages — the client sees it twice.</p>
        : <p className="okc">✅ No duplicates or skips so far.</p>}
    </div>
  );
}
