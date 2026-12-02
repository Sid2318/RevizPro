import React, { useState } from 'react';

const fmt = (n) => {
  if (n >= 1e15) return (n / 1e15).toFixed(1) + ' PB';
  if (n >= 1e12) return (n / 1e12).toFixed(1) + ' TB';
  if (n >= 1e9) return (n / 1e9).toFixed(1) + ' GB';
  if (n >= 1e6) return (n / 1e6).toFixed(1) + ' MB';
  return Math.round(n) + ' B';
};

export default function Estimator() {
  const [dau, setDau] = useState(10); // millions
  const [acts, setActs] = useState(2);
  const [size, setSize] = useState(300);
  const [years, setYears] = useState(5);
  const perDay = dau * 1e6 * acts;
  const qps = perDay / 86400;
  const storage = perDay * size * 365 * years;

  const Slider = ({ label, v, set, min, max, unit }) => (
    <label className="slider">
      <span>{label}: <b>{v}{unit}</b></span>
      <input type="range" min={min} max={max} value={v} onChange={(e) => set(+e.target.value)} />
    </label>
  );

  return (
    <div>
      <p className="muted">Drag the sliders to see how traffic and storage grow.</p>
      <Slider label="Daily active users" v={dau} set={setDau} min={1} max={500} unit="M" />
      <Slider label="Writes per user per day" v={acts} set={setActs} min={1} max={20} unit="" />
      <Slider label="Bytes per write" v={size} set={setSize} min={50} max={5000} unit=" B" />
      <Slider label="Retention" v={years} set={setYears} min={1} max={10} unit=" yr" />
      <div className="stats">
        <div className="stat"><span>Avg QPS</span><b>{Math.round(qps).toLocaleString()}</b></div>
        <div className="stat"><span>Peak QPS (×2)</span><b>{Math.round(qps * 2).toLocaleString()}</b></div>
        <div className="stat"><span>Storage</span><b>{fmt(storage)}</b></div>
        <div className="stat"><span>Servers @1k QPS each</span><b>{Math.max(1, Math.ceil((qps * 2) / 1000))}</b></div>
      </div>
    </div>
  );
}
