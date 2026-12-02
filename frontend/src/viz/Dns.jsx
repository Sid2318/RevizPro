import React, { useState } from 'react';

const STEPS = [
  ['👤 Browser', 'Browser cache / OS cache: do I already know the IP for example.com?', 'Cache hit ends here (0 ms).'],
  ['🧭 Recursive resolver (ISP)', 'Not cached. Ask the resolver, which checks its own cache first.', 'Hit here: ~5-20 ms.'],
  ['🌐 Root server', 'Resolver asks a root server: who handles .com?', 'Returns the .com TLD server address.'],
  ['🏢 TLD server (.com)', 'Resolver asks the .com server: who handles example.com?', 'Returns the authoritative name server.'],
  ['📖 Authoritative server', 'Resolver asks it for example.com, which answers with IP 93.184.216.34 and a TTL.', 'Answer is cached everywhere along the way.'],
  ['🔒 TCP + TLS handshake', 'Browser connects to the IP and negotiates HTTPS.', '1-2 extra round trips.'],
  ['⚖️ CDN / Load balancer', 'Request reaches the edge or LB, which picks a healthy server.', 'Static content may end here.'],
  ['🖥️ App server → cache → DB', 'App reads cache, falls back to DB, builds the response.', 'Response travels back to the browser.'],
];

export default function Dns() {
  const [i, setI] = useState(0);
  return (
    <div>
      <p className="muted">Step through what happens when you open https://example.com.</p>
      <div className="journey">
        {STEPS.map((s, n) => (
          <div key={n} className={'jstep ' + (n === i ? 'on' : n < i ? 'done' : '')} onClick={() => setI(n)}>{s[0]}</div>
        ))}
      </div>
      <div className="callout"><b>{STEPS[i][0]}</b><br />{STEPS[i][1]}<br /><i>{STEPS[i][2]}</i></div>
      <div className="btn-row">
        <button className="btn secondary" disabled={i === 0} onClick={() => setI(i - 1)}>← Back</button>
        <button className="btn" disabled={i === STEPS.length - 1} onClick={() => setI(i + 1)}>Next →</button>
        <button className="btn secondary" onClick={() => setI(0)}>Restart</button>
      </div>
    </div>
  );
}
