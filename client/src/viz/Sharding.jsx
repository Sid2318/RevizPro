import React, { useState } from 'react';
import { hashStr } from '../hash.js';

export default function Sharding() {
  const [n, setN] = useState(3);
  const [mode, setMode] = useState('hash');
  const [users, setUsers] = useState(['alice', 'bob', 'carol', 'dave', 'erin', 'frank', 'grace', 'heidi']);
  const [name, setName] = useState('');

  const shardOf = (u) => (mode === 'hash' ? hashStr(u) % n : Math.min(n - 1, Math.floor(((u.toLowerCase().charCodeAt(0) - 97) / 26) * n)));
  const shards = Array.from({ length: n }, () => []);
  users.forEach((u) => shards[Math.max(0, shardOf(u))].push(u));

  const add = () => { const v = name.trim(); if (v && !users.includes(v)) setUsers([...users, v]); setName(''); };

  return (
    <div>
      <div className="btn-row">
        <button className={'chip ' + (mode === 'hash' ? 'on' : '')} onClick={() => setMode('hash')}>Hash(user) % N</button>
        <button className={'chip ' + (mode === 'range' ? 'on' : '')} onClick={() => setMode('range')}>Range by first letter</button>
      </div>
      <label className="slider"><span>Number of shards: <b>{n}</b></span>
        <input type="range" min="1" max="6" value={n} onChange={(e) => setN(+e.target.value)} /></label>
      <div className="btn-row">
        <input className="input" value={name} placeholder="add a user…" onChange={(e) => setName(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && add()} />
        <button className="btn" onClick={add}>Add user</button>
        <button className="btn secondary" onClick={() => setUsers(users.concat(Array.from({ length: 10 }, (_, i) => 'anna' + (users.length + i))))}>+10 "a…" users</button>
      </div>
      <p className="muted">Try range mode and add many "a…" users to see a <b>hot shard</b>. Change the shard count in hash mode to see how many users move.</p>
      <div className="shards">
        {shards.map((s, i) => (
          <div className="shard" key={i}>
            <b>🗄️ Shard {i}</b> <small>({s.length})</small>
            <div className="bar"><div style={{ width: `${(s.length / Math.max(1, users.length)) * 100}%` }} /></div>
            <div className="chips">{s.map((u) => <span className="tag" key={u}>{u}</span>)}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
