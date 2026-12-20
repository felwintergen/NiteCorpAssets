// ------------------------------------------------------------ app state
const $ = id => document.getElementById(id);
const LS = 'nitecorp-fontkit-project';
let font = null, cur = 0, sel = new Set(), tool = 'sel', dirty = false, view = { s: .5, ox: 200, oy: 600 }, clip = null, pen = null;
let undoS = [], redoS = [], lastChecks = [], rulesText = null, rulesKey = null;
const TABS = [['t-glyphs', 'Glyphs'], ['t-edit', 'Draw'], ['t-spacing', 'Spacing'], ['t-preview', 'Preview'], ['t-specimen', 'Specimen'], ['t-info', 'Font info'], ['t-checks', 'Checks'], ['t-license', 'License'], ['t-help', 'Help']];   // (2.10.0) workspaces
function toast(m, ms = 2600) { const t = $('toast'); t.textContent = m; t.style.display = 'block'; clearTimeout(toast.h); toast.h = setTimeout(() => t.style.display = 'none', ms); }
function ask(html, buttons) { return new Promise(res => { $('dlg-body').innerHTML = html; const b = $('dlg-btns'); b.innerHTML = '';
  buttons.forEach(([v, l, pri]) => { const e = document.createElement('button'); e.value = v; e.textContent = l; if (pri) e.className = 'pri'; b.appendChild(e); });
  const d = $('dlg'); d.onclose = () => res(d.returnValue); d.returnValue = ''; d.showModal(); }); }
function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

// ------------------------------------------------------------ undo / autosave
function snap() { undoS.push(JSON.stringify(font)); if (undoS.length > 80) undoS.shift(); redoS = []; }
function changed(redrawGrid = true) { dirty = true; save(); if (redrawGrid) drawCell(cur); refreshSide(); draw(); status(); }
function undo() { if (!undoS.length) return; redoS.push(JSON.stringify(font)); font = JSON.parse(undoS.pop()); sel.clear(); afterLoad(false); toast('Undone'); }
function redo() { if (!redoS.length) return; undoS.push(JSON.stringify(font)); font = JSON.parse(redoS.pop()); sel.clear(); afterLoad(false); toast('Redone'); }
let saveT; function save() { clearTimeout(saveT); saveT = setTimeout(() => { try { localStorage.setItem(LS, JSON.stringify({ font, cur })); $('st-c').textContent = 'Saved in this browser'; } catch (e) { $('st-c').textContent = 'Not saved in the browser (use Save project)'; } }, 400); }

// ------------------------------------------------------------ tabs
function buildTabs() { const n = $('tabs'); n.innerHTML = '';
  const list = TABS.concat(rulesText !== null ? [['t-rules', 'Rules']] : []);
  for (const [id, l] of list) { const b = document.createElement('button'); b.role = 'tab'; b.textContent = l; b.dataset.t = id; b.onclick = () => showTab(id); n.appendChild(b); } }
function showTab(id) { document.querySelectorAll('section').forEach(s => s.classList.toggle('show', s.id === id));
  document.querySelectorAll('#tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.t === id));
  if (id === 't-edit') { fitSoon(); } if (id === 't-preview') { fillPresets(); drawPreview(); } if (id === 't-spacing') fillSpacing(); if (id === 't-checks') doChecks(); if (id === 't-info') fillInfo(); if (id === 't-license') fillLicense(); if (id === 't-glyphs') filterGrid(); if (id === 't-specimen') requestAnimationFrame(spDraw); showTab.cur = id; if (typeof shellTab === 'function') shellTab(id); }

// ------------------------------------------------------------ geometry
function pathOf(ctx, c, T) {
  const n = c.length; if (n < 2) return; const P = k => c[(k + n) % n];
  const on = k => P(k)[2] ? P(k) : (P(k - 1)[2] ? P(k - 1) : [(P(k - 1)[0] + P(k)[0]) / 2, (P(k - 1)[1] + P(k)[1]) / 2]);
  let st = c.findIndex(p => p[2]); let start;
  if (st < 0) { start = [(c[n - 1][0] + c[0][0]) / 2, (c[n - 1][1] + c[0][1]) / 2]; st = 0; } else { start = c[st]; st = st + 1; }
  ctx.moveTo(...T(start)); let k = st;
  for (let i = 0; i < n; i++, k++) { const p = P(k);
    if (p[2]) { ctx.lineTo(...T(p)); continue; }
    const nx = P(k + 1); const end = nx[2] ? nx : [(p[0] + nx[0]) / 2, (p[1] + nx[1]) / 2]; const [cx, cy] = T(p), [ex, ey] = T(end); ctx.quadraticCurveTo(cx, cy, ex, ey); if (nx[2]) { k++; i++; } }
  ctx.closePath();
}
function glyphPath(ctx, g, T) { ctx.beginPath(); for (const c of g.c) pathOf(ctx, c, T); }

// ------------------------------------------------------------ glyph grid
// app colors for the canvases, by mode (dark: grays; light mode: Chief 2026-12-12)
const PAL = { dark: { ink: '#e8e6e0', inkA: '#e8e6e033', edbg: '#121212', l1: '#454545', l2: '#6a6a6a', l3: '#9a9a9a' },
  light: { ink: '#1d1d1d', inkA: '#1d1d1d22', edbg: '#ffffff', l1: '#c9c9c9', l2: '#9a9a9a', l3: '#5f5f5f' } };
function pal() { return PAL[document.body.classList.contains('light') ? 'light' : 'dark']; }
function setTheme(light) { document.body.classList.toggle('light', light); $('b-theme').textContent = light ? 'Dark mode' : 'Light mode';
  try { localStorage.setItem('nc-fontkit-theme', light ? 'light' : 'dark'); } catch (e) { }
  if (font) { try { buildGrid(); draw(); } catch (e) { } } }
function cellCanvas(g, cv) { const ctx = cv.getContext('2d'), W = cv.width, H = cv.height; ctx.clearRect(0, 0, W, H);
  const I = font.info, span = I.hasc - I.hdesc, k = (H - 8) / span, w = Math.max(g.adv, 1) * k, x0 = (W - w) / 2;
  ctx.fillStyle = pal().ink; glyphPath(ctx, g, p => [x0 + p[0] * k, 4 + (I.hasc - p[1]) * k]); ctx.fill('nonzero'); }
// Cells draw only while on screen, so fonts with thousands of glyphs stay quick.
const cellObs = typeof IntersectionObserver !== 'undefined' ? new IntersectionObserver(es => { for (const e of es) { const d = e.target, g = font.glyphs[+d.dataset.i]; let cv = d.querySelector('canvas');
  if (e.isIntersecting) { if (!cv && g) { cv = document.createElement('canvas'); cv.width = cv.height = 144; d.prepend(cv); cellCanvas(g, cv); } } else if (cv) cv.remove(); } }, { rootMargin: '300px' }) : null;
function buildGrid() { const grid = $('grid'); grid.innerHTML = ''; if (cellObs) cellObs.disconnect();
  font.glyphs.forEach((g, i) => { const d = document.createElement('div'); d.className = 'cell'; d.dataset.i = i; d.title = glyphTitle(g);
    const sp = document.createElement('span'); sp.textContent = glyphLabel(g) === ' ' ? 'space' : glyphLabel(g);
    d.append(sp); d.onclick = () => { cur = i; sel.clear(); markCur(); showTab('t-edit'); }; grid.appendChild(d);
    if (cellObs) cellObs.observe(d); else { const cv = document.createElement('canvas'); cv.width = cv.height = 144; d.prepend(cv); cellCanvas(g, cv); } });
  markCur(); markBad(); $('g-count').textContent = font.glyphs.length + ' glyphs'; fillSets(); filterGrid(); }
// ------------------------------------------------------------ character sets (Glyphs tab Show bar, Spacing tab Add a set bar)
let showSet = '', setCache = {};
function setOf(id) { return setCache[id] || (setCache[id] = new Set(setChars(id))); }
function fillSets() { const bar = $('g-sets'); bar.innerHTML = ''; const have = new Set(); for (const g of font.glyphs) for (const u of g.u) have.add(u);
  const opts = [['', 'In the font']].concat(CSETS.sets.map(s => [s.id, s.name]), [['keyboards', 'Every keyboard'], ['all', 'Everything']]);
  for (const [id, name] of opts) { const b = document.createElement('button'); let n = '';
    if (id) { const S = setOf(id); let k = 0; for (const c of S) if (have.has(c)) k++; n = ' ' + k + '/' + S.size; b.title = (CSETS.sets.find(s => s.id === id) || {}).about || ''; }
    b.textContent = name + n; b.className = showSet === id ? 'on' : ''; b.onclick = () => { showSet = id; fillSets(); filterGrid(); }; bar.appendChild(b); }
  const add = $('g-addset'); if (!showSet) { add.style.display = 'none'; $('g-setinfo').textContent = ''; return; }
  let miss = 0; for (const c of setOf(showSet)) if (!have.has(c)) miss++;
  add.style.display = miss ? '' : 'none'; add.textContent = 'Add the ' + miss + ' missing as empty glyphs'; $('g-setinfo').textContent = miss ? miss + ' character(s) of this set are not in the font yet.' : 'Every character of this set is in the font.'; }
function fillKSets() { const bar = $('k-sets'); bar.innerHTML = ''; const add = (l, t, fn) => { const b = document.createElement('button'); b.textContent = l; if (t) b.title = t; b.onclick = fn; bar.appendChild(b); };
  add('Letters and figures', 'A-Z a-z 0-9', () => { $('k-glyphs').value += 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'; });
  for (const s of CSETS.sets) add(s.name, s.about, () => { $('k-glyphs').value += String.fromCodePoint(...setChars(s.id).filter(c => c > 32)); });
  add('Clear', '', () => { $('k-glyphs').value = ''; }); }
function glyphTitle(g) { return (g.u.length ? 'U+' + g.u[0].toString(16).toUpperCase().padStart(4, '0') + ' ' : '') + g.name; }
function drawCell(i) { const d = document.querySelector('.cell[data-i="' + i + '"]'), cv = d && d.querySelector('canvas'); if (cv) cellCanvas(font.glyphs[i], cv); }
function markCur() { document.querySelectorAll('.cell').forEach(c => c.classList.toggle('cur', +c.dataset.i === cur)); }
function markBad() { const bad = new Set(runChecks(font).filter(c => c.lvl === 'FAIL').map(c => c.glyph)); document.querySelectorAll('.cell').forEach(c => c.classList.toggle('bad', bad.has(glyphLabel(font.glyphs[+c.dataset.i])))); }
function filterGrid() { const q = $('g-find').value, S = showSet ? setOf(showSet) : null; document.querySelectorAll('.cell').forEach(c => { const g = font.glyphs[+c.dataset.i];
  c.style.display = (!S || g.u.some(u => S.has(u))) && (!q || glyphLabel(g).includes(q) || g.name.toLowerCase().includes(q.toLowerCase())) ? '' : 'none'; }); markBad(); }

// ------------------------------------------------------------ editor canvas
const ed = $('ed'); let ectx = ed.getContext('2d'), dpr = 1;
function sizeEd() { const r = $('edwrap').getBoundingClientRect(); dpr = window.devicePixelRatio || 1; ed.width = Math.max(1, r.width * dpr); ed.height = Math.max(1, r.height * dpr); draw(); }
const T = p => [view.ox + p[0] * view.s, view.oy - p[1] * view.s];
const U = (x, y) => [(x - view.ox) / view.s, (view.oy - y) / view.s];
function fit() { if (!font) return; const r = $('edwrap').getBoundingClientRect(), I = font.info, g = font.glyphs[cur];
  const w = Math.max(g.adv, I.upm * .6), h = I.hasc - I.hdesc; view.s = Math.min(r.width / (w * 1.3), r.height / (h * 1.15)); view.ox = (r.width - w * view.s) / 2; view.oy = (r.height - h * view.s) / 2 + I.hasc * view.s; draw(); }
function fitSoon() { requestAnimationFrame(() => { sizeEd(); fit(); refreshSide(); }); }
function draw() {
  if (!font) return; const g = font.glyphs[cur], I = font.info, W = ed.width / dpr, H = ed.height / dpr; ectx.setTransform(dpr, 0, 0, dpr, 0, 0); ectx.clearRect(0, 0, W, H);
  const P = pal(); ectx.fillStyle = P.edbg; ectx.fillRect(0, 0, W, H);
  const hl = (y, col, lab) => { const sy = T([0, y])[1]; ectx.strokeStyle = col; ectx.lineWidth = 1; ectx.beginPath(); ectx.moveTo(0, sy + .5); ectx.lineTo(W, sy + .5); ectx.stroke(); ectx.fillStyle = col; ectx.font = '11px system-ui'; ectx.fillText(lab + ' ' + y, 6, sy - 3); };
  hl(I.asc, P.l1, 'ascender'); hl(I.cap, P.l2, 'cap'); hl(I.xh, P.l1, 'x-height'); hl(0, P.l3, 'baseline'); hl(I.desc2, P.l1, 'descender');
  for (const x of [0, g.adv]) { const sx = T([x, 0])[0]; ectx.strokeStyle = P.l2; ectx.setLineDash([4, 4]); ectx.beginPath(); ectx.moveTo(sx + .5, 0); ectx.lineTo(sx + .5, H); ectx.stroke(); ectx.setLineDash([]); }
  const L = linesFor(font, g); if (L) { ectx.fillStyle = '#d4af3722'; for (const y of L) if (y !== null) { const sy = T([0, y])[1]; ectx.fillRect(0, sy - 2, W, 4); } }
  glyphPath(ectx, g, T); if ($('e-fill').checked) { ectx.fillStyle = P.inkA; ectx.fill('nonzero'); } ectx.strokeStyle = P.ink; ectx.lineWidth = 1.2; ectx.stroke();
  ectx.strokeStyle = '#58a6ff88'; ectx.lineWidth = 1;
  g.c.forEach((c, ci) => c.forEach((p, pi) => { if (!p[2]) { const a = c[(pi + c.length - 1) % c.length], b = c[(pi + 1) % c.length]; ectx.beginPath(); ectx.moveTo(...T(a)); ectx.lineTo(...T(p)); ectx.lineTo(...T(b)); ectx.stroke(); } }));
  g.c.forEach((c, ci) => c.forEach((p, pi) => { const [x, y] = T(p), s = sel.has(ci + ':' + pi); ectx.fillStyle = s ? '#d4af37' : p[2] ? P.ink : '#58a6ff';
    if (p[2]) ectx.fillRect(x - 3.5, y - 3.5, 7, 7); else { ectx.beginPath(); ectx.arc(x, y, 3.5, 0, 7); ectx.fill(); }
    if (pi === 0) { ectx.strokeStyle = '#6fbf73'; ectx.strokeRect(x - 6, y - 6, 12, 12); } }));
  if (pen && pen.length) { ectx.strokeStyle = '#d4af37'; ectx.beginPath(); ectx.moveTo(...T(pen[0])); for (const p of pen) ectx.lineTo(...T(p)); if (drag && drag.mouse) ectx.lineTo(drag.mouse[0], drag.mouse[1]); ectx.stroke();
    for (const p of pen) { const [x, y] = T(p); ectx.fillStyle = '#d4af37'; ectx.fillRect(x - 3, y - 3, 6, 6); } }
  if (drag && drag.box) { const [a, b] = drag.box; ectx.strokeStyle = '#d4af37'; ectx.setLineDash([3, 3]); ectx.strokeRect(Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])); ectx.setLineDash([]); }
}
function hit(x, y) { const g = font.glyphs[cur]; let best = null, bd = 8;
  g.c.forEach((c, ci) => c.forEach((p, pi) => { const [px, py] = T(p), d = Math.hypot(px - x, py - y); if (d < bd) { bd = d; best = ci + ':' + pi; } })); return best; }
function contourAt(x, y) { const g = font.glyphs[cur]; for (let ci = g.c.length - 1; ci >= 0; ci--) { ectx.beginPath(); pathOf(ectx, g.c[ci], T); ectx.setTransform(1, 0, 0, 1, 0, 0); if (ectx.isPointInPath(x * dpr, y * dpr)) { ectx.setTransform(dpr, 0, 0, dpr, 0, 0); return ci; } ectx.setTransform(dpr, 0, 0, dpr, 0, 0); } return -1; }
function snapY(y) { if (!$('e-snap').checked) return y; const I = font.info; for (const l of [0, I.xh, I.cap, I.asc, I.desc2]) if (Math.abs((y - l) * view.s) < 6) return l; return y; }
let drag = null, space = false;
ed.addEventListener('pointerdown', e => {
  if (!font) return; ed.setPointerCapture(e.pointerId); const r = ed.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
  if (tool === 'pan' || space || e.button === 1) { drag = { pan: [x, y, view.ox, view.oy] }; return; }
  if (tool === 'pen') { const [ux, uy] = U(x, y); if (!pen) pen = []; const p = [Math.round(ux), Math.round(snapY(uy)), e.shiftKey ? 0 : 1];
    if (pen.length > 2) { const [fx, fy] = T(pen[0]); if (Math.hypot(fx - x, fy - y) < 8) { closePen(); return; } } pen.push(p); draw(); return; }
  const h = hit(x, y);
  if (h) { if (e.shiftKey) { sel.has(h) ? sel.delete(h) : sel.add(h); } else if (!sel.has(h)) { sel.clear(); sel.add(h); } snap(); drag = { move: [x, y], moved: false }; refreshSide(); draw(); return; }
  const ci = contourAt(x, y);
  if (ci >= 0) { if (!e.shiftKey) sel.clear(); font.glyphs[cur].c[ci].forEach((p, pi) => sel.add(ci + ':' + pi)); snap(); drag = { move: [x, y], moved: false }; refreshSide(); draw(); return; }
  if (!e.shiftKey) sel.clear(); drag = { box: [[x, y], [x, y]], add: e.shiftKey }; draw(); refreshSide();
});
ed.addEventListener('pointermove', e => {
  const r = ed.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; const [ux, uy] = U(x, y); $('st-b').textContent = 'x ' + Math.round(ux) + '  y ' + Math.round(uy);
  if (pen) { drag = drag || {}; drag.mouse = [x, y]; draw(); }
  if (!drag) return;
  if (drag.pan) { view.ox = drag.pan[2] + x - drag.pan[0]; view.oy = drag.pan[3] + y - drag.pan[1]; draw(); return; }
  if (drag.box) { drag.box[1] = [x, y]; draw(); return; }
  if (drag.move) { const g = font.glyphs[cur]; const dx = Math.round((x - drag.move[0]) / view.s), dy = Math.round(-(y - drag.move[1]) / view.s); if (!dx && !dy) return;
    for (const k of sel) { const [ci, pi] = k.split(':').map(Number); const p = g.c[ci][pi]; p[0] += dx; p[1] += dy; }
    if (sel.size === 1) { const [ci, pi] = [...sel][0].split(':').map(Number); const p = g.c[ci][pi], sy = snapY(p[1]); p[1] = sy; }
    drag.move = [drag.move[0] + dx * view.s, drag.move[1] - dy * view.s]; drag.moved = true; draw(); refreshSide(false); }
});
ed.addEventListener('pointerup', e => {
  if (!drag) return;
  if (drag.box) { const [a, b] = drag.box, x0 = Math.min(a[0], b[0]), x1 = Math.max(a[0], b[0]), y0 = Math.min(a[1], b[1]), y1 = Math.max(a[1], b[1]);
    font.glyphs[cur].c.forEach((c, ci) => c.forEach((p, pi) => { const [px, py] = T(p); if (px >= x0 && px <= x1 && py >= y0 && py <= y1) sel.add(ci + ':' + pi); })); drag = null; draw(); refreshSide(); return; }
  if (drag.move) { if (drag.moved) changed(); else undoS.pop(); }
  drag = pen ? { mouse: drag.mouse } : null;
});
ed.addEventListener('dblclick', e => {
  const r = ed.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
  if (pen) { pen.pop(); closePen(); return; }
  const g = font.glyphs[cur]; let best = null, bd = 10;
  g.c.forEach((c, ci) => c.forEach((p, pi) => { const q = c[(pi + 1) % c.length], [ax, ay] = T(p), [bx, by] = T(q); const L2 = (bx - ax) ** 2 + (by - ay) ** 2 || 1;
    const t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L2)); const d = Math.hypot(ax + t * (bx - ax) - x, ay + t * (by - ay) - y); if (d < bd) { bd = d; best = [ci, pi, t]; } }));
  if (!best) return; snap(); const [ci, pi, t] = best, c = g.c[ci], p = c[pi], q = c[(pi + 1) % c.length];
  c.splice(pi + 1, 0, [Math.round(p[0] + (q[0] - p[0]) * t), Math.round(p[1] + (q[1] - p[1]) * t), 1]); sel.clear(); sel.add(ci + ':' + (pi + 1)); changed(); toast('Point added');
});
ed.addEventListener('wheel', e => { e.preventDefault(); const r = ed.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, [ux, uy] = U(x, y);
  view.s = Math.max(.02, Math.min(20, view.s * Math.exp(-e.deltaY * .0015))); view.ox = x - ux * view.s; view.oy = y + uy * view.s; draw(); status(); }, { passive: false });
function closePen() { if (pen && pen.length >= 3) { snap(); font.glyphs[cur].c.push(pen); sel.clear(); pen = null; drag = null; changed(); toast('Contour added (use Reverse if it should cut a hole)'); } else { pen = null; drag = null; draw(); } }
function setTool(t) { tool = t; pen = null; ['sel', 'pen', 'pan'].forEach(k => $('tool-' + k).classList.toggle('on', k === t)); ed.style.cursor = t === 'pan' ? 'grab' : 'crosshair'; draw(); }

// ------------------------------------------------------------ side panel
function selPts() { const g = font.glyphs[cur]; return [...sel].map(k => k.split(':').map(Number)).filter(([ci, pi]) => g.c[ci] && g.c[ci][pi]).map(([ci, pi]) => g.c[ci][pi]); }
function selContours() { return [...new Set([...sel].map(k => +k.split(':')[0]))]; }
function refreshSide() { if (!font) return; const g = font.glyphs[cur], b = bounds(g);
  $('e-name').textContent = (glyphLabel(g) === ' ' ? 'space' : glyphLabel(g)) + '  ' + glyphTitle(g); $('e-adv').value = g.adv; $('e-lsb').value = b ? b[0] : ''; $('e-rsb').value = b ? g.adv - b[2] : '';
  const ps = selPts(); $('e-x').value = ps.length === 1 ? ps[0][0] : ''; $('e-y').value = ps.length === 1 ? ps[0][1] : ''; $('e-x').placeholder = ps.length > 1 ? ps.length + ' points' : '';
  const ch = runChecks(font).filter(c => c.glyph === glyphLabel(g)); $('e-checks').innerHTML = ch.length ? ch.map(c => '<div class="' + c.lvl + '">' + c.lvl + ' rule ' + c.rule + ': ' + esc(c.msg) + '</div>').join('') : '<span class="OK">All checks pass</span>'; status(); }
function status() { if (!font) return; $('st-a').textContent = font.info.family + ' ' + font.info.version + ' | glyph ' + (cur + 1) + ' of ' + font.glyphs.length + ' | zoom ' + Math.round(view.s * 100) + '%' + (dirty ? ' | unsaved changes' : ''); $('fontname').textContent = fullName(font.info) + ' ' + font.info.version; }
function opSel(fn, msg) { const ps = selPts(); const g = font.glyphs[cur]; const pts = ps.length ? ps : g.c.flat(); if (!pts.length) return; snap(); fn(pts, g); changed(); if (msg) toast(msg); }
function bbox(pts) { const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]); return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]; }
function bindSide() {
  $('e-prev').onclick = () => go(-1); $('e-next').onclick = () => go(1);
  $('e-adv').onchange = e => { snap(); font.glyphs[cur].adv = Math.round(+e.target.value); changed(); };
  $('e-lsb').onchange = e => { const g = font.glyphs[cur], b = bounds(g); if (!b) return; snap(); const dx = Math.round(+e.target.value) - b[0]; g.c.forEach(c => c.forEach(p => p[0] += dx)); g.adv += dx; changed(); };
  $('e-rsb').onchange = e => { const g = font.glyphs[cur], b = bounds(g); if (!b) return; snap(); g.adv = b[2] + Math.round(+e.target.value); changed(); };
  $('e-x').onchange = e => { const ps = selPts(); if (ps.length !== 1) return; snap(); ps[0][0] = Math.round(+e.target.value); changed(); };
  $('e-y').onchange = e => { const ps = selPts(); if (ps.length !== 1) return; snap(); ps[0][1] = Math.round(+e.target.value); changed(); };
  $('e-toggle').onclick = () => { const ps = selPts(); if (!ps.length) return toast('Select points first'); snap(); ps.forEach(p => p[2] = p[2] ? 0 : 1); changed(); };
  $('e-delpt').onclick = delPts;
  $('e-fliph').onclick = () => opSel((pts, g) => { const b = bbox(pts); pts.forEach(p => p[0] = b[0] + b[2] - p[0]); reverseSel(); }, 'Flipped left-right');
  $('e-flipv').onclick = () => opSel((pts, g) => { const b = bbox(pts); pts.forEach(p => p[1] = b[1] + b[3] - p[1]); reverseSel(); }, 'Flipped top-bottom');
  $('e-rev').onclick = () => { const cs = selContours(); const g = font.glyphs[cur]; const list = cs.length ? cs : g.c.map((_, i) => i); snap(); list.forEach(ci => g.c[ci].reverse()); sel.clear(); changed(); toast('Direction reversed'); };
  $('e-doscale').onclick = () => { const k = +$('e-scale').value / 100; if (!(k > 0)) return; opSel(pts => { const b = bbox(pts), cx = b[0], cy = b[1]; pts.forEach(p => { p[0] = Math.round(cx + (p[0] - cx) * k); p[1] = Math.round(cy + (p[1] - cy) * k); }); }, 'Scaled'); };
  $('e-lines').onclick = () => { const g = font.glyphs[cur]; if (!linesFor(font, g)) return toast('This glyph keeps its own place (no set lines)'); snap(); sitOnLines(font, g); changed(); toast('Sitting on its lines'); };
  $('e-delc').onclick = () => { const cs = selContours().sort((a, b) => b - a); if (!cs.length) return toast('Click inside a shape to select it'); snap(); cs.forEach(ci => font.glyphs[cur].c.splice(ci, 1)); sel.clear(); changed(); };
  $('e-copy').onclick = copy; $('e-paste').onclick = paste; $('e-fit').onclick = fit;
  $('e-fill').onchange = draw;
  $('tool-sel').onclick = () => setTool('sel'); $('tool-pen').onclick = () => setTool('pen'); $('tool-pan').onclick = () => setTool('pan');
}
function reverseSel() { const g = font.glyphs[cur]; const cs = selContours(); (cs.length ? cs : g.c.map((_, i) => i)).forEach(ci => g.c[ci].reverse()); sel.clear(); }
function delPts() { const g = font.glyphs[cur]; if (!sel.size) return toast('Select points first'); snap(); const by = {};
  for (const k of sel) { const [ci, pi] = k.split(':').map(Number); (by[ci] = by[ci] || []).push(pi); }
  Object.keys(by).map(Number).sort((a, b) => b - a).forEach(ci => { by[ci].sort((a, b) => b - a).forEach(pi => g.c[ci].splice(pi, 1)); if (g.c[ci].length < 3) g.c.splice(ci, 1); }); sel.clear(); changed(); }
function copy() { const g = font.glyphs[cur]; const cs = selContours(); clip = JSON.stringify((cs.length ? cs.map(ci => g.c[ci]) : g.c)); toast('Copied ' + (cs.length || g.c.length) + ' contour(s)'); }
function paste() { if (!clip) return toast('Nothing copied'); snap(); const g = font.glyphs[cur]; const add = JSON.parse(clip); sel.clear(); add.forEach(c => { g.c.push(c); c.forEach((p, pi) => sel.add((g.c.length - 1) + ':' + pi)); }); changed(); toast('Pasted'); }
function go(d) { cur = (cur + d + font.glyphs.length) % font.glyphs.length; sel.clear(); pen = null; markCur(); refreshSide(); draw(); }

// ------------------------------------------------------------ keyboard
document.addEventListener('keydown', e => {
  if (e.ctrlKey && e.altKey && e.shiftKey && e.code === 'KeyK') { e.preventDefault(); unlockRules(); return; }
  const inField = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName); const mod = e.ctrlKey || e.metaKey;
  if (mod && e.key.toLowerCase() === 's') { e.preventDefault(); saveProject(); return; }
  if (mod && e.key.toLowerCase() === 'o') { e.preventDefault(); $('file').click(); return; }
  if (mod && e.key.toLowerCase() === 'e') { e.preventDefault(); exportTTF(); return; }
  if (inField) return;
  if (mod && e.key.toLowerCase() === 'z') { e.preventDefault(); e.shiftKey ? redo() : undo(); return; }
  if (mod && e.key.toLowerCase() === 'y') { e.preventDefault(); redo(); return; }
  if (showTab.cur !== 't-edit' || !font) return;
  if (mod && e.key.toLowerCase() === 'a') { e.preventDefault(); font.glyphs[cur].c.forEach((c, ci) => c.forEach((p, pi) => sel.add(ci + ':' + pi))); draw(); refreshSide(); return; }
  if (mod && e.key.toLowerCase() === 'c') { e.preventDefault(); copy(); return; }
  if (mod && e.key.toLowerCase() === 'v') { e.preventDefault(); paste(); return; }
  if (e.key === ' ') { space = true; ed.style.cursor = 'grab'; e.preventDefault(); return; }
  if (e.key === 'Enter' && pen) { closePen(); return; }
  if (e.key === 'Escape') { pen = null; drag = null; sel.clear(); draw(); refreshSide(); return; }
  if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); delPts(); return; }
  if (e.key.startsWith('Arrow') && sel.size) { e.preventDefault(); const n = e.shiftKey ? 10 : 1, dx = e.key === 'ArrowLeft' ? -n : e.key === 'ArrowRight' ? n : 0, dy = e.key === 'ArrowUp' ? n : e.key === 'ArrowDown' ? -n : 0;
    if (!e.repeat || !nudgeSnapped) { snap(); nudgeSnapped = true; } selPts().forEach(p => { p[0] += dx; p[1] += dy; }); changed(false); return; }
  const k = e.key.toLowerCase(); if (k === 'v') setTool('sel'); else if (k === 'p') setTool('pen'); else if (k === 'f') fit(); else if (k === 't') $('e-toggle').click(); else if (k === 'h') $('e-fliph').click(); else if (e.key === '[') go(-1); else if (e.key === ']') go(1);
});
let nudgeSnapped = false;
document.addEventListener('keyup', e => { if (e.key === ' ') { space = false; ed.style.cursor = tool === 'pan' ? 'grab' : 'crosshair'; } if (e.key.startsWith('Arrow')) { nudgeSnapped = false; drawCell(cur); } });

// ------------------------------------------------------------ files
function download(name, data, type) { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data], { type })); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500); }
function fileBase() { return fullName(font.info).replace(/[^A-Za-z0-9 _.-]/g, '').replace(/ /g, ''); }
function saveProject() { if (!font) return; download(fileBase() + '-fontkit-project.json', JSON.stringify({ fontkit: KIT_VERSION, font }, null, 1), 'application/json'); dirty = false; status(); toast('Project file saved'); }
async function openFile(f) {
  if (!f) return; if (dirty && await ask('<p>Open another font? Unsaved changes in this one will be lost (the browser copy is replaced).</p>', [['no', 'Cancel'], ['yes', 'Open', 1]]) !== 'yes') return;
  const buf = await f.arrayBuffer();
  try {
    if (/\.json$/i.test(f.name)) { const j = JSON.parse(new TextDecoder().decode(buf)); if (!j.font || !j.font.glyphs) throw new Error('This is not a fontkit project file.'); font = j.font; if (isNamed(font.info.family)) font.info.named = true; }
    else {
      const r = parseTTF(buf); let v = licenseVerdict(r.licText, r.fsType);
      if (v.ok === false) { await ask('<h3 style="margin-top:0">Not opened</h3><p>' + esc(v.why) + '</p><p style="color:var(--mut)">The kit is NiteLicense 1.3 and only opens NiteCorp\'s own fonts and fonts under CC BY, CC0 or public domain, so nothing in it can undo that.</p>', [['ok', 'OK', 1]]); return; }
      if (v.ok === null) { const a = await ask('<h3 style="margin-top:0">License not found in the font</h3><p>' + esc(f.name) + ' does not say its license. Open it only if its license file says one of these:</p>', [['no', 'Cancel'], ['cc0', 'CC0'], ['pd', 'Public domain'], ['ccby', 'CC BY 4.0', 1]]); if (!['cc0', 'pd', 'ccby'].includes(a)) return; v = { ok: true, src: a }; }
      font = r.font;
      if (v.src !== 'nitecorp') { font.info.base = 'Based on ' + r.srcFamily + (r.licText.trim() ? ' (' + r.licText.trim().slice(0, 160) + ')' : '') + ', ' + ({ cc0: 'CC0', pd: 'public domain', ccby: 'CC BY 4.0, credit kept' }[v.src]);
        font.info.copyright = (v.src === 'ccby' ? (font.info.copyright ? font.info.copyright + '; modifications ' : '') : '') + 'Copyright (c) ' + new Date().getFullYear() + ' NiteCorp, LLC'; font.info.named = false; }
    }
  } catch (err) { await ask('<h3 style="margin-top:0">Could not open the file</h3><p>' + esc(err.message) + '</p>', [['ok', 'OK', 1]]); return; }
  cur = Math.max(0, font.glyphs.findIndex(g => g.u.includes(65))); undoS = []; redoS = []; dirty = false; afterLoad(true); toast('Opened ' + fullName(font.info));
}
async function exportTTF() { if (!font) return; const ch = runChecks(font), fails = ch.filter(c => c.lvl === 'FAIL');
  if (fails.length) { lastChecks = ch; const a = await ask('<h3 style="margin-top:0">Not exported</h3><p>' + fails.length + ' check(s) fail. The font is exported only when every check passes.</p>', [['ok', 'Close'], ['go', 'Show the checks', 1]]); if (a === 'go') showTab('t-checks'); return; }
  const bytes = writeTTF(font); download(fileBase() + '.ttf', bytes, 'font/ttf'); toast('Exported ' + fileBase() + '.ttf (' + Math.round(bytes.length / 1024) + ' KB)' + (font.info.named ? '' : ' - working name')); }
async function newProject() { if (dirty && await ask('<p>Start a new font? Unsaved changes in this one will be lost.</p>', [['no', 'Cancel'], ['yes', 'New font', 1]]) !== 'yes') return;
  const n = await ask('<h3 style="margin-top:0">New font</h3><p>Working name:</p><input id="nf-name" value="WorkingName" style="width:100%">', [['no', 'Cancel'], ['yes', 'Create', 1]]); if (n !== 'yes') return;
  const name = (document.getElementById('nf-name').value || 'WorkingName').trim(); if (NO_FONTS.some(b => name.toLowerCase().includes(b))) return toast('That name holds a font name NiteCorp does not use');
  font = newFont(name); cur = 2; undoS = []; redoS = []; dirty = true; afterLoad(true); }
function afterLoad(full) { if (full) setNotdef(font); buildGrid(); fillInfo(); if (full) showTab('t-glyphs'); else { refreshSide(); draw(); } save(); status(); if (showTab.cur === 't-edit') fitSoon(); }

// ------------------------------------------------------------ spacing, info, checks
function fillSpacing() { if (!font) return; fillKern(); $('s-gap').value = font.info.sb * 2; $('s-space').value = (font.glyphs.find(g => g.u.includes(32)) || {}).adv || font.info.space;
  const tb = $('s-table').tBodies[0]; tb.innerHTML = '';
  font.glyphs.forEach((g, i) => { const b = bounds(g); if (!b || g.name === '.notdef') return; const tr = document.createElement('tr'), l = b[0], r = g.adv - b[2], off = l !== font.info.sb || r !== font.info.sb;
    tr.innerHTML = '<td><a href="#" data-i="' + i + '" style="color:var(--gold)">' + esc(glyphLabel(g)) + '</a></td><td class="' + (l !== font.info.sb ? 'FAIL' : '') + '">' + l + '</td><td class="' + (r !== font.info.sb ? 'FAIL' : '') + '">' + r + '</td><td>' + g.adv + '</td><td>' + (b[2] - b[0]) + '</td>'; tb.appendChild(tr); });
  tb.querySelectorAll('a').forEach(a => a.onclick = ev => { ev.preventDefault(); cur = +a.dataset.i; sel.clear(); markCur(); showTab('t-edit'); }); }
function chosenGlyphs() { if ($('k-every').checked) return font.glyphs.filter(g => g.name !== '.notdef' && bounds(g)); const t = $('k-glyphs').value, out = [], seen = new Set();
  for (const ch of t) { if (ch === ' ') continue; const g = font.glyphs.find(g => g.u.includes(ch.codePointAt(0))); if (g && !seen.has(g)) { seen.add(g); out.push(g); } } return out; }
function fillKern() { if (!font) return; const tb = $('k-table').tBodies[0]; tb.innerHTML = ''; const byN = {}; font.glyphs.forEach(g => byN[g.name] = g);
  const ks = Object.entries(font.kern || {}).sort((a, b) => a[0] < b[0] ? -1 : 1);
  for (const [k, v] of ks) { const [a, b] = k.split(','); if (!byN[a] || !byN[b]) continue; const tr = document.createElement('tr');
    tr.innerHTML = '<td>' + esc(glyphLabel(byN[a]) + glyphLabel(byN[b])) + '</td><td><input type="number" value="' + v + '" style="width:80px"></td><td><button>Remove</button></td>';
    tr.querySelector('input').onchange = e => { snap(); const n = Math.round(+e.target.value); if (n) font.kern[k] = n; else delete font.kern[k]; dirty = true; save(); fillKern(); };
    tr.querySelector('button').onclick = () => { snap(); delete font.kern[k]; dirty = true; save(); fillKern(); };
    tb.appendChild(tr); }
  $('k-table').closest('details').querySelector('summary').textContent = 'Kerning pairs (' + ks.length + ')'; }
function bindKern() {
  const lineVal = v => v === '' ? null : v === 'none' ? undefined : v === 'desc' ? font.info.desc2 : lineOf(font, v);
  $('k-lineup').onclick = () => { const gs = chosenGlyphs(); if (!gs.length) return toast('Type the glyphs, or tick All glyphs');
    const lo = $('k-lo').value, hi = $('k-hi').value; snap(); let n = 0, skip = [];
    for (const g of gs) { const L = linesFor(font, g) || [null, null];
      const l = lo === 'none' ? null : lo === '' ? L[0] : lineVal(lo), h = hi === 'none' ? null : hi === '' ? L[1] : lineVal(hi);
      if ((l === null && h === null) || !bounds(g)) { skip.push(glyphLabel(g)); continue; }
      if (l !== null && h !== null && l >= h) { skip.push(glyphLabel(g)); continue; }
      lineUp(font, g, l, h); respace(font, g, font.info.sb); n++; }
    dirty = true; save(); buildGrid(); fillSpacing(); $('k-msg').textContent = n + ' glyph(s) lined up' + (skip.length ? '; left as they were (no lines to use): ' + skip.join(' ') : '') + '.'; };
  $('k-auto').onclick = () => { const gs = chosenGlyphs(); if (gs.length < 1) return toast('Type the glyphs, or tick All glyphs'); snap();
    const n = autoKern(font, gs, Math.max(0, +$('k-str').value || 0) / 100); dirty = true; save(); fillKern(); if (showTab.cur === 't-preview') drawPreview();
    $('k-msg').textContent = n + ' pair(s) kerned among ' + gs.length + ' glyph(s); pairs that already look right have no kerning.'; };
  $('k-xform').onclick = () => { const gs = chosenGlyphs(); if (!gs.length) return toast('Type the glyphs, or tick All glyphs');
    const o = { dx: Math.round(+$('k-dx').value || 0), dy: Math.round(+$('k-dy').value || 0), rot: +$('k-rot').value || 0, scale: +$('k-scale').value || 100 };
    if (!o.dx && !o.dy && !o.rot && o.scale === 100) return toast('Nothing to change'); if (o.scale <= 0) return toast('Scale must be above 0');
    snap(); let n = 0; for (const g of gs) { if (transformGlyph(g, o)) { if ((o.rot || o.scale !== 100) && $('k-keepgap').checked) { const dx = o.dx; respace(font, g, font.info.sb); if (dx) { for (const c of g.c) for (const p of c) p[0] += dx; } } n++; } }
    dirty = true; save(); buildGrid(); fillSpacing(); if (showTab.cur === 't-preview') drawPreview(); $('k-msg').textContent = n + ' glyph(s) changed.'; };
  $('k-set').onclick = () => { const gs = chosenGlyphs(); if (!gs.length) return toast('Type the glyphs, or tick All glyphs'); snap(); const n = setKern(font, gs, +$('k-val').value || 0);
    dirty = true; save(); fillKern(); $('k-msg').textContent = n + ' pair(s) set to ' + Math.round(+$('k-val').value || 0) + '.'; };
  $('k-pset').onclick = () => { const t = [...$('k-pair').value.replace(/ /g, '')]; if (t.length !== 2) return toast('Type two characters, e.g. AV');
    const G = ch => font.glyphs.find(g => g.u.includes(ch.codePointAt(0))), a = G(t[0]), b = G(t[1]); if (!a || !b) return toast('Both characters must be in the font');
    snap(); font.kern = font.kern || {}; const v = Math.round(+$('k-pval').value || 0); if (v) font.kern[a.name + ',' + b.name] = v; else delete font.kern[a.name + ',' + b.name];
    dirty = true; save(); fillKern(); if (showTab.cur === 't-preview') drawPreview(); $('k-msg').textContent = 'Pair ' + t.join('') + ' set to ' + v + '.'; };
  $('k-clear').onclick = () => { const gs = chosenGlyphs(); if (!gs.length) return toast('Type the glyphs, or tick All glyphs'); snap(); const names = new Set(gs.map(g => g.name)); let n = 0;
    for (const k of Object.keys(font.kern || {})) { const [a, b] = k.split(','); if (names.has(a) || names.has(b)) { delete font.kern[k]; n++; } }
    dirty = true; save(); fillKern(); $('k-msg').textContent = n + ' pair(s) cleared.'; };
}
function bindSpacing() { bindKern();
  $('s-apply').onclick = () => { const gap = Math.round(+$('s-gap').value); if (!(gap >= 0) || gap % 2) return toast('Use an even number'); snap(); font.info.sb = gap / 2; let n = 0;
    font.glyphs.forEach(g => { if (g.name !== '.notdef' && bounds(g)) { respace(font, g, font.info.sb); n++; } }); dirty = true; save(); buildGrid(); fillSpacing(); $('s-msg').textContent = n + ' glyphs now have a ' + gap + '-unit gap.'; };
  $('s-setspace').onclick = () => { const g = font.glyphs.find(g => g.u.includes(32)); if (!g) return; snap(); g.adv = font.info.space = Math.round(+$('s-space').value); dirty = true; save(); toast('Word space set'); };
}
const INFO = { 'i-family': 'family', 'i-style': 'style', 'i-version': 'version', 'i-desc': 'desc', 'i-base': 'base', 'i-weight': 'weight', 'i-upm': 'upm', 'i-cap': 'cap', 'i-xh': 'xh', 'i-asc': 'asc', 'i-desc2': 'desc2', 'i-hasc': 'hasc', 'i-hdesc': 'hdesc', 'i-nsearch': 'nsearch', 'i-nresult': 'nresult' };
function fillStyles() { const I = font.info, bar = $('i-styles'); I.styles = I.styles || []; I.ignore = I.ignore || []; bar.innerHTML = '';
  for (const s of STYLES) { const b = document.createElement('button'); b.type = 'button'; b.textContent = s; b.classList.toggle('on', I.styles.includes(s));
    b.title = IRREGULAR.includes(s) ? 'Skips the line-up and even-spacing checks' : OVERSHOOT_OK.includes(s) ? 'Round glyphs may overshoot a little' : 'Every check runs';
    b.onclick = () => { snap(); I.styles = I.styles.includes(s) ? I.styles.filter(x => x !== s) : I.styles.concat(s); dirty = true; save(); fillStyles(); markBad(); }; bar.appendChild(b); }
  for (const k of Object.keys(IGNORE)) $('ig-' + k).checked = I.ignore.includes(k);
  const sk = ignoredOf(I); $('i-skipped').textContent = Object.keys(sk).length ? 'Not checked: ' + Object.entries(sk).map(([k, w]) => IGNORE[k] + ' (' + w + ')').join('; ') : ''; }
function fillLicense() { const t = $('lic-this'), I = font && font.info, L = I && I.lic, kf = I && I.kit && typeof KIT_FONTS !== 'undefined' ? KIT_FONTS.fonts[I.kit] : null;
  t.innerHTML = '<h2>This font</h2>' + (!I ? '<p>No font open.</p>' : kf ? '<p><b>' + esc(kf.family) + '</b> is in the kit (<code>fonts/' + esc(kf.folder) + '</code>): ' + esc(kf.license_name) + (kf.author ? ', by ' + esc(kf.author) : '') + '.<br>Credit line: "' + esc(kf.credit) + '"</p>' + (L && L.text ? '<p style="color:var(--mut)">' + esc(L.copyright) + '<br>' + esc(L.text) + (L.url ? '<br>' + esc(L.url) : '') + '</p>' : '')
    : L && (L.text || L.copyright) ? '<p>From the opened file:<br>' + esc(L.copyright) + '<br>' + esc(L.text) + (L.url ? '<br>' + esc(L.url) : '') + '</p><p style="color:var(--mut)">What you export from it is NiteCorp\'s: CC BY 4.0, attribution NiteCorp, LLC' + (I.base ? '; ' + esc(I.base) : '') + '.</p>'
    : '<p>A font made with the kit: NiteLicense 1.3, NiteCorp, LLC.</p>');
  const tb = $('lic-kit').tBodies[0]; tb.innerHTML = ''; if (typeof KIT_FONTS === 'undefined') return;
  for (const f of Object.values(KIT_FONTS.fonts)) { const tr = document.createElement('tr'); tr.innerHTML = '<td>' + esc(f.family) + '</td><td>' + esc(f.author || 'NiteCorp, LLC') + '</td><td>' + esc(f.license_name) + '</td><td>' + esc(f.credit) + '</td>'; tb.appendChild(tr); } }
function fillInfo() { if (!font) return; fillStyles(); for (const [id, k] of Object.entries(INFO)) $(id).value = font.info[k]; $('i-named').checked = !!font.info.named; $('i-first').checked = font.info.first !== false; fillNameChecks(); }
function fillNameChecks() {   // (2.4.2) what the kit's NAMECHECK.md records for this font
  const box = $('i-nchecks'); if (!box) return; const L = kitNameChecks(font.info.family); box.textContent = '';
  const h = document.createElement('div'); h.textContent = L.length ? 'Recorded in the kit\'s NAMECHECK.md:' : 'Nothing recorded for this name in the kit\'s NAMECHECK.md.'; box.appendChild(h);
  if (L.length) { const ul = document.createElement('ul'); ul.style.margin = '4px 0 0 18px'; ul.style.padding = '0'; for (const l of L) { const li = document.createElement('li'); li.textContent = l; ul.appendChild(li); } box.appendChild(ul); }
}
function bindInfo() { for (const [id, k] of Object.entries(INFO)) $(id).onchange = e => { snap(); font.info[k] = e.target.type === 'number' ? Math.round(+e.target.value) : e.target.value.trim(); dirty = true; save(); status(); draw(); if (k === 'family') fillNameChecks(); };
  $('i-named').onchange = e => { snap(); font.info.named = e.target.checked; dirty = true; save(); };
  $('i-first').onchange = e => { snap(); font.info.first = e.target.checked; dirty = true; save(); };
  for (const k of Object.keys(IGNORE)) $('ig-' + k).onchange = e => { snap(); const I = font.info; I.ignore = (I.ignore || []).filter(x => x !== k).concat(e.target.checked ? [k] : []); dirty = true; save(); fillStyles(); markBad(); }; }
function doChecks() { if (!font) return; lastChecks = runChecks(font); const tb = $('c-table').tBodies[0]; tb.innerHTML = ''; const f = lastChecks.filter(c => c.lvl === 'FAIL').length;
  $('c-sum').innerHTML = f ? '<span class="FAIL">' + f + ' fail</span>, ' + (lastChecks.length - f) + ' note' : '<span class="OK">Every check passes</span>' + (lastChecks.length ? ', ' + lastChecks.length + ' note' : '');
  lastChecks.forEach(c => { const tr = document.createElement('tr'); tr.innerHTML = '<td class="' + c.lvl + '">' + c.lvl + '</td><td>' + c.rule + '</td><td>' + esc(c.glyph) + '</td><td>' + esc(c.msg) + '</td>';
    if (c.glyph) { tr.style.cursor = 'pointer'; tr.onclick = () => { const i = font.glyphs.findIndex(g => glyphLabel(g) === c.glyph); if (i >= 0) { cur = i; sel.clear(); markCur(); showTab('t-edit'); } }; } tb.appendChild(tr); }); markBad();
  const sc = stdChecks(font), sb = $('c-std').tBodies[0]; sb.innerHTML = '';
  $('c-stdsum').innerHTML = sc.length ? '<span class="NOTE">' + sc.length + ' warning' + (sc.length === 1 ? '' : 's') + '</span>' : '<span class="OK">No warnings</span>';
  sc.forEach(c => { const tr = document.createElement('tr'); tr.innerHTML = '<td class="NOTE">WARN</td><td>' + esc(c.kind) + '</td><td>' + esc(c.msg) + '</td>'; sb.appendChild(tr); }); }

// ------------------------------------------------------------ preview and specimen
// Layouts: Text (what you type), 4:3 specimen, Every character, Waterfall, Word on 3 colors. Each draws at its own size; the
// preview shows it scaled to fit and Save picture writes it at 1x, 2x or 4x (transparent background if ticked).
let pvMap = null;
function gOf(ch) { const c = ch.codePointAt(0); if (pvMap) return pvMap.get(c) || font.glyphs[0]; return font.glyphs.find(g => g.u.includes(c)) || font.glyphs[0]; }
function drawText(ctx, text, x, y, size, track, color, boxes) { const k = size / font.info.upm; ctx.fillStyle = color; let pen = x;
  let prev = null; for (const ch of text) { const g = gOf(ch); if (prev) pen += kernOf(font, prev, g) * k; const px = pen;
    if (boxes) boxes.push([px, g.adv * k]); glyphPath(ctx, g, p => [px + p[0] * k, y - p[1] * k]); ctx.fill('nonzero'); pen += g.adv * k + track * k; prev = g; } return pen - x; }
function textW(text, size, track) { const k = size / font.info.upm; let w = 0, prev = null, n = 0; for (const ch of text) { const g = gOf(ch); w += (g.adv + track + (prev ? kernOf(font, prev, g) : 0)) * k; prev = g; n++; } return n ? w - track * k : 0; }
const THEMES = { navy: ['#0b1628', '#d4af37'], light: ['#ffffff', '#111111'], dark: ['#000000', '#ffffff'] };
const CONFUSABLES = ['0 O o', '1 l I i |', '5 S s', '2 Z z', '8 B', '6 b', '9 g q', 'rn m', 'vv w', 'cl d', 'C ( [', '– — -'];
function pvPresets() { const I = font ? font.info : { family: '' };
  return [['Name', (I.family || '').toUpperCase()], ['Alphabet', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\nabcdefghijklmnopqrstuvwxyz'], ['Numbers', '0123456789\n$ % & # @ + = * ( ) [ ] { }'],
    ['Pangram', 'The quick brown fox jumps over the lazy dog.\nSPHINX OF BLACK QUARTZ, JUDGE MY VOW!'], ['USA keyboard', US_KEYBOARD.slice(1, 48) + '\n' + US_KEYBOARD.slice(48)],
    ['Confusables', CONFUSABLES.join('   ')], ['Kerning', 'AVATAR WAVY TOYOTA\nLT Ty Yo Wa Va P. F.'], ['VERIDIAN POLICE', 'VERIDIAN POLICE'],
    ['World scripts', 'Ελληνικά Кириллица עברית العربية\nहिन्दी ไทย 한글 かな'], ['Emoji', '😀👮🚓🔫🚨']]; }
function pvOpts() { const th = $('p-theme').value; let fg = $('p-fg').value, bg = $('p-bg').value;
  if (THEMES[th]) { [bg, fg] = THEMES[th]; $('p-fg').value = fg; $('p-bg').value = bg; }
  return { kind: $('p-layout').value, text: $('p-text').value || ' ', size: Math.max(6, Math.min(600, +$('p-size').value || 120)), track: +$('p-track').value || 0,
    lead: Math.max(60, Math.min(400, +$('p-lead').value || 130)) / 100, align: $('p-align').value, fg, bg, clear: $('p-clear').checked,
    guides: { base: $('pg-base').checked, xh: $('pg-xh').checked, cap: $('pg-cap').checked, ad: $('pg-ad').checked, box: $('pg-box').checked } }; }
// guide lines for one line of text at baseline y, from x0 to x1
function pvGuides(ctx, o, y, size, x0, x1, boxes) { const I = font.info, k = size / I.upm, G = o.guides; ctx.save(); ctx.lineWidth = Math.max(1, size / 120);
  const fs = Math.max(10, Math.min(22, Math.round(size / 8))), showLab = size >= 40, labs = [];   // labels sit at the right end, out of the text's way
  const hl = (v, col, lab) => { const yy = y - v * k; ctx.strokeStyle = col; ctx.setLineDash([]); ctx.beginPath(); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.stroke(); labs.push([yy - 3, col, lab]); };
  if (G.ad) { hl(I.asc, 'rgba(255,120,200,.8)', 'ascender ' + I.asc); hl(I.desc2, 'rgba(255,120,200,.8)', 'descender ' + I.desc2); }
  if (G.cap) hl(I.cap, 'rgba(120,200,255,.85)', 'cap ' + I.cap); if (G.xh) hl(I.xh, 'rgba(140,255,160,.85)', 'x-height ' + I.xh); if (G.base) hl(0, 'rgba(255,90,90,.9)', 'baseline 0');
  if (showLab) { labs.sort((a, b) => a[0] - b[0]); let last = -1e9; ctx.font = fs + 'px sans-serif'; ctx.textAlign = 'right';   // labels never sit on each other
    for (const L of labs) { const ly = Math.max(L[0], last + fs + 2); ctx.fillStyle = L[1]; ctx.fillText(L[2], x1 - 4, ly); last = ly; } ctx.textAlign = 'left'; }
  if (G.box && boxes) { ctx.strokeStyle = 'rgba(160,160,255,.6)'; ctx.setLineDash([4, 3]); for (const [bx, bw] of boxes) ctx.strokeRect(bx, y - I.hasc * k, bw, (I.hasc - I.hdesc) * k); }
  ctx.restore(); }
const anyGuide = o => Object.values(o.guides).some(v => v);
// each layout: size(o) -> [W, H]; draw(ctx, o) draws at that size
const LAYOUTS = {
  live: { size(o) { const I = font.info, ls = o.text.split('\n'), pad = 40, w = Math.max(600, ...ls.map(l => textW(l, o.size, o.track))) + pad * 2 + (anyGuide(o) ? 200 : 0);
      return [Math.ceil(w), Math.ceil(pad * 2 + (I.hasc - I.hdesc) * o.size / I.upm + (ls.length - 1) * o.size * o.lead)]; },
    draw(ctx, o, W) { const I = font.info, pad = 40; let y = pad + I.hasc * o.size / I.upm;
      for (const l of o.text.split('\n')) { const gw = anyGuide(o) ? 200 : 0, w = textW(l, o.size, o.track), x = o.align === 'center' ? (W - gw - w) / 2 : o.align === 'right' ? W - gw - pad - w : pad, bx = [];
        drawText(ctx, l, x, y, o.size, o.track, o.fg, bx); if (anyGuide(o)) pvGuides(ctx, o, y, o.size, pad / 2, W - pad / 2, bx); y += o.size * o.lead; } } },
  word: { size() { return [2400, 1800]; },
    draw(ctx, o, W, H, cleared) { const bands = [['#0b1628', '#d4af37'], ['#ffffff', '#111111'], ['#000000', '#ffffff']], bh = H / 3, I = font.info;
      bands.forEach(([bg, fg], i) => { if (!cleared) { ctx.fillStyle = bg; ctx.fillRect(0, i * bh, W, bh); } const t = o.text.split('\n')[0]; let sz = 400;
        while (textW(t, sz, o.track) > W - 240 && sz > 12) sz -= 4; const capH = I.cap * sz / I.upm; drawText(ctx, t, (W - textW(t, sz, o.track)) / 2, i * bh + bh / 2 + capH / 2, sz, o.track, fg); }); } },
  waterfall: { SZ: [10, 12, 14, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128, 160, 200],
    size(o) { const I = font.info; return [2400, Math.ceil(80 + this.SZ.reduce((a, s) => a + Math.max(s * (I.hasc - I.hdesc) / I.upm, 24) + 18, 0))]; },
    draw(ctx, o, W) { const I = font.info, t = o.text.split('\n')[0]; let y = 40;
      for (const s of this.SZ) { const h = Math.max(s * (I.hasc - I.hdesc) / I.upm, 24); y += s * I.hasc / I.upm;
        ctx.fillStyle = o.fg; ctx.globalAlpha = .6; ctx.font = '18px sans-serif'; ctx.fillText(s + ' px', 30, y); ctx.globalAlpha = 1;
        const bx = []; drawText(ctx, t, 140, y, s, o.track, o.fg, bx); if (anyGuide(o)) pvGuides(ctx, o, y, s, 140, W - 30, bx); y += h - s * I.hasc / I.upm + 18; } } },
  charset: { cols: 14, cell: 160,
    list() { const out = []; for (const g of font.glyphs) for (const u of g.u) out.push([u, g]); return out.sort((a, b) => a[0] - b[0]); },
    size() { const n = this.list().length; return [this.cols * this.cell + 80, Math.ceil(n / this.cols) * (this.cell + 40) + 140]; },
    draw(ctx, o) { const I = font.info, L = this.list(), c = this.cell, k = (c * .62) / (I.hasc - I.hdesc);
      ctx.fillStyle = o.fg; ctx.font = 'bold 30px sans-serif'; ctx.fillText((I.family || '') + '  •  ' + L.length + ' characters', 40, 70);
      L.forEach(([u, g], i) => { const x = 40 + (i % this.cols) * c, y = 110 + Math.floor(i / this.cols) * (c + 40); ctx.strokeStyle = o.fg; ctx.globalAlpha = .25; ctx.strokeRect(x + 4, y, c - 8, c + 32); ctx.globalAlpha = 1;
        const bl = y + 14 + I.hasc * k, ox = x + c / 2 - g.adv * k / 2; ctx.fillStyle = o.fg; glyphPath(ctx, g, p => [ox + p[0] * k, bl - p[1] * k]); ctx.fill('nonzero');
        if (o.guides.base) { ctx.strokeStyle = 'rgba(255,90,90,.8)'; ctx.beginPath(); ctx.moveTo(x + 8, bl); ctx.lineTo(x + c - 8, bl); ctx.stroke(); }
        ctx.fillStyle = o.fg; ctx.globalAlpha = .65; ctx.font = '16px ui-monospace,monospace'; ctx.fillText('U+' + u.toString(16).toUpperCase().padStart(4, '0'), x + 12, y + c + 24); ctx.globalAlpha = 1; }); } },
  sheet: { size() { return [2400, 1800]; },
    draw(ctx, o, W, H, cleared) { const NAVY = '#0b1628', GOLD = '#d4af37', PALE = '#e2d6b4', I = font.info;
      if (!cleared) { ctx.fillStyle = NAVY; ctx.fillRect(0, 0, W, H); } ctx.strokeStyle = GOLD; ctx.lineWidth = 4; ctx.strokeRect(40, 40, W - 80, H - 80); ctx.lineWidth = 1; ctx.strokeRect(56, 56, W - 112, H - 112);
      const line = (t, y, sz, col, tr = 0, x0 = 0, x1 = W, m = 200) => { while (textW(t, sz, tr) > x1 - x0 - m && sz > 20) sz -= 4; drawText(ctx, t, x0 + (x1 - x0 - textW(t, sz, tr)) / 2, y + sz * .8, sz, tr, col); };
      line(I.family.toUpperCase(), 100, 220, GOLD, 60); ctx.fillStyle = GOLD; ctx.fillRect(300, 410, W - 600, 3);
      line(fullName(I).toUpperCase() + (I.named ? '' : ' (WORKING NAME)') + '  ' + I.version, 440, 58, PALE, 160);
      line('ABCDEFGHIJKLM', 560, 130, PALE, 26); line('NOPQRSTUVWXYZ', 715, 130, PALE, 26); line('abcdefghijklmnopqrstuvwxyz', 880, 100, PALE, 18); line('0123456789  &  @  $  %  #', 1015, 110, PALE, 16);
      line('. , : ; ! ?  ( ) [ ]  - / \\  + = *', 1160, 76, PALE, 0);
      // confusables panel: characters people mix up, side by side
      ctx.strokeStyle = GOLD; ctx.lineWidth = 2; ctx.strokeRect(160, 1275, W - 320, 270); ctx.fillStyle = NAVY; if (!cleared) ctx.fillRect(196, 1258, 250, 34);
      ctx.fillStyle = GOLD; ctx.font = 'bold 30px sans-serif'; ctx.fillText('CONFUSABLES', 206, 1286);
      const cw = (W - 400) / 6; CONFUSABLES.forEach((t, i) => { const cx = 200 + (i % 6) * cw, cy = 1300 + Math.floor(i / 6) * 120; line(t, cy, 84, PALE, 10, cx, cx + cw, 30); });
      ctx.fillStyle = GOLD; ctx.fillRect(300, 1590, W - 600, 3); line('PRODUCT OF NITECORP, LLC', 1615, 56, GOLD, 180); line('Licensed NiteLicense 1.3  NiteCorp, LLC', 1690, 38, PALE, 40);
      // caution box
      const bx = W - 440, by = 1612, bw = 330, bh = 118; ctx.fillStyle = '#e0b020'; ctx.fillRect(bx, by, bw, bh); ctx.fillStyle = '#111';
      ctx.save(); ctx.beginPath(); ctx.rect(bx, by, bw, bh); ctx.clip(); for (let s = -bh; s < bw; s += 28) { ctx.beginPath(); ctx.moveTo(bx + s, by + bh); ctx.lineTo(bx + s + 14, by + bh); ctx.lineTo(bx + s + 14 + bh, by); ctx.lineTo(bx + s + bh, by); ctx.fill(); } ctx.restore();
      ctx.fillStyle = '#e0b020'; ctx.fillRect(bx + 12, by + 12, bw - 24, bh - 24); ctx.fillStyle = '#111'; ctx.font = 'bold 28px sans-serif'; ctx.textAlign = 'center';
      ctx.fillText('CAUTION', bx + bw / 2, by + 50); ctx.font = 'bold 34px sans-serif'; ctx.fillText('LOT 20-26', bx + bw / 2, by + 90); ctx.textAlign = 'left'; } } };
function renderLayout(o, scale, forSave) { const L = LAYOUTS[o.kind] || LAYOUTS.live, [W, H] = L.size(o), cv = document.createElement('canvas'); cv.width = Math.round(W * scale); cv.height = Math.round(H * scale);
  const ctx = cv.getContext('2d'); ctx.scale(scale, scale); const cleared = o.clear && forSave !== 'opaque';
  if (!cleared && (o.kind === 'live' || o.kind === 'waterfall' || o.kind === 'charset')) { ctx.fillStyle = o.bg; ctx.fillRect(0, 0, W, H); }
  L.draw(ctx, o, W, H, cleared); return { cv, W, H }; }
function withMap(fn) { pvMap = new Map(); for (const g of font.glyphs) for (const u of g.u) if (!pvMap.has(u)) pvMap.set(u, g); try { return fn(); } finally { pvMap = null; } }
function drawPreview() { if (!font) return; const o = pvOpts(), cv = $('pv'), cw = Math.max(200, $('pv-wrap').clientWidth - 2), dpr = window.devicePixelRatio || 1;
  withMap(() => { const L = LAYOUTS[o.kind] || LAYOUTS.live, [W, H] = L.size(o), s = Math.min(1, cw / W), r = renderLayout(o, s * dpr);
    cv.width = r.cv.width; cv.height = r.cv.height; cv.style.width = Math.round(W * s) + 'px'; cv.style.height = Math.round(H * s) + 'px';
    cv.getContext('2d').drawImage(r.cv, 0, 0); $('p-dim').textContent = W + ' × ' + H + ' px at 1x' + (s < 1 ? ', shown at ' + Math.round(s * 100) + '%' : ''); }); }
function savePicture(kind) { if (!font) return; const o = pvOpts(); if (kind) o.kind = kind; const sc = +$('p-scale').value || 1;
  withMap(() => { const r = renderLayout(o, sc); r.cv.toBlob(b => download(fileBase() + '-' + (o.kind === 'sheet' ? 'specimen' : o.kind === 'live' ? 'preview' : o.kind) + (sc > 1 ? '@' + sc + 'x' : '') + '.png', b, 'image/png')); });
  toast('Saved ' + (o.kind === 'sheet' ? 'the 4:3 specimen' : 'the picture')); }
function specimen() { savePicture('sheet'); }
function fillPresets() { const bar = $('p-presets'); bar.innerHTML = ''; for (const [lab, t] of pvPresets()) { const b = document.createElement('button'); b.type = 'button'; b.textContent = lab; b.title = t;
  b.onclick = () => { $('p-text').value = t; drawPreview(); }; bar.appendChild(b); } }

// ------------------------------------------------------------ locked rules (hidden: Ctrl+Alt+Shift+K)
const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), tob64 = a => btoa(String.fromCharCode(...a));
async function keyFrom(pass, salt, iter) { const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(pass), 'PBKDF2', false, ['deriveKey']);
  return crypto.subtle.deriveKey({ name: 'PBKDF2', salt, iterations: iter, hash: 'SHA-256' }, base, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']); }
async function unlockRules() { if (!crypto.subtle) return toast('This browser cannot unlock the rules here');
  const a = await ask('<p>Password</p><input type="password" id="rk" style="width:100%" autocomplete="off">', [['no', 'Cancel'], ['yes', 'Unlock', 1]]); if (a !== 'yes') return;
  const pass = document.getElementById('rk').value; const L = RULES_LOCK;
  try { const key = await keyFrom(pass, b64(L.salt), L.iter); const pt = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64(L.iv) }, key, b64(L.ct)); rulesText = new TextDecoder().decode(pt); rulesKey = pass; }
  catch (e) { toast('Wrong password'); return; }
  buildTabs(); $('r-list').innerHTML = rulesText.split('\n').filter(Boolean).map(l => '<p style="margin:4px 0">' + esc(l) + '</p>').join(''); $('r-edit').value = rulesText; showTab('t-rules'); }
async function sealRules() { if (rulesKey === null) return; const salt = crypto.getRandomValues(new Uint8Array(16)), iv = crypto.getRandomValues(new Uint8Array(12)), iter = RULES_LOCK.iter;
  const key = await keyFrom(rulesKey, salt, iter); const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, new TextEncoder().encode($('r-edit').value)));
  download('rules.lock', JSON.stringify({ v: 1, kdf: 'PBKDF2-SHA256', iter, salt: tob64(salt), iv: tob64(iv), ct: tob64(ct) }), 'application/json'); toast('rules.lock saved: put it in the kit folder and in this file'); }
function lockRules() { rulesText = null; rulesKey = null; $('r-list').innerHTML = ''; $('r-edit').value = ''; buildTabs(); showTab('t-glyphs'); }

// ------------------------------------------------------------ start
function init() {
  buildTabs(); bindSide(); bindSpacing(); bindInfo();
  $('b-new').onclick = newProject; $('b-open').onclick = () => $('file').click(); $('file').onchange = e => { openFile(e.target.files[0]); e.target.value = ''; };
  let th = 'dark'; try { th = localStorage.getItem('nc-fontkit-theme') || 'dark'; } catch (e) { } setTheme(th === 'light'); $('b-theme').onclick = () => setTheme(!document.body.classList.contains('light'));
  $('b-save').onclick = saveProject; $('b-export').onclick = exportTTF; $('b-undo').onclick = undo; $('b-redo').onclick = redo;
  $('g-find').oninput = filterGrid;
  $('g-addset').onclick = async () => { const miss = setChars(showSet).length - coverage(font, showSet)[0];
    if (await ask('<p>Add ' + miss + ' empty glyphs to the font? You draw them on the Edit glyph tab; empty ones export as blanks.</p>', [['no', 'Cancel'], ['yes', 'Add', 1]]) !== 'yes') return;
    snap(); const n = addSet(font, showSet); dirty = true; buildGrid(); save(); status(); toast(n + ' glyphs added'); };
  $('e-dorot').onclick = () => { const a = (+$('e-rot').value || 0) * Math.PI / 180; if (!a) return; const cs = Math.cos(a), sn = Math.sin(a);
    opSel(pts => { const b = bbox(pts), cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2; pts.forEach(p => { const x = p[0] - cx, y = p[1] - cy; p[0] = Math.round(cx + x * cs - y * sn); p[1] = Math.round(cy + x * sn + y * cs); }); }, 'Rotated'); };
  fillKSets(); barify(); $('c-run').onclick = doChecks; $('r-seal').onclick = sealRules; $('r-lock').onclick = lockRules;
  $('g-add').onclick = async () => { const a = await ask('<p>Character to add (type it, or U+0041):</p><input id="ga" style="width:100%">', [['no', 'Cancel'], ['yes', 'Add', 1]]); if (a !== 'yes') return;
    let v = document.getElementById('ga').value.trim(); const cp = /^u\+[0-9a-f]+$/i.test(v) ? parseInt(v.slice(2), 16) : v.codePointAt(0); if (!cp) return;
    if (font.glyphs.some(g => g.u.includes(cp))) return toast('That character is already in the font'); snap();
    font.glyphs.push({ u: [cp], name: glyphNameFor(cp), adv: font.info.sb * 2, c: [] }); cur = font.glyphs.length - 1; dirty = true; buildGrid(); save(); showTab('t-edit'); };
  $('g-del').onclick = async () => { const g = font.glyphs[cur]; if (g.name === '.notdef') return toast('.notdef stays'); if (await ask('<p>Delete the glyph "' + esc(glyphLabel(g)) + '"?</p>', [['no', 'Cancel'], ['yes', 'Delete', 1]]) !== 'yes') return;
    snap(); font.glyphs.splice(cur, 1); cur = Math.max(0, cur - 1); dirty = true; buildGrid(); save(); };
  $('g-dup').onclick = async () => { const a = await ask('<p>Copy every shape from which character into "' + esc(glyphLabel(font.glyphs[cur])) + '"?</p><input id="gd" style="width:100%">', [['no', 'Cancel'], ['yes', 'Copy', 1]]); if (a !== 'yes') return;
    const ch = document.getElementById('gd').value; const src = font.glyphs.find(g => g.u.includes((ch || ' ').codePointAt(0))); if (!src) return toast('Not found'); snap(); const g = font.glyphs[cur];
    g.c = JSON.parse(JSON.stringify(src.c)); g.adv = src.adv; dirty = true; drawCell(cur); save(); toast('Copied from ' + ch); };
  ['p-text', 'p-size', 'p-track', 'p-lead', 'p-theme', 'p-layout', 'p-align', 'p-clear', 'pg-base', 'pg-xh', 'pg-cap', 'pg-ad', 'pg-box'].forEach(id => { $(id).oninput = drawPreview; $(id).onchange = drawPreview; });
  ['p-fg', 'p-bg'].forEach(id => $(id).oninput = () => { $('p-theme').value = 'custom'; $('p-theme').dispatchEvent(new Event('change')); drawPreview(); });
  $('p-spec').onclick = specimen; $('p-png').onclick = () => savePicture(); fillPresets();
  window.addEventListener('resize', () => { if (showTab.cur === 't-edit') sizeEd(); if (showTab.cur === 't-preview') drawPreview(); });
  window.addEventListener('beforeunload', e => { if (dirty) { e.preventDefault(); e.returnValue = ''; } });
  document.addEventListener('dragover', e => { e.preventDefault(); $('drop').style.display = 'flex'; });
  $('drop').addEventListener('dragleave', () => $('drop').style.display = 'none');
  document.addEventListener('drop', e => { e.preventDefault(); $('drop').style.display = 'none'; openFile(e.dataTransfer.files[0]); });
  let saved = null; try { saved = JSON.parse(localStorage.getItem(LS) || 'null'); } catch (e) { }
  if (saved && saved.font) { font = saved.font; cur = saved.cur || 0; if (isNamed(font.info.family)) font.info.named = true; toast('Picked up where you left off'); } else { font = newFont('WorkingName'); cur = 2; }
  buildGrid(); fillInfo(); showTab('t-glyphs'); status();
}

// ------------------------------------------------------------ button bars: every number can be typed or picked; every list is a row of buttons
const BARS = { 'e-adv': { n: [-50, -10, -1, 1, 10, 50] }, 'e-lsb': { n: [-10, -1, 1, 10] }, 'e-rsb': { n: [-10, -1, 1, 10] }, 'e-x': { n: [-10, -1, 1, 10] }, 'e-y': { n: [-10, -1, 1, 10] },
  'e-rot': { v: [-90, -45, -15, 15, 45, 90, 180] }, 'e-scale': { v: [50, 75, 90, 110, 125, 150, 200] },
  's-gap': { v: [20, 40, 60, 80, 100, 120], n: [-2, 2] }, 's-space': { v: [200, 250, 300, 350], n: [-10, 10] },
  'k-dx': { v: [0], n: [-100, -50, -10, -1, 1, 10, 50, 100] }, 'k-dy': { v: [0], n: [-100, -50, -10, -1, 1, 10, 50, 100] },
  'k-rot': { v: [-90, -45, -30, -15, -5, 0, 5, 15, 30, 45, 90, 180] }, 'k-scale': { v: [50, 75, 90, 100, 110, 125, 150, 200] },
  'k-str': { v: [25, 50, 75, 100, 125, 150] }, 'k-val': { v: [-100, -60, -40, -20, -10, 0, 10, 20] }, 'k-pval': { v: [-100, -60, -40, -20, -10, 0, 10, 20] },
  'p-size': { v: [12, 24, 36, 48, 72, 96, 120, 160, 200, 260, 400] }, 'p-track': { v: [-50, -20, 0, 20, 50, 100] }, 'p-lead': { v: [100, 120, 130, 150, 200] },
  'i-weight': { v: [100, 200, 300, 400, 500, 600, 700, 800, 900] }, 'i-upm': { v: [1000, 1024, 2048] },
  'i-style': { t: ['Regular', 'Bold', 'Italic', 'Bold Italic', 'Light', 'Black', 'Condensed'] }, 'i-version': { t: ['1.000'], bump: 1 },
  'k-pair': { t: ['AV', 'AW', 'AY', 'AT', 'LT', 'LV', 'TA', 'Te', 'To', 'VA', 'Va', 'WA', 'Yo', 'FA', 'PA', 'r.', 'y.'] } };
function fire(el) { el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); }
function barify() {
  document.querySelectorAll('input[type=number], input[type=range], input[type=text]:not([type=file]), input:not([type])').forEach(el => {
    if (el.dataset.barred || el.closest('dialog') || el.closest('.nobar')) return; const cfg = BARS[el.id] || (el.type === 'number' ? { n: [-10, -1, 1, 10] } : null); if (!cfg) return; el.dataset.barred = 1;
    const bar = document.createElement('span'); bar.className = 'bar'; const B = (l, t, fn) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = l; if (t) b.title = t; b.onclick = fn; bar.appendChild(b); };
    for (const v of cfg.v || []) B(String(v), 'Set to ' + v, () => { el.value = v; fire(el); });
    for (const d of cfg.n || []) B((d > 0 ? '+' : '\u2212') + Math.abs(d), (d > 0 ? 'Add ' : 'Take off ') + Math.abs(d), () => { el.value = Math.round(((+el.value || 0) + d) * 1000) / 1000; fire(el); });
    for (const t of cfg.t || []) B(t.length > 18 ? t.slice(0, 16) + '\u2026' : t, t, () => { el.value = t; fire(el); });
    if (cfg.bump) B('+0.001', 'Next version', () => { el.value = ((parseFloat(el.value) || 1) + .001).toFixed(3); fire(el); });
    el.after(bar); });
  document.querySelectorAll('select').forEach(el => { if (el.dataset.barred || el.closest('.nobar')) return; el.dataset.barred = 1; el.style.display = 'none';
    const bar = document.createElement('span'); bar.className = 'bar';
    const mark = () => bar.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.value === el.value));
    for (const o of el.options) { const b = document.createElement('button'); b.type = 'button'; b.value = o.value; b.textContent = o.textContent; b.onclick = () => { el.value = o.value; fire(el); mark(); }; bar.appendChild(b); }
    el.addEventListener('change', mark); el.after(bar); mark(); });
}
// init() is called by shell.js (2.10.0), after spec.js and shell.js are loaded
