/* Pruebas del motor de reglas. Uso: node tests/motor.test.js
   Lee el motor directamente de index.html, así se prueba lo que se publica. */
const fs = require('fs');
const path = require('path');
const assert = require('assert');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const source = html.match(/<script id="motor">([\s\S]*?)<\/script>/)[1];
const mod = { exports: {} };
new Function('module', source)(mod);
const E = mod.exports;

const item = (type, color, pattern = 'liso') => ({ type, color: E.HEX[color], pattern, color2: null });
const outfit = (top, bottom, shoes, extra) => Object.assign({ top: item(...top), bottom: item(...bottom), shoes: item(...shoes) }, extra);
const score = (o, ctx) => E.evaluate(o, ctx).total;
let seed = 7;
const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

let passed = 0;
function test(name, fn) {
  try { fn(); passed++; } catch (e) { console.error('FALLA: ' + name + '\n  ' + e.message); process.exitCode = 1; }
}

const classic = outfit(['camisa', 'celeste'], ['chinos', 'beige'], ['mocasines', 'marron'],
  { outer: item('americana', 'marino'), belt: item('cinturon', 'marron') });
const loud = outfit(['camiseta', 'rojo'], ['chinos', 'verde'], ['zapatillas', 'naranja']);

test('un conjunto clásico puntúa alto y uno estridente bajo', () => {
  assert(score(classic, { occasion: 'oficina' }) >= 90);
  assert(score(loud) < 60);
});
test('cambiar un color cambia la nota', () => {
  const before = outfit(['camiseta', 'blanco'], ['chinos', 'marino'], ['zapatillas', 'blanco']);
  const after = Object.assign({}, before, { top: item('camiseta', 'negro') });
  assert(score(after) < score(before));
});
test('ocasión, temperatura, estampados y estilo influyen', () => {
  const base = outfit(['camiseta', 'blanco'], ['vaqueros', 'vaquero'], ['zapatillas', 'blanco']);
  assert(score(base, { occasion: 'formal' }) < score(base) - 20);
  const shorts = outfit(['camiseta', 'blanco'], ['bermudas', 'marino'], ['sandalias', 'marron']);
  assert(score(shorts, { temp: 'frio' }) < score(shorts, { temp: 'calor' }) - 20);
  const mixed = outfit(['camisa', 'celeste', 'cuadros'], ['chinos', 'beige', 'cuadros'], ['chelsea', 'marron']);
  assert(score(mixed) < 75);
  assert(score(mixed, { style: 'atrevido' }) > score(mixed, { style: 'clasico' }));
});
test('un fallo serio impide la nota máxima', () => {
  assert(score(outfit(['camiseta', 'rojo'], ['chinos', 'rojo'], ['zapatillas', 'rojo'])) < 75);
  assert(score(outfit(['camiseta', 'amarillo'], ['chinos', 'morado'], ['zapatillas', 'blanco'])) < 75);
  assert(score(outfit(['camisa', 'celeste'], ['shorts', 'rojo'], ['zapatillas', 'blanco'])) < 75);
});
test('incompatibilidades concretas', () => {
  const tie = outfit(['camiseta', 'blanco'], ['vaqueros', 'vaquero'], ['zapatillas', 'blanco'], { tie: item('corbata', 'marino') });
  assert(E.evaluate(tie).findings.some(f => f.id === 'corbata-sin-camisa'));
  assert(score(outfit(['camiseta', 'blanco'], ['shorts', 'negro'], ['sandalias', 'marron']), { occasion: 'formal' }) < 30);
});
test('las sugerencias mejoran de verdad y respetan prendas fijas', () => {
  for (const s of E.suggest(loud, {})) assert(s.total > score(loud), s.text);
  const list = E.suggest(loud, {}, { locked: { bottom: loud.bottom }, max: 5 });
  assert(list.length && list.every(s => s.outfit.bottom.color === loud.bottom.color && s.slot !== 'bottom'));
});
test('colores personalizados', () => {
  const o = outfit(['camiseta', 'blanco'], ['chinos', 'marino'], ['zapatillas', 'blanco']);
  o.top.color = '#12e0c4';
  assert(Number.isInteger(score(o)));
  assert(E.colorName('#12e0c4').startsWith('tono próximo'));
});
test('datos guardados no válidos se descartan', () => {
  assert.deepStrictEqual(E.sanitize({ top: { type: 'toString', color: '#000000' }, bottom: { type: 'chinos', color: 'red' } }), {});
});

for (const occasion in E.OCCASIONS) for (const temp in E.TEMPS) for (const style in E.STYLES) {
  test(`genera desde cero: ${occasion}, ${temp}, ${style}`, () => {
    const ctx = { occasion, temp, style };
    const r = E.generate(ctx, { random });
    assert.strictEqual(r.error, null);
    assert.strictEqual(r.outfits.length, 3);
    for (const { outfit: o, result } of r.outfits) {
      assert(o.top && o.bottom && o.shoes);
      assert(result.total >= 85, 'nota ' + result.total);
      assert.strictEqual(result.total, score(o, ctx));
      if (temp === 'frio' && occasion !== 'deporte') assert(o.outer, 'sin abrigo con frío');
    }
  });
}
test('respeta cualquier prenda fija, de una en una', () => {
  for (const t of Object.values(E.TYPES)) {
    const locked = { [t.slot]: E.defaultItem(t.id) };
    const r = E.generate({}, { locked, random, samples: 200 });
    assert(r.outfits.length, t.id);
    for (const x of r.outfits) assert.deepStrictEqual(x.outfit[t.slot], locked[t.slot], t.id);
  }
});
test('respeta varias prendas fijas aunque combinen mal', () => {
  const locked = { top: loud.top, bottom: loud.bottom, tie: item('corbata', 'amarillo') };
  const r = E.generate({}, { locked, random });
  for (const x of r.outfits) for (const s in locked) assert.deepStrictEqual(x.outfit[s], locked[s]);
});
test('respeta los filtros de color, prendas, capas, estampados y complementos', () => {
  const colors = ['blanco', 'marino', 'beige'].map(c => E.HEX[c]);
  const filters = { colors, excluded: ['vaqueros', 'zapatillas'], mid: 'siempre', outer: 'nunca', patterns: false, accessories: false };
  for (const occasion in E.OCCASIONS) {
    for (const x of E.generate({ occasion }, { filters, random }).outfits) {
      assert(x.outfit.mid && !x.outfit.outer);
      for (const [slot, i] of Object.entries(x.outfit)) {
        assert(colors.includes(i.color), 'color ' + i.color);
        assert(!filters.excluded.includes(i.type));
        assert.strictEqual(i.pattern, 'liso');
        assert(!E.SLOT[slot].accessory);
      }
    }
  }
});
test('un solo color permitido sigue generando', () => {
  const r = E.generate({}, { filters: { colors: ['#00ff00'] }, random });
  assert(r.outfits.length && r.outfits.every(x => Object.values(x.outfit).every(i => i.color === '#00ff00')));
});
test('avisa si los filtros lo hacen imposible', () => {
  const excluded = Object.values(E.TYPES).filter(t => t.slot === 'shoes').map(t => t.id);
  const r = E.generate({}, { filters: { excluded } });
  assert(r.error && r.outfits.length === 0);
  assert(E.generate({}, { filters: { excluded }, locked: { shoes: item('chelsea', 'negro') }, random }).outfits.length);
});

/* ---------- Con lo que tengo ---------- */
const wardrobe = [
  item('camiseta', 'blanco'), item('camiseta', 'negro'), item('camisa', 'celeste'), item('jersey', 'burdeos'),
  item('vaqueros', 'vaquero'), item('chinos', 'beige'), item('zapatillas', 'blanco'), item('chelsea', 'marron'),
  item('abrigo', 'marino')
];
const keys = new Set(wardrobe.map(E.itemKey));

for (const occasion in E.OCCASIONS) for (const temp in E.TEMPS) {
  test(`solo usa mis prendas: ${occasion}, ${temp}`, () => {
    const r = E.generate({ occasion, temp }, { wardrobe, count: 8, random });
    assert(r.outfits.length);
    for (const x of r.outfits) for (const i of Object.values(x.outfit)) assert(keys.has(E.itemKey(i)), i.type);
  });
}
test('encuentra la mejor combinación posible', () => {
  let best = 0;
  const by = slot => wardrobe.filter(i => E.TYPES[i.type].slot === slot);
  for (const top of by('top')) for (const bottom of by('bottom')) for (const shoes of by('shoes'))
    for (const mid of [null, ...by('mid')]) for (const outer of [null, ...by('outer')]) {
      const o = { top, bottom, shoes };
      if (mid) o.mid = mid;
      if (outer) o.outer = outer;
      if (E.warning(o, {})) continue; /* el generador no propone nada que sobre */
      best = Math.max(best, score(o, {}));
    }
  assert.strictEqual(E.generate({}, { wardrobe, count: 8, random }).outfits[0].result.total, best);
});
test('completa solo lo imprescindible que falta', () => {
  const partial = [item('camiseta', 'blanco'), item('jersey', 'marino')];
  for (const x of E.generate({ temp: 'frio' }, { wardrobe: partial, random }).outfits) {
    assert(x.outfit.bottom && x.outfit.shoes);
    assert.strictEqual(E.itemKey(x.outfit.top), E.itemKey(partial[0]));
    assert(Object.keys(x.outfit).every(s => ['top', 'mid', 'bottom', 'shoes'].includes(s)));
  }
});
test('lista vacía no inventa conjuntos', () => {
  assert.deepStrictEqual(E.generate({}, { wardrobe: [] }), { outfits: [], error: null });
});
test('los filtros de color y prendas no ocultan mi lista', () => {
  const r = E.generate({}, { wardrobe, filters: { colors: [E.HEX.rosa], excluded: ['vaqueros', 'chinos'] }, random });
  assert(r.outfits.length && r.outfits.every(x => keys.has(E.itemKey(x.outfit.bottom))));
});
test('prenda fija y estampados propios', () => {
  const striped = { type: 'camiseta', color: E.HEX.blanco, pattern: 'rayas', color2: E.HEX.marino };
  const r = E.generate({}, { wardrobe: wardrobe.concat(striped), locked: { top: striped }, random });
  assert(r.outfits.every(x => E.itemKey(x.outfit.top) === E.itemKey(striped)));
});
test('con lista grande sigue respetándola', () => {
  const big = Object.values(E.TYPES).flatMap(t => t.c.slice(0, 3).map(c => item(t.id, c)));
  const all = new Set(big.map(E.itemKey));
  const r = E.generate({ occasion: 'oficina' }, { wardrobe: big, count: 8, random });
  assert(r.outfits[0].result.total >= 90, 'nota ' + r.outfits[0].result.total);
  for (const x of r.outfits) for (const i of Object.values(x.outfit)) assert(all.has(E.itemKey(i)));
});
test('las sugerencias salen de mi lista', () => {
  const bad = { top: wardrobe[1], bottom: wardrobe[4], shoes: wardrobe[7] };
  for (const temp in E.TEMPS) for (const s of E.suggest(bad, { temp, occasion: 'oficina' }, { wardrobe, max: 5 }))
    for (const i of Object.values(s.outfit)) assert(keys.has(E.itemKey(i)), s.text);
});
test('lista guardada: descarta basura y repetidas', () => {
  assert.strictEqual(E.sanitizeList([wardrobe[0], wardrobe[0], null, 4, { type: 'toString', color: '#000000' }]).length, 1);
  assert.deepStrictEqual(E.sanitizeList('x'), []);
});

/* ---------- Paletas ---------- */
const hexes = names => names.split(' ').map(n => E.HEX[n]);
const NEUTRALS = {
  americana: 'marino gris', abrigo: 'marino marengo gris camel', gabardina: 'marino marengo gris beige',
  cazadorapiel: 'marino marengo gris negro marron chocolate', bomber: 'marino marengo gris',
  jersey: 'marino gris beige crudo', sudadera: 'marino gris beige crudo', sobrecamisa: 'marino marengo gris',
  camisa: 'blanco celeste marino', polo: 'marino blanco gris', camiseta: 'blanco gris marino',
  chinos: 'marino marengo gris camel beige oliva', vaqueros: 'marino marengo gris camel beige oliva vaquero vaqueroosc negro',
  zapatillas: 'blanco marron chocolate camel negro', chelsea: 'marron chocolate camel negro', cinturon: 'negro marron chocolate marino'
};
const accentOf = (o, locked = {}) => new Set(Object.entries(o).filter(([s, i]) => !locked[s] && E.ACCENTS.includes(i.color)).map(([, i]) => i.color));

test('colores de la cápsula por prenda', () => {
  for (const [type, list] of Object.entries(NEUTRALS))
    assert.deepStrictEqual(E.paletteColours(type, 'capsula', 'diario').slice().sort(), hexes(list).sort(), type);
});
test('el negro entra solo en vaqueros, no en otros pantalones', () => {
  for (const type of ['chinos', 'vestir', 'cargo', 'bermudas']) assert(!E.paletteColours(type, 'capsula', 'diario').includes(E.HEX.negro), type);
});
test('acentos solo donde corresponde', () => {
  const withAccent = Object.keys(E.TYPES).filter(t => E.paletteColours(t, 'acentos', 'diario').includes(E.HEX.teja)).sort();
  assert.deepStrictEqual(withAccent, ('camiseta polo camisa cuelloalto jersey jerseypico cardigan chalecopunto '
    + 'cinturon calcetines corbata panuelo bufanda gorra gorro mochila').split(' ').sort());
  for (const occasion of ['oficina', 'formal', 'deporte']) assert(!E.paletteColours('camisa', 'acentos', occasion).includes(E.HEX.burdeos), occasion);
  assert(E.paletteColours('camisa', 'acentos', 'cita').includes(E.HEX.burdeos));
});
test('los colores predefinidos no se confunden entre sí; un tono casi idéntico sí cuenta', () => {
  for (const a of E.COLORS) for (const b of E.COLORS) if (a !== b) assert(E.dist(a.hex, b.hex) >= 0.04, a.id + ' ' + b.id);
  const o = outfit(['camiseta', 'blanco'], ['chinos', 'marino'], ['zapatillas', 'blanco']);
  o.bottom.color = '#202b46';
  assert.deepStrictEqual(E.offPalette(o, {}, 'capsula'), {});
});
test('señala lo que está fuera y el segundo acento', () => {
  const o = outfit(['camiseta', 'burdeos'], ['chinos', 'negro'], ['zapatillas', 'blanco'], { socks: item('calcetines', 'teja') });
  assert.deepStrictEqual(E.offPalette(o, {}, 'todos'), {});
  assert.deepStrictEqual(E.offPalette(o, {}, 'capsula'), { top: 'color', bottom: 'color', socks: 'color' });
  assert.deepStrictEqual(E.offPalette(o, {}, 'acentos'), { bottom: 'color', socks: 'acento' });
  o.socks.color = E.HEX.burdeos;
  assert.deepStrictEqual(E.offPalette(o, {}, 'acentos'), { bottom: 'color' });
});
test('la paleta no cambia la puntuación', () => {
  const o = outfit(['camiseta', 'rojo'], ['chinos', 'negro'], ['zapatillas', 'blanco']);
  assert.strictEqual(E.evaluate(o, { palette: 'capsula' }).total, score(o));
});
test('alternativas dentro de la paleta, aunque bajen la nota', () => {
  const o = outfit(['camiseta', 'negro'], ['vaqueros', 'vaquero'], ['zapatos', 'blanco']);
  const list = E.alternatives(o, {}, 'capsula');
  assert.deepStrictEqual(list.map(a => a.slot).sort(), ['shoes', 'top']);
  for (const a of list) {
    assert(!E.offPalette(a.outfit, {}, 'capsula')[a.slot]);
    assert.strictEqual(a.total, score(a.outfit));
    assert.strictEqual(a.before, score(o));
  }
  assert.deepStrictEqual(E.alternatives(o, {}, 'todos'), []);
});

let accents = 0, proposals = 0;
for (const palette of ['capsula', 'acentos']) for (const occasion in E.OCCASIONS) for (const temp in E.TEMPS) for (const style in E.STYLES) {
  test(`genera con ${palette}: ${occasion}, ${temp}, ${style}`, () => {
    const ctx = { occasion, temp, style };
    const r = E.generate(ctx, { palette, random, filters: { colors: [E.HEX.rosa] } });
    assert.strictEqual(r.outfits.length, 3);
    for (const { outfit: o, result } of r.outfits) {
      assert.deepStrictEqual(E.offPalette(o, ctx, palette), {}, JSON.stringify(o));
      assert(result.total >= 85, 'nota ' + result.total);
      assert(accentOf(o).size <= (palette === 'acentos' ? 1 : 0));
      if (o.shoes.color === E.HEX.blanco) assert(['zapatillas', 'deportivas'].includes(o.shoes.type));
      if (palette === 'acentos') { proposals++; accents += accentOf(o).size; }
      for (const s of E.suggest(o, ctx, { palette, max: 8 })) assert(!E.offPalette(s.outfit, ctx, palette)[s.slot], s.text);
    }
  });
}
test('con acentos, aparecen de verdad', () => assert(accents / proposals > 0.2, `${accents} de ${proposals}`));
test('respeta prendas fijadas fuera de la paleta y completa con ella', () => {
  for (const t of Object.values(E.TYPES)) {
    const locked = { [t.slot]: item(t.id, 'rosa') };
    const r = E.generate({}, { palette: 'capsula', locked, random, samples: 150 });
    assert(r.outfits.length, t.id);
    for (const x of r.outfits) {
      assert.deepStrictEqual(x.outfit[t.slot], locked[t.slot]);
      assert.deepStrictEqual(Object.keys(E.offPalette(x.outfit, {}, 'capsula', locked)), [t.slot], t.id);
    }
  }
});
test('una prenda fijada en acento ya gasta el acento', () => {
  for (const locked of [{ bottom: item('chinos', 'burdeos') }, { mid: item('jersey', 'burdeos') }]) {
    for (let n = 0; n < 6; n++) for (const x of E.generate({}, { palette: 'acentos', locked, random }).outfits)
      assert([...accentOf(x.outfit)].every(c => c === E.HEX.burdeos));
  }
});
test('lista propia y paleta: solo lo que coincide', () => {
  const list = wardrobe.concat(item('camiseta', 'rojo'), item('chinos', 'negro'));
  const r = E.generate({}, { wardrobe: list, palette: 'capsula', count: 8, random });
  assert(r.outfits.length);
  for (const x of r.outfits) {
    assert.deepStrictEqual(E.offPalette(x.outfit, {}, 'capsula'), {});
    const mine = new Set(list.map(E.itemKey));
    for (const i of Object.values(x.outfit)) assert(mine.has(E.itemKey(i)));
    for (const s of E.suggest(x.outfit, {}, { wardrobe: list, palette: 'capsula' })) assert(!E.offPalette(s.outfit, {}, 'capsula')[s.slot]);
  }
});
test('lista propia sin nada que encaje: avisa, no inventa', () => {
  const list = [item('camiseta', 'rojo'), item('chinos', 'marino'), item('zapatillas', 'blanco')];
  assert.deepStrictEqual(E.generate({}, { wardrobe: list, palette: 'capsula', random }), { outfits: [], error: null, blocked: ['top'] });
  assert(E.generate({}, { wardrobe: list, palette: 'todos', random }).outfits.length);
  assert(E.generate({}, { wardrobe: list, palette: 'capsula', locked: { top: list[0] }, random }).outfits.length);
});
test('lista propia sin una categoría: la completa con la paleta', () => {
  for (const x of E.generate({}, { wardrobe: [item('camiseta', 'blanco')], palette: 'capsula', random }).outfits)
    assert.deepStrictEqual(E.offPalette(x.outfit, {}, 'capsula'), {});
});
test('la versión coincide en la app, el modo sin conexión y el historial', () => {
  const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
  const v = html.match(/const VERSION = '([\d.]+)'/)[1];
  assert(read('sw.js').includes(`PREFIX + '${v}'`));
  assert(read('README.md').includes(`### ${v}`));
});

/* ---------- Avisos de abrigo ---------- */
const cold = { temp: 'frio' };
const shirt = outfit(['camisa', 'blanco'], ['vaqueros', 'vaquero'], ['chelsea', 'marron']);
const withMid = Object.assign({}, shirt, { mid: item('jersey', 'gris') });
const withCoat = Object.assign({}, withMid, { outer: item('abrigo', 'marino') });

test('con frío, lo que falta avisa pero no resta', () => {
  assert.strictEqual(E.warning(shirt, cold).id, 'sin-capas');
  assert.strictEqual(E.warning(withMid, cold).id, 'sin-abrigo');
  assert.strictEqual(E.warning(withCoat, cold), null);
  assert.strictEqual(E.warning(shirt, { temp: 'templado' }), null);
  for (const o of [shirt, withMid]) {
    const r = E.evaluate(o, cold);
    assert(r.total >= 90, 'nota ' + r.total);
    assert.strictEqual(r.categories.find(c => c.id === 'season').score, 100);
  }
});
test('en deporte solo avisa si no hay ninguna capa', () => {
  const sport = { temp: 'frio', occasion: 'deporte' };
  const o = outfit(['camiseta', 'gris'], ['jogger', 'negro'], ['deportivas', 'negro']);
  assert.strictEqual(E.warning(o, sport).id, 'sin-capas');
  assert.strictEqual(E.warning(Object.assign({}, o, { mid: item('capucha', 'gris') }), sport), null);
  assert(E.addLayer(o, sport));
});
test('lo elegido que no va con la temperatura sigue restando', () => {
  const sandals = Object.assign({}, withCoat, { shoes: item('sandalias', 'marron') });
  assert(E.evaluate(sandals, cold).findings.some(f => f.id === 'clima-shoes'));
  const light = Object.assign({}, withMid, { outer: item('cazadoravaquera', 'vaquero') });
  assert(E.evaluate(light, cold).findings.some(f => f.id === 'clima-outer'));
  for (const top of ['cuelloalto', 'camisavaquera'])
    assert(E.evaluate(Object.assign({}, shirt, { top: item(top, 'marino') }), { temp: 'calor' }).findings.some(f => f.id === 'clima-top'), top);
  const formal = E.evaluate(withMid, { temp: 'frio', occasion: 'formal' });
  assert(formal.findings.some(f => f.id === 'sin-americana'));
});
test('añadir la mejor prenda resuelve el aviso', () => {
  for (const occasion in E.OCCASIONS) for (const o of [shirt, withMid]) {
    const ctx = { temp: 'frio', occasion };
    if (!E.warning(o, ctx)) continue;
    const a = E.addLayer(o, ctx);
    assert.strictEqual(E.warning(a.outfit, ctx), null, occasion);
    assert.strictEqual(a.total, score(a.outfit, ctx));
    assert.strictEqual(a.before, score(o, ctx));
    assert.strictEqual(E.TYPES[a.outfit.outer ? a.outfit.outer.type : a.outfit.mid.type].w[2], 0, occasion);
  }
});
test('al añadir abrigo prefiere un color neutro', () => {
  for (const occasion in E.OCCASIONS) for (const o of [shirt, withMid]) {
    const a = E.addLayer(o, { temp: 'frio', occasion });
    if (a) assert(!E.profile(a.outfit[a.slot].color).accent, occasion + ' ' + a.text);
  }
});
test('añadir respeta paleta, lista y filtros', () => {
  for (const palette of ['capsula', 'acentos']) assert.deepStrictEqual(E.offPalette(E.addLayer(shirt, cold, { palette }).outfit, cold, palette), {});
  const mine = [item('americana', 'rojo'), item('cazadoravaquera', 'vaquero'), item('jersey', 'marino')];
  assert.strictEqual(E.addLayer(shirt, cold, { wardrobe: mine }).slot, 'outer');
  const capsule = E.addLayer(shirt, cold, { wardrobe: [mine[0], mine[2]], palette: 'capsula' });
  assert.strictEqual(capsule.slot, 'mid');
  assert.strictEqual(E.addLayer(withMid, cold, { wardrobe: [mine[2]] }), null);
  assert.strictEqual(E.addLayer(withMid, cold, { filters: { outer: 'nunca' } }), null);
  const colours = [E.HEX.mostaza];
  assert.strictEqual(E.addLayer(shirt, cold, { filters: { colors: colours } }).outfit.outer.color, E.HEX.mostaza);
});
test('las sugerencias nunca quitan el abrigo', () => {
  const o = Object.assign({}, withCoat, { outer: item('abrigo', 'rojo') });
  for (const s of E.suggest(o, cold, { max: 12 })) assert(s.outfit.outer, s.text);
});
test('el generador incluye abrigo con frío siempre que puede', () => {
  const ugly = [item('camisa', 'blanco'), item('chinos', 'marino'), item('chelsea', 'marron'), item('acolchado', 'mostaza'), item('chinos', 'verde')];
  for (let n = 0; n < 5; n++) for (const x of E.generate(cold, { wardrobe: ugly, count: 8, random }).outfits) assert(x.outfit.outer);
  for (const x of E.generate(cold, { locked: { top: item('camiseta', 'rojo'), bottom: item('chinos', 'verde') }, random }).outfits) assert(x.outfit.outer);
  const noCoat = [item('camisa', 'blanco'), item('jersey', 'marino'), item('chinos', 'beige'), item('chelsea', 'marron')];
  for (const x of E.generate(cold, { wardrobe: noCoat, random }).outfits) assert(x.outfit.mid && !x.outfit.outer);
  for (const x of E.generate(cold, { filters: { outer: 'nunca' }, random }).outfits) assert(x.outfit.mid && !x.outfit.outer);
  for (const x of E.generate({ temp: 'frio', occasion: 'deporte' }, { random }).outfits) assert(x.outfit.mid || x.outfit.outer);
});

/* ---------- Avisos de lo que sobra ---------- */
const hot = { temp: 'calor' }, mild = { temp: 'templado' };
const light = outfit(['camisa', 'blanco'], ['chinos', 'beige'], ['mocasines', 'marron']);
const wear = extra => Object.assign({}, light, extra);

test('con calor o templado, lo que se puede quitar no resta', () => {
  for (const t of Object.values(E.TYPES).filter(t => ['mid', 'outer', 'scarf', 'head'].includes(t.slot)))
    for (const occasion in E.OCCASIONS) for (const temp of ['calor', 'templado']) {
      const r = E.evaluate(wear({ [t.slot]: item(t.id, 'marino') }), { temp, occasion });
      assert(!r.findings.some(f => f.id === 'clima-' + t.slot || f.id === 'capas-calor'), t.id);
      assert.strictEqual(r.categories.find(c => c.id === 'season').score, 100, t.id);
    }
});
test('el aviso nombra lo que sobra', () => {
  assert.strictEqual(E.warning(wear({ outer: item('abrigo', 'marino') }), hot).text, 'Con calor te sobra el abrigo de paño.');
  assert.strictEqual(E.warning(wear({ outer: item('abrigo', 'marino') }), mild).text, 'Con tiempo templado te sobra el abrigo de paño.');
  assert.strictEqual(E.warning(wear({ outer: item('abrigo', 'marino'), mid: item('jersey', 'gris'), scarf: item('bufanda', 'gris') }), hot).text,
    'Con calor te sobran el abrigo de paño, el jersey y la bufanda.');
  assert.strictEqual(E.warning(wear({ outer: item('americana', 'marino') }), hot).text, 'Con calor, si puedes, prescinde de la americana.');
  assert.strictEqual(E.warning(wear({ outer: item('americana', 'marino'), mid: item('chalecopunto', 'gris') }), hot).text,
    'Con calor te sobra el chaleco de punto. Si puedes, prescinde también de la americana.');
});
test('no avisa de lo que no sobra', () => {
  assert.strictEqual(E.warning(light, hot), null);
  assert.strictEqual(E.warning(wear({ outer: item('americana', 'marino') }), { temp: 'calor', occasion: 'formal' }), null);
  for (const outer of ['americana', 'gabardina', 'cazadoravaquera', 'cazadorapiel', 'bomber'])
    assert.strictEqual(E.warning(wear({ outer: item(outer, 'marino') }), mild), null, outer);
  assert.strictEqual(E.warning(wear({ mid: item('jersey', 'gris') }), mild), null);
  assert.strictEqual(E.warning(wear({ head: item('gorra', 'marino') }), hot), null);
});
test('quitar lo que sobra resuelve el aviso', () => {
  const o = wear({ outer: item('americana', 'marino'), pocket: item('panuelo', 'burdeos'), scarf: item('bufanda', 'gris') });
  const ctx = { temp: 'calor', occasion: 'oficina' };
  const r = E.removeSurplus(o, ctx);
  assert.deepStrictEqual(r.slots, ['outer', 'scarf', 'pocket']);
  assert.deepStrictEqual(r.outfit, light);
  assert.strictEqual(E.warning(r.outfit, ctx), null);
  assert.strictEqual(r.total, score(r.outfit, ctx));
  assert.strictEqual(r.before, score(o, ctx));
  assert(o.outer && o.pocket, 'no modifica el original');
  assert.strictEqual(E.removeSurplus(light, hot), null);
  assert.strictEqual(E.removeSurplus(withCoat, cold), null);
  /* Con frío nada sobra, ni siquiera una cazadora ligera o una gorra. */
  for (const x of [{ outer: item('cazadoravaquera', 'vaquero') }, { outer: item('americana', 'marino') }, { head: item('gorra', 'marino') }])
    assert.strictEqual(E.removeSurplus(wear(x), cold), null);
  assert.strictEqual(E.addLayer(o, ctx), null);
});
test('el generador no propone nada que sobre', () => {
  for (const occasion in E.OCCASIONS) for (const temp of ['calor', 'templado']) for (const style in E.STYLES)
    for (const palette of ['todos', 'capsula']) {
      const ctx = { occasion, temp, style };
      for (const x of E.generate(ctx, { palette, count: 5, random }).outfits) assert.strictEqual(E.warning(x.outfit, ctx), null, occasion + temp);
    }
  const mine = [item('camisa', 'blanco'), item('chinos', 'beige'), item('mocasines', 'marron'), item('abrigo', 'marino'), item('bufanda', 'gris')];
  for (const x of E.generate(hot, { wardrobe: mine, count: 8, random }).outfits) assert.strictEqual(E.warning(x.outfit, hot), null);
});
test('una prenda fija que sobra se respeta, sin añadir otras', () => {
  const locked = { outer: item('abrigo', 'marino') };
  for (let n = 0; n < 5; n++) for (const x of E.generate(hot, { locked, random }).outfits) {
    assert.strictEqual(x.outfit.outer.type, 'abrigo');
    assert.deepStrictEqual(E.warning(x.outfit, hot).slots, ['outer']);
  }
});
test('si los filtros obligan a llevar capa con calor, elige de las ligeras', () => {
  let heavy = 0, all = 0;
  for (let n = 0; n < 20; n++) for (const x of E.generate(hot, { filters: { outer: 'siempre' }, random }).outfits) {
    all++; assert(x.outfit.outer);
    if (E.TYPES[x.outfit.outer.type].w[0] > 50) heavy++;
  }
  assert.strictEqual(heavy, 0, heavy + ' de ' + all);
});
test('las sugerencias no meten nada que sobre', () => {
  for (const occasion in E.OCCASIONS) for (const temp of ['calor', 'templado']) {
    const ctx = { occasion, temp };
    for (const o of [light, outfit(['camiseta', 'rojo'], ['chinos', 'verde'], ['zapatillas', 'naranja']), wear({ outer: item('abrigo', 'rojo') })])
      for (const s of E.suggest(o, ctx, { max: 12 })) {
        const w = E.warning(s.outfit, ctx);
        for (const slot of w ? w.slots : []) assert(o[slot] && o[slot].type === s.outfit[slot].type, s.text);
      }
  }
});

/* ---------- Veredicto: por qué falla ---------- */
test('si falla la ocasión, el veredicto dice que no es adecuado', () => {
  const sports = outfit(['camisa', 'blanco'], ['shorts', 'gris'], ['zapatillas', 'blanco']);
  const r = E.evaluate(sports, { occasion: 'formal', temp: 'templado' });
  assert.strictEqual(r.kind, 'ocasion'); assert.strictEqual(r.verdict, 'No es adecuado');
  const mild = E.evaluate(Object.assign({}, light, { outer: item('americana', 'marino') }), { occasion: 'deporte', temp: 'templado' });
  assert.strictEqual(mild.kind, 'ocasion'); assert(['Poco adecuado', 'No es adecuado'].includes(mild.verdict));
});
test('si falla el color, sigue diciendo que no combina', () => {
  const clash = outfit(['camiseta', 'amarillo'], ['chinos', 'morado'], ['zapatillas', 'rojo']);
  const r = E.evaluate(clash, { occasion: 'diario', temp: 'templado' });
  assert.strictEqual(r.kind, 'combinacion'); assert.strictEqual(r.verdict, 'No combina');
});
test('si fallan los dos a la par, lo dice', () => {
  const both = Object.assign(outfit(['camiseta', 'amarillo'], ['shorts', 'morado'], ['sandalias', 'rojo']),
    { outer: item('americana', 'naranja', 'cuadros'), mid: item('jersey', 'rosa', 'rayas') });
  const r = E.evaluate(both, { occasion: 'formal', temp: 'templado' });
  assert.strictEqual(r.kind, 'ambos'); assert.strictEqual(r.verdict, 'No combina ni es adecuado');
});
test('con nota de 60 o más no hay motivo y las etiquetas buenas no cambian', () => {
  for (const o of [light, wear({ outer: item('abrigo', 'marino') })]) {
    const r = E.evaluate(o, { occasion: 'diario', temp: 'templado' });
    assert(r.total >= 60 && r.kind === undefined);
    assert(['Combina muy bien', 'Combina', 'Pasa, con reservas'].includes(r.verdict));
  }
});
test('la temperatura sola no se llama inadecuada', () => {
  const r = E.evaluate(outfit(['cuelloalto', 'negro'], ['chinos', 'beige'], ['sandalias', 'marron']), { occasion: 'diario', temp: 'frio' });
  assert(r.kind !== 'ocasion' || r.categories.find(c => c.id === 'formality').score < 60);
});

console.log(`${passed} pruebas superadas${process.exitCode ? ', con fallos' : ''}`);
