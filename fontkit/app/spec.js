// (2.10.0) Specimen workspace: the specimen designer in the app (Chief 2026-12-19: "fontkit can produce better specimens,
// backgrounds/textures/patterns, borders, designs, etc and can export them in full and reduced version for zip at the same time";
// "add 17 more patterns and 11 more backgrounds"; "elements of the specimen in fontkit: can be turned on/off, recolored, resized").
// The same choices as the command line's `fontkit.py family` (fktool/design.py); drawn on a square page, 2400 x 2400 when saved.
const SP_BGS = ['solid', 'gradient', 'vignette', 'diagonal', 'spotlight', 'paper', 'concrete', 'canvas', 'brushed', 'carbon', 'grain', 'marble', 'wood', 'linen', 'leather', 'denim', 'felt', 'parchment', 'slate', 'sand'];
const SP_PATS = ['none', 'hatch', 'topo', 'lattice', 'waves', 'dots', 'grid', 'hex', 'chevron', 'stripes', 'crosshatch', 'circuit', 'halftone', 'blueprint',
  'diamonds', 'triangles', 'zigzag', 'plaid', 'herringbone', 'brick', 'fishscale', 'crosses', 'rings', 'sunburst', 'checker', 'polka', 'basketweave', 'bubbles', 'truchet', 'contour', 'confetti'];
const SP_BORDERS = ['none', 'double', 'corners', 'rules', 'ornate', 'dashed', 'ticket', 'thick', 'brackets', 'film', 'inset'];
const SP_ACCENTS = ['none', 'band', 'slash', 'stamp', 'ribbon'];
const SP_ELS = [['background', 'Background', 'cs'], ['pattern', 'Pattern', 'csz'], ['border', 'Border', 'cs'], ['accent', 'Accent', 'csz'], ['header', 'Top line', 'csz'],
  ['title', 'Title', 'csz'], ['rule', 'Lines', 'cs'], ['labels', 'Labels', 'csz'], ['samples', 'Sample text', 'csz'], ['glyphs', 'Glyph grid', 'csz'],
  ['confusables', 'Confusables', 'csz'], ['footer', 'Bottom line', 'csz']];
const SP_MADE = 'Made with NiteCorp fontkit.';
const SP_DEFAULT = { bg: 'canvas', pattern: 'halftone', border: 'ticket', accent: 'stamp', page: '#18191c', ink: '#e3d7b8', gold: '#c5a640', dim: '#8c92a0',
  title: '', sample: 'The quick brown fox jumps over the lazy dog', capsBeside: true, maker: 'PRODUCT OF NITECORP, LLC', license: 'Licensed NiteLicense 1.3  \u2022  NiteCorp, LLC', els: {} };
let SP = null;
function spState() { if (!SP) { try { SP = Object.assign({}, SP_DEFAULT, JSON.parse(localStorage.getItem('nitecorp-fontkit-specimen') || '{}')); } catch (e) { SP = Object.assign({}, SP_DEFAULT); } SP.els = SP.els || {}; } return SP; }
function spSave() { try { localStorage.setItem('nitecorp-fontkit-specimen', JSON.stringify(SP)); } catch (e) { } if (font) { font.info.specimen = JSON.parse(JSON.stringify(SP)); save(); } }
const spOn = n => (SP.els[n] || {}).show !== false;
const spCol = (n, d) => (SP.els[n] || {}).color || d;
const spSz = (n, v) => v * ((SP.els[n] || {}).scale || 1);
function hx(h) { h = h.replace('#', ''); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }
function rgbS(c) { return 'rgb(' + c.map(Math.round).join(',') + ')'; }
function mixC(a, b, k) { return a.map((v, i) => v + (b[i] - v) * k); }
function lumC(c) { return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; }
function toward(bg, k) { return mixC(bg, lumC(bg) < 128 ? [255, 255, 255] : [0, 0, 0], k); }
function rng(seed) { let s = seed >>> 0 || 1; return () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296; }
function vnoise(w, h, cell, r) { const gw = Math.ceil(w / cell) + 2, gh = Math.ceil(h / cell) + 2, g = new Float32Array(gw * gh); for (let i = 0; i < g.length; i++) g[i] = r();
  const out = new Float32Array(w * h), sm = t => t * t * (3 - 2 * t);
  for (let y = 0; y < h; y++) { const fy = y / cell, iy = fy | 0, ty = sm(fy - iy); for (let x = 0; x < w; x++) { const fx = x / cell, ix = fx | 0, tx = sm(fx - ix);
    const a = g[iy * gw + ix], b = g[iy * gw + ix + 1], c = g[(iy + 1) * gw + ix], d = g[(iy + 1) * gw + ix + 1]; out[y * w + x] = a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty; } }
  return out; }
// a texture in a few tones of the page colour, drawn at 600 px and scaled to the page
function spTexture(kind, bg) { const w = 600, h = 600, r = rng(11), A = new Float32Array(w * h);
  const N = (cell) => vnoise(w, h, cell, r);
  if (kind === 'paper') { const n = N(6); for (let i = 0; i < A.length; i++) A[i] = n[i] * 0.8 + (r() > 0.996 ? 0.5 : 0); }
  else if (kind === 'concrete') { const a = N(48), b = N(12), c = N(3); for (let i = 0; i < A.length; i++) A[i] = a[i] * 0.5 + b[i] * 0.3 + c[i] * 0.2 + (r() > 0.985 ? 0.6 : 0); }
  else if (kind === 'canvas') { for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) A[y * w + x] = 0.5 + 0.25 * Math.sin(x * Math.PI / 3) * Math.sin(y * Math.PI / 3) + 0.15 * r(); }
  else if (kind === 'brushed') { const row = []; for (let y = 0; y < h; y++) row.push(r()); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) A[y * w + x] = row[y] * 0.7 + 0.3 * r(); }
  else if (kind === 'carbon') { const t = 8; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) A[y * w + x] = (((x / t | 0) + (y / t | 0)) % 2 === 0 ? (x % t) / t : (y % t) / t) * 0.8 + 0.2; }
  else if (kind === 'marble') { const a = N(70), b = N(24), c = N(9); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; A[i] = Math.pow(Math.abs(Math.sin((x + y) / 45 + (a[i] + b[i] * 0.5 + c[i] * 0.25) * 6)), 0.35); } }
  else if (kind === 'wood') { const n = N(30); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; A[i] = (Math.sin(Math.hypot((x - w * 0.3) * 0.25, y - h * 1.4) / 7 + n[i] * 4) + 1) / 2; } }
  else if (kind === 'linen') { const cx = [], ry = []; for (let x = 0; x < w; x++) cx.push(r()); for (let y = 0; y < h; y++) ry.push(r()); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) A[y * w + x] = (cx[x] + ry[y]) * 0.4 + 0.2 * r(); }
  else if (kind === 'leather') { const n = N(4), m = N(10); for (let i = 0; i < A.length; i++) A[i] = Math.abs(n[i] - 0.5) * 1.4 + m[i] * 0.3; }
  else if (kind === 'denim') { for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) A[y * w + x] = ((x + y) % 4 < 2 ? 0.6 : 0) + 0.4 * r(); }
  else if (kind === 'felt') { const n = N(2); for (let i = 0; i < A.length; i++) A[i] = n[i]; }
  else if (kind === 'parchment') { const n = N(40); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const e = Math.min(1, Math.min(x, w - x) / (w * 0.15), Math.min(y, h - y) / (h * 0.15)); A[y * w + x] = n[y * w + x] * 0.6 + e * 0.4; } }
  else if (kind === 'slate') { const band = []; for (let y = 0; y < h; y++) band.push(0); const n = N(5); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) A[y * w + x] = n[(y) * w + ((x / 100 | 0) % w)] * 0.8 + 0.2 * r(); }
  else if (kind === 'sand') { for (let i = 0; i < A.length; i++) A[i] = (r() > 0.93 ? 0.7 : 0) + 0.3 * r(); }
  else { for (let i = 0; i < A.length; i++) A[i] = r(); }
  let lo = Infinity, hi = -Infinity; for (const v of A) { if (v < lo) lo = v; if (v > hi) hi = v; }
  const light = toward(bg, 0.07), dark = mixC(bg, [0, 0, 0], 0.1), cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const cx = cv.getContext('2d'), im = cx.createImageData(w, h);
  for (let i = 0; i < A.length; i++) { const t = Math.floor((A[i] - lo) / Math.max(hi - lo, 1e-6) * 5) / 4; for (let k = 0; k < 3; k++) im.data[i * 4 + k] = dark[k] + (light[k] - dark[k]) * Math.min(t, 1); im.data[i * 4 + 3] = 255; }
  cx.putImageData(im, 0, 0); return cv; }
const spTexCache = {};
function spBackground(c, W, H, bg) { c.fillStyle = rgbS(bg); c.fillRect(0, 0, W, H); if (!spOn('background')) return; const k = SP.bg;
  if (k === 'solid') return;
  if (k === 'gradient' || k === 'diagonal') { const g = k === 'gradient' ? c.createLinearGradient(0, 0, 0, H) : c.createLinearGradient(0, 0, W, H); g.addColorStop(0, rgbS(toward(bg, k === 'gradient' ? 0.1 : 0.12))); g.addColorStop(1, rgbS(mixC(bg, [0, 0, 0], k === 'gradient' ? 0.12 : 0.18))); c.fillStyle = g; c.fillRect(0, 0, W, H); return; }
  if (k === 'vignette' || k === 'spotlight') { const g = k === 'vignette' ? c.createRadialGradient(W / 2, H * 0.45, 0, W / 2, H * 0.45, Math.max(W, H) * 0.75) : c.createRadialGradient(W / 2, -H * 0.05, 0, W / 2, -H * 0.05, Math.max(W, H) * 0.95);
    g.addColorStop(0, rgbS(toward(bg, k === 'vignette' ? 0.08 : 0.16))); g.addColorStop(0.5, rgbS(bg)); g.addColorStop(1, rgbS(mixC(bg, [0, 0, 0], k === 'vignette' ? 0.28 : 0.2))); c.fillStyle = g; c.fillRect(0, 0, W, H); return; }
  const key = k + bg.join(','); if (!spTexCache[key]) spTexCache[key] = spTexture(k, bg); c.imageSmoothingEnabled = true; c.drawImage(spTexCache[key], 0, 0, W, H); }
function spPattern(c, W, H, bg) { if (!spOn('pattern') || SP.pattern === 'none') return; const col = spCol('pattern', null) ? hx(spCol('pattern')) : toward(bg, SP.pattern === 'hatch' || SP.pattern === 'stripes' ? 0.05 : 0.07);
  const k = (SP.els.pattern || {}).scale || 1; c.save(); c.scale(k, k); W /= k; H /= k; c.strokeStyle = c.fillStyle = rgbS(col); c.lineWidth = 0.8;
  const L = (a, b, x, y) => { c.beginPath(); c.moveTo(a, b); c.lineTo(x, y); c.stroke(); }, D = (x, y, r, f = true) => { c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); f ? c.fill() : c.stroke(); };
  const r = rng(5), P = SP.pattern;
  if (P === 'hatch') { c.lineWidth = 5; for (let k2 = -H; k2 < W; k2 += 22) L(k2, H, k2 + H, 0); }
  else if (P === 'topo' || P === 'contour') { for (let y0 = -40; y0 < H + 40; y0 += P === 'topo' ? 10 : 12) { c.lineWidth = P === 'topo' && (y0 / 10 | 0) % 5 === 0 ? 1.6 : 0.8; c.beginPath(); for (let x = 0; x <= W + 8; x += 6) { const y = y0 + 9 * Math.sin(x / 70 + y0 / 40) + (P === 'topo' ? 14 * Math.sin(x / 130 - y0 / 60) : 5 * Math.sin(x / 23)); x ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); } }
  else if (P === 'lattice' || P === 'crosshatch') { const s = P === 'lattice' ? 26 : 12; c.lineWidth = P === 'lattice' ? 0.7 : 0.5; for (let k2 = -H; k2 < W + H; k2 += s) { L(k2, 0, k2 + H, H); L(k2, H, k2 + H, 0); } }
  else if (P === 'waves') { c.lineWidth = 1.3; const R = 22; for (let row = 0, yy = -R; yy < H + R; row++, yy += R / 2) for (let xx = -2 * R + (row % 2 ? R : 0); xx < W + 2 * R; xx += 2 * R) for (const rr of [R, R * 0.68, R * 0.36]) { c.beginPath(); c.arc(xx, H - yy, rr, Math.PI, 0); c.stroke(); } }
  else if (P === 'dots') { for (let y = 0; y < H + 18; y += 18) for (let x = (y / 18) % 2 ? 9 : 0; x < W + 18; x += 18) D(x, y, 1.6); }
  else if (P === 'grid' || P === 'blueprint') { for (const [s, lw] of P === 'grid' ? [[20, 0.5]] : [[12, 0.3], [60, 0.9]]) { c.lineWidth = lw; for (let x = 0; x <= W; x += s) L(x, 0, x, H); for (let y = 0; y <= H; y += s) L(0, y, W, y); } }
  else if (P === 'hex') { const R = 16, dx = R * Math.sqrt(3); for (let row = -1; row < H / (1.5 * R) + 2; row++) for (let col = -1; col < W / dx + 2; col++) { const cx = col * dx + (row % 2 ? dx / 2 : 0), cy = row * 1.5 * R; c.beginPath(); for (let k2 = 0; k2 < 7; k2++) { const a = Math.PI / 6 + k2 * Math.PI / 3; k2 ? c.lineTo(cx + R * Math.cos(a), cy + R * Math.sin(a)) : c.moveTo(cx + R * Math.cos(a), cy + R * Math.sin(a)); } c.stroke(); } }
  else if (P === 'chevron' || P === 'zigzag') { c.lineWidth = P === 'chevron' ? 2.2 : 1.6; const st = P === 'chevron' ? 18 : 16, w2 = P === 'chevron' ? 20 : 12, a = P === 'chevron' ? 8 : 6; for (let y = -20; y < H + 20; y += st) { c.beginPath(); for (let x = -20; x < W + 40; x += w2) { const yy = y + (((x + 20) / w2 | 0) % 2 ? a : 0); x === -20 ? c.moveTo(x, yy) : c.lineTo(x, yy); } c.stroke(); } }
  else if (P === 'stripes') { c.lineWidth = 9; for (let k2 = -H; k2 < W; k2 += 26) L(k2, H, k2 + H, 0); }
  else if (P === 'circuit') { c.lineWidth = 1.1; const s = 24; for (let n = 0; n < W * H / 2600; n++) { let x = (r() * W / s | 0) * s, y = (r() * H / s | 0) * s; c.beginPath(); c.moveTo(x, y); const m = 2 + (r() * 3 | 0); for (let j = 0; j < m; j++) { const d = [[s, 0], [-s, 0], [0, s], [0, -s], [s, s], [-s, s]][r() * 6 | 0]; x += d[0]; y += d[1]; c.lineTo(x, y); } c.stroke(); D(x, y, 2.4, false); } }
  else if (P === 'halftone') { for (let y = 0; y < H + 14; y += 14) for (let x = 0; x < W + 14; x += 14) { const kk = 0.5 + 0.5 * Math.sin(x / W * 3.2 + (H - y) / H * 2.1) * Math.cos((H - y) / H * 3); const rr = 0.4 + 3.6 * kk; if (rr > 0.5) D(x + ((y / 14) % 2 ? 7 : 0), y, rr); } }
  else if (P === 'diamonds') { for (let y = 0; y < H + 22; y += 22) for (let x = 0; x < W + 22; x += 22) { c.beginPath(); c.moveTo(x, y - 7); c.lineTo(x + 7, y); c.lineTo(x, y + 7); c.lineTo(x - 7, y); c.closePath(); c.stroke(); } }
  else if (P === 'triangles') { const s = 26, hh = s * 0.866; for (let row = -1; row < H / hh + 2; row++) for (let k2 = -1; k2 < W / s + 2; k2++) { const x = k2 * s + (row % 2 ? s / 2 : 0), y = row * hh; c.beginPath(); c.moveTo(x, y); c.lineTo(x + s, y); c.lineTo(x + s / 2, y + hh); c.closePath(); c.stroke(); } }
  else if (P === 'plaid') { for (const [lw, o] of [[6, 0], [1.2, 12]]) { c.lineWidth = lw; for (let x = 0; x < W + 48; x += 48) L(x + o, 0, x + o, H); for (let y = 0; y < H + 48; y += 48) L(0, y + o, W, y + o); } }
  else if (P === 'herringbone') { c.lineWidth = 1; const s = 14; for (let col = 0; col < W / s + 2; col++) for (let y = -s; y < H + s; y += s) col % 2 ? L(col * s, y, col * s + s, y + s * 0.7) : L(col * s, y + s * 0.7, col * s + s, y); }
  else if (P === 'brick') { const bw = 36, bh = 14; for (let row = 0; row < H / bh + 1; row++) { const y = row * bh; L(0, y, W, y); for (let x = -bw; x < W + bw; x += bw) { const xx = x + (row % 2 ? bw / 2 : 0); L(xx, y, xx, y + bh); } } }
  else if (P === 'fishscale') { c.lineWidth = 0.9; const R = 12; for (let row = 0, y = 0; y < H + R; row++, y += R) for (let x = -R + (row % 2 ? R : 0); x < W + 2 * R; x += 2 * R) { c.beginPath(); c.arc(x, y, R, 0, Math.PI); c.stroke(); } }
  else if (P === 'crosses') { c.lineWidth = 1.2; for (let y = 0; y < H + 24; y += 24) for (let x = (y / 24) % 2 ? 12 : 0; x < W + 24; x += 24) { L(x - 4, y, x + 4, y); L(x, y - 4, x, y + 4); } }
  else if (P === 'rings') { for (let R = 12; R < Math.hypot(W, H); R += 14) D(W * 0.78, H * 0.78, R, false); }
  else if (P === 'sunburst') { c.lineWidth = 4; for (let k2 = 0; k2 < 360; k2 += 6) { const a = k2 * Math.PI / 180; L(W / 2, H * 1.2, W / 2 + Math.cos(a) * W * 2, H * 1.2 - Math.sin(a) * W * 2); } }
  else if (P === 'checker') { for (let y = 0; y < H + 18; y += 18) for (let x = 0; x < W + 18; x += 18) if (((x / 18) + (y / 18)) % 2 === 0) c.fillRect(x, y, 18, 18); }
  else if (P === 'polka') { for (let y = 0; y < H + 40; y += 40) for (let x = (y / 40) % 2 ? 20 : 0; x < W + 40; x += 40) D(x, y, 6); }
  else if (P === 'basketweave') { const s = 24; for (let y = 0; y < H + s; y += s) for (let x = 0; x < W + s; x += s) for (let j = 1; j < 4; j++) ((x / s + y / s) % 2) ? L(x + j * s / 4, y, x + j * s / 4, y + s) : L(x, y + j * s / 4, x + s, y + j * s / 4); }
  else if (P === 'bubbles') { c.lineWidth = 0.9; const q = rng(9); for (let n = 0; n < W * H / 1800; n++) D(q() * W, q() * H, 2 + q() * 12, false); }
  else if (P === 'truchet') { const q = rng(3), s = 20; for (let y = 0; y < H + s; y += s) for (let x = 0; x < W + s; x += s) { c.beginPath(); if (q() < 0.5) { c.arc(x, y, s / 2, 0, Math.PI / 2); c.moveTo(x + s / 2, y + s); c.arc(x + s, y + s, s / 2, Math.PI, Math.PI * 1.5); } else { c.arc(x + s, y, s / 2, Math.PI / 2, Math.PI); c.moveTo(x + s / 2, y + s); c.arc(x, y + s, s / 2, -Math.PI / 2, 0); } c.stroke(); } }
  else if (P === 'confetti') { c.lineWidth = 1.4; const q = rng(21); for (let n = 0; n < W * H / 700; n++) { const x = q() * W, y = q() * H, a = q() * Math.PI; L(x, y, x + 5 * Math.cos(a), y + 5 * Math.sin(a)); } }
  c.restore(); }
function spBorder(c, W, H, gold) { if (!spOn('border') || SP.border === 'none') return; const col = rgbS(spCol('border', null) ? hx(spCol('border')) : gold), B = SP.border; c.save(); c.strokeStyle = c.fillStyle = col;
  const rect = (i, lw) => { c.lineWidth = lw; c.strokeRect(i, i, W - 2 * i, H - 2 * i); };
  if (B === 'double') { rect(18, 1.2); rect(23, 0.4); }
  else if (B === 'corners' || B === 'brackets') { c.lineWidth = B === 'corners' ? 1.5 : 2.2; const L = B === 'corners' ? 26 : 46; for (const [x, y, dx, dy] of [[18, 18, 1, 1], [W - 18, 18, -1, 1], [18, H - 18, 1, -1], [W - 18, H - 18, -1, -1]]) { c.beginPath(); c.moveTo(x + L * dx, y); c.lineTo(x, y); c.lineTo(x, y + L * dy); if (B === 'brackets') { c.moveTo(x + 20 * dx, y + 6 * dy); c.lineTo(x + 6 * dx, y + 6 * dy); c.lineTo(x + 6 * dx, y + 20 * dy); } c.stroke(); } }
  else if (B === 'rules') { c.lineWidth = 1.2; c.beginPath(); c.moveTo(40, 30); c.lineTo(W - 40, 30); c.moveTo(40, H - 30); c.lineTo(W - 40, H - 30); c.stroke(); }
  else if (B === 'thick') rect(17, 7);
  else if (B === 'inset') { rect(14, 0.6); rect(20, 2.2); rect(26, 0.6); }
  else if (B === 'dashed') { c.setLineDash([6, 4]); rect(18, 1.2); }
  else if (B === 'ticket') { const R = 14, x0 = 18, y0 = 18, x1 = W - 18, y1 = H - 18; c.lineWidth = 1.2; c.beginPath(); c.moveTo(x0 + R, y0); c.lineTo(x1 - R, y0); c.arc(x1, y0, R, Math.PI, Math.PI / 2, true); c.lineTo(x1, y1 - R); c.arc(x1, y1, R, -Math.PI / 2, Math.PI, true); c.lineTo(x0 + R, y1); c.arc(x0, y1, R, 0, -Math.PI / 2, true); c.lineTo(x0, y0 + R); c.arc(x0, y0, R, Math.PI / 2, 0, true); c.closePath(); c.stroke(); c.setLineDash([2, 3]); rect(24, 0.6); }
  else if (B === 'film') { const bg = hx(SP.page); c.fillStyle = rgbS(mixC(bg, [0, 0, 0], 0.45)); c.fillRect(0, 0, W, 14); c.fillRect(0, H - 14, W, 14); c.fillStyle = rgbS(toward(bg, 0.25)); for (let x = 8; x < W; x += 18) { c.fillRect(x, 3, 9, 7); c.fillRect(x, H - 10, 9, 7); } }
  else if (B === 'ornate') { rect(18, 1); rect(24, 0.4); for (const [x, y, sx, sy] of [[24, 24, 1, 1], [W - 24, 24, -1, 1], [24, H - 24, 1, -1], [W - 24, H - 24, -1, -1]]) { c.lineWidth = 1; c.beginPath(); c.moveTo(x, y + 30 * sy); c.bezierCurveTo(x + 4 * sx, y + 14 * sy, x + 14 * sx, y + 4 * sy, x + 30 * sx, y); c.stroke(); c.beginPath(); c.arc(x + 9 * sx, y + 9 * sy, 2.2, 0, Math.PI * 2); c.fill(); } }
  c.restore(); }
function spGlyphText(c, text, x, y, size, color, track, align, maxw) {   // y is the baseline; the open font's own outlines and kerning
  let sz = size; if (maxw) while (textW(text, sz, track) > maxw && sz > 3) sz *= 0.97; const w = textW(text, sz, track);
  const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x; drawText(c, text, x0, y, sz, track, color); return [w, sz]; }
function spRender(cv, px) {
  const W = 720, H = 720, s = px / W; cv.width = px; cv.height = px; const c = cv.getContext('2d'); c.setTransform(s, 0, 0, s, 0, 0);
  const bg = spCol('background', null) ? hx(spCol('background')) : hx(SP.page), gold = hx(SP.gold), ink = SP.ink, dim = SP.dim, I = font.info;
  spBackground(c, W, H, bg); spPattern(c, W, H, bg);
  const acc = spCol('accent', SP.gold);
  if (spOn('accent') && SP.accent === 'band') { c.fillStyle = rgbS(toward(bg, 0.06)); c.fillRect(0, 10, W, 160); c.fillStyle = acc; c.fillRect(0, 170, W, 2.5); }
  if (spOn('accent') && SP.accent === 'slash') { c.fillStyle = acc; for (const [o, w] of [[0, 8], [13, 4]]) { const a = 26 + o, b = a + w; c.beginPath(); c.moveTo(0, a); c.lineTo(a, 0); c.lineTo(b, 0); c.lineTo(0, b); c.fill(); c.beginPath(); c.moveTo(W, H - a); c.lineTo(W - a, H); c.lineTo(W - b, H); c.lineTo(W, H - b); c.fill(); } }
  spBorder(c, W, H, gold);
  withMap(() => {
    const hc = spCol('header', SP.gold), hs = spSz('header', 9);
    if (spOn('header')) { spGlyphText(c, 'FONT FAMILY', 40, 52, hs, hc, 2.2, 'left'); spGlyphText(c, ('VERSION ' + I.version + '     1 STYLE').toUpperCase(), W - 40 - (SP.accent === 'ribbon' ? 26 : 0), 52, hs, hc, 2.2, 'right'); }
    const room = spOn('accent') && SP.accent === 'stamp' ? 110 * ((SP.els.accent || {}).scale || 1) : 0;
    if (spOn('title')) spGlyphText(c, SP.title || I.family, 40, 128, spSz('title', 64), spCol('title', SP.gold), 0, 'left', W - 80 - room);
    if (spOn('rule')) { c.strokeStyle = spCol('rule', SP.gold); c.lineWidth = 0.6; c.beginPath(); c.moveTo(40, 162); c.lineTo(W - 40, 162); c.stroke(); }
    let y = 190;
    if (spOn('labels')) spGlyphText(c, fullName(I).toUpperCase(), 40, y, spSz('labels', 7.5), spCol('labels', SP.gold), 1.4, 'left');
    y += 34; const sc = spCol('samples', ink), sample = SP.sample || 'The quick brown fox jumps over the lazy dog';
    if (spOn('samples')) {
      if (SP.capsBeside) { const half = (W - 104) / 2; let sz = spSz('samples', 30); while ((textW(sample, sz, 0) > half || textW(sample.toUpperCase(), sz, 0) > half) && sz > 4) sz *= 0.97;
        spGlyphText(c, sample, 40, y, sz, sc, 0, 'left'); spGlyphText(c, sample.toUpperCase(), 40 + half + 24, y, sz, sc, 0, 'left');
        c.strokeStyle = spCol('rule', SP.gold); c.lineWidth = 0.8; c.beginPath(); c.moveTo(40 + half + 12, y + sz * 0.25); c.lineTo(40 + half + 12, y - sz * 0.75); c.stroke(); }
      else spGlyphText(c, sample, 40, y, spSz('samples', 30), sc, 0, 'left', W - 80);
      y += 30; spGlyphText(c, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 40, y, spSz('samples', 20), dim, 1, 'left', W - 80);
      y += 26; spGlyphText(c, 'abcdefghijklmnopqrstuvwxyz  0123456789', 40, y, spSz('samples', 20), dim, 1, 'left', W - 80); }
    y += 24;
    const shown = new Set((sample + sample.toUpperCase() + 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789').split(''));
    const rest = font.glyphs.filter(g => bounds(g) && g.name !== '.notdef' && !(g.u.length && shown.has(String.fromCodePoint(g.u[0]))));
    const confH = spOn('confusables') ? 30 : 0, bot = 66 + confH + 10;
    if (spOn('labels') && rest.length) spGlyphText(c, 'MORE GLYPHS  \u2022  ' + rest.length + ' NOT SHOWN ABOVE', 40, y, spSz('labels', 7), spCol('labels', SP.gold), 1.4, 'left');
    y += 10;
    if (spOn('glyphs') && rest.length) { const gw = W - 80, gh = H - bot - y; let cell = 0, cols = 1; for (cols = 1; cols <= rest.length; cols++) { const sz = gw / cols; if (Math.ceil(rest.length / cols) * sz <= gh) { cell = sz; break; } }
      cell = Math.max(cell, 14); cols = Math.floor(gw / cell); const span = I.hasc - I.hdesc, k = cell * 0.7 / span * Math.min((SP.els.glyphs || {}).scale || 1, 1.15), gc = spCol('glyphs', ink);
      c.strokeStyle = rgbS(toward(bg, 0.08)); c.lineWidth = 0.5;
      rest.forEach((g, i) => { const cx = 40 + (i % cols) * cell, cy = y + (i / cols | 0) * cell; if (cy + cell > H - bot + 2) return; c.strokeRect(cx + 0.5, cy + 0.5, cell - 1, cell - 1); const b = bounds(g);
        c.save(); c.translate(cx + cell / 2 - (b[0] + b[2]) / 2 * k, cy + cell * 0.87 + I.hdesc * k); c.fillStyle = gc; glyphPath(c, g, p => [p[0] * k, -p[1] * k]); c.fill('nonzero'); c.restore(); }); }
    if (spOn('confusables')) { const yt = H - 66 - confH; c.fillStyle = rgbS(toward(bg, 0.06)); c.fillRect(40, yt, W - 80, confH); spGlyphText(c, 'CONFUSABLES', 48, yt + 10, 6, dim, 1, 'left');
      spGlyphText(c, 'B8  D0  O0Q  S5  I1  Z2  6G9  A4  E3      Il1|  rn m  cl d  vv w  O0o', 48, yt + 24, spSz('confusables', 10), spCol('confusables', ink), 0.5, 'left', W - 96); }
    if (spOn('rule')) { c.strokeStyle = spCol('rule', SP.gold); c.lineWidth = 0.6; c.beginPath(); c.moveTo(40, H - 52); c.lineTo(W - 40, H - 52); c.stroke(); }
    if (spOn('footer')) { const fc = spCol('footer', SP.gold); let fs = spSz('footer', 8.5); const L = SP.maker, M = SP_MADE, R = SP.license;
      while (fs > 4 && !(40 + textW(L, fs, 1.2) + 14 <= W / 2 - textW(M, fs, 1.2) / 2 && W / 2 + textW(M, fs, 1.2) / 2 + 14 <= W - 40 - textW(R, fs, 1.2))) fs -= 0.25;
      spGlyphText(c, L, 40, H - 36, fs, fc, 1.2, 'left'); spGlyphText(c, M, W / 2, H - 36, fs, fc, 1.2, 'center'); spGlyphText(c, R, W - 40, H - 36, fs, fc, 1.2, 'right'); }
    if (spOn('accent') && SP.accent === 'stamp') { const ks = (SP.els.accent || {}).scale || 1, cx = W - 92, cy = 106, R = 42 * ks; c.strokeStyle = c.fillStyle = acc;
      c.lineWidth = 2.2 * ks; c.beginPath(); c.arc(cx, cy, R, 0, 7); c.stroke(); c.lineWidth = 0.8 * ks; c.beginPath(); c.arc(cx, cy, R - 6 * ks, 0, 7); c.stroke(); c.beginPath(); c.arc(cx, cy, R - 19 * ks, 0, 7); c.stroke();
      const ring = ' NITEFONTS \u2022 NITECORP, LLC \u2022', n = ring.length; for (let j = 0; j < n; j++) { const a = -Math.PI / 2 + j * 2 * Math.PI / n; c.save(); c.translate(cx + (R - 13 * ks) * Math.cos(a), cy + (R - 13 * ks) * Math.sin(a)); c.rotate(a + Math.PI / 2); spGlyphText(c, ring[j], 0, 2.2 * ks, 6.2 * ks, acc, 0, 'center'); c.restore(); }
      spGlyphText(c, 'v' + I.version, cx, cy + 3 * ks, 9 * ks, acc, 0.5, 'center', (R - 21 * ks) * 1.8); }
    if (spOn('accent') && SP.accent === 'ribbon') { c.fillStyle = acc; c.beginPath(); c.moveTo(W - 64, 0); c.lineTo(W - 42, 0); c.lineTo(W, 42); c.lineTo(W, 64); c.fill(); c.save(); c.translate(W - 26.5, 26.5); c.rotate(Math.PI / 4); spGlyphText(c, 'NITEFONTS', 0, 2.6, 7.5, rgbS(bg), 1.5, 'center'); c.restore(); }
  });
}
function spHalf(full) {   // the zip copy: half the width and height, each pixel the exact average of the 2 x 2 it replaces (as fktool/shrink.py)
  const W = full.width, H = full.height, w = W >> 1, h = H >> 1, src = full.getContext('2d').getImageData(0, 0, W, H).data, out = document.createElement('canvas'); out.width = w; out.height = h;
  const oc = out.getContext('2d'), im = oc.createImageData(w, h), d = im.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const o = (y * w + x) * 4, a = ((2 * y) * W + 2 * x) * 4, b = a + 4, c2 = a + W * 4, e = c2 + 4; for (let k = 0; k < 4; k++) d[o + k] = (src[a + k] + src[b + k] + src[c2 + k] + src[e + k] + 2) >> 2; }
  oc.putImageData(im, 0, 0); return out; }
function spExport(which) { if (!font) return toast('Open a font first'); const full = document.createElement('canvas'); spRender(full, 2400); const base = fileBase() + '-specimen';
  const dl = (cv, name) => cv.toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500); }, 'image/png');
  if (which !== 'min') dl(full, base + '.png'); if (which !== 'full') setTimeout(() => dl(spHalf(full), base + '-min.png'), 300);
  toast(which === 'both' ? 'Saved the full specimen (2400 px) and the zip copy (1200 px)' : 'Saved'); }
function spDraw() { if (!font) return; const cv = $('sp-cv'), wrap = $('sp-wrap'), size = Math.max(240, Math.min(wrap.clientWidth, wrap.clientHeight) - 24), dpr = window.devicePixelRatio || 1;
  spRender(cv, Math.round(size * dpr)); cv.style.width = cv.style.height = size + 'px'; }
let spT; function spChanged() { spSave(); clearTimeout(spT); spT = setTimeout(spDraw, 60); }
function spBuild() { spState(); const opt = (id, list) => { const s = $(id); s.innerHTML = list.map(v => '<option value="' + v + '">' + v[0].toUpperCase() + v.slice(1) + '</option>').join(''); };
  opt('sp-bg', SP_BGS); opt('sp-pat', SP_PATS); opt('sp-bor', SP_BORDERS); opt('sp-acc', SP_ACCENTS);
  const bindV = (id, k, ev = 'change') => { const e = $(id); e.value = SP[k]; e.addEventListener(ev, () => { SP[k] = e.type === 'checkbox' ? e.checked : e.value; spChanged(); }); };
  bindV('sp-bg', 'bg'); bindV('sp-pat', 'pattern'); bindV('sp-bor', 'border'); bindV('sp-acc', 'accent'); bindV('sp-page', 'page', 'input'); bindV('sp-ink', 'ink', 'input'); bindV('sp-gold', 'gold', 'input');
  bindV('sp-title', 'title', 'input'); bindV('sp-sample', 'sample', 'input'); const cb = $('sp-caps'); cb.checked = SP.capsBeside; cb.onchange = () => { SP.capsBeside = cb.checked; spChanged(); };
  const box = $('sp-els'); box.innerHTML = '';
  for (const [k, label, caps] of SP_ELS) { const e = SP.els[k] = SP.els[k] || {}, row = document.createElement('div'); row.className = 'elrow';
    row.innerHTML = '<label class="eltog"><input type="checkbox"' + (e.show !== false ? ' checked' : '') + '> ' + label + '</label>' +
      '<input type="color" title="Recolor ' + label.toLowerCase() + '" value="' + (e.color || '#c5a640') + '"' + (e.color ? '' : ' class="unset"') + '>' +
      '<button class="mini" title="Back to the design colour">\u21BA</button>' +
      (caps.includes('z') ? '<input type="range" min="50" max="160" step="5" title="Size of ' + label.toLowerCase() + '" value="' + Math.round((e.scale || 1) * 100) + '"><span class="pct">' + Math.round((e.scale || 1) * 100) + '%</span>' : '<span class="pct"></span>');
    const [chk, col, rst] = row.querySelectorAll('input[type=checkbox],input[type=color],button'), rg = row.querySelector('input[type=range]');
    chk.onchange = () => { e.show = chk.checked; spChanged(); }; col.oninput = () => { e.color = col.value; col.classList.remove('unset'); spChanged(); };
    rst.onclick = () => { delete e.color; delete e.scale; col.classList.add('unset'); if (rg) { rg.value = 100; row.querySelector('.pct').textContent = '100%'; } spChanged(); };
    if (rg) rg.oninput = () => { e.scale = rg.value / 100; row.querySelector('.pct').textContent = rg.value + '%'; spChanged(); };
    box.appendChild(row); }
  $('sp-both').onclick = () => spExport('both'); $('sp-full').onclick = () => spExport('full'); $('sp-min').onclick = () => spExport('min');
  $('sp-reset').onclick = async () => { if (await ask('<p>Reset the specimen design to the NiteCorp default?</p>', [['no', 'Cancel'], ['yes', 'Reset']]) !== 'yes') return; SP = JSON.parse(JSON.stringify(SP_DEFAULT)); spSave(); spBuild(); spDraw(); };
  $('sp-json').onclick = () => { download(fileBase() + '-specimen-design.json', JSON.stringify({ specimen: { bg: SP.bg, pattern: SP.pattern, border: SP.border, accent: SP.accent, elements: SP.els } }, null, 1), 'application/json'); toast('Saved: paste "specimen" into the font\'s font.json to use it with fontkit.py family'); };
  new ResizeObserver(() => { if ($('t-specimen').classList.contains('show')) spDraw(); }).observe($('sp-wrap')); }
