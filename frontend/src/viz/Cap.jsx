import React, { useState } from 'react';

export default function Cap() {
  const [partitioned, setPartitioned] = useState(false);
  const [mode, setMode] = useState('CP');
  const [a, setA] = useState(1);
  const [b, setB] = useState(1);
  const [msg, setMsg] = useState('Write a new value on Node A, then read from Node B.');

  const write = () => {
    const v = a + 1;
    if (!partitioned) { setA(v); setB(v); return setMsg(`✅ Write replicated to both nodes (v${v}).`); }
    if (mode === 'CP') return setMsg('⛔ CP: network is split, so the write is REJECTED to keep data consistent. (Not available)');
    setA(v); setMsg(`⚠️ AP: write accepted on A only (v${v}). B is now stale until the network heals.`);
  };
  const read = () => {
    if (!partitioned) return setMsg(`✅ Read from B → v${b} (consistent).`);
    if (mode === 'CP') return setMsg('⛔ CP: B cannot confirm it is up to date, so the read is REJECTED.');
    setMsg(b === a ? `Read from B → v${b}.` : `⚠️ AP: Read from B → v${b}, but A has v${a}. STALE read!`);
  };
  const heal = () => { setPartitioned(false); setB(a); setMsg('🔗 Network healed. Nodes synced (eventual consistency).'); };

  return (
    <div>
      <div className="btn-row">
        <button className={'chip ' + (mode === 'CP' ? 'on' : '')} onClick={() => setMode('CP')}>CP (consistency)</button>
        <button className={'chip ' + (mode === 'AP' ? 'on' : '')} onClick={() => setMode('AP')}>AP (availability)</button>
      </div>
      <div className="cap">
        <div className="node">🗄️ Node A<br /><b>v{a}</b></div>
        <div className={'link ' + (partitioned ? 'cut' : '')}>{partitioned ? '✂️ partition' : '⟷ replication'}</div>
        <div className="node">🗄️ Node B<br /><b>v{b}</b></div>
      </div>
      <div className="btn-row">
        <button className="btn" onClick={write}>Write to A</button>
        <button className="btn" onClick={read}>Read from B</button>
        {!partitioned ? <button className="btn danger" onClick={() => { setPartitioned(true); setMsg('💥 Network partition! A and B cannot talk.'); }}>Cut network</button>
          : <button className="btn secondary" onClick={heal}>Heal network</button>}
      </div>
      <div className="callout">{msg}</div>
    </div>
  );
}
