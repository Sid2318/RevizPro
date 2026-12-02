import React, { useEffect, useRef, useState } from 'react';

const CAP = 10, REFILL_PER_SEC = 2;

export default function RateLimiter() {
  const [tokens, setTokens] = useState(CAP);
  const [log, setLog] = useState([]);
  const ref = useRef(CAP);

  useEffect(() => {
    const t = setInterval(() => {
      ref.current = Math.min(CAP, ref.current + REFILL_PER_SEC / 5);
      setTokens(ref.current);
    }, 200);
    return () => clearInterval(t);
  }, []);

  const request = () => {
    const ok = ref.current >= 1;
    if (ok) ref.current -= 1;
    setTokens(ref.current);
    setLog((l) => [{ ok, t: new Date().toLocaleTimeString() }, ...l].slice(0, 8));
  };
  const burst = () => { for (let i = 0; i < 15; i++) request(); };

  return (
    <div>
      <p className="muted">Token bucket: capacity {CAP}, refills {REFILL_PER_SEC} tokens/sec. Each request costs 1 token.</p>
      <div className="bucket">{Array.from({ length: CAP }).map((_, i) => <div key={i} className={'token ' + (i < Math.floor(tokens) ? 'full' : '')}>🪙</div>)}</div>
      <div className="btn-row">
        <button className="btn" onClick={request}>Send request</button>
        <button className="btn danger" onClick={burst}>Burst of 15</button>
      </div>
      <ul className="log">
        {log.map((e, i) => <li key={i} className={e.ok ? 'okc' : 'badc'}>{e.t}: {e.ok ? '200 OK' : '429 Too Many Requests'}</li>)}
      </ul>
    </div>
  );
}
