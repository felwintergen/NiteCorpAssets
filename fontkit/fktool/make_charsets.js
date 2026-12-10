// Builds app/charsets.json: the character sets of the standard world keyboards, plus every emoji.
// Run: node fktool/make_charsets.js   (needs Node 18+; emoji come from Node's Unicode data)
const fs = require('fs'), path = require('path');
const R = (...rs) => { const out = []; for (const r of rs) { const [a, b] = Array.isArray(r) ? r : [r, r]; for (let c = a; c <= b; c++) out.push(c); } return out; };
const ok = c => /\P{Cn}/u.test(String.fromCodePoint(c)) && !/\p{Cc}|\p{Cs}|\p{Co}/u.test(String.fromCodePoint(c));
const SETS = [
  ['latin', 'Latin', 'English, Western, Central and Eastern European, Turkish, Baltic, Nordic, African and American Latin keyboards',
    R([0x20, 0x7E], [0xA0, 0xFF], [0x100, 0x17F], 0x192, [0x218, 0x21B], 0x259, 0x18F, 0x2BC, 0x2C6, 0x2C7, [0x2D8, 0x2DD], 0x1E9E)],
  ['vietnamese', 'Vietnamese', 'Vietnamese keyboard', R(0x1A0, 0x1A1, 0x1AF, 0x1B0, 0x300, 0x301, 0x303, 0x309, 0x323, [0x1EA0, 0x1EF9], 0x20AB)],
  ['symbols', 'Punctuation and symbols', 'Dashes, quotes, bullets, currency signs and keyboard symbols',
    R([0x2010, 0x2027], [0x2030, 0x203A], 0x203C, 0x2044, 0x2049, [0x20A0, 0x20C0], 0x2103, 0x2109, 0x2116, 0x2122, [0x2190, 0x2195], 0x2202, 0x2206, 0x220F, 0x2211, 0x2212, 0x221A, 0x221E, 0x222B, 0x2248, 0x2260, 0x2264, 0x2265, 0x25CA)],
  ['greek', 'Greek', 'Greek keyboard', R([0x384, 0x38A], 0x38C, [0x38E, 0x3A1], [0x3A3, 0x3CE])],
  ['cyrillic', 'Cyrillic', 'Russian, Ukrainian, Belarusian, Bulgarian, Serbian, Macedonian, Kazakh and other Cyrillic keyboards', R([0x400, 0x4FF])],
  ['armenian', 'Armenian', 'Armenian keyboard', R([0x531, 0x556], [0x559, 0x58A], 0x58D, 0x58E, 0x58F)],
  ['georgian', 'Georgian', 'Georgian keyboard', R([0x10D0, 0x10FF])],
  ['hebrew', 'Hebrew', 'Hebrew keyboard (letters, vowel points, punctuation)', R([0x5B0, 0x5C7], [0x5D0, 0x5EA], [0x5EF, 0x5F4], 0x20AA)],
  ['arabic', 'Arabic', 'Arabic, Persian and Urdu keyboards (letters, marks, digits, joined forms)', R([0x600, 0x6FF], [0xFE70, 0xFEFC])],
  ['devanagari', 'Devanagari', 'Hindi, Marathi and Nepali keyboards', R([0x900, 0x97F], 0x20B9)],
  ['bengali', 'Bengali', 'Bengali keyboard', R([0x980, 0x9FF])],
  ['tamil', 'Tamil', 'Tamil keyboard', R([0xB80, 0xBFF])],
  ['thai', 'Thai', 'Thai keyboard', R([0xE01, 0xE5B])],
  ['korean', 'Korean letters', 'Korean keyboard letters (jamo)', R([0x3131, 0x318E])],
  ['japanese', 'Japanese kana', 'Japanese keyboard kana, punctuation and full-width forms', R([0x3000, 0x303F], [0x3041, 0x309F], [0x30A0, 0x30FF], [0xFF01, 0xFF9F])],
  ['emoji', 'Emoji', 'Every emoji character, with skin tones, flag letters, keycap and joiner marks',
    R([0x0, 0x10FFFF]).filter(c => c > 0x7F && /\p{Emoji}/u.test(String.fromCodePoint(c))).concat(R(0x200D, 0x20E3, 0xFE0F, [0xE0020, 0xE007F]))],
];
const ranges = cs => { cs = [...new Set(cs)].filter(ok).sort((a, b) => a - b); const out = []; for (const c of cs) { const L = out[out.length - 1]; if (L && c === L[1] + 1) L[1] = c; else out.push([c, c]); } return out; };
const data = { unicode: process.versions.unicode, sets: SETS.map(([id, name, about, cs]) => { const r = ranges(cs); return { id, name, about, count: r.reduce((t, [a, b]) => t + b - a + 1, 0), ranges: r }; }) };
fs.writeFileSync(path.join(__dirname, '..', 'app', 'charsets.json'), JSON.stringify(data));
for (const s of data.sets) console.log(s.id.padEnd(11), s.count);
console.log('total', data.sets.reduce((t, s) => t + s.count, 0), 'unicode', data.unicode);
