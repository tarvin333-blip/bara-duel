// Our own pixel icons (11x11) and damage digits (7x10), drawn from text so they stay sharp at any whole scale.
const PAL = { k: '#17143a', w: '#ffffff', s: '#c7d4ee', g: '#7f8fc0', y: '#ffd670', o: '#ff9a4a', r: '#e0455a', p: '#ff9fb0', b: '#4f8fff', c: '#a5ecff', v: '#9a5dff', l: '#dcc2ff', n: '#8a5a3a', e: '#6fe07a' };
const ICO = {
  sword: ['........kkk', '.......kwsk', '......kwswk', '.....kwswk.', '.k..kwswk..', 'kyk.kswk...', '.kykswk....', '..kyyk.....', '.knkyyk....', 'knk.kkyk...', 'kk....k....'],
  shield: ['.kkkkkkkkk.', 'kwccwccccbk', 'kwcbwbbbbbk', 'kwcbwbbbbbk', 'kwwwwwwwwbk', 'kccbwbbbbbk', 'kccbwbbbbbk', '.kcbwbbbbk.', '..kcwbbbk..', '...kcbbk...', '....kkk....'],
  heart: ['...........', '.kkk...kkk.', 'kprrk.krrrk', 'kwprrkrrrrk', 'kprrrrrrrrk', 'krrrrrrrrrk', '.krrrrrrrk.', '..krrrrrk..', '...krrrk...', '....krk....', '.....k.....'],
  burn: ['.....k.....', '....kok....', '....kook...', '.k.kooork..', 'kokkoyork.k', 'kooooyoorko', 'krooyyyoorr', 'kroyywyyork', 'kroywwwyork', '.kroywyork.', '..kkkkkkk..'],
  chill: ['....kck....', '.kk.kck.kk.', 'kwckkckkcwk', '.kcckckcck.', '..kccwcck..', 'cccwwwwwccc', '..kccwcck..', '.kcckckcck.', 'kwckkckkcwk', '.kk.kck.kk.', '....kck....'],
  mark: ['....kkk....', '...krrrk...', '.kkrkkkrkk.', 'krrk.k.krrk', 'krk.krk.krk', 'krkkrwrkkrk', 'krk.krk.krk', 'krrk.k.krrk', '.kkrkkkrkk.', '...krrrk...', '....kkk....'],
  weak: ['...kkkkkk..', '...kllllk..', '...kvvvvk..', '...kvvvvk..', '...kvvvvk..', 'kkkkvvvvkkk', '.kvvvvvvvk.', '..kvvvvvk..', '...kvvvk...', '....kvk....', '.....k.....'],
  pow: ['.....k.....', '....kyk....', '...kywyk...', '..kywwyyk..', '.kyywyyyyk.', 'kkkkyyyokkk', '...kyyyok..', '...kyyyok..', '...kooook..', '...krrrrk..', '...kkkkkk..'],
  draw: ['..kkkkkk...', '..kccccck..', '.kkkkkkkck.', 'kwwwwwwkck.', 'kwssssskck.', 'kwsyyssk ck'.replace(' ', ''), 'kwsyysskck.', 'kwssssskck.', 'kwwwwwwkk..', '.kkkkkkk...', '...........'],
  en: ['.....kkkkk.', '....kcwwk..', '...kccwk...', '..kbcck....', '.kbccckkk..', 'kbbccccck..', '.kkkbcck...', '...kbck....', '..kbck.....', '..kbk......', '...k.......'],
  skull: ['..kkkkkkk..', '.kwwwwwwsk.', 'kwwwwwwwwsk', 'kwkkwwwkksk', 'kwkkwwwkksk', 'kwwwwkwwwsk', '.kwwkkkwsk.', '..kwwwwsk..', '..kwkwksk..', '..kwkwksk..', '...kkkkk...'],
  once: ['..kkkkkkk..', '.kyyyyyyyk.', 'kyyykkyyyyk', 'kyykyykyyok', 'kyyyyykyyok', 'kyyyyykyyok', 'kyyyyykyyok', 'kyyyykkkyok', 'kyyyyyyyook', '.kyooooook.', '..kkkkkkk..'],
  snd: ['....kk.....', '...kwk..k..', 'kkkwwk.kck.', 'kwwwwkk.kck', 'kwsswkck.kc', 'kwsswkck.kc', 'kwsswkck.kc', 'kwwwwkk.kck', 'kkkwwk.kck.', '...kwk..k..', '....kk.....'],
  mute: ['....kk.....', '...kwk.....', 'kkkwwkk...k', 'kwwwwkrk.kr', 'kwsswk.rkr.', 'kwsswk..r..', 'kwsswk.rkr.', 'kwwwwkrk.kr', 'kkkwwkk...k', '...kwk.....', '....kk.....'],
};
function drawRows(rows, pal) { const c = document.createElement('canvas'); c.width = Math.max(...rows.map(r => r.length)); c.height = rows.length; const x = c.getContext('2d'); rows.forEach((r, y) => [...r].forEach((k, i) => { const p = typeof pal === 'function' ? pal(k, i, y) : pal[k]; if (p) { x.fillStyle = p; x.fillRect(i, y, 1, 1); } })); return c; }
const ICV = {}; { let css = '.pi{display:inline-block;width:22px;height:22px;background:center/100% 100% no-repeat;image-rendering:pixelated;vertical-align:middle;flex:none}'; for (const k in ICO) { ICV[k] = drawRows(ICO[k], PAL); css += `.pi.${k}{background-image:url(${ICV[k].toDataURL()})}`; }
  // checker dither for panels, 2 px cells
  const d = drawRows(['a...', '....', '..a.', '....'], { a: '#ffffff12' }); css += `:root{--dither:url(${d.toDataURL()})}`;
  document.head.append(Object.assign(document.createElement('style'), { textContent: css })); }
const pi = k => `<i class="pi ${k}"></i>`;
const DG = {
  0: ['.#####.', '#######', '##...##', '##...##', '##...##', '##...##', '##...##', '##...##', '#######', '.#####.'],
  1: ['..###..', '.####..', '#####..', '..###..', '..###..', '..###..', '..###..', '..###..', '#######', '#######'],
  2: ['######.', '#######', '.....##', '.....##', '.######', '######.', '##.....', '##.....', '#######', '#######'],
  3: ['######.', '#######', '.....##', '.....##', '..####.', '..####.', '.....##', '.....##', '#######', '######.'],
  4: ['##..##.', '##..##.', '##..##.', '##..##.', '##..##.', '#######', '#######', '....##.', '....##.', '....##.'],
  5: ['#######', '#######', '##.....', '##.....', '######.', '#######', '.....##', '.....##', '#######', '######.'],
  6: ['.#####.', '######.', '##.....', '##.....', '######.', '#######', '##...##', '##...##', '#######', '.#####.'],
  7: ['#######', '#######', '.....##', '....###', '....##.', '...###.', '...##..', '..###..', '..##...', '..##...'],
  8: ['.#####.', '#######', '##...##', '##...##', '.#####.', '.#####.', '##...##', '##...##', '#######', '.#####.'],
  9: ['.#####.', '#######', '##...##', '##...##', '#######', '.######', '.....##', '.....##', '.######', '.#####.'],
  '+': ['.......', '.......', '..##...', '..##...', '######.', '######.', '..##...', '..##...', '.......', '.......'],
};
// colour ramps for numbers: highlight, body, shade
const RAMP = { hit: ['#ffffff', '#ffe9c8', '#ffb48a'], crit: ['#ffffff', '#ffe066', '#ff8a2a'], burn: ['#fff3b8', '#ffa23a', '#e0452a'], ice: ['#ffffff', '#a5ecff', '#4f8fff'], heal: ['#f4ffd8', '#8df08a', '#2fa55a'], hurt: ['#ffe0e0', '#ff6a6a', '#c0203a'], vio: ['#ffffff', '#dcc2ff', '#9a5dff'] };
const NC = {};
function outlined(src, col = '#17143a') { const c = document.createElement('canvas'); c.width = src.width + 2; c.height = src.height + 2; const x = c.getContext('2d'), t = document.createElement('canvas'); t.width = src.width; t.height = src.height; const y = t.getContext('2d'); y.drawImage(src, 0, 0); y.globalCompositeOperation = 'source-in'; y.fillStyle = col; y.fillRect(0, 0, t.width, t.height); for (let i = 0; i < 9; i++) x.drawImage(t, i % 3, i / 3 | 0); x.drawImage(src, 1, 1); return c; }
function numSprite(txt, ramp) { // digits in our own font, words in the Thai pixel font
  const key = txt + ramp; if (NC[key]) return NC[key]; const R = RAMP[ramp]; let c;
  if (/^[\d+]+$/.test(txt)) { const g = [...txt].map(k => DG[k]); c = document.createElement('canvas'); c.width = g.length * 8 - 1; c.height = 10; const x = c.getContext('2d'); g.forEach((r, i) => x.drawImage(drawRows(r, (k, _, y) => k === '#' ? R[y < 2 ? 0 : y < 7 ? 1 : 2] : 0), i * 8, 0)); }
  else { c = document.createElement('canvas'); c.width = 150; c.height = 20; const x = c.getContext('2d', { willReadFrequently: true }); x.font = '16px "Antler Pixel"'; const w = Math.min(149, Math.ceil(x.measureText(txt).width)); c.width = Math.max(1, w); x.font = '16px "Antler Pixel"'; x.fillStyle = '#fff'; x.fillText(txt, 0, 16); const d = x.getImageData(0, 0, c.width, 20), v = R.map(h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16))); for (let i = 0; i < d.data.length; i += 4) { const on = d.data[i + 3] > 110, q = v[(i / 4 / c.width | 0) < 9 ? 0 : 1]; d.data[i] = q[0]; d.data[i + 1] = q[1]; d.data[i + 2] = q[2]; d.data[i + 3] = on ? 255 : 0; } x.putImageData(d, 0, 0); }
  return NC[key] = outlined(c);
}
