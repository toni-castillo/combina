"""Selector «Paleta»: se guarda, el generador la respeta, ¿Combina? avisa sin cambiar la nota, y los datos antiguos se cargan."""
import asyncio, json
from comun import *

async def main(s):
    pg = s.pg
    # --- opciones y persistencia
    opciones = await pg.evaluate("[...document.querySelectorAll('#palette option')].map(o=>o.textContent)")
    s.ok(opciones == ['Todos', 'Mi cápsula', 'Mi cápsula + acentos'], f'tres opciones: {opciones}')
    s.ok(await pg.input_value('#palette') == 'todos', 'por defecto «Todos»')
    await pg.select_option('#palette', 'capsula'); await s.wait(200)
    await pg.reload(); s.ok(await pg.input_value('#palette') == 'capsula', 'la elección se guarda en el dispositivo')

    # --- ¿Combina?: no cambia la nota, avisa y sugiere
    fuera = "{mode:'check',palette:'%s',ctx:{occasion:'diario',temp:'templado'},outfit:{top:I('camisa','blanco'),bottom:I('chinos','negro'),shoes:I('mocasines','marron')}}"
    await s.load(fuera % 'todos'); n_todos = await s.score(); s.ok(not await s.visible('#swaps .tip'), 'con «Todos» no hay avisos de paleta')
    await s.load(fuera % 'capsula'); n_caps = await s.score()
    s.ok(n_todos == n_caps, f'la nota no cambia con la paleta: {n_todos} = {n_caps}')
    s.ok(await s.visible('#palette-block') and 'Fuera de tu paleta' in await s.text('#items'), '¿Combina? marca la prenda: ' + (await s.text('#swaps'))[:90])
    s.ok(await pg.locator('#swaps .tip').count() >= 1, 'propone una alternativa')

    # --- ¿Qué me pongo?: solo con la paleta
    for pal in ('capsula', 'acentos'):
        for occ, temp in (('diario', 'templado'), ('oficina', 'frio'), ('cita', 'calor'), ('formal', 'templado')):
            await s.load("{mode:'make',palette:'%s',ctx:{occasion:'%s',temp:'%s'}}" % (pal, occ, temp))
            malas = 0; acentos = []
            for i in range(6):
                st = await s.state(); o = st['results'][st['index']]
                acentos.append(await pg.evaluate("(o)=>{"+SEED+"const A=E.ACCENTS.map(a=>typeof a==='string'?E.HEX[a]||a:a); return new Set(Object.values(o).filter(v=>A.includes(v.color)).map(v=>v.color)).size}", o))
                malas += await pg.evaluate("(a)=>{"+SEED+"const [o,pal,ctx]=a; return Object.keys(E.offPalette(o,ctx,pal)).length}", [o, pal, {'occasion': occ, 'temp': temp}])
                await s.tap('#another'); await s.wait(80)
            s.ok(malas == 0, f'{pal} · {occ}/{temp}: 6 propuestas dentro de la paleta')
            if pal == 'capsula': s.ok(max(acentos) == 0, f'  sin acentos en «Mi cápsula»')
            else: s.ok(max(acentos) <= 1, f'  como mucho un color de acento ({max(acentos)})')

    # --- prenda fijada fuera de la paleta: se respeta y el resto se completa con la paleta
    await s.load("{mode:'make',palette:'capsula',ctx:{occasion:'diario',temp:'templado'},locked:{top:I('camiseta','rojo')}}")
    bien = True
    for i in range(5):
        st = await s.state(); o = st['results'][st['index']]; bien &= o['top']['type'] == 'camiseta' and o['top']['color'] == st['locked']['top']['color']
        await s.tap('#another'); await s.wait(80)
    s.ok(bien, 'la prenda fijada roja se respeta en las propuestas')

    # --- filtro de colores oculto con paleta activa
    await s.load("{mode:'make',palette:'capsula',ctx:{occasion:'diario',temp:'templado'}}")
    await s.tap('#options summary'); s.ok(not await s.visible('#f-colors-block'), 'con paleta activa se oculta el filtro avanzado de colores')
    await pg.select_option('#palette', 'todos'); await s.wait(200); s.ok(await s.visible('#f-colors-block'), 'con «Todos» vuelve a verse')

    # --- datos de la versión 1.1 (sin paleta): se cargan sin romper
    await pg.evaluate("localStorage.setItem('combina:v1', JSON.stringify({mode:'make',ctx:{occasion:'oficina',temp:'frio',style:'clasico'},outfit:null,locked:{},filters:{colors:[],excluded:[],mid:'auto',outer:'auto',patterns:true,accessories:true},source:'own',wardrobe:[{type:'camisa',color:'#ffffff',pattern:'liso',color2:null},{type:'chinos',color:'#1f3a5f',pattern:'liso',color2:null},{type:'mocasines',color:'#6b4423',pattern:'liso',color2:null}],results:[],index:0}))")
    await pg.reload(); await s.wait(300)
    s.ok(await pg.input_value('#palette') == 'todos' and await pg.input_value('#occasion') == 'oficina', 'datos antiguos: paleta «Todos» y el resto se conserva')
    s.ok(await s.score() > 0 and (await s.state())['wardrobe'].__len__() == 3, 'datos antiguos: la lista y las propuestas funcionan')
    # datos corruptos
    await pg.evaluate("localStorage.setItem('combina:v1','{no es json')"); await pg.reload(); s.ok(await s.score() > 0, 'datos corruptos: arranca de cero sin romperse')

asyncio.run(correr(main))
