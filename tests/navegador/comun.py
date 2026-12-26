"""Utilidades comunes de las pruebas de navegador (Playwright, móvil Android simulado)."""
import asyncio, json, os
from playwright.async_api import async_playwright

URL = os.environ.get('COMBINA_URL', 'http://localhost:8765/')
CAP = os.environ.get('CAPTURAS', '/tmp/')
SEED = "const E=CombinaEngine,I=(t,c,p,c2)=>({type:t,color:E.HEX[c],pattern:p||'liso',color2:c2?E.HEX[c2]:null});"
EMPTY = '{"wardrobe":[],"palette":"todos"}'


class Sesion:
    def __init__(self, pg, ctx, errs):
        self.pg, self.ctx, self.errs, self.fallos, self.aciertos = pg, ctx, errs, 0, 0

    def ok(self, cond, msg):
        print(('OK   ' if cond else 'FAIL ') + msg)
        self.aciertos += bool(cond); self.fallos += not cond

    async def state(self):
        return await self.pg.evaluate(f"JSON.parse(localStorage['combina:v1'] || '{EMPTY}')")

    async def load(self, js):
        """Escribe un estado (expresión JS con I(tipo,color,estampado,color2)) y recarga."""
        await self.pg.evaluate("()=>{" + SEED + "localStorage['combina:v1']=JSON.stringify(" + js + ")}")
        await self.pg.reload()
        if "mode:'make'" in js:  # la app guarda las propuestas al primer cambio: se lo provocamos
            await self.pg.evaluate("document.getElementById('occasion').dispatchEvent(new Event('change'))")
            await self.pg.wait_for_timeout(150)

    async def text(self, sel):
        return (await self.pg.inner_text(sel)).replace('\n', ' | ')

    async def visible(self, sel):
        return await self.pg.is_visible(sel)

    async def tap(self, sel):
        await self.pg.tap(sel)

    async def wait(self, ms=250):
        await self.pg.wait_for_timeout(ms)

    async def score(self):
        return int(await self.pg.inner_text('#score'))


async def correr(main, ancho=None):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(**p.devices['Pixel 7'], accept_downloads=True)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        await pg.goto(URL)
        await pg.evaluate('localStorage.clear()')
        await pg.reload()
        s = Sesion(pg, ctx, errs)
        await main(s)
        s.ok(not errs, 'sin errores de consola: ' + str(errs[:2]))
        print(f'RESULTADO aciertos={s.aciertos} fallos={s.fallos}')
        await b.close()
        raise SystemExit(1 if s.fallos else 0)
