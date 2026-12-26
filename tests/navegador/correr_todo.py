#!/usr/bin/env python3
"""Lanza todas las pruebas: las del motor (Node) y las de navegador (Playwright, móvil Android simulado).
Uso, desde la carpeta de la app:   python3 tests/navegador/correr_todo.py
Necesita Node, Python y `pip install playwright` con Chromium. Las capturas van a la carpeta indicada en CAPTURAS."""
import os, subprocess, sys, time, socket, pathlib, shutil
AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
def libre():
    with socket.socket() as s: s.bind(('127.0.0.1', 0)); return s.getsockname()[1]
puerto = libre()
servidor = subprocess.Popen([sys.executable, '-m', 'http.server', str(puerto), '--bind', '127.0.0.1'], cwd=RAIZ, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
env = dict(os.environ, COMBINA_URL=f'http://localhost:{puerto}/', CAPTURAS=os.environ.get('CAPTURAS', '/tmp/combina-capturas/'))
pathlib.Path(env['CAPTURAS']).mkdir(parents=True, exist_ok=True)
resultados = []
try:
    if shutil.which('node'):
        r = subprocess.run(['node', str(RAIZ / 'tests' / 'motor.test.js')], capture_output=True, text=True)
        resultados.append(('motor (Node)', r.returncode == 0, (r.stdout.strip().splitlines() or [''])[-1]))
    for f in sorted(AQUI.glob('*.py')):
        if f.name in ('comun.py', 'correr_todo.py'): continue
        r = subprocess.run([sys.executable, str(f)], capture_output=True, text=True, cwd=AQUI, env=env, timeout=400)
        ok = sum(1 for l in r.stdout.splitlines() if l.startswith('OK'))
        mal = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
        errores = [l for l in r.stdout.splitlines() if l.startswith('errores:') and l.strip() != 'errores: []']
        resultados.append((f.stem, r.returncode == 0 and not mal and not errores, f'{ok} bien, {len(mal)} fallos' + (f' · {errores[0]}' if errores else '')))
        for l in mal: print('   ', f.stem, '→', l)
        if r.returncode and not mal: print('   ', f.stem, 'terminó con error:', (r.stderr.strip().splitlines() or ['?'])[-1])
finally:
    servidor.terminate()
print()
for nombre, bien, detalle in resultados: print(('✔ ' if bien else '✘ ') + nombre.ljust(16) + detalle)
sys.exit(0 if all(b for _, b, _ in resultados) else 1)
