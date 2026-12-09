'use strict';
const KIT_VERSION = '2.0.0';
const CC_URL = 'https://creativecommons.org/licenses/by/4.0/';
const CC_TEXT = 'This Font Software is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0). Attribution: NiteCorp, LLC.';
const KEPT_OUT = ['open font license', 'sil ofl', 'ofl', 'gust', 'freeware', 'cc by-sa', 'by-sa', 'sharealike', 'share alike', 'cc by-nd', 'by-nd', 'cc by-nc', 'by-nc', 'gpl', 'apache', '1001fonts', 'all rights reserved', 'eula', 'personal use'];
const NO_FONTS = ['dejavu', 'bitstream', 'mangabey', 'wkwk', 'national first font', 'essai', 'aiozbrush', 'freedom', 'novedosa stick', 'really free', 'comic sans'];
const LINES = [['ABCDEFGHIJKLMNOPRSTUVWXYZ0123456789!?&%#©®', 'base', 'cap'], ['Q', null, 'cap'], ['acemnorsuvwxz', 'base', 'xh'],
  ['bdfhkli', 'base', 'asc'], ['gpqy', 'desc', 'xh'], ['j', 'desc', 'asc'], ['t', 'base', null]];
const BASIC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?\'"()-/&';

// ------------------------------------------------------------ binary
class Rd {
  constructor(buf, p = 0) { this.dv = new DataView(buf); this.p = p; }
  u8() { return this.dv.getUint8(this.p++); } i8() { return this.dv.getInt8(this.p++); }
  u16() { const v = this.dv.getUint16(this.p); this.p += 2; return v; } i16() { const v = this.dv.getInt16(this.p); this.p += 2; return v; }
  u32() { const v = this.dv.getUint32(this.p); this.p += 4; return v; }
  tag() { let s = ''; for (let i = 0; i < 4; i++) s += String.fromCharCode(this.u8()); return s; }
}
class Wr {
  constructor() { this.a = []; }
  u8(v) { this.a.push(v & 255); return this; } u16(v) { this.a.push((v >> 8) & 255, v & 255); return this; }
  i16(v) { return this.u16(v < 0 ? v + 65536 : v); } u32(v) { v = v >>> 0; this.a.push(v >>> 24, (v >>> 16) & 255, (v >>> 8) & 255, v & 255); return this; }
  tag(s) { for (let i = 0; i < 4; i++) this.u8(s.charCodeAt(i)); return this; } bytes(b) { for (const x of b) this.a.push(x & 255); return this; }
  get length() { return this.a.length; }
}

// ------------------------------------------------------------ model
function lineOf(font, key) { const i = font.info; return key === 'base' ? 0 : key === 'cap' ? i.cap : key === 'xh' ? i.xh : key === 'asc' ? i.asc : key === 'desc' ? i.desc2 : null; }
function linesFor(font, g) {
  const ch = g.u.length ? String.fromCodePoint(g.u[0]) : '';
  for (const [chars, lo, hi] of LINES) if (ch && chars.includes(ch)) return [lo ? lineOf(font, lo) : null, hi ? lineOf(font, hi) : null];
  return null;
}
function bounds(g) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const c of g.c) for (const p of c) { if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; if (p[1] < y0) y0 = p[1]; if (p[1] > y1) y1 = p[1]; }
  return x0 === Infinity ? null : [x0, y0, x1, y1];
}
function glyphLabel(g) { return g.u.length ? String.fromCodePoint(g.u[0]) : g.name; }
function newFont(family) {
  const font = { info: { family: family || 'WorkingName', style: 'Regular', version: '1.000', desc: '', base: 'Drawn from scratch by NiteCorp, no outside font data', upm: 1000, cap: 700, xh: 500,
    asc: 740, desc2: -210, hasc: 900, hdesc: -260, weight: 400, sb: 42, space: 250, nsearch: '', nresult: '', named: false, copyright: 'Copyright (c) ' + new Date().getFullYear() + ' NiteCorp, LLC' }, glyphs: [] };
  font.glyphs.push({ u: [], name: '.notdef', adv: 540, c: [[[60, 0, 1], [60, 700, 1], [480, 700, 1], [480, 0, 1]], [[110, 50, 1], [430, 50, 1], [430, 650, 1], [110, 650, 1]]] });
  font.glyphs.push({ u: [32, 160], name: 'space', adv: 250, c: [] });
  for (const ch of BASIC) font.glyphs.push({ u: [ch.codePointAt(0)], name: 'uni' + ch.codePointAt(0).toString(16).toUpperCase().padStart(4, '0'), adv: 500, c: [] });
  return font;
}

// ------------------------------------------------------------ read .ttf
function licenseVerdict(text, fsType) {
  text = (text || '').toLowerCase();
  if (fsType) return { ok: false, why: 'This font restricts embedding, so the kit will not open it.' };
  for (const k of KEPT_OUT) { const re = new RegExp('(^|[^a-z])' + k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '([^a-z]|$)'); if (re.test(text)) return { ok: false, why: 'This font is under a license the kit keeps out ("' + k + '"), so it will not open it.' }; }
  if (text.includes('nitecorp') && text.includes('cc by 4.0')) return { ok: true, src: 'nitecorp' };
  if (text.includes('cc0') || text.includes('public domain') || text.includes('creativecommons.org/publicdomain')) return { ok: true, src: 'cc0' };
  if (text.includes('cc by 4.0') || text.includes('creativecommons.org/licenses/by/4.0') || text.includes('cc-by')) return { ok: true, src: 'ccby' };
  return { ok: null };
}
function parseTTF(buf) {
  const r = new Rd(buf); const ver = r.u32();
  if (ver === 0x4F54544F) throw new Error('This is a CFF (.otf) font. The kit opens TrueType (.ttf) outlines only.');
  if (ver !== 0x00010000 && ver !== 0x74727565) throw new Error('This file is not a TrueType font.');
  const n = r.u16(); r.p += 6; const T = {};
  for (let i = 0; i < n; i++) { const t = r.tag(); r.u32(); T[t] = [r.u32(), r.u32()]; }
  for (const t of ['head', 'maxp', 'hhea', 'hmtx', 'loca', 'glyf', 'cmap', 'name']) if (!T[t]) throw new Error('This font has no "' + t + '" table.');
  const at = t => new Rd(buf, T[t][0]);
  let q = at('head'); q.p += 18; const upm = q.u16(); q.p += 30; const locFmt = q.i16();
  q = at('maxp'); q.p += 4; const ng = q.u16();
  q = at('hhea'); q.p += 4; const hasc = q.i16(), hdesc = q.i16(); q.p += 26; const nh = q.u16();
  const adv = []; q = at('hmtx'); for (let i = 0; i < ng; i++) { if (i < nh) { adv[i] = q.u16(); q.i16(); } else adv[i] = adv[nh - 1]; }
  const loca = []; q = at('loca'); for (let i = 0; i <= ng; i++) loca[i] = locFmt ? q.u32() : q.u16() * 2;
  const cache = {};
  function glyph(i, depth = 0) {
    if (cache[i]) return cache[i];
    if (loca[i + 1] === loca[i] || depth > 8) return (cache[i] = []);
    const g = new Rd(buf, T.glyf[0] + loca[i]); const nc = g.i16(); g.p += 8; let out = [];
    if (nc >= 0) {
      const ends = []; for (let k = 0; k < nc; k++) ends.push(g.u16());
      const np = nc ? ends[nc - 1] + 1 : 0; const il = g.u16(); g.p += il;
      const fl = []; while (fl.length < np) { const f = g.u8(); fl.push(f); if (f & 8) { let rep = g.u8(); while (rep--) fl.push(f); } }
      const xs = [], ys = []; let v = 0;
      for (let k = 0; k < np; k++) { const f = fl[k]; if (f & 2) { const d = g.u8(); v += (f & 16) ? d : -d; } else if (!(f & 16)) v += g.i16(); xs.push(v); }
      v = 0;
      for (let k = 0; k < np; k++) { const f = fl[k]; if (f & 4) { const d = g.u8(); v += (f & 32) ? d : -d; } else if (!(f & 32)) v += g.i16(); ys.push(v); }
      let s = 0; for (const e of ends) { const c = []; for (let k = s; k <= e; k++) c.push([xs[k], ys[k], fl[k] & 1]); s = e + 1; if (c.length) out.push(c); }
    } else {
      let more = true;
      while (more) {
        const f = g.u16(), gi = g.u16(); let dx = 0, dy = 0, a = 1, b = 0, c = 0, d = 1;
        if (f & 1) { dx = g.i16(); dy = g.i16(); } else { dx = g.i8(); dy = g.i8(); }
        if (!(f & 2)) { dx = 0; dy = 0; }
        if (f & 8) a = d = g.i16() / 16384; else if (f & 0x40) { a = g.i16() / 16384; d = g.i16() / 16384; } else if (f & 0x80) { a = g.i16() / 16384; b = g.i16() / 16384; c = g.i16() / 16384; d = g.i16() / 16384; }
        for (const cc of glyph(gi, depth + 1)) out.push(cc.map(p => [Math.round(p[0] * a + p[1] * c + dx), Math.round(p[0] * b + p[1] * d + dy), p[2]]));
        more = !!(f & 0x20);
      }
    }
    return (cache[i] = out);
  }
  // cmap
  const map = {}; q = at('cmap'); q.u16(); const nt = q.u16(); let best = null;
  for (let i = 0; i < nt; i++) { const pl = q.u16(), en = q.u16(), off = q.u32(); const fm = new DataView(buf).getUint16(T.cmap[0] + off);
    const score = (fm === 12 ? 4 : fm === 4 ? 3 : 0) + (pl === 3 ? 1 : 0); if (fm === 4 || fm === 12) if (!best || score > best[0]) best = [score, off, fm]; }
  if (!best) throw new Error('This font has no character map the kit can read.');
  q = new Rd(buf, T.cmap[0] + best[1]);
  if (best[2] === 4) {
    q.p += 6; const sc = q.u16() / 2; q.p += 6; const end = [], start = [], delta = [], ro = [];
    for (let i = 0; i < sc; i++) end.push(q.u16()); q.u16(); for (let i = 0; i < sc; i++) start.push(q.u16()); for (let i = 0; i < sc; i++) delta.push(q.i16());
    const rop = q.p; for (let i = 0; i < sc; i++) ro.push(q.u16());
    for (let i = 0; i < sc; i++) for (let c = start[i]; c <= end[i] && c < 0xFFFF; c++) {
      let gi; if (ro[i] === 0) gi = (c + delta[i]) & 0xFFFF; else { const pos = rop + i * 2 + ro[i] + (c - start[i]) * 2; gi = new DataView(buf).getUint16(pos); if (gi) gi = (gi + delta[i]) & 0xFFFF; }
      if (gi && gi < ng) map[c] = gi;
    }
  } else { q.p += 12; const ngr = q.u32(); for (let i = 0; i < ngr; i++) { const s = q.u32(), e = q.u32(), g0 = q.u32(); for (let c = s; c <= e && c - s < 70000; c++) if (g0 + c - s < ng) map[c] = g0 + c - s; } }
  // names
  const nm = {}; q = at('name'); q.u16(); const cnt = q.u16(), so = q.u16();
  for (let i = 0; i < cnt; i++) { const pl = q.u16(), en = q.u16(), la = q.u16(), id = q.u16(), len = q.u16(), off = q.u16(); const b = new Uint8Array(buf, T.name[0] + so + off, len); let s = '';
    if (pl === 3 || pl === 0) { for (let k = 0; k + 1 < len; k += 2) s += String.fromCharCode(b[k] << 8 | b[k + 1]); if (!nm[id] || pl === 3) nm[id] = s; } else if (pl === 1 && !nm[id]) { for (let k = 0; k < len; k++) s += String.fromCharCode(b[k]); nm[id] = s; } }
  let fsType = 0, cap = 0, xh = 0, weight = 400;
  if (T['OS/2']) { q = at('OS/2'); const ov = q.u16(); q.i16(); weight = q.u16(); q.u16(); fsType = q.u16(); if (ov >= 2 && T['OS/2'][1] >= 90) { q.p = T['OS/2'][0] + 86; xh = q.i16(); cap = q.i16(); } }
  const byG = {}; for (const c of Object.keys(map)) (byG[map[c]] = byG[map[c]] || []).push(+c);
  const glyphs = [];
  for (let i = 0; i < ng; i++) { const u = (byG[i] || []).sort((a, b) => a - b); const c = glyph(i);
    if (i && !u.length && !c.length) continue;
    glyphs.push({ u, name: i === 0 ? '.notdef' : u.length ? (u[0] === 32 ? 'space' : 'uni' + u[0].toString(16).toUpperCase().padStart(4, '0')) : 'glyph' + i, adv: adv[i], c: c.map(cc => cc.map(p => p.slice())) }); }
  const find = ch => glyphs.find(g => g.u.includes(ch.codePointAt(0))); const top = ch => { const g = find(ch), b = g && bounds(g); return b ? b[3] : 0; }; const bot = ch => { const g = find(ch), b = g && bounds(g); return b ? b[1] : 0; };
  const family = nm[16] || nm[1] || 'Untitled', style = nm[17] || (nm[16] ? nm[2] : 'Regular') || 'Regular';
  const H = find('H') || find('I'), hb = H && bounds(H);
  const info = { family: nm[16] ? family : family.replace(new RegExp(' ' + style + '$'), ''), style, version: ((nm[5] || '').match(/(\d+\.\d+)/) || [0, '1.000'])[1], desc: nm[10] || '', base: '', upm,
    cap: cap || top('H') || Math.round(upm * .7), xh: xh || top('x') || Math.round(upm * .5), asc: top('l') || top('b') || Math.round(upm * .74), desc2: bot('p') || -Math.round(upm * .21), hasc, hdesc, weight,
    sb: hb ? hb[0] : 40, space: (find(' ') || { adv: Math.round(upm / 4) }).adv, nsearch: '', nresult: '', named: false, copyright: nm[0] || '' };
  return { font: { info, glyphs }, licText: [nm[0], nm[13], nm[14]].join(' '), fsType, srcFamily: family };
}

// ------------------------------------------------------------ write .ttf
function encodeGlyph(g) {
  if (!g.c.length) return [];
  const w = new Wr(), b = bounds(g); w.i16(g.c.length).i16(b[0]).i16(b[1]).i16(b[2]).i16(b[3]);
  let e = -1; for (const c of g.c) { e += c.length; w.u16(e); } w.u16(0);
  const fl = [], xs = new Wr(), ys = new Wr(); let px = 0, py = 0;
  for (const c of g.c) for (const p of c) { let f = p[2] ? 1 : 0; const dx = p[0] - px, dy = p[1] - py; px = p[0]; py = p[1];
    if (dx === 0) f |= 16; else if (Math.abs(dx) < 256) { f |= 2; if (dx > 0) f |= 16; xs.u8(Math.abs(dx)); } else xs.i16(dx);
    if (dy === 0) f |= 32; else if (Math.abs(dy) < 256) { f |= 4; if (dy > 0) f |= 32; ys.u8(Math.abs(dy)); } else ys.i16(dy);
    fl.push(f); }
  w.bytes(fl).bytes(xs.a).bytes(ys.a); while (w.length % 4) w.u8(0); return w.a;
}
function fullName(i) { return i.style && i.style !== 'Regular' ? i.family + ' ' + i.style : i.family; }
function writeTTF(font) {
  const I = font.info; let gl = font.glyphs.slice(); const nd = gl.findIndex(g => g.name === '.notdef');
  if (nd > 0) gl.unshift(gl.splice(nd, 1)[0]); if (nd < 0) gl.unshift(newFont('x').glyphs[0]);
  const ng = gl.length, tables = {};
  const glyf = new Wr(), loca = new Wr(); let maxP = 0, maxC = 0, X0 = 0, Y0 = 0, X1 = 0, Y1 = 0, advMax = 0, minL = 32767, minR = 32767, maxExt = 0, any = false, advSum = 0;
  const hmtx = new Wr();
  for (const g of gl) { loca.u32(glyf.length); glyf.bytes(encodeGlyph(g)); const b = bounds(g); const np = g.c.reduce((s, c) => s + c.length, 0);
    maxP = Math.max(maxP, np); maxC = Math.max(maxC, g.c.length); advMax = Math.max(advMax, g.adv); advSum += g.adv; hmtx.u16(g.adv).i16(b ? b[0] : 0);
    if (b) { if (!any) { X0 = b[0]; Y0 = b[1]; X1 = b[2]; Y1 = b[3]; any = true; } X0 = Math.min(X0, b[0]); Y0 = Math.min(Y0, b[1]); X1 = Math.max(X1, b[2]); Y1 = Math.max(Y1, b[3]);
      minL = Math.min(minL, b[0]); minR = Math.min(minR, g.adv - b[2]); maxExt = Math.max(maxExt, b[2]); } }
  loca.u32(glyf.length); if (!any) minL = minR = 0;
  tables.glyf = glyf.a; tables.loca = loca.a; tables.hmtx = hmtx.a;
  const now = Math.floor(Date.now() / 1000) + 2082844800, hi = Math.floor(now / 4294967296), lo = now >>> 0;
  let w = new Wr(); w.u32(0x00010000).u32(Math.round(parseFloat(I.version || '1') * 65536)).u32(0).u32(0x5F0F3CF5).u16(3).u16(I.upm).u32(hi).u32(lo).u32(hi).u32(lo).i16(X0).i16(Y0).i16(X1).i16(Y1).u16(0).u16(8).i16(2).i16(1).i16(0); tables.head = w.a;
  w = new Wr(); w.u32(0x00010000).i16(I.hasc).i16(I.hdesc).i16(0).u16(advMax).i16(minL).i16(minR).i16(maxExt).i16(1).i16(0).i16(0).i16(0).i16(0).i16(0).i16(0).i16(0).u16(ng); tables.hhea = w.a;
  w = new Wr(); w.u32(0x00010000).u16(ng).u16(maxP).u16(maxC).u16(0).u16(0).u16(1).u16(0).u16(0).u16(0).u16(0).u16(0).u16(0).u16(0).u16(0); tables.maxp = w.a;
  const pairs = []; gl.forEach((g, gi) => g.u.forEach(c => { if (c < 0xFFFF) pairs.push([c, gi]); })); pairs.sort((a, b) => a[0] - b[0]);
  const segs = []; for (const [c, gi] of pairs) { const L = segs[segs.length - 1]; if (L && c === L.e + 1 && gi - c === L.d) L.e = c; else segs.push({ s: c, e: c, d: gi - c }); }
  segs.push({ s: 0xFFFF, e: 0xFFFF, d: 1 }); const sc = segs.length, es = Math.floor(Math.log2(sc)), sr = 2 * Math.pow(2, es);
  w = new Wr(); w.u16(0).u16(2).u16(0).u16(3).u32(20).u16(3).u16(1).u32(20); w.u16(4).u16(16 + 8 * sc).u16(0).u16(sc * 2).u16(sr).u16(es).u16(2 * sc - sr);
  for (const s of segs) w.u16(s.e); w.u16(0); for (const s of segs) w.u16(s.s); for (const s of segs) w.u16(s.d & 0xFFFF); for (const s of segs) w.u16(0); tables.cmap = w.a;
  const full = fullName(I), reg = !I.style || I.style === 'Regular';
  const N = { 0: I.copyright || 'Copyright (c) ' + new Date().getFullYear() + ' NiteCorp, LLC', 1: full, 2: 'Regular', 3: 'NiteCorp, LLC: ' + full + ': ' + I.version, 4: full, 5: 'Version ' + I.version,
    6: reg ? I.family.replace(/ /g, '') + '-Regular' : full.replace(/ /g, '-'), 8: 'NiteCorp, LLC', 9: 'NiteCorp, LLC', 10: I.desc || '', 13: CC_TEXT, 14: CC_URL };
  if (!reg) { N[16] = I.family; N[17] = I.style; }
  const recs = []; for (const id of Object.keys(N).map(Number)) if (N[id] !== '') { const s = N[id]; recs.push([1, 0, 0, id, Array.from(s, ch => ch.charCodeAt(0) < 128 ? ch.charCodeAt(0) : 63)]);
    const u = []; for (let k = 0; k < s.length; k++) { const cc = s.charCodeAt(k); u.push(cc >> 8, cc & 255); } recs.push([3, 1, 0x409, id, u]); }
  recs.sort((a, b) => a[0] - b[0] || a[3] - b[3]); w = new Wr(); w.u16(0).u16(recs.length).u16(6 + 12 * recs.length); let so = 0; const str = [];
  for (const [pl, en, la, id, b] of recs) { w.u16(pl).u16(en).u16(la).u16(id).u16(b.length).u16(so); so += b.length; str.push(...b); } w.bytes(str); tables.name = w.a;
  const codes = pairs.map(p => p[0]);
  w = new Wr(); w.u16(4).i16(Math.round(advSum / ng)).u16(I.weight || 400).u16(5).u16(0).i16(650).i16(600).i16(0).i16(75).i16(650).i16(600).i16(0).i16(350).i16(50).i16(250).i16(0);
  for (let k = 0; k < 10; k++) w.u8(0); w.u32(3).u32(0).u32(0).u32(0).tag('NITE').u16(0x40).u16(codes.length ? codes[0] : 0).u16(codes.length ? codes[codes.length - 1] : 0)
    .i16(I.hasc).i16(I.hdesc).i16(0).u16(I.hasc + 20).u16(-I.hdesc + 20).u32(1).u32(0).i16(I.xh).i16(I.cap).u16(0).u16(32).u16(0); tables['OS/2'] = w.a;
  w = new Wr(); w.u32(0x00030000).u32(0).i16(-100).i16(50).u32(0).u32(0).u32(0).u32(0).u32(0); tables.post = w.a;
  const tags = Object.keys(tables).sort(), nT = tags.length, e2 = Math.floor(Math.log2(nT)), srr = 16 * Math.pow(2, e2);
  const sum = a => { let s = 0; for (let k = 0; k < a.length; k += 4) s = (s + ((a[k] << 24 >>> 0) + ((a[k + 1] || 0) << 16) + ((a[k + 2] || 0) << 8) + (a[k + 3] || 0))) >>> 0; return s; };
  const out = new Wr(); out.u32(0x00010000).u16(nT).u16(srr).u16(e2).u16(nT * 16 - srr); let off = 12 + 16 * nT; const offs = {};
  for (const t of tags) { const a = tables[t]; offs[t] = off; out.tag(t).u32(sum(a)).u32(off).u32(a.length); off += (a.length + 3) & ~3; }
  for (const t of tags) { out.bytes(tables[t]); while (out.length % 4) out.u8(0); }
  const adj = (0xB1B0AFBA - sum(out.a)) >>> 0, hp = offs.head + 8; out.a[hp] = adj >>> 24; out.a[hp + 1] = (adj >>> 16) & 255; out.a[hp + 2] = (adj >>> 8) & 255; out.a[hp + 3] = adj & 255;
  return new Uint8Array(out.a);
}

// ------------------------------------------------------------ checks (rule numbers only: the rules themselves are locked)
function runChecks(font) {
  const out = [], I = font.info, add = (lvl, rule, glyph, msg) => out.push({ lvl, rule, glyph, msg });
  const fam = (I.family || '').toLowerCase();
  if (!I.family || !I.family.trim()) add('FAIL', 5, '', 'The font has no name.');
  for (const b of NO_FONTS) if (fam.includes(b)) add('FAIL', 3, '', 'The family name holds a font name NiteCorp does not use ("' + b + '").');
  if (!/^\d+\.\d{3}$/.test(I.version || '')) add('FAIL', 8, '', 'The version must look like 1.000.');
  for (const k of ['family', 'desc', 'base', 'nsearch', 'nresult']) if (/licence/i.test(I[k] || '')) add('FAIL', 15, '', 'Spelled "licence": it is "license".');
  if (!I.nsearch || !I.nresult) add('NOTE', 5, '', 'No name check is recorded on the Font info tab.');
  if (!I.named) add('NOTE', 5, '', '"' + I.family + '" is a working name until Chief chooses it.');
  const have = new Set(); for (const g of font.glyphs) for (const u of g.u) have.add(u);
  const miss = [...BASIC].filter(ch => !have.has(ch.codePointAt(0))); if (miss.length) add('NOTE', 16, '', 'Not in the font: ' + miss.join(' '));
  for (const g of font.glyphs) { const lab = glyphLabel(g), b = bounds(g);
    if (!b) { if (g.name !== 'space' && g.u.length && !g.u.includes(32) && !g.u.includes(160)) add('NOTE', 16, lab, 'Empty: nothing drawn yet.'); continue; }
    if (g.name !== '.notdef') { const rsb = g.adv - b[2]; if (b[0] !== I.sb || rsb !== I.sb) add('FAIL', 13, lab, 'Gaps are ' + b[0] + ' and ' + rsb + '; the font\'s standard is ' + I.sb + '.'); }
    const L = linesFor(font, g); if (L) { if (L[0] !== null && b[1] !== L[0]) add('FAIL', 12, lab, 'Bottom is at ' + b[1] + ', its line is ' + L[0] + '.'); if (L[1] !== null && b[3] !== L[1]) add('FAIL', 12, lab, 'Top is at ' + b[3] + ', its line is ' + L[1] + '.'); }
    g.c.forEach((c, ci) => { if (c.length < 3) add('FAIL', 14, lab, 'A contour has only ' + c.length + ' point(s).');
      for (let k = 0; k < c.length; k++) { const p = c[k], o = c[(k + c.length - 1) % c.length]; if (p[0] === o[0] && p[1] === o[1] && c.length > 1) { add('FAIL', 14, lab, 'Two points sit on the same spot (' + p[0] + ', ' + p[1] + ').'); break; } }
      if (c.some(p => p[0] !== Math.round(p[0]) || p[1] !== Math.round(p[1]))) add('FAIL', 14, lab, 'A point is not on a whole unit.'); });
  }
  return out;
}
function sitOnLines(font, g) {
  const L = linesFor(font, g), b = bounds(g); if (!L || !b) return false;
  const lo = L[0], hi = L[1];
  if (lo !== null && hi !== null && b[3] > b[1]) { const k = (hi - lo) / (b[3] - b[1]); for (const c of g.c) for (const p of c) { p[0] = Math.round(b[0] + (p[0] - b[0]) * k); p[1] = Math.round(lo + (p[1] - b[1]) * k); }
    const nb = bounds(g); for (const c of g.c) for (const p of c) { if (p[1] === nb[1]) p[1] = lo; if (p[1] === nb[3]) p[1] = hi; } }
  else { const dy = lo !== null ? lo - b[1] : hi - b[3]; for (const c of g.c) for (const p of c) p[1] += dy; }
  const nb = bounds(g); g.adv = Math.round(g.adv + (nb[2] - b[2])); return true;
}
function respace(font, g, sb) { const b = bounds(g); if (!b) return; const dx = sb - b[0]; for (const c of g.c) for (const p of c) p[0] += dx; g.adv = b[2] + dx + sb; }
if (typeof module !== 'undefined') module.exports = { parseTTF, writeTTF, runChecks, newFont, licenseVerdict, bounds, respace, sitOnLines };
