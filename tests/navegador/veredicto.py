"""Veredicto «No es adecuado» / «No combina» según el motivo."""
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
    S="const E=CombinaEngine,I=(t,c,p)=>({type:t,color:E.HEX[c],pattern:p||'liso',color2:p?E.HEX.blanco:null});"
    async def load(js): await pg.evaluate("()=>{"+S+"localStorage['combina:v1']=JSON.stringify("+js+")}"); await pg.reload()
    def ok(c,m): print(('OK   ' if c else 'FAIL ')+m)
    v=lambda: pg.inner_text('#verdict')
    await load("{mode:'check',ctx:{temp:'templado',occasion:'formal'},outfit:{top:I('camisa','blanco'),bottom:I('shorts','gris'),shoes:I('zapatillas','blanco')}}")
    t=await v(); ok('No es adecuado' in t and 'Para un evento formal' in t,'ocasión: '+t.replace('\n',' | ')); await pg.screenshot(path=CAP+'v1.png')
    await load("{mode:'check',ctx:{temp:'templado',occasion:'diario'},outfit:{top:I('camiseta','amarillo'),bottom:I('chinos','morado'),shoes:I('zapatillas','rojo')}}")
    t=await v(); ok('No combina' in t and 'Para' not in t,'color: '+t.replace('\n',' | '))
    await load("{mode:'check',ctx:{temp:'templado',occasion:'diario'},outfit:{top:I('camisa','blanco'),bottom:I('chinos','beige'),shoes:I('mocasines','marron')}}")
    t=await v(); ok('Combina muy bien' in t,'bien: '+t.replace('\n',' | '))
    await pg.set_viewport_size({'width':320,'height':640})
    await load("{mode:'check',ctx:{temp:'templado',occasion:'formal'},outfit:{top:I('camiseta','amarillo'),bottom:I('shorts','morado'),shoes:I('sandalias','rojo'),outer:I('americana','naranja','cuadros'),mid:I('jersey','rosa','rayas')}}")
    t=await v(); ok('ni es adecuado' in t and await pg.evaluate('document.documentElement.scrollWidth')<=320,'ambos en 320: '+t.replace('\n',' | ')); await pg.screenshot(path=CAP+'v2.png')
    # modo generar: etiqueta nunca contradice
    await load("{mode:'make',ctx:{temp:'templado',occasion:'formal'}}"); t=await v(); ok('Propuesta' in t and 'adecuado' not in t,'generador: '+t.replace('\n',' | '))
    print('errores:',errs); await b.close()
asyncio.run(main())
