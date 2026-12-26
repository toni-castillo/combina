"""Aviso de lo que sobra con calor o templado: botón «Quitar», deshacer, prendas fijadas y generador."""
import os, tempfile
URL = os.environ.get("COMBINA_URL", "http://localhost:8765/")
CAP = os.environ.get("CAPTURAS", "/tmp/")
import asyncio, json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(**p.devices['Pixel 7']); pg=await ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    await pg.goto(URL); await pg.evaluate('localStorage.clear()'); await pg.reload()
    def ok(c,m): print(('OK   ' if c else 'FAIL ')+m)
    st=lambda: pg.evaluate("JSON.parse(localStorage['combina:v1'])")
    S="const E=CombinaEngine,I=(t,c)=>({type:t,color:E.HEX[c],pattern:'liso',color2:null});"
    async def load(js): await pg.evaluate("()=>{"+S+"localStorage['combina:v1']=JSON.stringify("+js+")}"); await pg.reload()
    txt=lambda s: pg.inner_text(s)
    async def warn(): return (await txt('#warn')).replace('\n',' / ')
    base="top:I('camisa','blanco'),bottom:I('chinos','beige'),shoes:I('mocasines','marron')"
    await load("{mode:'check',ctx:{temp:'templado'},outfit:{"+base+",outer:I('abrigo','marino')}}")
    ok(await pg.is_visible('#warn') and await txt('#fix')=='Quitar' and 'Sobra ropa' in await txt('#bars'),'templado: '+await warn())
    ok(await pg.locator('#tips b',has_text='Quita el abrigo').count()==0,'sin sugerencia duplicada')
    box=await pg.locator('#warn').bounding_box(); ok(box['y']+box['height']<pg.viewport_size['height'],'aviso visible sin desplazar')
    ok('Nota' not in await warn() and not await pg.is_visible('#warn-help'),'sin línea de nota: '+await warn())
    await pg.screenshot(path=CAP+'h1.png')
    await pg.locator('#bars').scroll_into_view_if_needed(); await pg.screenshot(path=CAP+'h2.png')
    s0=await txt('#score'); await pg.tap('#fix')
    s1=await txt('#score'); ok(not await pg.is_visible('#warn') and 'outer' not in (await st())['outfit'] and 'Sobra ropa' not in await txt('#bars') and await txt('#toast-text')=='Prenda quitada',f'quitar {s0}->{s1}')
    await pg.tap('#undo'); ok(await pg.is_visible('#warn') and (await st())['outfit']['outer']['type']=='abrigo' and await txt('#score')==s0,'deshacer')
    await load("{mode:'check',ctx:{temp:'calor',occasion:'oficina'},outfit:{"+base+",outer:I('americana','marino'),pocket:I('panuelo','burdeos'),mid:I('chalecopunto','gris'),scarf:I('bufanda','gris')}}")
    ok('Si puedes' in await warn(),'varias: '+await warn())
    await pg.screenshot(path=CAP+'h3.png'); await pg.tap('#fix')
    ok(sorted((await st())['outfit'])==['bottom','shoes','top'] and await txt('#toast-text')=='Prendas quitadas' and not await pg.is_visible('#warn'),'quita todas y el pañuelo')
    await load("{mode:'check',ctx:{temp:'calor',occasion:'formal'},outfit:{"+base+",outer:I('americana','marino')}}")
    ok(not await pg.is_visible('#warn') and 'Sobra ropa' not in await txt('#bars'),'formal: americana sin aviso')
    await load("{mode:'check',ctx:{temp:'calor'},outfit:{top:I('cuelloalto','negro'),bottom:I('chinos','beige'),shoes:I('mocasines','marron'),outer:I('abrigo','marino')}}")
    b_=await txt('#bars'); ok('Sobra ropa' in b_ and 'cuello alto' in await txt('#reasons'),'aviso sin cifra y la base sigue restando: '+b_.replace('\n',' '))
    # generador: prenda fija que sobra
    await load("{mode:'make',ctx:{temp:'templado'},locked:{outer:I('abrigo','marino')}}")
    await pg.tap('#temps [data-value=calor]')
    s=await st(); ok(await pg.is_visible('#warn') and s['results'][s['index']]['outer']['type']=='abrigo','fija respetada: '+await warn())
    await pg.tap('#fix'); s=await st(); ok('outer' not in s['locked'] and 'outer' not in s['results'][s['index']],'quitar suelta el candado')
    await pg.tap('#undo'); s=await st(); ok('outer' in s['locked'] and 'outer' in s['results'][s['index']],'deshacer recupera el candado')
    await pg.tap('#fix')
    back=False
    for i in range(7):
      await pg.tap('#another'); s=await st(); back|='outer' in s['results'][s['index']]
    ok(not back,'no vuelve en las siguientes')
    good=True
    for occ in ['diario','oficina','cita','formal','deporte']:
      await pg.select_option('#occasion',occ)
      for t in ['calor','templado','frio']:
        await pg.tap(f'#temps [data-value={t}]')
        for i in range(3):
          good&=not await pg.is_visible('#warn')
          if await pg.is_enabled('#another'): await pg.tap('#another')
    ok(good,'generador sin avisos en 15 combinaciones')
    await pg.select_option('#occasion','diario'); await pg.tap('#temps [data-value=calor]')
    await pg.tap('#options summary'); await pg.tap('#f-outer [data-value=siempre]')
    s=await st(); ok(await pg.is_visible('#warn') and s['results'][s['index']].get('outer'),'filtro siempre: '+await warn())
    await pg.tap('#f-outer [data-value=auto]')
    # con frío el aviso sí conserva la nota
    await load("{mode:'check',ctx:{temp:'frio'},outfit:{"+base+"}}")
    ok(await pg.is_visible('#warn-help') and 'Mejor opción' in await warn(),'aviso de frío intacto: '+await warn())
    # quitar una prenda fijada desde «Cambiar»
    async def sheet_remove(slot):
      await pg.tap(f'#items [data-slot={slot}].row'); await pg.tap('#remove'); await pg.wait_for_timeout(300)
    async def tour(n=9):
      seen=[]
      for i in range(n):
        s=await st(); seen.append(s['results'][s['index']])
        if await pg.is_enabled('#another'): await pg.tap('#another')
      return seen
    for temp,occ,t,c in [('templado','diario','abrigo','teja'),('frio','diario','abrigo','teja'),('templado','formal','americana','burdeos'),('calor','diario','abrigo','teja')]:
      await load("{mode:'make',ctx:{temp:'%s',occasion:'%s'},locked:{outer:I('%s','%s')}}"%(temp,occ,t,c))
      await pg.tap(f'#temps [data-value={temp}]')
      before=await st(); hexc=before['locked']['outer']['color']
      ok(all(o['outer']['color']==hexc for o in before['results']),f'{temp}/{occ}: fijada en todas')
      await sheet_remove('outer'); s=await st()
      ok('outer' not in s['locked'] and 'outer' not in s['results'][s['index']] and len(s['results'])>1,f'{temp}/{occ}: se suelta y se ve sin ella')
      await pg.tap('#undo'); u=await st()
      ok(u['locked']==before['locked'] and u['results']==before['results'] and u['index']==before['index'],f'{temp}/{occ}: deshacer lo recupera todo')
      await sheet_remove('outer'); s=await st(); rest=s['results'][1:]
      seen=(await tour())[1:len(s['results'])]
      ok(not any(o.get('outer',{}).get('type')==t and o['outer']['color']==hexc for o in seen),f'{temp}/{occ}: no reaparece en las siguientes')
      ok(all(('outer' in o) for o in rest) if temp=='frio' or occ=='formal' else True,f'{temp}/{occ}: las nuevas siguen completas '+str([o.get('outer',{}).get('type') for o in rest]))
    # lista propia con un solo abrigo y frío
    await load("{mode:'make',source:'own',ctx:{temp:'frio'},wardrobe:[I('camisa','blanco'),I('camisa','celeste'),I('chinos','beige'),I('chinos','marino'),I('chelsea','marron'),I('abrigo','marino')],locked:{outer:I('abrigo','marino')}}")
    await pg.tap('#temps [data-value=frio]'); await sheet_remove('outer')
    seen=await tour(); ok(all('outer' not in o for o in seen) and await pg.is_visible('#warn'),'lista con un solo abrigo: sale de todas y avisa')
    # quitar una no fijada no toca las demás
    await load("{mode:'make',ctx:{temp:'frio'}}"); await pg.tap('#temps [data-value=frio]'); before=await st()
    await sheet_remove('outer'); s=await st(); ok(s['results'][1:]==before['results'][1:],'no fijada: las demás no cambian')
    await pg.set_viewport_size({'width':320,'height':640})
    await load("{mode:'check',ctx:{temp:'calor'},outfit:{top:I('cuelloalto','negro'),bottom:I('chinos','beige'),shoes:I('mocasines','marron'),outer:I('abrigo','marino'),mid:I('capucha','gris'),scarf:I('bufanda','gris'),head:I('gorro','marino')}}")
    ok(await pg.evaluate('document.documentElement.scrollWidth')<=320 and await pg.is_visible('#fix'),'320 con aviso largo: '+await warn()); await pg.screenshot(path=CAP+'h4.png')
    await pg.locator('#bars').scroll_into_view_if_needed(); await pg.screenshot(path=CAP+'h5.png')
    print('errores:',errs); await b.close()
asyncio.run(main())
