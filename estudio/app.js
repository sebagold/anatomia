/* Anatomía II · app de estudio (sin servidor: todo sale de data.js / pages.js) */
(() => {
  'use strict';
  const D = window.DATA;
  if (!D) {
    document.getElementById('view').innerHTML =
      '<div class="empty"><div class="em">⚠</div>No se encontró <code>data.js</code>. Corré <code>python -I tools/build_estudio.py</code>.</div>';
    return;
  }

  // ------------------------------------------------------------------ utilidades
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  // normaliza conservando la longitud (para resaltar sobre el texto original)
  const normKeep = s => {
    let o = '';
    for (const ch of s) {
      if (ch.length !== 1) { o += ch; continue; }
      const b = ch.normalize('NFD')[0].toLowerCase();
      o += b.length === 1 ? b : ch;
    }
    return o;
  };
  // desplaza un contenedor para mostrar un hijo, sin mover la página
  const revealIn = (box, el) => {
    if (!box || !el) return;
    const b = box.getBoundingClientRect(), r = el.getBoundingClientRect();
    if (r.top < b.top + 8) box.scrollTop -= (b.top + 8 - r.top);
    else if (r.bottom > b.bottom - 8) box.scrollTop += (r.bottom - b.bottom + 8);
  };
  const norm = s => normKeep(s);
  const slug = s => norm(s).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 64);
  const stripMd = s => s
    .replace(/\[\[figs?:[^\]]+\]\]/g, '')
    .replace(/\[(?:dyce|getty)\b[^\]]*\]/gi, '')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/\*\*|__|`|\\\*/g, '').replace(/(^|\s)\*(\S)/g, '$1$2').replace(/(\S)\*(\s|$)/g, '$1$2')
    .replace(/\s+/g, ' ').trim();
  const today = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const plural = (n, s, p) => `${n} ${n === 1 ? s : (p || s + 's')}`;

  const ICON = {
    home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>',
    cards: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="14" height="14" rx="2"/><path d="M7 6V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-2"/></svg>',
    img: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m21 16-5-5-9 9"/></svg>',
    search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
    sun: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    moon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg>',
    menu: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg>',
    check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5L20 7"/></svg>',
    clock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    q: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14"/><path d="M12 17.5h.01"/></svg>',
    book: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5V5a2 2 0 0 1 2-2h14v16H6.5A2.5 2.5 0 0 0 4 21.5"/><path d="M20 19v3H6.5"/></svg>',
    x: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>',
    left: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg>',
    right: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>',
    play: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg>',
  };

  // ------------------------------------------------------------------ estado
  const KEY = 'anat2:v1';
  let ST;
  try { ST = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { ST = {}; }
  ST.read = ST.read || {};
  if (ST.noStrips) document.body.classList.add('no-strips'); ST.cards = ST.cards || {}; ST.fs = ST.fs || 17;
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(ST)); } catch (e) {} };

  const TOPICS = D.topics;
  const T = Object.fromEntries(TOPICS.map(t => [t.id, t]));
  const UNITS = Object.keys(D.units);
  const ALLCARDS = [];
  TOPICS.forEach(t => t.questions.forEach((q, i) => ALLCARDS.push({ id: `${t.id}#${i}`, t: t.id, q: q.q, a: q.a })));
  const INTERVALS = [0, 1, 2, 4, 8, 16, 32];

  const cardState = id => ST.cards[id];
  const isDue = id => { const c = cardState(id); return !c || c.due <= today(); };
  const mastered = id => { const c = cardState(id); return !!c && c.box >= 3; };
  const topicMastery = tid => {
    const cs = ALLCARDS.filter(c => c.t === tid);
    return cs.length ? Math.round(100 * cs.filter(c => mastered(c.id)).length / cs.length) : 0;
  };
  const readMin = t => Math.max(1, Math.round(t.words / 190));

  // ------------------------------------------------------------------ citas (páginas)
  function parseCite(str) {
    const out = []; let book = null;
    const re = /(dyce|getty)|p\.?\s?(\d+)(?:\s*[-–]\s*p?(\d+))?/gi; let m;
    while ((m = re.exec(str))) {
      if (m[1]) { book = m[1].toLowerCase(); continue; }
      if (!book) continue;
      const a = +m[2]; let z = m[3] ? +m[3] : a;
      if (z < a) z = +(String(a).slice(0, String(a).length - String(z).length) + z);
      if (z - a > 20) z = a;
      for (let p = a; p <= z; p++) out.push({ book, p });
    }
    return out;
  }
  // página impresa del libro (las citas internas usan la página del PDF)
  const PP = D.pp || {};
  const imp = (book, p) => (PP[book] && PP[book][p]) || null;
  const impLabel = (book, p) => { const n = imp(book, p); return n ? `p${n}` : `p${p} (PDF)`; };
  function citeLabel(c) {
    let book = null;
    return c.replace(/(dyce|getty)|p\.?\s?(\d+)(?:(\s*[-–]\s*)p?(\d+))?/gi, (m, bk, a, sep, z) => {
      if (bk) { book = bk.toLowerCase(); return book === 'dyce' ? 'Dyce' : 'Getty'; }
      if (!book) return m;
      let A = +a, Z = z ? +z : null;
      if (Z !== null && Z < A) Z = +(String(A).slice(0, String(A).length - String(Z).length) + Z);
      const ia = imp(book, A), iz = Z !== null ? imp(book, Z) : null;
      if (!ia || (Z !== null && !iz)) return m + ' (PDF)';
      return 'p' + ia + (Z !== null ? '–' + iz : '');
    });
  }
  const figLabel = k => {
    const m = k.match(/fig_(\d+)-(\d+)/); const b = k.split('/')[0];
    return m ? `${b === 'getty' ? 'G' : 'D'} ${+m[1]}-${+m[2]}` : k;
  };

  // ------------------------------------------------------------------ markdown → HTML
  let CUR = null; // tema actual (para no autoenlazarse)
  function inline(s) {
    const ph = [];
    const keep = h => { ph.push(h); return `\u0000${ph.length - 1}\u0001`; };
    s = s.replace(/\\\*/g, () => keep('*'));
    s = esc(s);
    s = s.replace(/\[\[figs:([^\]]+)\]\]/g, (m, ks) => {
      const keys = ks.split(',').filter(k => D.figs[k]);
      if (!keys.length) return '';
      return keep(`<span class="figstrip" data-list="${esc(keys.join('|'))}">` + keys.map(k =>
        `<button data-fig="${esc(k)}" title="${esc(figLabel(k) + ' · ' + (D.figs[k].cap || '').slice(0, 140))}"><img loading="lazy" src="${D.figs[k].src}" alt=""><span>${figLabel(k)}</span></button>`
      ).join('') + '</span>');
    });
    s = s.replace(/\[\[fig:([^\]]+)\]\]/g, (m, k) => keep(D.figs[k]
      ? `<button class="figchip" data-fig="${esc(k)}">${ICON.img}${figLabel(k)}</button>` : ''));
    s = s.replace(/`([^`]+)`/g, (m, c) => keep(`<code>${c}</code>`));
    s = s.replace(/\[((?:dyce|getty)\b[^\]]*)\]/gi, (m, c) => {
      const lab = citeLabel(c).replace(/\s+/g, ' ');
      const g = /^getty/i.test(c) ? ' getty' : '';
      return keep(`<button class="cite${g}" data-cite="${esc(c)}" title="Ver la página del libro (numeración impresa del libro)">${lab}</button>`);
    });
    s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, t, u) => {
      const tm = u.match(/^(U\d\.\d+)_.*\.md$/);
      if (tm && T[tm[1]]) return keep(`<a href="#/t/${tm[1]}">${t}</a>`);
      return keep(`<a href="${u}" target="_blank" rel="noopener">${t}</a>`);
    });
    s = s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/(^|[^\w*])\*(?=\S)([^*\n]+?)\*(?!\w)/g, '$1<em>$2</em>');
    s = s.replace(/⚠/g, '<span class="warn-ico">⚠</span>');
    s = s.replace(/\b(U[1-4]\.\d)\b/g, (m, id) => (T[id] && id !== CUR) ? keep(`<a class="tref" href="#/t/${id}" title="${esc(T[id].title)}">${id}</a>`) : m);
    for (let i = 0; i < 3 && /\u0000\d+\u0001/.test(s); i++) s = s.replace(/\u0000(\d+)\u0001/g, (m, i2) => ph[+i2]);
    return s;
  }

  function renderList(lines) {
    // árbol por sangría
    const roots = []; const stack = [];
    for (const ln of lines) {
      const m = ln.match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/);
      if (m) {
        const node = { ind: m[1].replace(/\t/g, '    ').length, ord: /\d/.test(m[2]), start: parseInt(m[2]) || 1, text: m[3], cont: [], kids: [] };
        while (stack.length && stack[stack.length - 1].ind >= node.ind) stack.pop();
        (stack.length ? stack[stack.length - 1].kids : roots).push(node);
        stack.push(node);
      } else if (ln.trim() && stack.length) {
        stack[stack.length - 1].cont.push(ln.trim());
      }
    }
    const build = nodes => {
      let h = ''; let i = 0;
      while (i < nodes.length) {
        const ord = nodes[i].ord; const grp = [];
        while (i < nodes.length && nodes[i].ord === ord) grp.push(nodes[i++]);
        const tag = ord ? 'ol' : 'ul';
        const st = ord && grp[0].start !== 1 ? ` start="${grp[0].start}"` : '';
        h += `<${tag}${st}>` + grp.map(n =>
          `<li>${inline(n.text)}${n.cont.map(c => `<div class="cont">${inline(c)}</div>`).join('')}${n.kids.length ? build(n.kids) : ''}</li>`
        ).join('') + `</${tag}>`;
      }
      return h;
    };
    return build(roots);
  }

  function splitRow(r) {
    let s = r.trim(); if (s.startsWith('|')) s = s.slice(1); if (s.endsWith('|')) s = s.slice(0, -1);
    const cells = []; let cur = '';
    for (let i = 0; i < s.length; i++) {
      if (s[i] === '\\' && s[i + 1] === '|') { cur += '|'; i++; continue; }
      if (s[i] === '|') { cells.push(cur.trim()); cur = ''; } else cur += s[i];
    }
    cells.push(cur.trim());
    return cells;
  }

  function md2html(md, toc) {
    const L = md.replace(/\r/g, '').split('\n');
    let h = ''; let i = 0; let para = [];
    const ids = {};
    const flush = () => { if (para.length) { h += `<p>${inline(para.join(' '))}</p>`; para = []; } };
    const isList = l => /^\s*([-*+]|\d+[.)])\s+/.test(l);
    while (i < L.length) {
      const l = L[i];
      if (!l.trim()) { flush(); i++; continue; }
      let m;
      if ((m = l.match(/^(#{1,6})\s+(.*)$/))) {
        flush();
        const lv = m[1].length; const txt = m[2].trim();
        let id = 's-' + slug(stripMd(txt)); if (ids[id]) id += '-' + (++ids[id]); else ids[id] = 1;
        if (toc && (lv === 2 || lv === 3)) toc.push({ lv, id, txt: stripMd(txt) });
        h += `<h${lv} id="${id}">${inline(txt)}</h${lv}>`; i++; continue;
      }
      if (/^\s*(-{3,}|\*{3,}|_{3,})\s*$/.test(l)) { flush(); h += '<hr>'; i++; continue; }
      if (l.trim().startsWith('|') && i + 1 < L.length && /^\s*\|?\s*:?-{2,}/.test(L[i + 1])) {
        flush();
        const head = splitRow(l); i += 2; const rows = [];
        while (i < L.length && L[i].trim().startsWith('|')) rows.push(splitRow(L[i++]));
        h += '<div class="tbl"><table><thead><tr>' + head.map(c => `<th>${inline(c)}</th>`).join('') + '</tr></thead><tbody>' +
          rows.map(r => '<tr>' + head.map((_, k) => `<td>${inline(r[k] || '')}</td>`).join('') + '</tr>').join('') + '</tbody></table></div>';
        continue;
      }
      if (isList(l)) {
        flush();
        const blk = [];
        while (i < L.length) {
          const x = L[i];
          if (isList(x) || (x.trim() && /^\s+/.test(x))) { blk.push(x); i++; continue; }
          if (!x.trim()) {
            let j = i + 1; while (j < L.length && !L[j].trim()) j++;
            if (j < L.length && (isList(L[j]) || /^\s+\S/.test(L[j]))) { i = j; continue; }
          }
          break;
        }
        h += renderList(blk); continue;
      }
      if (l.startsWith('>')) {
        flush(); const q = [];
        while (i < L.length && L[i].startsWith('>')) q.push(L[i++].replace(/^>\s?/, ''));
        h += `<blockquote>${md2html(q.join('\n'))}</blockquote>`; continue;
      }
      para.push(l.trim()); i++;
    }
    flush();
    return h;
  }

  // ------------------------------------------------------------------ índice de búsqueda
  const SIDX = [];
  TOPICS.forEach(t => {
    const ids = {}; let sec = { id: '', title: t.title, text: [] };
    const push = () => { const txt = stripMd(sec.text.join(' ')); if (txt) SIDX.push({ t: t.id, id: sec.id, title: sec.title, text: txt, n: norm(txt), nt: norm(sec.title) }); };
    t.md.split('\n').forEach(l => {
      const m = l.match(/^(#{1,6})\s+(.*)$/);
      if (m) {
        let id = 's-' + slug(stripMd(m[2])); if (ids[id]) id += '-' + (++ids[id]); else ids[id] = 1;
        if (m[1].length === 2 || m[1].length === 3) { push(); sec = { id, title: stripMd(m[2]), text: [] }; }
        else sec.text.push(stripMd(m[2]));
      } else sec.text.push(l.replace(/^\s*\|?/, '').replace(/\|/g, ' · '));
    });
    push();
  });

  function search(q) {
    const terms = norm(q).split(/\s+/).filter(x => x.length > 1);
    if (!terms.length) return { topics: [], secs: [], figs: [], terms };
    const topics = TOPICS.filter(t => terms.every(w => norm(t.title + ' ' + t.id).includes(w)));
    const secs = [];
    for (const s of SIDX) {
      if (!terms.every(w => s.n.includes(w) || s.nt.includes(w))) continue;
      let sc = 0; terms.forEach(w => { sc += s.n.split(w).length - 1; if (s.nt.includes(w)) sc += 8; });
      secs.push({ ...s, sc });
    }
    secs.sort((a, b) => b.sc - a.sc);
    const figs = [];
    for (const [k, f] of Object.entries(D.figs)) {
      const n = norm(f.cap);
      if (terms.every(w => n.includes(w))) figs.push(k);
      if (figs.length >= 8) break;
    }
    return { topics, secs: secs.slice(0, 40), figs, terms };
  }

  function snippet(text, terms, len = 190) {
    const n = norm(text); let pos = -1;
    for (const w of terms) { const p = n.indexOf(w); if (p >= 0 && (pos < 0 || p < pos)) pos = p; }
    let a = Math.max(0, pos - 60); const z = Math.min(text.length, a + len);
    if (a > 0) { const sp = text.indexOf(' ', a); if (sp > 0 && sp < a + 20) a = sp + 1; }
    return (a > 0 ? '… ' : '') + hl(text.slice(a, z), terms) + (z < text.length ? ' …' : '');
  }
  function hl(text, terms) {
    const n = norm(text); const marks = new Array(text.length).fill(false);
    terms.forEach(w => { let p = 0; while ((p = n.indexOf(w, p)) >= 0) { for (let k = p; k < p + w.length; k++) marks[k] = true; p += w.length; } });
    let o = '', on = false;
    for (let k = 0; k < text.length; k++) {
      if (marks[k] !== on) { o += marks[k] ? '<mark class="hit">' : '</mark>'; on = marks[k]; }
      o += esc(text[k]);
    }
    return o + (on ? '</mark>' : '');
  }
  function highlightIn(root, terms) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: n => n.parentElement.closest('button, code, mark') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT,
    });
    const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(node => {
      const t = node.nodeValue; const n = norm(t);
      if (!terms.some(w => n.includes(w))) return;
      const span = document.createElement('span'); span.innerHTML = hl(t, terms);
      node.replaceWith(...span.childNodes);
    });
  }

  // ------------------------------------------------------------------ layout fijo
  const view = $('#view');
  $('#btn-menu').innerHTML = ICON.menu;
  $('#btn-search .ico').innerHTML = ICON.search;
  const setThemeIcon = () => { $('#btn-theme').innerHTML = document.documentElement.dataset.theme === 'dark' ? ICON.sun : ICON.moon; };
  setThemeIcon();
  $('#btn-theme').onclick = () => {
    const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = t; ST.theme = t; save(); setThemeIcon();
  };
  const setFs = d => {
    ST.fs = Math.min(22, Math.max(14, (ST.fs || 17) + d)); save();
    document.documentElement.style.setProperty('--fs', ST.fs + 'px');
    toast(`Tamaño de texto: ${ST.fs}px`);
  };
  $('#btn-font-up').onclick = () => setFs(1);
  $('#btn-font-dn').onclick = () => setFs(-1);
  $('#btn-search').onclick = () => openSearch();
  $('#btn-menu').onclick = () => document.body.classList.toggle('nav-open');
  $('#scrim').onclick = () => document.body.classList.remove('nav-open');

  function toast(msg) {
    $$('.toast').forEach(x => x.remove());
    const d = document.createElement('div'); d.className = 'toast'; d.textContent = msg;
    document.body.appendChild(d); setTimeout(() => d.remove(), 1800);
  }

  function dueCount() { return ALLCARDS.filter(c => cardState(c.id) && isDue(c.id)).length; }

  function renderSidebar(active) {
    const due = dueCount();
    const r = location.hash;
    $('#sidebar').innerHTML = `
      <a class="brand" href="#/"><div class="brand-logo">A</div><div><b>Anatomía II</b><small>Veterinaria · resúmenes</small></div></a>
      <nav class="side-nav">
        <a class="side-link ${r === '' || r === '#/' ? 'active' : ''}" href="#/">${ICON.home} Inicio</a>
        <a class="side-link ${r.startsWith('#/repaso') ? 'active' : ''}" href="#/repaso">${ICON.cards} Repaso con tarjetas ${due ? `<span class="badge">${due}</span>` : ''}</a>
        <a class="side-link ${r.startsWith('#/figuras') ? 'active' : ''}" href="#/figuras">${ICON.img} Figuras</a>
      </nav>
      <div class="side-scroll">
        ${UNITS.map((u, k) => `
          <div class="side-unit u-${u}">
            <div class="side-unit-h"><i></i>Unidad ${['I', 'II', 'III', 'IV'][k]} · ${esc(D.units[u])}</div>
            ${TOPICS.filter(t => t.unit === u).map(t => `
              <a class="side-topic ${t.id === active ? 'active' : ''}" href="#/t/${t.id}" title="${esc(t.title)}">
                <span class="tid">${t.id}</span><span class="ttl">${esc(t.title)}</span>
                <span class="ring ${ST.read[t.id] ? 'read' : ''}" style="--p:${topicMastery(t.id)}" title="${ST.read[t.id] ? 'Leído · ' : ''}${topicMastery(t.id)}% de tarjetas dominadas"></span>
              </a>`).join('')}
          </div>`).join('')}
      </div>
      <div class="side-foot"><kbd>Ctrl</kbd><kbd>K</kbd> buscar · <kbd>Espacio</kbd> girar tarjeta</div>`;
    const box = $('.side-scroll'); if (box) box.scrollTop = renderSidebar._top || 0;
    box && box.addEventListener('scroll', () => { renderSidebar._top = box.scrollTop; }, { passive: true });
    revealIn(box, $('.side-topic.active'));
  }

  // ------------------------------------------------------------------ vistas
  function viewHome() {
    renderSidebar(null);
    const nRead = Object.keys(ST.read).filter(k => T[k]).length;
    const nMast = ALLCARDS.filter(c => mastered(c.id)).length;
    const due = dueCount();
    const fresh = ALLCARDS.filter(c => !cardState(c.id)).length;
    const last = ST.last && T[ST.last];
    const totalWords = TOPICS.reduce((a, t) => a + t.words, 0);
    view.innerHTML = `
      <div class="home">
        <section class="hero">
          <div class="hero-deco">II</div>
          <h1>Anatomía II</h1>
          <p>${TOPICS.length} temas del programa resumidos desde Dyce y Getty, con ${Object.keys(D.figs).length} figuras, ${ALLCARDS.length} preguntas de repaso y la página del libro a un clic en cada dato.</p>
          <div class="hero-actions">
            ${last ? `<a class="btn primary" href="#/t/${last.id}">${ICON.book} Seguir: ${last.id} ${esc(last.title)}</a>` : `<a class="btn primary" href="#/t/${TOPICS[0].id}">${ICON.book} Empezar por ${TOPICS[0].id}</a>`}
            <a class="btn" href="#/repaso">${ICON.cards} ${due ? `Repasar ${plural(due, 'tarjeta')} pendiente${due === 1 ? '' : 's'}` : 'Repasar con tarjetas'}</a>
            <button class="btn" id="h-search">${ICON.search} Buscar</button>
          </div>
        </section>
        <div class="stats">
          <div class="stat"><b>${nRead}<small style="font-size:15px;color:var(--muted)"> / ${TOPICS.length}</small></b><span>temas leídos</span><div class="bar"><i style="width:${100 * nRead / TOPICS.length}%"></i></div></div>
          <div class="stat"><b>${nMast}<small style="font-size:15px;color:var(--muted)"> / ${ALLCARDS.length}</small></b><span>tarjetas dominadas</span><div class="bar"><i style="width:${100 * nMast / ALLCARDS.length}%;background:var(--ok)"></i></div></div>
          <div class="stat"><b>${due}</b><span>para repasar hoy</span></div>
          <div class="stat"><b>${fresh}</b><span>tarjetas nuevas · ~${Math.round(totalWords / 190 / 60)} h de lectura en total</span></div>
        </div>
        ${UNITS.map((u, k) => {
          const ts = TOPICS.filter(t => t.unit === u);
          const rd = ts.filter(t => ST.read[t.id]).length;
          return `<section class="unit-sec u-${u}">
            <div class="unit-h"><span class="num">Unidad ${['I', 'II', 'III', 'IV'][k]}</span><h2>${esc(D.units[u])}</h2><span class="meta">${rd}/${ts.length} leídos</span></div>
            <div class="topic-grid">${ts.map(t => {
              const m = topicMastery(t.id);
              return `<a class="tcard" href="#/t/${t.id}">
                <div class="row"><span class="tid">${t.id}</span>${ST.read[t.id] ? `<span class="chk">${ICON.check} Leído</span>` : ''}</div>
                <h3>${esc(t.title)}</h3>
                <div class="facts"><span>${ICON.clock} ${readMin(t)} min</span><span>${ICON.q} ${t.questions.length}</span><span>${ICON.img} ${t.figs.length}</span>${t.warn ? `<span style="color:var(--warn)">⚠ ${t.warn}</span>` : ''}</div>
                <div class="bar" title="${m}% de tarjetas dominadas"><i style="width:${m}%"></i></div>
              </a>`;
            }).join('')}</div></section>`;
        }).join('')}
      </div>`;
    $('#h-search').onclick = () => openSearch();
  }

  function viewTopic(id, sec, q) {
    const t = T[id];
    if (!t) return viewHome();
    CUR = id; ST.last = id; save();
    renderSidebar(id);
    const idx = TOPICS.indexOf(t); const prev = TOPICS[idx - 1]; const next = TOPICS[idx + 1];
    // separar preámbulo (fuentes) del cuerpo
    const lines = t.md.split('\n');
    const firstH2 = lines.findIndex(l => /^##\s/.test(l));
    const pre = lines.slice(0, firstH2 < 0 ? 0 : firstH2).filter(l => !/^#\s/.test(l) && !/^\s*-{3,}\s*$/.test(l));
    const body = lines.slice(firstH2 < 0 ? 0 : firstH2).join('\n');
    const toc = [];
    const html = md2html(body, toc);
    const k = UNITS.indexOf(t.unit);
    view.innerHTML = `
      <div class="topic-layout u-${t.unit}">
        <article>
          <header class="topic-head">
            <div class="crumb"><a href="#/">Inicio</a> › <span>Unidad ${['I', 'II', 'III', 'IV'][k]} · ${esc(D.units[t.unit])}</span></div>
            <h1><span class="tid">${t.id}</span>${esc(t.title)}</h1>
            <div class="topic-meta">
              <span class="chip u">${ICON.clock} ${readMin(t)} min de lectura</span>
              <span class="chip">${ICON.q} ${t.questions.length} preguntas</span>
              <span class="chip">${ICON.img} ${t.figs.length} figuras</span>
              ${t.warn ? `<span class="chip warnc" title="Puntos del temario que no están (o son dudosos) en las fuentes">⚠ ${t.warn} a completar</span>` : ''}
            </div>
            <div class="topic-src">${pre.filter(l => l.trim()).map(l => `<p>${inline(l)}</p>`).join('')}</div>
            <div class="topic-actions">
              <button class="btn ${ST.read[id] ? 'done' : ''}" id="t-read">${ICON.check} ${ST.read[id] ? 'Leído' : 'Marcar como leído'}</button>
              <a class="btn" href="#/repaso/${id}">${ICON.cards} Repasar este tema</a>
              ${t.figs.length ? `<button class="btn ghost" id="t-figs">${ICON.img} Ver figuras</button>` : ''}
              ${t.md.includes('[[figs:') ? `<button class="btn ghost" id="t-strips">${ICON.img} ${ST.noStrips ? 'Mostrar' : 'Ocultar'} figuras en el texto</button>` : ''}
            </div>
          </header>
          <div class="prose" id="prose">${html}</div>
          <div class="topic-end">
            <div class="grow"><b>¿Terminaste ${t.id}?</b><div style="color:var(--muted);font-size:14px">Marcalo como leído y fijá lo aprendido con las ${t.questions.length} tarjetas.</div></div>
            <button class="btn ${ST.read[id] ? 'done' : ''}" id="t-read2">${ICON.check} ${ST.read[id] ? 'Leído' : 'Marcar como leído'}</button>
            <a class="btn primary" href="#/repaso/${id}">${ICON.play} Repasar</a>
          </div>
          <nav class="pager">
            ${prev ? `<a class="prev" href="#/t/${prev.id}"><small>← Anterior</small>${prev.id} · ${esc(prev.title)}</a>` : '<span></span>'}
            ${next ? `<a class="next" href="#/t/${next.id}"><small>Siguiente →</small>${next.id} · ${esc(next.title)}</a>` : ''}
          </nav>
        </article>
        <aside class="toc"><h4>En este tema</h4>${toc.map(x => `<a class="l${x.lv}" href="#/t/${id}/${x.id}" data-id="${x.id}">${esc(x.txt)}</a>`).join('')}</aside>
      </div>`;

    const prose = $('#prose');
    enhanceProse(prose, t);
    const toggleRead = () => {
      if (ST.read[id]) delete ST.read[id]; else ST.read[id] = Date.now();
      save(); toast(ST.read[id] ? `${id} marcado como leído ✓` : `${id} sin marcar`);
      const html2 = `${ICON.check} ${ST.read[id] ? 'Leído' : 'Marcar como leído'}`;
      ['#t-read', '#t-read2'].forEach(s => { const b = $(s); b.innerHTML = html2; b.classList.toggle('done', !!ST.read[id]); });
      renderSidebar(id);
    };
    $('#t-read').onclick = toggleRead; $('#t-read2').onclick = toggleRead;
    if ($('#t-figs')) $('#t-figs').onclick = () => openLightbox(t.figs, 0);
    if ($('#t-strips')) $('#t-strips').onclick = () => {
      ST.noStrips = !ST.noStrips; save();
      document.body.classList.toggle('no-strips', !!ST.noStrips);
      $('#t-strips').innerHTML = `${ICON.img} ${ST.noStrips ? 'Mostrar' : 'Ocultar'} figuras en el texto`;
    };

    // TOC: los enlaces no cambian de ruta, solo desplazan
    $$('.toc a').forEach(a => a.onclick = e => {
      e.preventDefault(); const el = document.getElementById(a.dataset.id);
      if (el) el.scrollIntoView({ behavior: 'smooth' });
      history.replaceState(null, '', `#/t/${id}/${a.dataset.id}`);
    });
    scrollSpy();

    if (q) {
      const terms = norm(q).split(/\s+/).filter(x => x.length > 1);
      highlightIn(prose, terms);
    }
    requestAnimationFrame(() => {
      let target = sec && document.getElementById(sec);
      if (q && target) {
        // primera coincidencia dentro de la sección
        let n = target; let hit = null;
        while (n && !hit) { hit = n.matches && n.matches('mark.hit') ? n : n.querySelector && n.querySelector('mark.hit'); n = n.nextElementSibling; if (n && /^H2$/.test(n.tagName) && target.tagName === 'H2') break; }
        if (hit) target = hit;
      } else if (q && !target) target = $('mark.hit', prose);
      if (target && target.matches('mark') && target.closest('h2, h3, h4')) target = target.closest('h2, h3, h4');
      if (target) target.scrollIntoView({ block: target.matches('mark') ? 'center' : 'start' });
      else window.scrollTo(0, 0);
    });
  }

  function enhanceProse(prose, t) {
    // secciones especiales
    $$('h2', prose).forEach(h => {
      const name = norm(h.textContent);
      const nxt = h.nextElementSibling;
      if (name.startsWith('ideas clave') && nxt && /^(OL|UL)$/.test(nxt.tagName)) nxt.classList.add('ideas');
      if (name.startsWith('preguntas') && nxt && nxt.tagName === 'OL') {
        const wrap = document.createElement('div'); wrap.className = 'qa-list';
        $$(':scope > li', nxt).forEach((li, k) => {
          const st = li.querySelector('strong');
          const qHtml = st ? st.innerHTML : li.innerHTML;
          if (st) st.remove();
          const d = document.createElement('details'); d.className = 'qa';
          d.innerHTML = `<summary data-n="${k + 1}">${qHtml}</summary><div class="ans">${li.innerHTML.trim()}</div>`;
          wrap.appendChild(d);
        });
        nxt.replaceWith(wrap);
        const b = document.createElement('div');
        b.innerHTML = `<a class="btn primary sm" href="#/repaso/${t.id}">${ICON.cards} Practicar como tarjetas</a>`;
        wrap.after(b);
      }
      if (name.startsWith('figuras') && nxt && nxt.tagName === 'UL') {
        const grid = document.createElement('div'); grid.className = 'fig-grid';
        $$(':scope > li', nxt).forEach(li => {
          const chips = $$('.figchip', li); if (!chips.length) { return; }
          const keys = chips.map(c => c.dataset.fig);
          chips.forEach(c => c.remove());
          let txt = li.innerHTML.replace(/^[\s,;:·—–-]+/, '').replace(/^(y|e)\s+/, '').replace(/^[\s,;:·—–-]+/, '');
          const card = document.createElement('div'); card.className = 'fig-card';
          card.innerHTML = `<div class="fig-thumbs">${keys.slice(0, 3).map(k => `<button data-fig="${esc(k)}" title="${esc(figLabel(k))}"><img loading="lazy" src="${D.figs[k].src}" alt=""></button>`).join('')}</div>
            <div class="fig-txt"><b>${keys.map(figLabel).join(' · ')}</b><br>${txt}</div>`;
          grid.appendChild(card);
        });
        if (grid.children.length) nxt.replaceWith(grid);
      }
    });
    // avisos ⚠
    $$('.warn-ico', prose).forEach(w => {
      const host = w.closest('td') || w.closest('li') || w.closest('p');
      if (host && !host.closest('.ideas')) host.classList.add('has-warn');
    });
  }

  function scrollSpy() {
    const links = $$('.toc a'); if (!links.length) return;
    const hs = links.map(a => document.getElementById(a.dataset.id)).filter(Boolean);
    const io = new IntersectionObserver(es => {
      es.forEach(e => {
        if (e.isIntersecting) {
          links.forEach(a => a.classList.toggle('on', a.dataset.id === e.target.id));
          revealIn($('.toc'), $('.toc a.on'));
        }
      });
    }, { rootMargin: '-70px 0px -70% 0px' });
    hs.forEach(h => io.observe(h));
    viewTopic._io && viewTopic._io.disconnect(); viewTopic._io = io;
  }

  // progreso de lectura
  window.addEventListener('scroll', () => {
    const bar = $('#progress-bar');
    if (!$('#prose')) { bar.style.width = 0; return; }
    const h = document.documentElement.scrollHeight - innerHeight;
    bar.style.width = (h > 0 ? 100 * scrollY / h : 0) + '%';
  }, { passive: true });

  // ------------------------------------------------------------------ repaso
  const RV = { scope: null, mode: 'due', size: 20 };
  function viewReview(tid) {
    CUR = null; renderSidebar(null);
    if (tid && T[tid]) { startSession(ALLCARDS.filter(c => c.t === tid), `${tid} · ${T[tid].title}`); return; }
    if (!RV.scope) RV.scope = new Set(TOPICS.map(t => t.id));
    const draw = () => {
      const sel = ALLCARDS.filter(c => RV.scope.has(c.t));
      const pool = RV.mode === 'due' ? sel.filter(c => isDue(c.id)) : sel;
      const n = RV.size ? Math.min(RV.size, pool.length) : pool.length;
      const seenDue = sel.filter(c => cardState(c.id) && isDue(c.id)).length;
      const nNew = sel.filter(c => !cardState(c.id)).length;
      view.innerHTML = `
        <div class="review">
          <h1 class="page-h">Repaso con tarjetas</h1>
          <p class="page-sub">Pregunta → pensás la respuesta → girás la tarjeta y te calificás. Las que no sabías vuelven antes; las que sabías se espacian (1, 2, 4, 8… días). El progreso queda guardado en este navegador.</p>
          <div class="panel">
            <h3>Qué temas</h3>
            <div class="chips">
              <button class="chip ${RV.scope.size === TOPICS.length ? 'on' : ''}" data-all>Todos</button>
              ${UNITS.map((u, k) => {
                const ids = TOPICS.filter(t => t.unit === u).map(t => t.id);
                const on = ids.every(x => RV.scope.has(x));
                return `<button class="chip u-${u} ${on ? 'on' : ''}" data-unit="${u}">Unidad ${['I', 'II', 'III', 'IV'][k]} · ${esc(D.units[u])}</button>`;
              }).join('')}
              <button class="chip" data-none>Ninguno</button>
            </div>
            <div class="scope-list">
              ${TOPICS.map(t => {
                const cs = ALLCARDS.filter(c => c.t === t.id);
                const d = cs.filter(c => isDue(c.id)).length;
                return `<label class="scope-item u-${t.unit} ${RV.scope.has(t.id) ? 'on' : ''}"><input type="checkbox" data-t="${t.id}" ${RV.scope.has(t.id) ? 'checked' : ''}>
                  <span class="tid">${t.id}</span><span>${esc(t.title)}</span><span class="n">${d}/${cs.length}</span></label>`;
              }).join('')}
            </div>
          </div>
          <div class="panel">
            <h3>Cómo</h3>
            <div class="start-row">
              <div class="seg" id="seg-mode">
                <button data-m="due" class="${RV.mode === 'due' ? 'on' : ''}">Pendientes y nuevas</button>
                <button data-m="all" class="${RV.mode === 'all' ? 'on' : ''}">Todas, mezcladas</button>
              </div>
              <div class="seg" id="seg-size">
                ${[10, 20, 40, 0].map(s => `<button data-s="${s}" class="${RV.size === s ? 'on' : ''}">${s || 'Sin límite'}</button>`).join('')}
              </div>
            </div>
          </div>
          <div class="panel start-row">
            <button class="btn primary" id="rv-start" ${n ? '' : 'disabled style="opacity:.5;cursor:default"'}>${ICON.play} Empezar · ${plural(n, 'tarjeta')}</button>
            <span class="info">${seenDue} para repasar · ${nNew} nuevas · ${sel.filter(c => mastered(c.id)).length} dominadas de ${sel.length}</span>
          </div>
        </div>`;
      $$('[data-t]').forEach(cb => cb.onchange = () => { cb.checked ? RV.scope.add(cb.dataset.t) : RV.scope.delete(cb.dataset.t); draw(); });
      $$('[data-unit]').forEach(b => b.onclick = () => {
        const ids = TOPICS.filter(t => t.unit === b.dataset.unit).map(t => t.id);
        const on = ids.every(x => RV.scope.has(x)); ids.forEach(x => on ? RV.scope.delete(x) : RV.scope.add(x)); draw();
      });
      $('[data-all]').onclick = () => { RV.scope = new Set(TOPICS.map(t => t.id)); draw(); };
      $('[data-none]').onclick = () => { RV.scope = new Set(); draw(); };
      $$('#seg-mode button').forEach(b => b.onclick = () => { RV.mode = b.dataset.m; draw(); });
      $$('#seg-size button').forEach(b => b.onclick = () => { RV.size = +b.dataset.s; draw(); });
      $('#rv-start').onclick = () => {
        if (!n) return;
        // primero las vencidas (por caja), después nuevas; todo mezclado dentro de cada grupo
        let deck = shuffle(pool.slice());
        if (RV.mode === 'due') deck = shuffle(pool.filter(c => cardState(c.id))).concat(shuffle(pool.filter(c => !cardState(c.id))));
        startSession(deck.slice(0, n), RV.scope.size === TOPICS.length ? 'Todos los temas' : plural(RV.scope.size, 'tema'));
      };
    };
    draw();
  }

  let SESSION = null;
  function startSession(deck, label) {
    if (!deck.length) {
      view.innerHTML = `<div class="review"><div class="panel empty"><div class="em">🎉</div>No hay tarjetas para este tema.</div></div>`;
      return;
    }
    SESSION = { deck: deck.slice(), i: 0, label, res: {}, total: deck.length, done: 0 };
    drawCard();
  }
  const nextLabel = (id, r) => {
    const c = cardState(id) || { box: 0 };
    if (r === 1) return 'otra vez hoy';
    if (r === 2) return 'mañana';
    const b = Math.min((c.box || 0) + 1, INTERVALS.length - 1);
    const d = INTERVALS[b]; return d <= 1 ? 'en 1 día' : `en ${d} días`;
  };
  function drawCard() {
    const S = SESSION; if (!S) return;
    if (S.i >= S.deck.length) return drawSummary();
    const c = S.deck[S.i]; const t = T[c.t];
    CUR = c.t;
    view.innerHTML = `
      <div class="review u-${t.unit}">
        <div class="session-top">
          <a class="btn sm ghost" href="#/repaso">${ICON.left} Salir</a>
          <div class="bar"><i style="width:${100 * S.done / S.total}%"></i></div>
          <span class="count">${S.done}/${S.total}</span>
        </div>
        <div class="flash-stage">
          <div class="flash" tabindex="0" id="flash">
            <div class="face front">
              <div class="face-top"><a class="chip u" href="#/t/${t.id}">${t.id} · ${esc(t.title)}</a><span class="lbl">Pregunta</span></div>
              <div class="q">${inline(c.q)}</div>
              <div class="hint">Pensá la respuesta y tocá la tarjeta (o <kbd>Espacio</kbd>)</div>
            </div>
            <div class="face back">
              <div class="face-top"><span class="chip u">${t.id}</span><span class="lbl">Respuesta</span></div>
              <div class="qsmall">${inline(c.q)}</div>
              <div class="a">${md2html(c.a)}</div>
            </div>
          </div>
        </div>
        <div class="rate" id="rate">
          <button class="r1" data-r="1">No la sabía <small>${nextLabel(c.id, 1)} · tecla 1</small></button>
          <button class="r2" data-r="2">Dudé <small>${nextLabel(c.id, 2)} · tecla 2</small></button>
          <button class="r3" data-r="3">La sabía <small>${nextLabel(c.id, 3)} · tecla 3</small></button>
        </div>
      </div>`;
    const fl = $('#flash');
    fl.onclick = e => { if (e.target.closest('a, button')) return; flip(); };
    fl.focus({ preventScroll: true });
    $$('#rate button').forEach(b => b.onclick = () => rate(+b.dataset.r));
  }
  function flip() {
    const fl = $('#flash'); if (!fl) return;
    fl.classList.toggle('flipped');
    if (fl.classList.contains('flipped')) $('#rate').classList.add('show');
  }
  function rate(r) {
    const S = SESSION; if (!S || !$('#rate.show')) return;
    const c = S.deck[S.i]; const st = cardState(c.id) || { box: 0, due: today(), n: 0 };
    st.n = (st.n || 0) + 1; st.last = Date.now();
    if (r === 1) { st.box = 0; st.due = today(); }
    else if (r === 2) { st.box = Math.max(1, Math.min(st.box, 2)); st.due = today() + 1; }
    else { st.box = Math.min((st.box || 0) + 1, INTERVALS.length - 1); st.due = today() + Math.max(1, INTERVALS[st.box]); }
    ST.cards[c.id] = st; save();
    if (!(c.id in S.res)) { S.res[c.id] = r; }
    if (r === 1) { S.deck.splice(Math.min(S.i + 4, S.deck.length), 0, c); }
    else S.done++;
    S.i++;
    drawCard();
  }
  function drawSummary() {
    const S = SESSION; const vals = Object.values(S.res);
    const n1 = vals.filter(v => v === 1).length, n2 = vals.filter(v => v === 2).length, n3 = vals.filter(v => v === 3).length;
    const pct = vals.length ? Math.round(100 * n3 / vals.length) : 0;
    const failed = Object.keys(S.res).filter(k => S.res[k] === 1).map(k => ALLCARDS.find(c => c.id === k));
    view.innerHTML = `
      <div class="review"><div class="panel summary">
        <div class="big">${pct}%</div>
        <p style="color:var(--muted);margin:6px 0 0">sabías a la primera · ${esc(S.label)}</p>
        <div class="summary-bars">
          <div><b style="color:var(--bad)">${n1}</b>No la sabía</div>
          <div><b style="color:var(--mid)">${n2}</b>Dudé</div>
          <div><b style="color:var(--ok)">${n3}</b>La sabía</div>
        </div>
        <div class="start-row" style="justify-content:center">
          ${failed.length ? '<button class="btn primary" id="rv-again">Repetir las que no sabía</button>' : ''}
          <a class="btn" href="#/repaso">Otra sesión</a>
          <a class="btn ghost" href="#/">Inicio</a>
        </div>
      </div></div>`;
    renderSidebar(null);
    if (failed.length) $('#rv-again').onclick = () => startSession(shuffle(failed), S.label + ' · repaso');
  }

  // ------------------------------------------------------------------ galería
  let GAL = { q: '', unit: null };
  function viewGallery() {
    CUR = null; renderSidebar(null);
    view.innerHTML = `
      <div class="home">
        <h1 class="page-h">Figuras</h1>
        <p class="page-sub">Las ${Object.keys(D.figs).length} figuras citadas en los resúmenes, agrupadas por tema. Tocá una para verla grande con su leyenda.</p>
        <div class="gallery-tools">
          <input class="input" id="g-q" placeholder="Filtrar por leyenda (ej.: rumen, laringe, perro)…" value="${esc(GAL.q)}">
          <div class="chips">${UNITS.map((u, k) => `<button class="chip u-${u} ${GAL.unit === u ? 'on' : ''}" data-u="${u}">Unidad ${['I', 'II', 'III', 'IV'][k]}</button>`).join('')}</div>
        </div>
        <div id="g-out"></div>
      </div>`;
    const out = $('#g-out');
    const draw = () => {
      const terms = norm(GAL.q).split(/\s+/).filter(x => x.length > 1);
      const seen = new Set(); let html = ''; let total = 0;
      TOPICS.filter(t => !GAL.unit || t.unit === GAL.unit).forEach(t => {
        const ks = t.figs.filter(k => !seen.has(k) && (!terms.length || terms.every(w => norm(D.figs[k].cap + ' ' + k).includes(w))));
        ks.forEach(k => seen.add(k));
        if (!ks.length) return;
        total += ks.length;
        html += `<section class="gal-group u-${t.unit}"><h3><span class="chip u">${t.id}</span><a href="#/t/${t.id}">${esc(t.title)}</a></h3>
          <div class="gal-grid">${ks.map(k => `<button class="gal-item" data-k="${esc(k)}" data-list="${esc(ks.join('|'))}">
            <div class="im"><img loading="lazy" src="${D.figs[k].src}" alt=""></div>
            <div class="cap"><b>${figLabel(k)}</b> · ${terms.length ? hl(D.figs[k].cap || 'Sin leyenda', terms) : esc(D.figs[k].cap || 'Sin leyenda')}</div></button>`).join('')}</div></section>`;
      });
      out.innerHTML = html || '<div class="empty"><div class="em">🔍</div>Ninguna figura coincide.</div>';
      $$('.gal-item', out).forEach(b => b.onclick = () => { const list = b.dataset.list.split('|'); openLightbox(list, list.indexOf(b.dataset.k)); });
    };
    let tm; $('#g-q').oninput = e => { clearTimeout(tm); tm = setTimeout(() => { GAL.q = e.target.value; draw(); }, 120); };
    $$('[data-u]').forEach(b => b.onclick = () => { GAL.unit = GAL.unit === b.dataset.u ? null : b.dataset.u; viewGallery(); });
    draw();
  }

  // ------------------------------------------------------------------ overlays
  const root = $('#overlay-root');
  function closeOverlay() { root.innerHTML = ''; document.body.style.overflow = ''; }
  function openOverlay(html, cls = '') {
    root.innerHTML = `<div class="ov ${cls}">${html}</div>`;
    document.body.style.overflow = 'hidden';
    return root.firstElementChild;
  }

  // buscador
  function openSearch(initial = '') {
    const ov = openOverlay(`<div class="ov-dim"></div><div class="palette" role="dialog">
      <div class="pin">${ICON.search}<input id="sq" placeholder="Buscar: rumen, nervio facial, margo plicatus…" autocomplete="off" spellcheck="false"><kbd>Esc</kbd></div>
      <div class="res" id="sres"><div class="none">Escribí al menos 2 letras. Busca en todos los temas, sin importar tildes.</div></div>
      <div class="foot"><span><kbd>↑</kbd><kbd>↓</kbd> moverse</span><span><kbd>Enter</kbd> abrir</span><span><kbd>Esc</kbd> cerrar</span></div></div>`);
    $('.ov-dim', ov).onclick = closeOverlay;
    const inp = $('#sq'); const res = $('#sres'); let items = []; let sel = 0;
    const go = it => {
      closeOverlay();
      if (it.fig) { openLightbox([it.fig], 0); return; }
      const qq = encodeURIComponent(inp.value.trim());
      location.hash = `#/t/${it.t}${it.id ? '/' + it.id : ''}?q=${qq}`;
    };
    const draw = () => {
      const q = inp.value.trim();
      if (q.length < 2) { res.innerHTML = '<div class="none">Escribí al menos 2 letras. Busca en todos los temas, sin importar tildes.</div>'; items = []; return; }
      const r = search(q); items = []; let h = '';
      if (r.topics.length) {
        h += '<div class="grp">Temas</div>';
        r.topics.forEach(t => { items.push({ t: t.id }); h += `<div class="r u-${t.unit}" data-i="${items.length - 1}"><span class="tid">${t.id}</span><div><div class="rt">${hl(t.title, r.terms)}</div></div></div>`; });
      }
      if (r.secs.length) {
        h += `<div class="grp">En el texto · ${r.secs.length}${r.secs.length === 40 ? '+' : ''}</div>`;
        r.secs.forEach(s => {
          items.push({ t: s.t, id: s.id });
          h += `<div class="r u-${T[s.t].unit}" data-i="${items.length - 1}"><span class="tid">${s.t}</span><div><div class="rt">${esc(s.title)}</div><div class="rs">${snippet(s.text, r.terms)}</div></div></div>`;
        });
      }
      if (r.figs.length) {
        h += '<div class="grp">Figuras</div>';
        r.figs.forEach(k => { items.push({ fig: k }); h += `<div class="r" data-i="${items.length - 1}"><img src="${D.figs[k].src}" alt=""><div><div class="rt">${figLabel(k)}</div><div class="rs">${snippet(D.figs[k].cap, r.terms, 140)}</div></div></div>`; });
      }
      res.innerHTML = h || `<div class="none">Sin resultados para “${esc(q)}”.</div>`;
      sel = 0; mark();
      $$('.r', res).forEach(el => {
        el.onclick = () => go(items[+el.dataset.i]);
        el.onmousemove = () => { if (sel !== +el.dataset.i) { sel = +el.dataset.i; mark(false); } };
      });
    };
    const mark = (scroll = true) => {
      $$('.r', res).forEach(el => el.classList.toggle('sel', +el.dataset.i === sel));
      const s = $('.r.sel', res); if (s && scroll) s.scrollIntoView({ block: 'nearest' });
    };
    let tm; inp.oninput = () => { clearTimeout(tm); tm = setTimeout(draw, 90); };
    inp.onkeydown = e => {
      if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, items.length - 1); mark(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); mark(); e.preventDefault(); }
      else if (e.key === 'Enter' && items[sel]) go(items[sel]);
    };
    inp.value = initial; inp.focus(); if (initial) draw();
  }

  // visor de figuras
  let LB = null;
  function openLightbox(list, i) {
    if (!list.length) return;
    LB = { list, i, zoom: 1 };
    const ov = openOverlay(`<div class="lb ov" style="position:fixed">
      <span class="lb-count"></span>
      <button class="lb-btn lb-close" title="Cerrar (Esc)">${ICON.x}</button>
      ${list.length > 1 ? `<button class="lb-btn lb-prev" title="Anterior (←)">${ICON.left}</button><button class="lb-btn lb-next" title="Siguiente (→)">${ICON.right}</button>` : ''}
      <div class="lb-stage"><img alt=""></div>
      <div class="lb-bar"><div class="cap"></div><button class="btn sm" id="lb-src">${ICON.book} Ver página</button></div>
    </div>`);
    const stage = $('.lb-stage', ov); const img = $('img', stage);
    $('.lb-close', ov).onclick = closeOverlay;
    if (list.length > 1) { $('.lb-prev', ov).onclick = () => lbGo(-1); $('.lb-next', ov).onclick = () => lbGo(1); }
    stage.onclick = e => {
      if (e.target !== img) { if (LB.zoom === 1) closeOverlay(); else setZoom(1); return; }
      setZoom(LB.zoom > 1 ? 1 : 2.2, e);
    };
    stage.onmousemove = e => { if (LB.zoom > 1) origin(e); };
    stage.onwheel = e => { e.preventDefault(); setZoom(Math.min(5, Math.max(1, LB.zoom * (e.deltaY < 0 ? 1.15 : 1 / 1.15))), e); };
    function origin(e) {
      const r = img.getBoundingClientRect();
      const x = ((e.clientX - r.left) / r.width) * 100, y = ((e.clientY - r.top) / r.height) * 100;
      img.style.transformOrigin = `${Math.min(100, Math.max(0, x))}% ${Math.min(100, Math.max(0, y))}%`;
    }
    function setZoom(z, e) {
      LB.zoom = z; if (e) origin(e);
      img.style.transform = z > 1 ? `scale(${z})` : '';
      stage.classList.toggle('zoomed', z > 1);
    }
    LB.setZoom = setZoom;
    lbShow();
  }
  function lbShow() {
    const ov = root.firstElementChild; if (!ov || !LB) return;
    const k = LB.list[LB.i]; const f = D.figs[k];
    const img = $('.lb-stage img', ov); img.src = f.src; LB.setZoom(1);
    $('.lb-count', ov).textContent = LB.list.length > 1 ? `${LB.i + 1} / ${LB.list.length}` : '';
    $('.lb-bar .cap', ov).innerHTML = `<b>${figLabel(k)}</b> — ${esc(f.cap || 'Sin leyenda')}
      <div class="src">${esc(D.books[f.book])} · pág. ${imp(f.book, f.page) || '?'} del libro (PDF ${f.page}) · leyenda de OCR (puede tener errores) · rueda o clic para hacer zoom</div>`;
    $('#lb-src').onclick = () => openSource([{ book: f.book, p: f.page }], 0);
  }
  function lbGo(d) { if (!LB) return; LB.i = (LB.i + d + LB.list.length) % LB.list.length; lbShow(); }

  // páginas fuente
  let PAGES_P = null;
  const loadPages = () => PAGES_P || (PAGES_P = new Promise((res, rej) => {
    if (window.PAGES) return res(window.PAGES);
    const s = document.createElement('script'); s.src = 'pages.js';
    s.onload = () => res(window.PAGES || {}); s.onerror = () => rej(new Error('pages.js')); document.head.appendChild(s);
  }));
  function openSource(pages, i) {
    if (!pages.length) return;
    const prevOv = root.innerHTML && LB ? { list: LB.list, i: LB.i } : null;
    const ov = openOverlay(`<div class="ov-dim"></div><div class="drawer">
      <div class="drawer-h"><div class="t"><b></b><small></small></div>
        ${prevOv ? `<button class="btn sm" id="src-back">${ICON.left} Figura</button>` : ''}
        <button class="icon-btn" id="src-prev" title="Anterior">${ICON.left}</button>
        <button class="icon-btn" id="src-next" title="Siguiente">${ICON.right}</button>
        <button class="icon-btn" id="src-x" title="Cerrar">${ICON.x}</button></div>
      ${pages.length > 1 ? `<div class="drawer-tabs">${pages.map((p, k) => `<button data-k="${k}">${p.book === 'dyce' ? 'Dyce' : 'Getty'} ${impLabel(p.book, p.p)}</button>`).join('')}</div>` : ''}
      <div class="drawer-b"><div class="empty">Cargando…</div></div></div>`);
    $('.ov-dim', ov).onclick = closeOverlay; $('#src-x').onclick = closeOverlay;
    if (prevOv) $('#src-back').onclick = () => openLightbox(prevOv.list, prevOv.i);
    let cur = i; let P = null;
    const show = () => {
      const pg = pages[cur]; const key = `${pg.book}:${pg.p}`; const rec = P && P[key];
      $('.drawer-h b', ov).textContent = D.books[pg.book];
      $('.drawer-h small', ov).textContent = `Página ${imp(pg.book, pg.p) || '?'} del libro · PDF ${pg.p}${pages.length > 1 ? ` · ${cur + 1} de ${pages.length} citadas` : ''}`;
      $$('.drawer-tabs button', ov).forEach(b => b.classList.toggle('on', +b.dataset.k === cur));
      const on = $('.drawer-tabs button.on', ov); if (on) on.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      $('#src-prev').disabled = cur === 0; $('#src-next').disabled = cur === pages.length - 1;
      $('#src-prev').style.opacity = cur === 0 ? .4 : 1; $('#src-next').style.opacity = cur === pages.length - 1 ? .4 : 1;
      const figs = Object.entries(D.figs).filter(([, f]) => f.book === pg.book && f.page === pg.p).map(([k]) => k);
      $('.drawer-b', ov).innerHTML = !P ? '<div class="empty">Cargando…</div>' : rec
        ? `<div class="note">Texto obtenido por OCR del libro escaneado: puede tener letras cambiadas.</div>
           ${figs.length ? `<div class="drawer-figs">${figs.map(k => `<button data-fig="${esc(k)}" title="${figLabel(k)}"><img src="${D.figs[k].src}" alt=""></button>`).join('')}</div>` : ''}
           <pre>${esc(rec.t)}</pre>`
        : '<div class="empty">Esta página no está incluida en el paquete.</div>';
      $('.drawer-b', ov).scrollTop = 0;
      $$('.drawer-figs button', ov).forEach(b => b.onclick = () => openLightbox(figs, figs.indexOf(b.dataset.fig)));
    };
    $('#src-prev').onclick = () => { if (cur > 0) { cur--; show(); } };
    $('#src-next').onclick = () => { if (cur < pages.length - 1) { cur++; show(); } };
    $$('.drawer-tabs button', ov).forEach(b => b.onclick = () => { cur = +b.dataset.k; show(); });
    show();
    loadPages().then(p => { P = p; if (root.contains(ov)) show(); })
      .catch(() => { $('.drawer-b', ov).innerHTML = '<div class="empty">No se pudo cargar <code>pages.js</code>.</div>'; });
    LB = null;
  }

  // vista previa al pasar el mouse por una figura
  const peek = document.createElement('div'); peek.id = 'peek'; document.body.appendChild(peek);
  let peekT;
  document.addEventListener('mouseover', e => {
    const c = e.target.closest && e.target.closest('.figchip');
    if (!c || !matchMedia('(hover: hover)').matches) return;
    const f = D.figs[c.dataset.fig]; if (!f) return;
    clearTimeout(peekT);
    peekT = setTimeout(() => {
      peek.innerHTML = `<img src="${f.src}" alt=""><div><b>${figLabel(c.dataset.fig)}</b> · ${esc(f.cap || '')}</div>`;
      const r = c.getBoundingClientRect();
      let x = Math.min(innerWidth - 276, Math.max(8, r.left));
      let y = r.bottom + 8; if (y + 270 > innerHeight) y = Math.max(8, r.top - 278);
      peek.style.left = x + 'px'; peek.style.top = y + 'px'; peek.classList.add('on');
    }, 180);
  });
  document.addEventListener('mouseout', e => {
    if (e.target.closest && e.target.closest('.figchip')) { clearTimeout(peekT); peek.classList.remove('on'); }
  });

  // clics delegados: figuras y citas en cualquier parte
  document.addEventListener('click', e => {
    const f = e.target.closest('[data-fig]');
    if (f && !f.closest('.drawer-figs')) {
      e.preventDefault(); peek.classList.remove('on');
      const t = CUR && T[CUR];
      const strip = f.closest('.figstrip');
      const list = strip ? strip.dataset.list.split('|') : (t && t.figs.includes(f.dataset.fig) ? t.figs : [f.dataset.fig]);
      openLightbox(list, list.indexOf(f.dataset.fig)); return;
    }
    const c = e.target.closest('.cite');
    if (c) { e.preventDefault(); const ps = parseCite(c.dataset.cite); if (ps.length) openSource(ps, 0); else toast('Cita sin número de página'); }
  });

  // teclado
  document.addEventListener('keydown', e => {
    const typing = /^(INPUT|TEXTAREA)$/.test(document.activeElement && document.activeElement.tagName);
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openSearch(); return; }
    if (e.key === 'Escape') { if (root.innerHTML) { closeOverlay(); LB = null; } document.body.classList.remove('nav-open'); return; }
    if (root.innerHTML && LB) {
      if (e.key === 'ArrowRight') lbGo(1); else if (e.key === 'ArrowLeft') lbGo(-1);
      return;
    }
    if (typing || root.innerHTML) return;
    if (e.key === '/') { e.preventDefault(); openSearch(); return; }
    if ($('#flash')) {
      if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); flip(); }
      else if (/^[123]$/.test(e.key)) rate(+e.key);
    }
  });

  // ------------------------------------------------------------------ router
  function route() {
    document.body.classList.remove('nav-open');
    if (root.innerHTML) closeOverlay();
    const raw = location.hash.replace(/^#\/?/, '');
    const [path, qs] = raw.split('?');
    const parts = path.split('/').filter(Boolean).map(decodeURIComponent);
    const q = qs ? new URLSearchParams(qs).get('q') : null;
    $('#progress-bar').style.width = 0;
    if (parts[0] !== 't') CUR = null;
    if (parts[0] === 't') return viewTopic(parts[1], parts[2], q);
    if (parts[0] === 'repaso') { window.scrollTo(0, 0); return viewReview(parts[1]); }
    if (parts[0] === 'figuras') { window.scrollTo(0, 0); return viewGallery(); }
    window.scrollTo(0, 0); viewHome();
  }
  let lastPath = null;
  window.addEventListener('hashchange', () => {
    // dentro del mismo tema, cambiar solo la sección no re-renderiza
    const raw = location.hash.replace(/^#\/?/, ''); const [path, qs] = raw.split('?'); const p = path.split('/');
    if (p[0] === 't' && lastPath === `t/${p[1]}` && p[2] && !qs) {
      const el = document.getElementById(p[2]); if (el) { el.scrollIntoView({ behavior: 'smooth' }); return; }
    }
    lastPath = p[0] === 't' ? `t/${p[1]}` : p[0];
    route();
  });
  lastPath = (location.hash.replace(/^#\/?/, '').split('?')[0].split('/').slice(0, 2).join('/')) || '';
  route();
})();
