import React, { useEffect, useState } from 'react';
import { getTopic } from '../api.js';
import Flow from './Flow.jsx';
import BeforeAfter from './BeforeAfter.jsx';
import BA from '../viz/beforeAfterData.js';
import Estimator from '../viz/Estimator.jsx';
import LoadBalancer from '../viz/LoadBalancer.jsx';
import Cache from '../viz/Cache.jsx';
import Sharding from '../viz/Sharding.jsx';
import Ring from '../viz/Ring.jsx';
import Cap from '../viz/Cap.jsx';
import Queue from '../viz/Queue.jsx';
import RateLimiter from '../viz/RateLimiter.jsx';
import Dns from '../viz/Dns.jsx';
import Realtime from '../viz/Realtime.jsx';
import Circuit from '../viz/Circuit.jsx';
import Bloom from '../viz/Bloom.jsx';
import Cdn from '../viz/Cdn.jsx';
import Pagination from '../viz/Pagination.jsx';
import IndexScan from '../viz/IndexScan.jsx';
import Gateway from '../viz/Gateway.jsx';
import Durability from '../viz/Durability.jsx';
import Trace from '../viz/Trace.jsx';

const VIZ = { estimator: Estimator, loadbalancer: LoadBalancer, cache: Cache, sharding: Sharding, ring: Ring, cap: Cap, queue: Queue, ratelimiter: RateLimiter, dns: Dns, realtime: Realtime, circuit: Circuit, bloom: Bloom, cdn: Cdn, pagination: Pagination, index: IndexScan, gateway: Gateway, durability: Durability, trace: Trace };

export default function Topic({ id, topics }) {
  const [t, setT] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    setT(null); setErr(null);
    getTopic(id).then(setT).catch((e) => setErr(e.message));
    window.scrollTo(0, 0);
  }, [id]);

  if (err) return <p className="error">Could not load topic: {err}</p>;
  if (!t) return <p className="muted">Loading…</p>;

  const Viz = VIZ[t.viz];
  const ba = BA[t.id];
  const idx = topics.findIndex((x) => x.id === id);
  const prev = topics[idx - 1], next = topics[idx + 1];

  // section numbering: a running counter so optional sections slot in cleanly
  const hasTypes = Array.isArray(t.types) && t.types.length > 0;
  const hasProblems = Array.isArray(t.problems) && t.problems.length > 0;
  const hasMarket = Array.isArray(t.market) && t.market.length > 0;
  const cmp = t.comparison && Array.isArray(t.comparison.rows) && t.comparison.rows.length > 0 ? t.comparison : null;
  let s = 1;
  const nConcepts = s++;
  const nTypes = hasTypes ? s++ : null;
  const nBA = ba ? s++ : null;
  const nViz = Viz ? s++ : null;
  const nEx = s++;
  const nProblems = hasProblems ? s++ : null;
  const nMarket = hasMarket ? s++ : null;
  const nCmp = cmp ? s++ : null;

  return (
    <article>
      <header className="topic-head">
        <div className="big-emoji">{t.emoji}</div>
        <div><h1>{t.title}</h1><p className="muted">{t.tagline}</p></div>
      </header>

      <div className="callout"><b>Why it matters:</b> {t.why}</div>

      <h2>{nConcepts} · Concepts</h2>
      <div className="grid">
        {t.concepts.map((c) => (
          <div className="card" key={c.h}>
            <h3>{c.h}</h3>
            <p>{c.p}</p>
            <p className="analogy">💡 {c.analogy}</p>
          </div>
        ))}
      </div>

      {hasTypes && (<>
        <h2>{nTypes} · Types &amp; how they work</h2>
        <div className="types">
          {t.types.map((ty) => (
            <div className="card type-card" key={ty.name}>
              <h3>{ty.name}</h3>
              <p><b>How it works:</b> {ty.how}</p>
              {ty.use && <p className="muted"><b>Where it's used:</b> {ty.use}</p>}
              {(ty.pros || ty.cons) && (
                <p className="type-pc">
                  {ty.pros && <span className="pro">👍 {ty.pros}</span>}
                  {ty.cons && <span className="con">👎 {ty.cons}</span>}
                </p>
              )}
            </div>
          ))}
        </div>
      </>)}

      {ba && (<>
        <h2>{nBA} · Before → After</h2>
        <BeforeAfter data={ba} />
      </>)}

      {Viz && (<>
        <h2>{nViz} · Try it yourself</h2>
        <div className="viz-box"><Viz /></div>
      </>)}

      <h2>{nEx} · Use it in system design</h2>
      {t.examples.map((e) => (
        <section className="example" key={e.title}>
          <h3>{e.title}</h3>
          <p className="muted"><b>Scenario:</b> {e.scenario}</p>
          <Flow nodes={e.flow} />
          <ol>{e.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
        </section>
      ))}

      {hasProblems && (<>
        <h2>{nProblems} · Problems &amp; solutions</h2>
        <div className="ps-list">
          {t.problems.map((p, i) => (
            <div className="ps-item" key={i}>
              <div className="ps-problem"><span className="ps-tag ps-tag-bad">Problem</span><p>{p.problem}</p></div>
              <div className="ps-solution"><span className="ps-tag ps-tag-ok">Solution</span><p>{p.solution}</p></div>
            </div>
          ))}
        </div>
      </>)}

      {hasMarket && (<>
        <h2>{nMarket} · Used in the market</h2>
        <p className="muted">Real tools and companies, and how they use this in production.</p>
        <div className="grid">
          {t.market.map((m, i) => (
            <div className="card market-card" key={i}>
              <h3>{m.name}</h3>
              {m.what && <p className="market-what">{m.what}</p>}
              <p><b>How it's used:</b> {m.how}</p>
            </div>
          ))}
        </div>
      </>)}

      {cmp && (<>
        <h2>{nCmp} · Compare the options</h2>
        {cmp.caption && <p className="muted">{cmp.caption}</p>}
        <div className="table-wrap">
          <table className="cmp-table">
            <thead><tr>{cmp.headers.map((h, i) => <th key={i}>{h}</th>)}</tr></thead>
            <tbody>
              {cmp.rows.map((row, ri) => (
                <tr key={ri}>{row.map((cell, ci) => ci === 0
                  ? <th scope="row" key={ci}>{cell}</th>
                  : <td key={ci}>{cell}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
        {Array.isArray(cmp.diagrams) && cmp.diagrams.length > 0 && (
          <div className="cmp-diagrams">
            {cmp.diagrams.map((d, di) => (
              <div className="cmp-diagram" key={di}>
                {d.label && <h4>{d.label}</h4>}
                <Flow nodes={d.flow} />
              </div>
            ))}
          </div>
        )}
      </>)}

      <h2>Key takeaways</h2>
      <ul className="takeaways">{t.takeaways.map((k) => <li key={k}>✅ {k}</li>)}</ul>

      <nav className="pager">
        {prev ? <a href={`#/sd/learn/${prev.id}`}>← {prev.title}</a> : <span />}
        {next ? <a href={`#/sd/learn/${next.id}`}>{next.title} →</a> : <a href="#/sd/case/url-shortener">Start case studies →</a>}
      </nav>
    </article>
  );
}
