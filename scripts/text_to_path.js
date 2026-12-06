// Ubah teks menjadi path SVG (outline), supaya logo tidak bergantung pada font terpasang.
// Input (stdin): JSON [{font, text, size, x, y, anchor: "start"|"middle", ls}]
// Output (stdout): JSON [{d, w}]
// Butuh: npm i opentype.js  (set NODE_PATH ke folder node_modules-nya)
const fs = require('fs');
const opentype = require('opentype.js');

const specs = JSON.parse(fs.readFileSync(0, 'utf8'));
const cache = {};
const out = specs.map((s) => {
  if (!cache[s.font]) {
    const buf = fs.readFileSync(s.font);
    cache[s.font] = opentype.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
  }
  const font = cache[s.font];
  const scale = s.size / font.unitsPerEm;
  const glyphs = font.stringToGlyphs(s.text);
  const adv = glyphs.map((g, i) => {
    let a = g.advanceWidth * scale;
    if (i < glyphs.length - 1) a += font.getKerningValue(g, glyphs[i + 1]) * scale + (s.ls || 0);
    return a;
  });
  const w = adv.reduce((a, b) => a + b, 0);
  let x = s.x - (s.anchor === 'middle' ? w / 2 : 0);
  let d = '';
  glyphs.forEach((g, i) => {
    d += g.getPath(x, s.y, s.size).toPathData(2);
    x += adv[i];
  });
  return { d, w };
});
process.stdout.write(JSON.stringify(out));
