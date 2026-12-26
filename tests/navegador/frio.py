"""Aviso de abrigo con frío: no resta nota, propone la mejor prenda y se puede deshacer."""
import asyncio
from comun import *

BASE = "top:I('camisa','blanco'),bottom:I('chinos','beige'),shoes:I('mocasines','marron')"

async def main(s):
    pg = s.pg
    # --- sin prenda exterior ni capa
    await s.load("{mode:'check',ctx:{occasion:'diario',temp:'frio'},outfit:{%s}}" % BASE)
    s.ok(await s.visible('#warn') and 'abrigo' in await s.text('#warn-text'), 'frío sin capas: aviso → ' + await s.text('#warn'))
    ids = await pg.evaluate("()=>{" + SEED + "return E.evaluate({" + BASE + "},{occasion:'diario',temp:'frio'}).findings.map(f=>f.id)}")
    s.ok(not any(i in ids for i in ('sin-capas', 'sin-abrigo')), 'la falta de abrigo no es un motivo de la nota: ' + str(ids))
    b = (await s.text('#bars')).replace('\n', ' '); s.ok('Temperatura | Falta abrigo' in b, 'la barra de Temperatura dice «Falta abrigo», sin cifra: ' + b)
    s.ok(await s.text('#fix') == 'Añadir' and 'Mejor opción' in await s.text('#warn-help'), 'ofrece la mejor opción')
    await s.tap('#fix'); await s.wait(250)
    st = await s.state(); s.ok(('outer' in st['outfit']) or ('mid' in st['outfit']), 'el botón añade una prenda de abrigo: ' + str({k: v['type'] for k, v in st['outfit'].items()}))
    s.ok(await s.text('#toast-text') == 'Prenda añadida', 'avisa «Prenda añadida»')
    await s.tap('#undo'); await s.wait(200); st = await s.state(); s.ok('outer' not in st['outfit'] and 'mid' not in st['outfit'] and await s.visible('#warn'), 'deshacer quita la prenda y vuelve el aviso')
    # --- solo capa intermedia
    await s.load("{mode:'check',ctx:{occasion:'diario',temp:'frio'},outfit:{%s,mid:I('jersey','gris')}}" % BASE)
    s.ok(await s.visible('#warn') and 'prenda de abrigo' in await s.text('#warn-text'), 'con jersey pero sin abrigo: aviso más suave → ' + await s.text('#warn-text'))
    # --- abrigado: sin aviso
    await s.load("{mode:'check',ctx:{occasion:'diario',temp:'frio'},outfit:{%s,mid:I('jersey','gris'),outer:I('abrigo','marino')}}" % BASE)
    s.ok(not await s.visible('#warn'), 'con abrigo no hay aviso')
    # --- el aviso desaparece con calor y templado si no sobra nada
    await s.tap('#temps [data-value=templado]'); await s.wait(150)
    s.ok(await s.visible('#warn') and await s.text('#fix') == 'Quitar', 'con templado y abrigo, el aviso es de quitar')
    # --- lo elegido que no va con el frío sigue restando
    await s.load("{mode:'check',ctx:{occasion:'diario',temp:'frio'},outfit:{top:I('camiseta','blanco'),bottom:I('shorts','beige'),shoes:I('sandalias','marron'),outer:I('cazadoravaquera','vaquero')}}")
    s.ok(await s.score() < 70, f'shorts y sandalias con frío restan: {await s.score()}')
    # --- formal sin americana sigue penalizando (no es un abrigo)
    await s.load("{mode:'check',ctx:{occasion:'formal',temp:'templado'},outfit:{top:I('camisa','blanco'),bottom:I('vestir','marino'),shoes:I('zapatos','negro')}}")
    s.ok(await s.score() < 90, f'formal sin americana sigue restando: {await s.score()}')
    # --- deporte: solo avisa si no hay ninguna capa
    await s.load("{mode:'check',ctx:{occasion:'deporte',temp:'frio'},outfit:{top:I('camiseta','gris'),bottom:I('jogger','marengo'),shoes:I('deportivas','blanco')}}")
    s.ok(await s.visible('#warn'), 'deporte con frío y sin capa: avisa')
    await s.load("{mode:'check',ctx:{occasion:'deporte',temp:'frio'},outfit:{top:I('camiseta','gris'),bottom:I('jogger','marengo'),shoes:I('deportivas','blanco'),mid:I('sudadera','gris')}}")
    s.ok(not await s.visible('#warn'), 'deporte con una sudadera: no avisa')
    # --- el generador abriga siempre que puede
    sin_aviso = True
    for occ in ('diario', 'oficina', 'cita', 'formal'):
        await s.load("{mode:'make',ctx:{occasion:'%s',temp:'frio'}}" % occ)
        for i in range(5):
            sin_aviso &= not await s.visible('#warn'); await s.tap('#another'); await s.wait(80)
    s.ok(sin_aviso, 'el generador no propone conjuntos sin abrigo con frío')
    # --- si los filtros lo impiden, avisa y lo explica
    await s.load("{mode:'make',ctx:{occasion:'diario',temp:'frio'},filters:{colors:[],excluded:[],mid:'nunca',outer:'nunca',patterns:true,accessories:true}}")
    s.ok(await s.visible('#warn') and not await s.visible('#fix') and 'descartan' in await s.text('#warn-help'), 'con «nunca» en capas: avisa sin ofrecer botón → ' + await s.text('#warn-help'))

asyncio.run(correr(main))
