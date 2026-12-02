import React from 'react';

// Renders ['A','B','C'] as  [A] → [B] → [C]
export default function Flow({ nodes }) {
  return (
    <div className="flow">
      {nodes.map((n, i) => (
        <React.Fragment key={i}>
          <div className="flow-node" style={{ animationDelay: `${i * 90}ms` }}>{n}</div>
          {i < nodes.length - 1 && <div className="flow-arrow">→</div>}
        </React.Fragment>
      ))}
    </div>
  );
}
