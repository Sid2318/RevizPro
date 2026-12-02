import React, { useState } from 'react';

const ALPHA = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz';
const enc = (n) => { if (n === 0) return '0'; let s = ''; while (n > 0) { s = ALPHA[n % 62] + s; n = Math.floor(n / 62); } return s; };

export default function Base62() {
  const [id, setId] = useState(125);
  const code = enc(id);
  return (
    <div>
      <p className="muted">A unique numeric ID becomes a short code using base 62 (0-9, A-Z, a-z).</p>
      <label className="slider"><span>Unique ID: <b>{id.toLocaleString()}</b></span>
        <input type="range" min="0" max="3500000000000" step="1000000000" value={id} onChange={(e) => setId(+e.target.value)} /></label>
      <div className="btn-row">
        <input className="input" type="number" min="0" value={id} onChange={(e) => setId(Math.max(0, Math.floor(+e.target.value || 0)))} />
        {[125, 1000000, 3521614606207].map((n) => <button key={n} className="chip" onClick={() => setId(n)}>{n.toLocaleString()}</button>)}
      </div>
      <div className="stats">
        <div className="stat"><span>Short URL</span><b>sho.rt/{code}</b></div>
        <div className="stat"><span>Characters</span><b>{code.length}</b></div>
      </div>
      <p className="muted">7 characters hold 62⁷ = 3,521,614,606,208 codes (~3.5 trillion), more than enough for 365B URLs.</p>
    </div>
  );
}
