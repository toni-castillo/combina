"""Evaluador y generador: la nota se actualiza, los dos modos generan, filtros, colores propios y sin conexión."""
import json
import asyncio
from comun import *

async def main(s):
    pg = s.pg
    # --- Evaluador: la nota reacciona a prendas, ocasión, temperatura y estilo
    await s.load("{mode:'check',ctx:{occasion:'diario',temp:'templado',style:'equilibrado'},outfit:{top:I('camisa','blanco'),bottom:I('chinos','beige'),shoes:I('mocasines','marron')}}")
    bueno = await s.score(); s.ok(bueno >= 88, f'conjunto clásico puntúa alto ({bueno})')
    await s.tap('#items .row >> nth=0'); await pg.wait_for_selector('#sheet[open]')
    await s.tap('#colors .sw[aria-label="Naranja"]'); await s.wait(150)
    s.ok((await s.text('#live-score')).strip().isdigit() and await s.visible('#live'), 'la nota en vivo se ve en la hoja: ' + await s.text('#live-score'))
    await s.tap('#done'); naranja = await s.score()
    await s.tap('#items .row >> nth=1'); await pg.wait_for_selector('#sheet[open]'); await s.tap('#colors .sw[aria-label="Morado"]'); await s.tap('#done')
    malo = await s.score(); s.ok(malo <= bueno - 10, f'al añadir un color que desentona baja la nota: {bueno} → {naranja} → {malo}')
    s.ok(not (await s.text('#verdict')).startswith(('Combina muy bien', 'Combina |')), 'el veredicto acompaña a la nota: ' + await s.text('#verdict'))
    # ocasión
    await s.load("{mode:'check',ctx:{occasion:'diario',temp:'templado',style:'equilibrado'},outfit:{top:I('camiseta','blanco'),bottom:I('shorts','gris'),shoes:I('zapatillas','blanco')}}")
    diario = await s.score(); await pg.select_option('#occasion', 'formal'); await s.wait(150); formal = await s.score()
    s.ok(formal < diario and 'adecuado' in await s.text('#verdict'), f'ocasión formal con shorts: {diario} → {formal}, ' + await s.text('#verdict'))
    # temperatura
    await s.load("{mode:'check',ctx:{occasion:'diario',temp:'templado'},outfit:{top:I('cuelloalto','negro'),bottom:I('chinos','beige'),shoes:I('mocasines','marron')}}")
    t1 = await s.score(); await s.tap('#temps [data-value=calor]'); await s.wait(150); t2 = await s.score()
    s.ok(t2 < t1, f'cuello alto con calor baja la nota: {t1} → {t2}')
    # estilo
    await s.load("{mode:'check',ctx:{occasion:'diario',temp:'templado',style:'equilibrado'},outfit:{top:I('camiseta','rojo'),bottom:I('chinos','verde'),shoes:I('zapatillas','blanco')}}")
    await s.tap('#options summary'); e = await s.score()
    await s.tap('[data-act=ctx][data-key=style][data-value=clasico]'); await s.wait(150); c = await s.score()
    await s.tap('[data-act=ctx][data-key=style][data-value=atrevido]'); await s.wait(150); a = await s.score()
    s.ok(c <= e <= a and c < a, f'estilo cambia la severidad: clásico {c} ≤ equilibrado {e} ≤ atrevido {a}')
    # color personalizado
    await s.tap('#items .row >> nth=0'); await pg.wait_for_selector('#sheet[open]')
    await pg.evaluate("()=>{const i=document.getElementById('custom'); i.value='#2a7f8f'; i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true}))}")
    await s.wait(200); st = await s.state(); s.ok(st['outfit']['top']['color'] == '#2a7f8f', 'color personalizado aplicado')
    s.ok('azul' in (await s.text('#sheet-sub')).lower() or 'verde' in (await s.text('#sheet-sub')).lower() or 'tono' in (await s.text('#sheet-sub')).lower(), 'se le pone nombre: ' + await s.text('#sheet-sub'))
    await s.tap('#done')

    # --- Generador desde cero
    await s.load("{mode:'make',ctx:{occasion:'oficina',temp:'templado',style:'equilibrado'}}")
    st = await s.state(); s.ok(len(st['results']) > 0 and await s.score() >= 60, f"genera propuesta desde cero (nota {await s.score()})")
    firmas = set()
    for i in range(6):
        st = await s.state(); o = st['results'][st['index']]; firmas.add(str({k: (v['type'], v['color']) for k, v in o.items()}))
        await s.tap('#another'); await s.wait(120)
    s.ok(len(firmas) >= 4, f'«Otra propuesta» da conjuntos distintos ({len(firmas)} de 6)')
    mi = await s.text('#items'); await s.tap('#use'); await s.wait(200)
    st = await s.state(); s.ok(st['mode'] == 'check' and await s.text('#items') == mi, '«Retocar» lleva el conjunto al evaluador')
    # --- Generador condicionado
    await s.load("{mode:'make',ctx:{occasion:'diario',temp:'templado'},locked:{bottom:I('vaqueros','vaquero'),top:I('camisa','celeste')}}")
    seguidos = True
    for i in range(6):
        st = await s.state(); o = st['results'][st['index']]
        seguidos &= o['bottom']['type'] == 'vaqueros' and o['top']['type'] == 'camisa' and o['top']['color'] == st['locked']['top']['color']
        await s.tap('#another'); await s.wait(100)
    s.ok(seguidos, 'respeta las prendas fijadas en 6 propuestas'); s.ok(await pg.locator('.chip[data-act=unlock]').count() == 2, 'aparecen como fijas')
    await s.tap('.chip[data-act=unlock] >> nth=0'); await s.wait(200); st = await s.state(); s.ok(len(st['locked']) == 1, 'soltar una prenda fija')
    # --- Filtros
    await s.load("{mode:'make',ctx:{occasion:'diario',temp:'templado'},filters:{colors:[],excluded:['jeans','vaqueros','chinos'],mid:'nunca',outer:'nunca',patterns:false,accessories:false}}")
    ok_f = True
    for i in range(8):
        st = await s.state(); o = st['results'][st['index']]
        ok_f &= o['bottom']['type'] not in ('vaqueros', 'chinos') and 'mid' not in o and 'outer' not in o and all(v['pattern'] == 'liso' for v in o.values()) and not any(k in o for k in ('belt', 'socks', 'scarf', 'head', 'bag', 'tie', 'pocket'))
        await s.tap('#another'); await s.wait(100)
    s.ok(ok_f, 'filtros: sin esos pantalones, sin capas, sin estampados ni complementos')
    cols = await pg.evaluate("()=>{"+SEED+"return [E.HEX.marino,E.HEX.blanco,E.HEX.beige]}")
    await s.load("{mode:'make',ctx:{occasion:'diario',temp:'templado'},filters:{colors:%s,excluded:[],mid:'auto',outer:'auto',patterns:true,accessories:true}}" % json.dumps(cols))
    permitidos = True
    for i in range(6):
        st = await s.state(); o = st['results'][st['index']]; permitidos &= all(k in ('belt', 'socks', 'shoes') or v['color'] in cols or v['color'] in ('#ffffff',) for k, v in o.items())
        await s.tap('#another'); await s.wait(100)
    s.ok(permitidos, 'filtro de colores: solo marino, blanco y beige en las prendas principales')
    # --- Persistencia y sin conexión
    await s.load("{mode:'check',ctx:{occasion:'cita',temp:'frio',style:'atrevido'},outfit:{top:I('polo','marino'),bottom:I('chinos','beige'),shoes:I('mocasines','marron')}}")
    await pg.reload(); st = await s.state(); s.ok(st['ctx']['occasion'] == 'cita' and await pg.input_value('#occasion') == 'cita', 'los ajustes se conservan al recargar')
    ok_sw = await pg.evaluate("navigator.serviceWorker ? navigator.serviceWorker.ready.then(()=>true) : false"); s.ok(ok_sw, 'service worker activo')
    await s.wait(600); await pg.reload(); await s.wait(600)
    await s.ctx.set_offline(True); await pg.reload(); await s.wait(500)
    s.ok(await s.visible('#score') and (await s.text('#score')).strip().isdigit(), 'sin conexión la app abre y puntúa'); await s.ctx.set_offline(False)

asyncio.run(correr(main))
