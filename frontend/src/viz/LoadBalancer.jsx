import React, { useState, useRef } from 'react';

const ALGOS = { rr: 'Round robin', lc: 'Least connections', hash: 'IP hash' };
const IPS = ['10.0.0.1', '10.0.0.2', '10.0.0.3', '10.0.0.4', '10.0.0.5'];

export default function LoadBalancer() {
  const [algo, setAlgo] = useState('rr');
  const [servers, setServers] = useState([{ up: true, load: 0, total: 0 }, { up: true, load: 0, total: 0 }, { up: true, load: 0, total: 0 }]);
  const rr = useRef(0);
  const [last, setLast] = useState(null);

  const send = () => {
    const alive = servers.map((s, i) => (s.up ? i : -1)).filter((i) => i >= 0);
    if (!alive.length) return setLast('❌ All servers down!');
    const ip = IPS[Math.floor(Math.random() * IPS.length)];
    let pick;
    if (algo === 'rr') { pick = alive[rr.current % alive.length]; rr.current++; }
    else if (algo === 'lc') pick = alive.reduce((a, b) => (servers[b].load < servers[a].load ? b : a));
    else pick = alive[IPS.indexOf(ip) % alive.length];
    setServers((ss) => ss.map((s, i) => (i === pick ? { ...s, load: s.load + 1, total: s.total + 1 } : s)));
    setLast(`Request from ${ip} → Server ${pick + 1}`);
    // request finishes after a random time (simulates uneven work)
    setTimeout(() => setServers((ss) => ss.map((s, i) => (i === pick ? { ...s, load: Math.max(0, s.load - 1) } : s))), 800 + Math.random() * 2500);
  };
  const toggle = (i) => setServers((ss) => ss.map((s, k) => (k === i ? { ...s, up: !s.up, load: 0 } : s)));
  const burst = () => { for (let i = 0; i < 10; i++) setTimeout(send, i * 120); };
  const max = Math.max(1, ...servers.map((s) => s.total));

  return (
    <div>
      <div className="btn-row">
        {Object.entries(ALGOS).map(([k, v]) => <button key={k} className={'chip ' + (algo === k ? 'on' : '')} onClick={() => setAlgo(k)}>{v}</button>)}
      </div>
      <div className="btn-row">
        <button className="btn" onClick={send}>Send request</button>
        <button className="btn secondary" onClick={burst}>Send 10</button>
        <button className="btn secondary" onClick={() => setServers((ss) => ss.map((s) => ({ ...s, load: 0, total: 0 })))}>Reset</button>
      </div>
      <p className="muted">{last || 'Click "Send request". Click a server to crash/revive it.'}</p>
      <div className="lb">
        <div className="node client">👥 Clients</div>
        <div className="flow-arrow">→</div>
        <div className="node lbnode">⚖️ LB<br /><small>{ALGOS[algo]}</small></div>
        <div className="flow-arrow">→</div>
        <div className="servers">
          {servers.map((s, i) => (
            <div key={i} className={'server ' + (s.up ? '' : 'down')} onClick={() => toggle(i)} title="Click to toggle">
              <div>{s.up ? '🖥️' : '💀'} Server {i + 1}</div>
              <div className="bar"><div style={{ width: `${(s.total / max) * 100}%` }} /></div>
              <small>{s.total} handled · {s.load} active</small>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
