import React, { useEffect, useRef, useState } from 'react';

export default function Queue() {
  const [queue, setQueue] = useState([]);
  const [workers, setWorkers] = useState(1);
  const [done, setDone] = useState(0);
  const [auto, setAuto] = useState(false);
  const id = useRef(1);
  const busy = useRef(0);
  const wRef = useRef(workers);
  wRef.current = workers;

  const produce = (n = 1) => setQueue((q) => [...q, ...Array.from({ length: n }, () => id.current++)]);

  // Each tick, every free worker takes a job; jobs take ~1s
  useEffect(() => {
    const t = setInterval(() => {
      setQueue((q) => {
        const free = wRef.current - busy.current;
        if (free <= 0 || !q.length) return q;
        const take = Math.min(free, q.length);
        busy.current += take;
        for (let i = 0; i < take; i++) setTimeout(() => { busy.current -= 1; setDone((d) => d + 1); }, 1000);
        return q.slice(take);
      });
    }, 300);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    if (!auto) return;
    const t = setInterval(() => produce(2), 700);
    return () => clearInterval(t);
  }, [auto]);

  return (
    <div>
      <div className="btn-row">
        <button className="btn" onClick={() => produce(1)}>Produce 1 message</button>
        <button className="btn secondary" onClick={() => produce(20)}>Spike: 20 messages</button>
        <button className={'chip ' + (auto ? 'on' : '')} onClick={() => setAuto(!auto)}>{auto ? '⏸ Stop' : '▶ Auto traffic'}</button>
      </div>
      <label className="slider"><span>Consumers (workers): <b>{workers}</b></span>
        <input type="range" min="1" max="8" value={workers} onChange={(e) => setWorkers(+e.target.value)} /></label>
      <div className="queue-row">
        <div className="node">📤 Producers</div>
        <div className="flow-arrow">→</div>
        <div className="qbox">{queue.slice(0, 24).map((m) => <span className="msg" key={m}>{m}</span>)}{queue.length > 24 && <span className="muted"> +{queue.length - 24}</span>}</div>
        <div className="flow-arrow">→</div>
        <div className="node">👷 {workers} consumer{workers > 1 ? 's' : ''}</div>
      </div>
      <div className="stats">
        <div className="stat"><span>Queue depth</span><b>{queue.length}</b></div>
        <div className="stat"><span>Processed</span><b>{done}</b></div>
      </div>
      <p className="muted">The queue absorbs bursts. If depth keeps growing, add more consumers.</p>
    </div>
  );
}
