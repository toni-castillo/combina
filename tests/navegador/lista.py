"""«Con lo que tengo»: añadir, quitar, vaciar, fijar, categorías que faltan y paleta sin conjunto."""
import asyncio, json
from comun import *

LISTA = "[I('camisa','blanco'),I('camisa','celeste'),I('polo','marino'),I('chinos','beige'),I('chinos','marino'),I('vaqueros','vaquero'),I('mocasines','marron'),I('zapatillas','blanco'),I('abrigo','camel')]"

async def main(s):
    pg = s.pg
    # --- estado vacío y alta desde la pantalla
    await s.load("{mode:'make',source:'own',ctx:{occasion:'diario',temp:'templado'},wardrobe:[]}")
    s.ok(await s.visible('#own-empty') and 'Dime qué tienes' in await s.text('#own-empty'), 'lista vacía: invita a añadir prendas')
    await s.tap('#own-empty [data-act=own-add]'); await pg.wait_for_selector('#sheet[open]')
    await s.tap('#slot-chips [data-value=top]')
    await s.tap('#colors .sw >> nth=0'); await s.tap('#colors .sw >> nth=4'); await s.tap('#done'); await s.wait(200)
    msg = await s.text('#sheet-sub'); s.ok('Añadidas 2' in msg, 'añadir dos colores a la vez: ' + msg)
    await s.tap('#colors .sw >> nth=0'); await s.tap('#done'); await s.wait(150)
    s.ok('Ya estaba en tu lista' in await s.text('#sheet-sub'), 'un duplicado no se añade dos veces')
    await pg.keyboard.press('Escape'); await s.wait(200)
    st = await s.state(); s.ok(len(st['wardrobe']) == 2, 'quedan 2 prendas guardadas')
    s.ok('En tu lista falta' in await s.text('#own-note'), 'avisa de lo que falta (pantalón y calzado): ' + await s.text('#own-note'))
    s.ok(await pg.locator('.tag', has_text='No está en tu lista').count() >= 1, 'lo que falta se completa con una sugerencia marcada')
    s.ok((await s.text('#own-count')).endswith('(2)'), 'contador: ' + await s.text('#own-count'))

    # --- propuestas solo con lo que hay
    await s.load("{mode:'make',source:'own',ctx:{occasion:'diario',temp:'templado'},wardrobe:%s}" % LISTA)
    hex_ = await pg.evaluate("()=>{"+SEED+"return Object.fromEntries(['blanco','celeste','marino','beige','vaquero','marron','camel'].map(c=>[c,E.HEX[c]]))}")
    mias = {('camisa', hex_['blanco']), ('camisa', hex_['celeste']), ('polo', hex_['marino']), ('chinos', hex_['beige']), ('chinos', hex_['marino']),
            ('vaqueros', hex_['vaquero']), ('mocasines', hex_['marron']), ('zapatillas', hex_['blanco']), ('abrigo', hex_['camel'])}
    solo = True; total = 0
    for i in range(10):
        st = await s.state(); o = st['results'][st['index']]
        solo &= all((v['type'], v['color']) in mias for k, v in o.items() if k in ('top', 'bottom', 'shoes', 'outer'))
        total += 1; await s.tap('#another'); await s.wait(100)
    s.ok(solo, f'{total} propuestas solo con prendas de la lista')
    s.ok(await s.score() >= 60, 'nota razonable: ' + str(await s.score()))
    # recorren en bucle
    st = await s.state(); n = len(st['results']); s.ok(n > 1, f'{n} propuestas para recorrer')
    # --- fijar
    await s.tap('[data-act=own-lock] >> nth=0'); await s.wait(200)
    st = await s.state(); fijada = list(st['locked'].values())[0]; s.ok(len(st['locked']) == 1, 'el candado fija una prenda')
    ok_ = True
    for i in range(6):
        st = await s.state(); o = st['results'][st['index']]; ok_ &= any(v['type'] == fijada['type'] and v['color'] == fijada['color'] for v in o.values())
        await s.tap('#another'); await s.wait(100)
    s.ok(ok_, 'la prenda fijada sale en todas las propuestas')
    await s.tap('[data-act=own-lock] >> nth=0'); await s.wait(150); st = await s.state(); s.ok(not st['locked'], 'se suelta con otro toque')
    # --- quitar una y deshacer
    n0 = len((await s.state())['wardrobe']); await s.tap('[data-act=own-remove] >> nth=0'); await s.wait(200)
    s.ok(len((await s.state())['wardrobe']) == n0 - 1, 'quitar una prenda de la lista')
    await s.tap('#undo'); await s.wait(200); s.ok(len((await s.state())['wardrobe']) == n0, 'deshacer la recupera')
    # --- vaciar: pide confirmar con un segundo toque
    await s.tap('#own-clear'); st = await s.state(); s.ok(len(st['wardrobe']) == n0 and 'otra vez' in await s.text('#own-clear'), 'vaciar pide un segundo toque')
    await s.tap('#own-clear'); await s.wait(200); st = await s.state(); s.ok(st['wardrobe'] == [], 'segundo toque: vacía la lista')
    await s.tap('#undo'); await s.wait(200); s.ok(len((await s.state())['wardrobe']) == n0, 'deshacer vuelve a llenarla')
    # --- persistencia
    await pg.reload(); s.ok((await s.text('#own-count')).endswith(f'({n0})'), 'la lista sobrevive a recargar')

    # --- paleta y lista
    await s.load("{mode:'make',source:'own',palette:'capsula',ctx:{occasion:'diario',temp:'templado'},wardrobe:[I('camisa','rojo'),I('chinos','naranja'),I('zapatillas','rojo')]}")
    s.ok(await s.visible('#blocked') and 'Todos' in await s.text('#blocked'), 'con paleta y prendas que no encajan: avisa y ofrece «Todos»: ' + await s.text('#blocked-text'))
    await s.tap('#blocked [data-act=palette-all]'); await s.wait(250)
    st = await s.state(); s.ok(st['palette'] == 'todos' and not await s.visible('#blocked') and await s.score() > 0, 'cambiar a «Todos» desbloquea')
    await s.load("{mode:'make',source:'own',palette:'capsula',ctx:{occasion:'diario',temp:'templado'},wardrobe:[]}")
    s.ok(await s.visible('#own-empty') or await s.visible('#result'), 'lista vacía con paleta: no se rompe')
    await s.load("{mode:'make',source:'own',palette:'capsula',ctx:{occasion:'diario',temp:'templado'},wardrobe:[I('camisa','blanco'),I('camisa','rojo'),I('chinos','beige'),I('mocasines','marron')]}")
    st = await s.state(); o = st['results'][st['index']]
    s.ok(o['top']['color'] != (await pg.evaluate("()=>{"+SEED+"return E.HEX.rojo}")), 'con paleta se descarta la camisa roja de la lista')

asyncio.run(correr(main))
