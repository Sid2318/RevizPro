import React, { useEffect, useRef, useState } from 'react';

const THRESHOLD = 3, COOLDOWN = 4000;

export default function Circuit() {
  const [state, setState] = useState('CLOSED'); // CLOSED | OPEN | HALF
  const [fails, setFails] = useState(0);
  const [healthy, setHealthy] = useState(true);
  const [log, setLog] = useState([]);
  const timer = useRef(null);
  const add = (m, ok) => setLog((l) => [{ m, ok }, ...l].slice(0, 7));

  useEffect(() => () => clearTimeout(timer.current), []);

  const call = () => {
    if (state === 'OPEN') return add('⚡ Circuit OPEN → failed fast, served fallback (no call to service)', null);
    if (healthy) {
      add(state === 'HALF' ? '✅ Test call succeeded → circuit CLOSED' : '✅ 200 OK from service', true);
      setFails(0); setState('CLOSED');
    } else {
      const f = fails + 1;
      add(`❌ Service failed (${f}/${THRESHOLD})`, false);
      if (state === 'HALF' || f >= THRESHOLD) {
        setState('OPEN'); setFails(0); add('🔌 Circuit OPENED. Cooling down 4 s…', null);
        clearTimeout(timer.current);
        timer.current = setTimeout(() => { setState('HALF'); add('🟡 Cooldown over → HALF-OPEN: next call is a test', null); }, COOLDOWN);
      } else setFails(f);
    }
  };

  return (
    <div>
      <div className="breaker">
        {['CLOSED', 'OPEN', 'HALF'].map((s) => <div key={s} className={'bstate ' + s.toLowerCase() + (state === s ? ' on' : '')}>{s === 'HALF' ? 'HALF-OPEN' : s}</div>)}
      </div>
      <p className="muted">Downstream service is currently: <b>{healthy ? '🟢 healthy' : '🔴 broken'}</b> · Failures: {fails}/{THRESHOLD}</p>
      <div className="btn-row">
        <button className="btn" onClick={call}>Call service</button>
        <button className={'btn ' + (healthy ? 'danger' : 'secondary')} onClick={() => setHealthy(!healthy)}>{healthy ? 'Break the service' : 'Fix the service'}</button>
      </div>
      <p className="muted">Try: break the service, call it 3 times, watch the circuit open, fix it, wait for half-open, call again.</p>
      <ul className="log">{log.map((e, i) => <li key={i} className={e.ok === true ? 'okc' : e.ok === false ? 'badc' : ''}>{e.m}</li>)}</ul>
    </div>
  );
}
