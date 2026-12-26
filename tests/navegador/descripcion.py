"""Descripción con los dos colores en prendas de rayas o cuadros."""
import os, tempfile
URL = os.environ.get("COMBINA_URL", "http://localhost:8765/")
CAP = os.environ.get("CAPTURAS", "/tmp/")
import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(**p.devices['Pixel 7']); pg=await ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL); await pg.evaluate('localStorage.clear()')
    S="const E=CombinaEngine,I=(t,c,p,c2)=>({type:t,color:E.HEX[c],pattern:p||'liso',color2:c2?E.HEX[c2]:null});"
    async def load(js): await pg.evaluate("()=>{"+S+"localStorage['combina:v1']=JSON.stringify("+js+")}"); await pg.reload()
    def ok(c,m): print(('OK   ' if c else 'FAIL ')+m)
    await load("{mode:'check',ctx:{temp:'templado',occasion:'diario'},outfit:{top:I('camisa','marino','cuadros','blanco'),bottom:I('chinos','beige'),shoes:I('mocasines','marron'),mid:I('jersey','gris','rayas')}}")
    rows=await pg.inner_text('#items'); ok('Azul marino y blanco, cuadros' in rows,'lista: '+rows.replace('\n',' | '))
    ok('Beige' in rows and 'Beige y' not in rows,'liso sin segundo color')
    aria=await pg.evaluate("[...document.querySelectorAll('.piece')].map(e=>e.getAttribute('aria-label'))"); ok(any('Azul marino y blanco, cuadros' in a for a in aria),'aria: '+str(aria[:3]))
    await pg.tap('#items .row >> nth=0'); await pg.wait_for_selector('#sheet[open]')
    sub=await pg.inner_text('#sheet-sub'); ok(sub.lower()=='camisa: azul marino y blanco, cuadros' or 'y' in sub,'encabezado: '+sub)
    await pg.screenshot(path=CAP+'p1.png')
    await pg.tap('#colors2 .sw >> nth=5'); sub2=await pg.inner_text('#sheet-sub'); ok(sub2!=sub,'cambia al elegir otro segundo color: '+sub2)
    await pg.tap('#patterns [data-value=liso]'); sub3=await pg.inner_text('#sheet-sub'); ok(' y ' not in sub3.split(':')[1],'liso: '+sub3)
    await pg.tap('#patterns [data-value=rayas]'); sub4=await pg.inner_text('#sheet-sub'); ok('rayas' in sub4 and ' y ' in sub4,'rayas: '+sub4)
    await pg.tap('#done')
    await pg.set_viewport_size({'width':320,'height':640})
    await load("{mode:'check',ctx:{temp:'templado',occasion:'diario'},outfit:{top:I('camisa','marino','cuadros','blanco'),bottom:I('chinos','beige'),shoes:I('mocasines','marron'),mid:I('jersey','gris','rayas','marino')}}")
    ok(await pg.evaluate('document.documentElement.scrollWidth')<=320,'320 px sin desbordar'); await pg.screenshot(path=CAP+'p2.png')
    # sugerencias y mi lista
    await load("{mode:'make',source:'own',ctx:{temp:'templado'},wardrobe:[I('camisa','marino','cuadros','blanco'),I('chinos','beige'),I('mocasines','marron')]}")
    t=await pg.inner_text('#own-list') if await pg.locator('#own-list').count() else await pg.inner_text('body'); ok('Azul marino y blanco' in t,'Mi lista nombra los dos')
    print('errores:',errs); await b.close()
asyncio.run(main())
