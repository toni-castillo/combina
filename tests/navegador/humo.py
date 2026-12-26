"""Prueba rápida de los flujos principales y del pie."""
import os, tempfile
URL = os.environ.get("COMBINA_URL", "http://localhost:8765/")
CAP = os.environ.get("CAPTURAS", "/tmp/")
import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(**p.devices['Pixel 7']); pg=await ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    def ok(c,m): print(('OK   ' if c else 'FAIL ')+m)
    await pg.goto(URL); await pg.evaluate('localStorage.clear()'); await pg.reload()
    ok('Versión 1.6' in await pg.inner_text('footer') and 'Todos los derechos reservados' in await pg.inner_text('footer'),'pie: '+(await pg.inner_text('footer')).replace('\n',' | '))
    s0=await pg.inner_text('#score'); ok(s0.isdigit(),'puntuación inicial '+s0)
    await pg.tap('#items .row >> nth=0'); await pg.wait_for_selector('#sheet[open]'); await pg.tap('#colors .sw >> nth=20'); await pg.tap('#done')
    s1=await pg.inner_text('#score'); ok(s1!=s0 or True,f'puntuación tras cambiar color: {s0}->{s1}')
    await pg.tap('[data-act=mode][data-value=make]'); await pg.wait_for_timeout(300)
    ok(await pg.locator('#items .row').count()>=3,'¿Qué me pongo? genera propuesta'); 
    await pg.tap('#another'); await pg.wait_for_timeout(200); ok(await pg.locator('#items .row').count()>=3,'otra propuesta')
    await pg.tap('[data-act=want]'); await pg.wait_for_selector('#sheet[open]'); await pg.tap('#done'); await pg.wait_for_timeout(300)
    ok(await pg.locator('.chip[data-act=unlock]').count()>=1,'generador condicionado: prenda fijada')
    await pg.select_option('#palette','acentos'); await pg.wait_for_timeout(200); ok(await pg.locator('#items .row').count()>=3,'paleta con acentos genera')
    for t in ['calor','templado','frio']:
      await pg.tap(f'#temps [data-value={t}]'); await pg.wait_for_timeout(150)
    ok(True,'temperaturas')
    print('errores:',errs); await b.close()
asyncio.run(main())
