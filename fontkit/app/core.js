'use strict';
const KIT_VERSION = '2.4.2';
const CC_URL = 'https://github.com/felwintergen/NiteCorpAssets/blob/main/LICENSE.txt';   // (2.8.0) NiteLicense 1.3 (Chief 2026-12-19); was CC BY 4.0
const CC_TEXT = 'This Font Software is licensed under NiteLicense 1.3 (NiteCorp, LLC): it may be embedded in and shipped with a larger work, but not sold or shared on its own or used to train AI. Attribution: NiteCorp, LLC.';
const KEPT_OUT = ['open font license', 'sil ofl', 'ofl', 'gust', 'freeware', 'cc by-sa', 'by-sa', 'sharealike', 'share alike', 'cc by-nd', 'by-nd', 'cc by-nc', 'by-nc', 'gpl', 'apache', '1001fonts', 'all rights reserved', 'eula', 'personal use'];
const NO_FONTS = ['[removed]', '[removed]', '[removed]', '[removed]', '[removed]', '[removed]', '[removed]', '[removed]', '[removed]', '[removed]', '[removed]'];
const LINES = [['ABCDEFGHIJKLMNOPRSTUVWXYZ0123456789!?&%#©®', 'base', 'cap'], ['Q', null, 'cap'], ['acemnorsuvwxz', 'base', 'xh'],
  ['bdfhkli', 'base', 'asc'], ['gpqy', 'desc', 'xh'], ['j', 'desc', 'asc'], ['t', 'base', null]];
// Character sets: the standard world keyboards plus every emoji (app/charsets.json, made by fktool/make_charsets.js).
const CSETS = (typeof CHARSETS !== 'undefined') ? CHARSETS : require('./charsets.json');
function setChars(ids) { const want = ids === 'keyboards' ? CSETS.sets.filter(s => s.id !== 'emoji').map(s => s.id) : ids === 'all' ? CSETS.sets.map(s => s.id) : [].concat(ids);
  const out = new Set(); for (const s of CSETS.sets) if (want.includes(s.id)) for (const [a, b] of s.ranges) for (let c = a; c <= b; c++) out.add(c); return [...out].sort((a, b) => a - b); }
function glyphNameFor(cp) { return cp > 0xFFFF ? 'u' + cp.toString(16).toUpperCase() : 'uni' + cp.toString(16).toUpperCase().padStart(4, '0'); }
// Add an empty glyph for every character of the sets that the font does not have yet. Returns how many were added.
function addSet(font, ids) { const have = new Set(); for (const g of font.glyphs) for (const u of g.u) have.add(u); let n = 0;
  for (const cp of setChars(ids)) if (!have.has(cp)) { const ws = cp === 0x20 || cp === 0xA0 || cp === 0x3000; font.glyphs.push({ u: [cp], name: cp === 0x20 ? 'space' : glyphNameFor(cp), adv: ws ? (cp === 0x3000 ? font.info.upm : Math.round(font.info.upm / 4)) : font.info.sb * 2, c: [] }); n++; }
  return n; }
function coverage(font, id) { const have = new Set(); for (const g of font.glyphs) if (g.u.length) for (const u of g.u) have.add(u); const all = setChars(id); return [all.filter(c => have.has(c)).length, all.length]; }
// Font styles (Chief 2026-12-12; the same lists as fktool/policy.py): a font's styles change what the checks hold it to.
const STYLES = ['Serif', 'Sans', 'Slab', 'Display', 'Monospace', 'Script', 'Calligraphy', 'Handwriting', 'Graffiti', 'Brush', 'Painted', 'Decorative', 'Grunge', 'Stencil', 'Pixel', 'Blocky'];
const IRREGULAR = ['Script', 'Calligraphy', 'Handwriting', 'Graffiti', 'Brush', 'Painted', 'Decorative', 'Grunge'], OVERSHOOT_OK = ['Stencil', 'Pixel', 'Blocky'];
const IGNORE = { lines: 'line-up and sizes (rule 12)', gaps: 'even spacing and kerning (rule 13)', overshoot: 'round glyphs exactly on their lines (rule 12)' };
const ROUND = 'CGJOQSUcegjosu0235689@&%$';
function ignoredOf(I) { const out = {};
  for (const s of I.styles || []) { if (IRREGULAR.includes(s)) for (const k of ['lines', 'gaps', 'overshoot']) out[k] = out[k] || 'style ' + s; if (OVERSHOOT_OK.includes(s)) out.overshoot = out.overshoot || 'style ' + s; }
  for (const k of I.ignore || []) if (IGNORE[k]) out[k] = out[k] || 'ignore box'; return out; }
// Fonts in the kit (fonts/*/font.json, written into the app by `fontkit.py app`): their styles and licenses.
function kitFontOf(names) { if (typeof KIT_FONTS === 'undefined') return null; for (const n of names) if (n && KIT_FONTS.byName[n]) return KIT_FONTS.fonts[KIT_FONTS.byName[n]]; return null; }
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
    asc: 740, desc2: -210, hasc: 900, hdesc: -260, weight: 400, first: true, styles: [], ignore: [], sb: 42, space: 250, nsearch: '', nresult: '', named: false, copyright: 'Copyright (c) ' + new Date().getFullYear() + ' NiteCorp, LLC' }, glyphs: [] };
  font.glyphs.push({ u: [], name: '.notdef', adv: 540, c: [[[60, 0, 1], [60, 700, 1], [480, 700, 1], [480, 0, 1]], [[110, 50, 1], [430, 50, 1], [430, 650, 1], [110, 650, 1]]] });
  font.glyphs.push({ u: [32, 160], name: 'space', adv: 250, c: [] });
  for (const ch of BASIC) font.glyphs.push({ u: [ch.codePointAt(0)], name: 'uni' + ch.codePointAt(0).toString(16).toUpperCase().padStart(4, '0'), adv: 500, c: [] });
  return font;
}

// ------------------------------------------------------------ read .ttf
function licenseVerdict(text, fsType) {
  text = (text || '').toLowerCase();
  if (fsType) return { ok: false, why: 'This font restricts embedding, so the kit will not open it.' };
  if (text.includes('nitecorp') && text.includes('nitelicense')) return { ok: true, src: 'nitecorp' };   // (2.8.0) before the kept-out list: NiteLicense's notice says "all rights reserved"
  for (const k of KEPT_OUT) { const re = new RegExp('(^|[^a-z])' + k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '([^a-z]|$)'); if (re.test(text)) return { ok: false, why: 'This font is under a license the kit keeps out ("' + k + '"), so it will not open it.' }; }
  if (text.includes('nitecorp') && (text.includes('nitelicense') || text.includes('cc by 4.0'))) return { ok: true, src: 'nitecorp' };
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
  let q = at('head'); q.p += 16; const hdFlags = q.u16(), upm = q.u16(); q.p += 18; const hdYMin = q.i16(); q.i16(); const hdYMax = q.i16(); q.p += 6; const locFmt = q.i16();
  q = at('maxp'); q.p += 4; const ng = q.u16();
  q = at('hhea'); q.p += 4; const hasc = q.i16(), hdesc = q.i16(), hgap = q.i16(); q.p += 24; const nh = q.u16();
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
  let fsType = 0, cap = 0, xh = 0, weight = 400, fsSel = 0, ulPos = 0, ulThick = 0, typo = null, win = null;
  if (T['OS/2']) { q = at('OS/2'); const ov = q.u16(); q.i16(); weight = q.u16(); q.u16(); fsType = q.u16(); if (T['OS/2'][1] >= 64) { q.p = T['OS/2'][0] + 62; fsSel = q.u16(); }
    if (T['OS/2'][1] >= 78) { q.p = T['OS/2'][0] + 68; typo = [q.i16(), q.i16(), q.i16()]; win = [q.u16(), q.u16()]; }
    if (ov >= 2 && T['OS/2'][1] >= 90) { q.p = T['OS/2'][0] + 86; xh = q.i16(); cap = q.i16(); } }
  if (T.post && T.post[1] >= 12) { q = at('post'); q.p += 8; ulPos = q.i16(); ulThick = q.i16(); }
  const byG = {}; for (const c of Object.keys(map)) (byG[map[c]] = byG[map[c]] || []).push(+c);
  const glyphs = [], nameOf = {};
  for (let i = 0; i < ng; i++) { const u = (byG[i] || []).sort((a, b) => a - b); const c = glyph(i);
    if (i && !u.length && !c.length) continue;
    nameOf[i] = i === 0 ? '.notdef' : u.length ? (u[0] === 32 ? 'space' : 'uni' + u[0].toString(16).toUpperCase().padStart(4, '0')) : 'glyph' + i;
    glyphs.push({ u, name: i === 0 ? '.notdef' : u.length ? (u[0] === 32 ? 'space' : 'uni' + u[0].toString(16).toUpperCase().padStart(4, '0')) : 'glyph' + i, adv: adv[i], c: c.map(cc => cc.map(p => p.slice())) }); }
  const find = ch => glyphs.find(g => g.u.includes(ch.codePointAt(0))); const top = ch => { const g = find(ch), b = g && bounds(g); return b ? b[3] : 0; }; const bot = ch => { const g = find(ch), b = g && bounds(g); return b ? b[1] : 0; };
  const family = nm[16] || nm[1] || 'Untitled', style = nm[17] || (nm[16] ? nm[2] : 'Regular') || 'Regular';
  const H = find('H') || find('I'), hb = H && bounds(H);
  const info = { family: nm[16] ? family : family.replace(new RegExp(' ' + style + '$'), ''), style, version: ((nm[5] || '').match(/(\d+\.\d+)/) || [0, '1.000'])[1], desc: nm[10] || '', base: '', upm,
    cap: cap || top('H') || Math.round(upm * .7), xh: xh || top('x') || Math.round(upm * .5), asc: top('l') || top('b') || Math.round(upm * .74), desc2: bot('p') || -Math.round(upm * .21), hasc, hdesc, weight,
    sb: hb ? hb[0] : 40, space: (find(' ') || { adv: Math.round(upm / 4) }).adv, nsearch: '', nresult: '', named: isNamed(nm[16] ? family : family.replace(new RegExp(' ' + style + '$'), '')) || /nitecorp/i.test((nm[0] || '') + ' ' + (nm[8] || '')), copyright: nm[0] || '', first: true,
    src: { fsSel, ulPos, ulThick, cap, xh, names: [1, 2, 4, 5, 6].filter(id => !nm[id]), hhea: [hasc, hdesc, hgap], typo, win, flags: hdFlags, yMin: hdYMin, yMax: hdYMax } };
  const kern = {};  // legacy 'kern' table, format 0 pairs only
  if (T.kern) { try { q = at('kern'); q.u16(); const nk = q.u16();
    for (let t = 0; t < nk; t++) { const st = q.p; q.u16(); const len = q.u16(), cov = q.u16();
      if ((cov >> 8) === 0 && (cov & 1)) { const np = q.u16(); q.p += 6; for (let k = 0; k < np; k++) { const L = q.u16(), R = q.u16(), v = q.i16(); if (nameOf[L] && nameOf[R] && v) kern[nameOf[L] + ',' + nameOf[R]] = v; } }
      q.p = st + len; } } catch (e) { } }
  info.lic = { copyright: nm[0] || '', text: nm[13] || '', url: nm[14] || '' };                       // the opened file's own license, for the License tab
  const kf = kitFontOf([nm[4], nm[1], nm[16]]); info.styles = []; info.ignore = [];
  if (kf) { const fs = kf.file_styles[nm[4]] || kf.file_styles[nm[1]]; info.styles = (fs || kf.styles).slice(); info.ignore = kf.ignore.slice(); info.kit = kf.folder; }
  return { font: { info, glyphs, kern }, licText: [nm[0], nm[13], nm[14]].join(' '), fsType, srcFamily: family };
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
// GPOS 'kern' feature (DFLT and latn), pair adjustment format 1; same pairs as the kern table, no pair limit.
function gposKern(kp) {
  const by = new Map(); for (const [a, b, v] of kp) { if (!by.has(a)) by.set(a, []); by.get(a).push([b, v]); }
  const firsts = [...by.keys()].sort((x, y) => x - y), subs = []; let cur = [], size = 10;
  const flush = () => { if (!cur.length) return; const w = new Wr(), n = cur.length, cov = 10 + 2 * n; let off = cov + 4 + 2 * n;
    w.u16(1).u16(cov).u16(4).u16(0).u16(n); for (const a of cur) { w.u16(off); off += 2 + 4 * by.get(a).length; }
    w.u16(1).u16(n); for (const a of cur) w.u16(a); for (const a of cur) { const ps = by.get(a); w.u16(ps.length); for (const [b, v] of ps) w.u16(b).i16(v); }
    subs.push(w.a); cur = []; size = 10; };
  for (const a of firsts) { const add = 6 + 4 * by.get(a).length; if (size + add > 60000) flush(); cur.push(a); size += add; } flush();
  const big = 6 + 2 * subs.length + subs.reduce((t, x) => t + x.length, 0) > 65535, lk = new Wr();
  lk.u16(big ? 9 : 2).u16(0).u16(subs.length); let o = 6 + 2 * subs.length;
  if (big) { for (const x of subs) { lk.u16(o); o += 8; } let o2 = o; subs.forEach((x, k) => { lk.u16(1).u16(2).u32(o2 - (6 + 2 * subs.length + 8 * k)); o2 += x.length; }); }
  else for (const x of subs) { lk.u16(o); o += x.length; }
  for (const x of subs) lk.bytes(x);
  const w = new Wr(); // header 10, ScriptList at 10 (2 scripts), FeatureList, LookupList
  const sl = new Wr(); sl.u16(2).tag('DFLT').u16(14).tag('latn').u16(26); for (let k = 0; k < 2; k++) sl.u16(4).u16(0).u16(0).u16(0xFFFF).u16(1).u16(0);
  const fl = new Wr(); fl.u16(1).tag('kern').u16(8).u16(0).u16(1).u16(0);
  const ll = new Wr(); ll.u16(1).u16(4).bytes(lk.a);
  w.u32(0x00010000).u16(10).u16(10 + sl.length).u16(10 + sl.length + fl.length).bytes(sl.a).bytes(fl.a).bytes(ll.a); return w.a;
}
// OS/2 Unicode range bits for the scripts the font holds.
function unicodeRanges(codes) { const R = [[0, 0x20, 0x7E], [1, 0x80, 0xFF], [2, 0x100, 0x17F], [3, 0x180, 0x24F], [6, 0x300, 0x36F], [7, 0x370, 0x3FF], [9, 0x400, 0x52F], [10, 0x530, 0x58F], [11, 0x590, 0x5FF], [13, 0x600, 0x6FF],
  [15, 0x900, 0x97F], [16, 0x980, 0x9FF], [20, 0xB80, 0xBFF], [24, 0xE00, 0xE7F], [26, 0x10A0, 0x10FF], [29, 0x1E00, 0x1EFF], [31, 0x2000, 0x206F], [33, 0x20A0, 0x20CF], [35, 0x2100, 0x214F], [36, 0x2190, 0x21FF],
  [37, 0x2200, 0x22FF], [38, 0x2300, 0x23FF], [45, 0x2500, 0x257F], [46, 0x25A0, 0x25FF], [46, 0x2600, 0x26FF], [47, 0x2700, 0x27BF], [48, 0x3000, 0x303F], [49, 0x3040, 0x309F], [50, 0x30A0, 0x30FF], [52, 0x3130, 0x318F],
  [56, 0xAC00, 0xD7AF], [57, 0x10000, 0x10FFFF], [67, 0xFE70, 0xFEFF], [68, 0xFF00, 0xFFEF]];
  const u = [0, 0, 0, 0]; for (const c of codes) for (const [bit, a, b] of R) if (c >= a && c <= b) u[bit >> 5] |= (1 << (bit & 31)); return u.map(x => x >>> 0); }
// The NiteCorp .notdef (Chief 2026-12-12): a box with the font's own "?" inside, in its style (same as fktool/notdef.py).
function notdefFor(font) { const cap = font.info.cap || 700, X0 = 60, W = 420, WALL = 50;
  const c = [[[X0, 0, 1], [X0, cap, 1], [X0 + W, cap, 1], [X0 + W, 0, 1]], [[X0 + WALL, WALL, 1], [X0 + W - WALL, WALL, 1], [X0 + W - WALL, cap - WALL, 1], [X0 + WALL, cap - WALL, 1]]];
  const q = font.glyphs.find(g => g.u.includes(63)), b = q && bounds(q);
  if (b && b[2] > b[0] && b[3] > b[1]) { const ih = cap - 2 * WALL, iw = W - 2 * WALL, s = Math.min(0.70 * ih / (b[3] - b[1]), 0.9 * iw / (b[2] - b[0]));
    const dx = X0 + W / 2 - s * (b[0] + b[2]) / 2, dy = cap / 2 - s * (b[1] + b[3]) / 2;
    for (const cc of q.c) { const r = []; for (const p of cc) { const n = [Math.round(dx + p[0] * s), Math.round(dy + p[1] * s), p[2]]; const l = r[r.length - 1]; if (!l || l[0] !== n[0] || l[1] !== n[1]) r.push(n); }
      while (r.length > 1 && r[0][0] === r[r.length - 1][0] && r[0][1] === r[r.length - 1][1]) r.pop(); if (r.length >= 3) c.push(r); } }
  return { u: [], name: '.notdef', adv: 540, c }; }
function setNotdef(font) { const g = font.glyphs.find(g => g.name === '.notdef'); if (g) { const n = notdefFor(font); g.c = n.c; g.adv = n.adv; } }
function writeTTF(font) {
  const I = font.info; let gl = font.glyphs.slice(); const nd = gl.findIndex(g => g.name === '.notdef');
  if (nd > 0) gl.unshift(gl.splice(nd, 1)[0]); if (nd < 0) gl.unshift(newFont('x').glyphs[0]); gl[0] = notdefFor(font);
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
  const pairs = [], seenCp = new Set(); gl.forEach((g, gi) => g.u.forEach(c => { if (c !== 0xFFFF && c <= 0x10FFFF && !seenCp.has(c)) { seenCp.add(c); pairs.push([c, gi]); } })); pairs.sort((a, b) => a[0] - b[0]);
  const segs = []; for (const [c, gi] of pairs) { if (c > 0xFFFF) break; const L = segs[segs.length - 1]; if (L && c === L.e + 1 && gi - c === L.d) L.e = c; else segs.push({ s: c, e: c, d: gi - c }); }
  segs.push({ s: 0xFFFF, e: 0xFFFF, d: 1 }); const sc = segs.length, es = Math.floor(Math.log2(sc)), sr = 2 * Math.pow(2, es);
  const f4 = new Wr(); f4.u16(4).u16(16 + 8 * sc).u16(0).u16(sc * 2).u16(sr).u16(es).u16(2 * sc - sr);
  for (const s of segs) f4.u16(s.e); f4.u16(0); for (const s of segs) f4.u16(s.s); for (const s of segs) f4.u16(s.d & 0xFFFF); for (const s of segs) f4.u16(0);
  w = new Wr();
  if (pairs.some(p => p[0] > 0xFFFF)) { // characters past U+FFFF (emoji) need a format 12 map as well
    const grp = []; for (const [c, gi] of pairs) { const L = grp[grp.length - 1]; if (L && c === L[1] + 1 && gi === L[2] + (c - L[0])) L[1] = c; else grp.push([c, c, gi]); }
    const f12 = new Wr(); f12.u16(12).u16(0).u32(16 + 12 * grp.length).u32(0).u32(grp.length); for (const [a, b, g0] of grp) f12.u32(a).u32(b).u32(g0);
    const o4 = 4 + 8 * 4, o12 = o4 + f4.length; w.u16(0).u16(4).u16(0).u16(3).u32(o4).u16(0).u16(4).u32(o12).u16(3).u16(1).u32(o4).u16(3).u16(10).u32(o12).bytes(f4.a).bytes(f12.a);
  } else w.u16(0).u16(2).u16(0).u16(3).u32(20).u16(3).u16(1).u32(20).bytes(f4.a);
  tables.cmap = w.a;
  const full = fullName(I), reg = !I.style || I.style === 'Regular';
  const N = { 0: I.copyright || 'Copyright (c) ' + new Date().getFullYear() + ' NiteCorp, LLC. All rights reserved. Licensed under NiteLicense 1.3.', 1: full, 2: 'Regular', 3: 'NiteCorp, LLC: ' + full + ': ' + I.version, 4: full, 5: 'Version ' + I.version,
    6: reg ? I.family.replace(/ /g, '') + '-Regular' : full.replace(/ /g, '-'), 7: 'NiteCorp, NiteFonts, NiteTools, NiteBase, NiteHub, NiteDex, NiteDrop, NiteLicense and Veridian Police are trademarks of NiteCorp, LLC.', 8: 'NiteCorp, LLC', 9: 'NiteCorp, LLC', 10: I.desc || '', 13: CC_TEXT, 14: CC_URL };
  if (!reg) { N[16] = I.family; N[17] = I.style; }
  const recs = []; for (const id of Object.keys(N).map(Number)) if (N[id] !== '') { const s = N[id]; recs.push([1, 0, 0, id, Array.from(s, ch => ch.charCodeAt(0) < 128 ? ch.charCodeAt(0) : 63)]);
    const u = []; for (let k = 0; k < s.length; k++) { const cc = s.charCodeAt(k); u.push(cc >> 8, cc & 255); } recs.push([3, 1, 0x409, id, u]); }
  recs.sort((a, b) => a[0] - b[0] || a[3] - b[3]); w = new Wr(); w.u16(0).u16(recs.length).u16(6 + 12 * recs.length); let so = 0; const str = [];
  for (const [pl, en, la, id, b] of recs) { w.u16(pl).u16(en).u16(la).u16(id).u16(b.length).u16(so); so += b.length; str.push(...b); } w.bytes(str); tables.name = w.a;
  const codes = pairs.map(p => p[0]), ur = unicodeRanges(codes);
  w = new Wr(); w.u16(4).i16(Math.round(advSum / ng)).u16(I.weight || 400).u16(5).u16(0).i16(650).i16(600).i16(0).i16(75).i16(650).i16(600).i16(0).i16(350).i16(50).i16(250).i16(0);
  for (let k = 0; k < 10; k++) w.u8(0); w.u32(ur[0]).u32(ur[1]).u32(ur[2]).u32(ur[3]).tag('NITE').u16(0x40).u16(codes.length ? Math.min(codes[0], 0xFFFF) : 0).u16(codes.length ? Math.min(codes[codes.length - 1], 0xFFFF) : 0)
    .i16(I.hasc).i16(I.hdesc).i16(0).u16(I.hasc + 20).u16(-I.hdesc + 20).u32(1).u32(0).i16(I.xh).i16(I.cap).u16(0).u16(32).u16(0); tables['OS/2'] = w.a;
  w = new Wr(); w.u32(0x00030000).u32(0).i16(-100).i16(50).u32(0).u32(0).u32(0).u32(0).u32(0); tables.post = w.a;
  const gix = {}; gl.forEach((g, gi) => { gix[g.name] = gi; });
  const kp = Object.entries(font.kern || {}).map(([k, v]) => { const [a, b] = k.split(','); return [gix[a], gix[b], Math.round(v)]; })
    .filter(p => p[0] !== undefined && p[1] !== undefined && p[2]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (kp.length) { const n = Math.min(kp.length, 10920), e = Math.floor(Math.log2(n)), sr = 6 * Math.pow(2, e);
    w = new Wr(); w.u16(0).u16(1).u16(0).u16(14 + 6 * n).u16(1).u16(n).u16(sr).u16(e).u16(6 * n - sr);
    for (const [a, b, v] of kp.slice(0, n)) w.u16(a).u16(b).i16(v); tables.kern = w.a; tables.GPOS = gposKern(kp); }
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
  if ((!I.nsearch || !I.nresult) && !kitNameChecks(I.family).length) add('NOTE', 5, '', 'No name check is recorded on the Font info tab or in the kit\'s NAMECHECK.md.');
  if (!I.named) add('NOTE', 5, '', '"' + I.family + '" is a working name until Chief chooses it.');
  const have = new Set(); for (const g of font.glyphs) for (const u of g.u) have.add(u);
  const miss = [...BASIC].filter(ch => !have.has(ch.codePointAt(0))); if (miss.length) add('NOTE', 16, '', 'Not in the font: ' + miss.join(' '));
  const skip = ignoredOf(I), tol = skip.overshoot ? Math.round(0.03 * (I.upm || 1000)) : 0;
  for (const [k, why] of Object.entries(skip)) add('NOTE', k === 'gaps' ? 13 : 12, '', 'Not checked: ' + IGNORE[k] + ' (' + why + ').');
  for (const g of font.glyphs) { const lab = glyphLabel(g), b = bounds(g);
    if (!b) { if (g.name !== 'space' && g.u.length && !g.u.includes(32) && !g.u.includes(160)) add('NOTE', 16, lab, 'Empty: nothing drawn yet.'); continue; }
    if (g.name !== '.notdef' && !skip.gaps) { const rsb = g.adv - b[2]; if (b[0] !== I.sb || rsb !== I.sb) add('FAIL', 13, lab, 'Gaps are ' + b[0] + ' and ' + rsb + '; the font\'s standard is ' + I.sb + '.'); }
    const L = !skip.lines && linesFor(font, g), t = g.u.some(u => ROUND.includes(String.fromCodePoint(u))) ? tol : 0;   // stencil, pixel, blocky: round glyphs may overshoot a little
    if (L) { if (L[0] !== null && !(b[1] <= L[0] && b[1] >= L[0] - t)) add('FAIL', 12, lab, 'Bottom is at ' + b[1] + ', its line is ' + L[0] + '.'); if (L[1] !== null && !(b[3] >= L[1] && b[3] <= L[1] + t)) add('FAIL', 12, lab, 'Top is at ' + b[3] + ', its line is ' + L[1] + '.'); }
    g.c.forEach((c, ci) => { if (c.length < 3) add('FAIL', 14, lab, 'A contour has only ' + c.length + ' point(s).');
      for (let k = 0; k < c.length; k++) { const p = c[k], o = c[(k + c.length - 1) % c.length]; if (p[0] === o[0] && p[1] === o[1] && c.length > 1) { add('FAIL', 14, lab, 'Two points sit on the same spot (' + p[0] + ', ' + p[1] + ').'); break; } }
      if (c.some(p => p[0] !== Math.round(p[0]) || p[1] !== Math.round(p[1]))) add('FAIL', 14, lab, 'A point is not on a whole unit.'); });
  }
  return out;
}
// ------------------------------------------------------------ standard checker (warnings only; export never waits on it)
// USA keyboard characters, weight vs style (custom styles and the base style - Regular or the first style - are exempt), missing settings.
const US_KEYBOARD = Array.from({ length: 95 }, (_, k) => String.fromCharCode(32 + k)).join('');
const STD_WEIGHTS = { thin: 100, hairline: 100, extralight: 200, ultralight: 200, light: 300, regular: 400, normal: 400, book: 400, medium: 500, semibold: 600, demibold: 600, bold: 700, extrabold: 800, ultrabold: 800, black: 900, heavy: 900 };
function styleWeight(style) { let s = (style || 'Regular').toLowerCase().replace(/[ -]/g, ''); for (const sl of ['italic', 'oblique']) if (s.endsWith(sl)) s = s.slice(0, -sl.length) || 'regular'; return STD_WEIGHTS[s] || null; }
function stdChecks(font) {
  const out = [], I = font.info, add = (kind, msg) => out.push({ kind, msg });
  const have = new Set(); for (const g of font.glyphs) for (const u of g.u) have.add(u);
  const miss = [...US_KEYBOARD].filter(ch => !have.has(ch.codePointAt(0))); if (miss.length) add('keyboard', 'Missing USA keyboard characters: ' + miss.map(c => c === ' ' ? 'space' : c).join(' '));
  const want = styleWeight(I.style), base = (I.style || 'Regular').trim().toLowerCase() === 'regular' || I.first !== false;
  if (want && !base && (I.weight || 400) !== want) add('weight', 'Weight is ' + (I.weight || 400) + ' but the style "' + I.style + '" is ' + want + '.');
  if (!I.cap) add('settings', 'No cap height.'); if (!I.xh) add('settings', 'No x-height.');
  const S = I.src; if (S) { const lack = [];
    if (!S.ulThick) lack.push('underline thickness'); if (!S.ulPos) lack.push('underline position'); if (!(S.fsSel & 0x61)) lack.push('style flag (Regular, Bold or Italic)');
    if (!S.cap) lack.push('cap height'); if (!S.xh) lack.push('x-height'); if (S.names.length) lack.push('name ID ' + S.names.join(', '));
    if (lack.length) add('settings', 'The opened file has no ' + lack.join(', ') + '.');
    if (!(S.fsSel & 0x80)) add('metrics', 'The opened file has no typo metrics flag: line height can differ between programs.');
    if (S.win && S.win[0] < S.yMax) add('metrics', 'The opened file\'s Windows top line ' + S.win[0] + ' is below its tallest glyph ' + S.yMax + ': tops can be cut off on Windows.');
    if (S.win && S.win[1] < -S.yMin) add('metrics', 'The opened file\'s Windows bottom line ' + -S.win[1] + ' is above its lowest glyph ' + S.yMin + ': bottoms can be cut off on Windows.');
    if (S.typo && S.hhea.join() !== S.typo.join()) add('metrics', 'The opened file\'s Mac lines (' + S.hhea.join('/') + ') and typo lines (' + S.typo.join('/') + ') differ.');
    if (!(S.flags & 1)) add('metrics', 'The opened file has no baseline flag (head.flags bit 0).'); }
  let y0 = 0, y1 = 0; for (const g of font.glyphs) { const b = bounds(g); if (b) { y0 = Math.min(y0, b[1]); y1 = Math.max(y1, b[3]); } }
  if (y1 > I.hasc + 20) add('metrics', 'The tallest glyph (' + y1 + ') goes above the exported Windows top line (' + (I.hasc + 20) + '): raise Line top on Font info.');
  if (y0 < I.hdesc - 20) add('metrics', 'The lowest glyph (' + y0 + ') goes below the exported Windows bottom line (' + (I.hdesc - 20) + '): lower Line bottom on Font info.');
  return out;
}
// NiteCorp fonts have no working names (Chief 2026-12-12): an opened NiteCorp font, or one named in the kit (NAMED_FONTS, from
// fonts/*/font.json), is named. Only a font started with New stays a working name until Chief names it.
function kitNameChecks(family) {   // (2.4.2) lines recorded for this font in the kit's NAMECHECK.md (Chief 2026-12-18)
  if (typeof NAMECHECKS === 'undefined' || !family) return [];
  const f = family.trim(), dir = typeof KIT_FONTS !== 'undefined' ? KIT_FONTS.byName[f] : null, kf = dir && KIT_FONTS.fonts[dir];
  return NAMECHECKS[f] || (kf && (NAMECHECKS[kf.family] || NAMECHECKS[dir])) || [];
}
function isNamed(family) { return typeof NAMED_FONTS !== 'undefined' && NAMED_FONTS.includes(family); }
function sitOnLines(font, g) {
  const L = linesFor(font, g), b = bounds(g); if (!L || !b) return false;
  const lo = L[0], hi = L[1];
  if (lo !== null && hi !== null && b[3] > b[1]) { const k = (hi - lo) / (b[3] - b[1]); for (const c of g.c) for (const p of c) { p[0] = Math.round(b[0] + (p[0] - b[0]) * k); p[1] = Math.round(lo + (p[1] - b[1]) * k); }
    const nb = bounds(g); for (const c of g.c) for (const p of c) { if (p[1] === nb[1]) p[1] = lo; if (p[1] === nb[3]) p[1] = hi; } }
  else { const dy = lo !== null ? lo - b[1] : hi - b[3]; for (const c of g.c) for (const p of c) p[1] += dy; }
  const nb = bounds(g); g.adv = Math.round(g.adv + (nb[2] - b[2])); return true;
}
// Line up a glyph you choose: its bottom on line `lo`, its top on line `hi` (null = the glyph's own line from LINES).
// Only heights change: the outline is stretched up or down between the two lines; widths and gaps stay.
function lineUp(font, g, lo, hi) {
  const b = bounds(g); if (!b) return false; const L = linesFor(font, g) || [null, null];
  lo = lo === undefined || lo === null ? L[0] : lo; hi = hi === undefined || hi === null ? L[1] : hi;
  if (lo === null && hi === null) return false;
  if (lo !== null && hi !== null && b[3] > b[1]) { const k = (hi - lo) / (b[3] - b[1]); for (const c of g.c) for (const p of c) p[1] = Math.round(lo + (p[1] - b[1]) * k);
    const nb = bounds(g); for (const c of g.c) for (const p of c) { if (p[1] === nb[1]) p[1] = lo; if (p[1] === nb[3]) p[1] = hi; } }
  else { const dy = lo !== null ? lo - b[1] : hi - b[3]; for (const c of g.c) for (const p of c) p[1] += dy; }
  return true;
}
// Outline edges: for each height band, the leftmost and rightmost ink of a glyph.
function flatten(c) { const out = [], n = c.length; if (!n) return out;
  let s = c.findIndex(p => p[2]); const pts = s < 0 ? c.map(p => [p[0], p[1], 0]) : c.slice(s).concat(c.slice(0, s));
  if (s < 0) { const m = [(pts[0][0] + pts[n - 1][0]) / 2, (pts[0][1] + pts[n - 1][1]) / 2, 1]; pts.unshift(m); }
  const N = pts.length; let prev = pts[0]; out.push([prev[0], prev[1]]);
  for (let i = 1; i <= N; i++) { const p = pts[i % N];
    if (p[2]) { out.push([p[0], p[1]]); prev = p; continue; }
    const nx = pts[(i + 1) % N], end = nx[2] ? nx : [(p[0] + nx[0]) / 2, (p[1] + nx[1]) / 2, 1];
    for (let t = 1; t <= 8; t++) { const u = t / 8, a = (1 - u) * (1 - u), bq = 2 * u * (1 - u), cq = u * u; out.push([a * prev[0] + bq * p[0] + cq * end[0], a * prev[1] + bq * p[1] + cq * end[1]]); }
    prev = end; if (nx[2]) i++; }
  return out; }
function edges(g, ys) { const polys = g.c.map(flatten); return ys.map(y => { let lo = Infinity, hi = -Infinity;
  for (const P of polys) for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length];
    if ((a[1] <= y && b[1] > y) || (b[1] <= y && a[1] > y)) { const x = a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]); if (x < lo) lo = x; if (x > hi) hi = x; } }
  return lo === Infinity ? null : [lo, hi]; }); }
// How far apart two glyphs look side by side: the average gap over the heights both cover, capped so open shapes don't count as huge gaps.
function lookGap(font, gl, gr, kern = 0) { const I = font.info, ys = []; for (let k = 0; k < 40; k++) ys.push(I.desc2 + (k + .5) * (I.asc - I.desc2) / 40);
  const el = edges(gl, ys), er = edges(gr, ys), cap = I.sb * 2 * 2.5; let sum = 0, n = 0;
  ys.forEach((y, k) => { if (!el[k] && !er[k]) return; let d;
    if (el[k] && er[k]) d = gl.adv + kern + er[k][0] - el[k][1];
    else { const bl = bounds(gl), br = bounds(gr); d = gl.adv + kern + (er[k] ? er[k][0] : br[0]) - (el[k] ? el[k][1] : bl[2]); d = Math.max(d, cap * .8); }
    sum += Math.min(d, cap); n++; });
  return n ? sum / n : I.sb * 2; }
// Kern the glyphs you choose so every pair among them looks as far apart as two straight letters (H H).
function autoKern(font, gs, strength = 1) {
  font.kern = font.kern || {}; const ref = font.glyphs.find(g => g.u.includes(72)) || font.glyphs.find(g => g.u.includes(73));
  const target = ref && bounds(ref) ? lookGap(font, ref, ref) : font.info.sb * 2; let n = 0;
  for (const a of gs) for (const b of gs) { if (!bounds(a) || !bounds(b)) continue; const key = a.name + ',' + b.name;
    let v = Math.round((target - lookGap(font, a, b)) * strength); v = Math.max(-Math.round(font.info.upm * .12), Math.min(Math.round(font.info.upm * .05), v));
    if (Math.abs(v) < 4) delete font.kern[key]; else { font.kern[key] = v; n++; } }
  return n; }
// Move, rotate (degrees, about the glyph's middle) and scale (%) a glyph; dx/dy in font units. Points stay on whole units.
function transformGlyph(g, o) { const b = bounds(g); if (!b) return false; const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
  const k = (o.scale || 100) / 100, a = (o.rot || 0) * Math.PI / 180, cs = Math.cos(a), sn = Math.sin(a);
  for (const c of g.c) for (const p of c) { let x = (p[0] - cx) * k, y = (p[1] - cy) * k; const xr = x * cs - y * sn, yr = x * sn + y * cs;
    p[0] = Math.round(cx + xr + (o.dx || 0)); p[1] = Math.round(cy + yr + (o.dy || 0)); }
  if (k !== 1 && !o.keepAdv) g.adv = Math.round(g.adv * k); return true; }
// Give every pair among the glyphs you choose the same kerning value (0 removes it).
function setKern(font, gs, v) { font.kern = font.kern || {}; v = Math.round(v); let n = 0;
  for (const a of gs) for (const b of gs) { if (!bounds(a) || !bounds(b)) continue; const key = a.name + ',' + b.name; if (v) font.kern[key] = v; else delete font.kern[key]; n++; } return n; }
function kernOf(font, a, b) { return (font.kern && font.kern[a.name + ',' + b.name]) || 0; }
function respace(font, g, sb) { const b = bounds(g); if (!b) return; const dx = sb - b[0]; for (const c of g.c) for (const p of c) p[0] += dx; g.adv = b[2] + dx + sb; }
if (typeof module !== 'undefined') module.exports = { ignoredOf, STYLES, parseTTF, writeTTF, notdefFor, setNotdef, runChecks, stdChecks, styleWeight, newFont, licenseVerdict, bounds, respace, sitOnLines, lineUp, autoKern, lookGap, kernOf, transformGlyph, setKern, setChars, addSet, coverage, glyphNameFor, CSETS };
