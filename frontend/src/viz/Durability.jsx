import React, { useState } from 'react';

// Two ways object storage keeps your blob alive across disk failures.
const MODES = {
  replica: { label: '3× Replication', disks: 3, needed: 1, overhead: '3.0×', kind: (i) => 'copy ' + (i + 1) },
  erasure: { label: 'Erasure coding 4+2', disks: 6, needed: 4, overhead: '1.5×', kind: (i) => (i < 4 ? 'data ' + (i + 1) : 'parity ' + (i - 3)) },
};

export default function Durability() {
  const [mode, setMode] = useState('replica');
  const [dead, setDead] = useState({});
  const m = MODES[mode];

  const alive = Array.from({ length: m.disks }).filter((_, i) => !dead[i]).length;
  const safe = alive >= m.needed;

  const toggle = (i) => setDead((d) => ({ ...d, [i]: !d[i] }));
  const pick = (k) => { setMode(k); setDead({}); };

  return (
    <div>
      <div className="btn-row">
        {Object.entries(MODES).map(([k, v]) => <button key={k} className={'chip ' + (mode === k ? 'on' : '')} onClick={() => pick(k)}>{v.label}</button>)}
      </div>
      <p className="muted">The object is spread across {m.disks} disks; you need any {m.needed} to recover it. Click a disk to fail it and watch durability.</p>
      <div className="servers">
        {Array.from({ length: m.disks }).map((_, i) => (
          <div key={i} className={'server ' + (dead[i] ? 'down' : '')} onClick={() => toggle(i)} title="Click to fail / restore">
            <div>{dead[i] ? '💀' : '💽'} Disk {i + 1}</div>
            <small>{m.kind(i)}</small>
          </div>
        ))}
      </div>
      <div className="stats">
        <div className="stat"><span>Disks alive</span><b>{alive}/{m.disks}</b></div>
        <div className="stat"><span>Needed to recover</span><b>{m.needed}</b></div>
        <div className="stat"><span>Storage overhead</span><b>{m.overhead}</b></div>
      </div>
      <p className={safe ? 'okc' : 'badc'}>
        {safe
          ? `✅ Object still recoverable — survives up to ${m.disks - m.needed} more failure${m.disks - m.needed === 1 ? '' : 's'}.`
          : '❌ Data lost — too many disks failed to reconstruct the object.'}
      </p>
      <p className="muted">Replication is simple but costs 3× space; erasure coding tolerates the same two failures for only 1.5× — the trade-off big object stores make.</p>
    </div>
  );
}
