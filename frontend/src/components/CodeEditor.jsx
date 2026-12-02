import React, { useEffect, useMemo, useRef } from 'react';

// Minimal, dependency-free JS syntax highlighter. Renders a highlighted <pre>
// layer underneath a transparent <textarea> (the classic overlay editor trick),
// plus a line-number gutter — the VS Code look without a heavy editor library.

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const RE = /(\/\/[^\n]*|\/\*[\s\S]*?\*\/)|(`(?:\\[\s\S]|[^`\\])*`|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|\b(const|let|var|function|return|if|else|for|of|in|while|do|switch|case|break|continue|new|typeof|instanceof|this|class|extends|super|try|catch|finally|throw|void|delete|async|await|default|yield|export|import|from)\b|\b(true|false|null|undefined|NaN)\b|\b(\d+(?:\.\d+)?)\b|([A-Za-z_$][\w$]*)(?=\s*\()/g;

function highlight(code) {
  let out = '', last = 0, m;
  RE.lastIndex = 0;
  while ((m = RE.exec(code))) {
    out += esc(code.slice(last, m.index));
    if (m[1]) out += `<span class="tk-c">${esc(m[1])}</span>`;
    else if (m[2]) out += `<span class="tk-s">${esc(m[2])}</span>`;
    else if (m[3]) out += `<span class="tk-k">${esc(m[3])}</span>`;
    else if (m[4]) out += `<span class="tk-l">${esc(m[4])}</span>`;
    else if (m[5]) out += `<span class="tk-n">${esc(m[5])}</span>`;
    else if (m[6]) out += `<span class="tk-f">${esc(m[6])}</span>`;
    last = RE.lastIndex;
  }
  out += esc(code.slice(last));
  return out;
}

export default function CodeEditor({ value, onChange, readOnly = false, onCursor, language = 'js' }) {
  const ta = useRef(null), pre = useRef(null), gut = useRef(null);
  const html = useMemo(() => (language === 'js' ? highlight(value) : esc(value)) + '\n', [value, language]);
  const lineCount = useMemo(() => value.split('\n').length, [value]);

  const sync = () => {
    const el = ta.current;
    if (!el) return;
    const st = el.scrollTop, sl = el.scrollLeft;
    if (pre.current) pre.current.style.transform = `translate(${-sl}px, ${-st}px)`;
    if (gut.current) gut.current.style.transform = `translateY(${-st}px)`;
  };

  useEffect(() => { sync(); }, [value]);

  const reportCursor = (el) => {
    if (!onCursor) return;
    const upto = el.value.slice(0, el.selectionStart);
    const line = upto.split('\n').length;
    const col = upto.length - upto.lastIndexOf('\n');
    onCursor({ line, col });
  };

  const onKey = (e) => {
    if (e.key === 'Tab' && !readOnly) {
      e.preventDefault();
      const el = e.target, s = el.selectionStart, en = el.selectionEnd;
      onChange(value.slice(0, s) + '  ' + value.slice(en));
      requestAnimationFrame(() => { el.selectionStart = el.selectionEnd = s + 2; });
    }
  };

  return (
    <div className="cm">
      <div className="cm-gutter">
        <div ref={gut} className="cm-gutter-inner">
          {Array.from({ length: lineCount }, (_, i) => <div key={i} className="cm-ln">{i + 1}</div>)}
        </div>
      </div>
      <div className="cm-scroll">
        <pre ref={pre} className="cm-pre" aria-hidden="true" dangerouslySetInnerHTML={{ __html: html }} />
        <textarea
          ref={ta}
          className="cm-ta"
          spellCheck={false}
          readOnly={readOnly}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={onKey}
          onScroll={sync}
          onKeyUp={(e) => reportCursor(e.target)}
          onClick={(e) => reportCursor(e.target)}
        />
      </div>
    </div>
  );
}
