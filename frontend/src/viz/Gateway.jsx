import React, { useState } from 'react';

const ROUTES = [
  { path: '/auth/login', svc: '🔑 Auth service', protected: false },
  { path: '/orders/42', svc: '📦 Orders service', protected: true },
  { path: '/payments', svc: '💳 Payments service', protected: true },
  { path: '/catalog/search', svc: '🔎 Catalog service', protected: false },
];

export default function Gateway() {
  const [loggedIn, setLoggedIn] = useState(false);
  const [sel, setSel] = useState(null);
  const [log, setLog] = useState([]);

  const send = (r) => {
    setSel(r.path);
    const steps = [];
    steps.push({ ok: true, m: `Gateway received ${r.path}` });
    if (r.protected && !loggedIn) {
      steps.push({ ok: false, m: '🔒 AuthN failed → 401 Unauthorized (never reaches the service)' });
      setLog(steps); return;
    }
    if (r.protected) steps.push({ ok: true, m: '🔑 AuthN: valid token' });
    steps.push({ ok: true, m: '⏱️ Rate limit: under quota' });
    steps.push({ ok: true, m: `➡️ Routed to ${r.svc} → 200 OK` });
    setLog(steps);
  };

  return (
    <div>
      <div className="btn-row">
        <button className={'btn ' + (loggedIn ? 'secondary' : 'danger')} onClick={() => setLoggedIn((v) => !v)}>
          {loggedIn ? '🔓 Logged in (click to log out)' : '🔒 Logged out (click to log in)'}
        </button>
      </div>
      <p className="muted">Every request enters through one gateway, which handles auth, rate limiting and logging before routing to the right microservice.</p>
      <div className="lb">
        <div className="node client">👥 Clients</div>
        <div className="flow-arrow">→</div>
        <div className="node lbnode">🚪 API Gateway<br /><small>authN · rate limit · routing</small></div>
        <div className="flow-arrow">→</div>
        <div className="servers">
          {ROUTES.map((r) => (
            <div key={r.path} className={'server ' + (sel === r.path ? '' : 'down')} onClick={() => send(r)} title="Send this request">
              <div>{r.svc}</div>
              <small>{r.path} {r.protected ? '· 🔒' : '· public'}</small>
            </div>
          ))}
        </div>
      </div>
      <ul className="log">{log.map((e, i) => <li key={i} className={e.ok ? 'okc' : 'badc'}>{e.m}</li>)}</ul>
    </div>
  );
}
