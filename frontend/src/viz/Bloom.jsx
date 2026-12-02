import React, { useState } from 'react';
import { hashStr } from '../hash.js';

const M = 32, K = 3;
const bitsFor = (w) => Array.from({ length: K }, (_, i) => hashStr(i + ':' + w.toLowerCase()) % M);

export default function Bloom() {
  const [added, setAdded] = useState([]);
  const [bits, setBits] = useState(Array(M).fill(0));
  const [word, setWord] = useState('');
  const [result, setResult] = useState(null);

  const add = () => {
    const w = word.trim(); if (!w) return;
    const b = [...bits]; bitsFor(w).forEach((i) => (b[i] = 1));
    setBits(b); if (!added.includes(w)) setAdded([...added, w]);
    setResult({ w, msg: `Added "${w}": set bits ${bitsFor(w).join(', ')}.`, kind: 'info' }); setWord('');
  };
  const check = () => {
    const w = word.trim(); if (!w) return;
    const idx = bitsFor(w); const all = idx.every((i) => bits[i]);
    const really = added.map((x) => x.toLowerCase()).includes(w.toLowerCase());
    let msg, kind;
    if (!all) { msg = `"${w}": bit ${idx.find((i) => !bits[i])} is 0 → DEFINITELY NOT present.`; kind = 'ok'; }
    else if (really) { msg = `"${w}": all bits are 1 → probably present (and it really is).`; kind = 'ok'; }
    else { msg = `"${w}": all bits happen to be 1 → says "maybe present", but it was never added. FALSE POSITIVE!`; kind = 'bad'; }
    setResult({ w, msg, kind });
  };
  const hi = result ? bitsFor(result.w) : [];

  return (
    <div>
      <p className="muted">{M}-bit array, {K} hash functions. Add words, then check words you did and did not add. Add many words to provoke a false positive.</p>
      <div className="bits">{bits.map((b, i) => <div key={i} className={'bit ' + (b ? 'on ' : '') + (hi.includes(i) ? 'hi' : '')}>{b}</div>)}</div>
      <div className="btn-row">
        <input className="input" value={word} placeholder="type a word" onChange={(e) => setWord(e.target.value)} />
        <button className="btn" onClick={add}>Add</button>
        <button className="btn secondary" onClick={check}>Check</button>
        <button className="btn secondary" onClick={() => { setBits(Array(M).fill(0)); setAdded([]); setResult(null); }}>Reset</button>
      </div>
      {result && <div className={'callout ' + (result.kind === 'bad' ? 'bad' : result.kind === 'ok' ? 'ok' : '')}>{result.msg}</div>}
      <p className="muted">Added: {added.join(', ') || 'nothing yet'}</p>
    </div>
  );
}
