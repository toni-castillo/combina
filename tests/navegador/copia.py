"""Copia de seguridad: guardar, restaurar, rechazar archivos erróneos y deshacer."""
import os, tempfile
URL = os.environ.get("COMBINA_URL", "http://localhost:8765/")
CAP = os.environ.get("CAPTURAS", "/tmp/")
import asyncio, json, os
from playwright.async_api import async_playwright
T=tempfile.mkdtemp()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(**p.devices['Pixel 7'],accept_downloads=True); pg=await ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    def ok(c,m): print(('OK   ' if c else 'FAIL ')+m)
    st=lambda: pg.evaluate("JSON.parse(localStorage['combina:v1'] || '{\"wardrobe\":[],\"palette\":\"todos\"}')")
    await pg.goto(URL); await pg.evaluate('localStorage.clear()')
    S="const E=CombinaEngine,I=(t,c,p,c2)=>({type:t,color:E.HEX[c],pattern:p||'liso',color2:c2?E.HEX[c2]:null});"
    await pg.evaluate("()=>{"+S+"localStorage['combina:v1']=JSON.stringify({mode:'make',source:'own',palette:'acentos',ctx:{occasion:'oficina',temp:'frio',style:'clasico'},filters:{colors:[],excluded:['cargo'],mid:'siempre',outer:'auto',patterns:false,accessories:true},wardrobe:[I('camisa','blanco'),I('camisa','celeste','cuadros','marino'),I('chinos','beige'),I('vaqueros','vaquero'),I('mocasines','marron'),I('abrigo','camel')],outfit:{top:I('camisa','blanco'),bottom:I('chinos','beige'),shoes:I('mocasines','marron')},locked:{}})}"); await pg.reload()
    orig=await st()
    await pg.tap('#options summary'); await pg.wait_for_timeout(150)
    ok(await pg.is_visible('#backup') and await pg.is_visible('[data-act=b-export]'),'bloque visible en Opciones avanzadas')
    async with pg.expect_download() as d: await pg.tap('[data-act=b-export]')
    dl=await d.value; path=os.path.join(T,'copia.json'); await dl.save_as(path); data=json.load(open(path))
    ok(dl.suggested_filename.startswith('combina-copia-') and dl.suggested_filename.endswith('.json'),'nombre: '+dl.suggested_filename)
    ok(data['app']=='combina' and data['formato']==1 and data['version']=='1.6.1' and set(data['data'])=={'ctx','source','palette','filters','wardrobe'},'contenido: '+str(sorted(data['data'])))
    ok(len(data['data']['wardrobe'])==6 and 'results' not in data['data'] and 'outfit' not in data['data'],'6 prendas, sin propuestas ni conjunto')
    ok('Copia guardada' in await pg.inner_text('#backup-msg'),'mensaje: '+await pg.inner_text('#backup-msg'))
    # móvil nuevo: datos vacíos
    await pg.evaluate('localStorage.clear()'); await pg.reload(); await pg.tap('#options summary')
    ok((await st())['wardrobe']==[] if await pg.evaluate("!!localStorage['combina:v1']") else True,'datos vacíos')
    async def pick(f): await pg.set_input_files('#backup-file',f); await pg.wait_for_timeout(250)
    await pick(path)
    ask=await pg.inner_text('#backup-ask-text'); ok(await pg.is_visible('#backup-ask') and '6 prendas' in ask and 'versión 1.6.1' in ask,'pregunta: '+ask)
    await pg.tap('[data-act=b-cancel]'); s=await st(); ok(not await pg.is_visible('#backup-ask') and s['wardrobe']==[],'cancelar no cambia nada')
    await pick(path); await pg.tap('[data-act=b-apply]'); await pg.wait_for_timeout(300); s=await st()
    same=all(s[k]==orig[k] for k in ['wardrobe','palette','source','ctx','filters'])
    ok(same,'restaurado igual: '+str({k:s[k]==orig[k] for k in ['wardrobe','palette','source','ctx','filters']}))
    ok(await pg.inner_text('#toast-text')=='Copia restaurada' and s['mode']=='check','aviso «Copia restaurada»; el modo no cambia')
    await pg.tap('#undo'); s=await st(); ok(s['wardrobe']==[] and s['palette']=='todos','deshacer vuelve al estado anterior')
    # modo generar tras restaurar
    await pg.tap('[data-act=mode][data-value=make]'); await pick(path); await pg.tap('[data-act=b-apply]'); await pg.wait_for_timeout(300); s=await st()
    ok(s['mode']=='make' and len(s['results'])>0 and all(o['top']['type'] in ('camisa',) for o in s['results']),'generando con la lista restaurada: '+str([o['top']['type']+'/'+o['bottom']['type'] for o in s['results']][:3]))
    # archivos que no valen
    before=await st()
    bad={'otra app':json.dumps({'app':'muevete','data':{}}),'no JSON':'esto no es json','sin datos':json.dumps({'app':'combina'}),'array':'[1,2,3]','más nueva':json.dumps({'app':'combina','formato':99,'data':{}}),'vacío':''}
    for n,txt in bad.items():
      f=os.path.join(T,'bad.json'); open(f,'w').write(txt); await pick(f); m=await pg.inner_text('#backup-msg')
      ok(not await pg.is_visible('#backup-ask') and 'No se ha cambiado nada' in m and await st()==before,f'rechaza {n}: '+m[:60])
    open(os.path.join(T,'big.json'),'w').write(' '*2100000); await pick(os.path.join(T,'big.json')); ok('demasiado grande' in await pg.inner_text('#backup-msg'),'rechaza archivo enorme')
    # copia vieja o parcial y con basura
    f=os.path.join(T,'old.json'); json.dump({'app':'combina','version':'1.1','data':{'wardrobe':[{'type':'camisa','color':'#ffffff','pattern':'liso'},{'type':'inventada','color':'#ff0000'},{'type':'chinos','color':'rojo'},7,None,{'type':'vaqueros','color':'#1f3a5f','pattern':'cuadros'}],'palette':'xx','ctx':{'occasion':'nada','temp':'frio'},'filters':{'colors':['#zzzzzz','#aabbcc'],'excluded':['__proto__','cargo'],'mid':'raro'}}},open(f,'w'))
    await pick(f); ask=await pg.inner_text('#backup-ask-text'); ok('2 prendas' in ask,'basura filtrada: '+ask); await pg.tap('[data-act=b-apply]'); await pg.wait_for_timeout(300); s=await st()
    ok(len(s['wardrobe'])==2 and s['palette']=='todos' and s['ctx']['occasion']=='diario' and s['ctx']['temp']=='frio' and s['filters']['colors']==['#aabbcc'] and s['filters']['excluded']==['cargo'] and s['filters']['mid']=='auto','copia vieja: valores por defecto donde falta o no vale')
    # lista vacía
    f=os.path.join(T,'vacia.json'); json.dump({'app':'combina','data':{}},open(f,'w')); await pick(f); ok('sin prendas' in await pg.inner_text('#backup-ask-text'),'copia sin prendas: '+await pg.inner_text('#backup-ask-text'))
    await pg.tap('[data-act=b-apply]'); await pg.wait_for_timeout(300)
    # diseño a 320
    await pg.set_viewport_size({'width':320,'height':640}); await pick(path)
    ok(await pg.evaluate('document.documentElement.scrollWidth')<=320,'320 px sin desbordar')
    await pg.locator('#backup').scroll_into_view_if_needed(); await pg.screenshot(path=CAP+'b1.png')
    # recarga conserva
    await pg.tap('[data-act=b-cancel]'); await pg.reload(); ok(isinstance((await st())['wardrobe'],list),'recarga sin errores')
    print('errores:',errs); await b.close()
asyncio.run(main())
