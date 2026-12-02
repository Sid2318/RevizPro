import React from 'react';

export default function TableView({ frame }) {
  return (
    <div className="tables">
      {(frame.tables || []).map((t, ti) => (
        <div className="tbl-block" key={ti}>
          {t.name && <div className="tbl-name">{t.name}</div>}
          <div className="scroll-x">
            <table className="datat">
              <thead><tr>{t.columns.map((c) => <th key={c}>{c}</th>)}</tr></thead>
              <tbody>
                {t.rows.map((row, r) => (
                  <tr key={r} className={(t.rowStates || {})[String(r)] ? 'st-' + t.rowStates[String(r)] : ''}>
                    {row.map((v, c) => {
                      const cs = (t.cellStates || {})[`${r},${c}`];
                      return <td key={c} className={cs ? 'st-' + cs : ''}>{v === null || v === undefined ? <i className="null">NULL</i> : String(v)}</td>;
                    })}
                  </tr>
                ))}
                {t.rows.length === 0 && <tr><td colSpan={t.columns.length} className="muted">(empty)</td></tr>}
              </tbody>
            </table>
          </div>
        </div>
      ))}
    </div>
  );
}
