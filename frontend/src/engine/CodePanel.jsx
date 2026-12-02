import React, { useEffect, useRef } from 'react';

const KW = new Set(('def class return if else elif for while in not and or is None True False import from as with try except finally raise lambda pass break continue yield ' +
  'int long short byte char float double boolean void String var let const function new this super public private protected static final abstract interface extends implements ' +
  'struct enum typedef unsigned signed include using namespace template typename virtual override switch case default do throw throws catch null true false nullptr ' +
  'SELECT FROM WHERE GROUP BY HAVING ORDER JOIN INNER LEFT RIGHT FULL OUTER ON AS INSERT INTO VALUES UPDATE SET DELETE CREATE TABLE ALTER DROP INDEX PRIMARY KEY FOREIGN REFERENCES NOT NULL AND OR IN EXISTS UNION DISTINCT LIMIT COMMIT ROLLBACK BEGIN WITH OVER PARTITION select from where group by having order join inner left right full outer on as insert into values update set delete create table alter drop index primary key foreign references not null and or in exists union distinct limit commit rollback begin with over partition').split(' '));

const TOKEN = /("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|#.*$|\/\/.*$|--.*$|\b\d+(?:\.\d+)?\b|\b[A-Za-z_]\w*\b)/;

export function highlight(line) {
  return line.split(TOKEN).map((tok, i) => {
    if (!tok) return null;
    let cls = null;
    if (/^["']/.test(tok)) cls = 'tk-str';
    else if (/^(#|\/\/|--)/.test(tok)) cls = 'tk-com';
    else if (/^\d/.test(tok)) cls = 'tk-num';
    else if (KW.has(tok)) cls = 'tk-kw';
    return cls ? <span key={i} className={cls}>{tok}</span> : tok;
  });
}

// Code with optional highlighted (active) lines, 1-based.
export default function CodePanel({ lines, active = [], lang }) {
  const ref = useRef(null);
  const first = active[0];
  useEffect(() => {
    const el = ref.current && first ? ref.current.querySelector(`[data-ln="${first}"]`) : null;
    const box = ref.current;
    if (el && box) {
      const top = el.offsetTop - box.clientHeight / 2 + el.clientHeight / 2;
      box.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
    }
  }, [first]);

  return (
    <div className="codepanel">
      {lang && <div className="code-lang">{lang}</div>}
      <pre ref={ref}>
        {lines.map((l, i) => (
          <div key={i} data-ln={i + 1} className={'cl' + (active.includes(i + 1) ? ' on' : '')}>
            <span className="ln">{i + 1}</span>
            <code>{highlight(l) || ' '}</code>
          </div>
        ))}
      </pre>
    </div>
  );
}
