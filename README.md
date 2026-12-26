# Combina

Asesor de estilismo masculino. Dos modos: **¿Combina?** puntúa un conjunto y **¿Qué me pongo?** lo propone. Funciona con reglas, sin IA, sin registro, sin publicidad y sin conexión.

## Con lo que tengo

En **¿Qué me pongo?**, la opción *Con lo que tengo* propone conjuntos usando solo las prendas que añadas (tipo, color y estampado; varios colores de una vez).

- Si no has añadido ninguna parte de arriba, pantalón o calzado, lo completa con una sugerencia marcada como *No está en tu lista*. Las capas y complementos solo salen de tu lista.
- El candado de cada prenda obliga a llevarla.
- Las mejoras sugeridas también salen de tu lista.
- La lista se guarda en el navegador de cada dispositivo. No se sincroniza, y se pierde si borras los datos del sitio. Para no perderla, usa la copia de seguridad (más abajo).

## Paleta

El selector **Paleta** es independiente del estilo: *Todos* (por defecto), *Mi cápsula* y *Mi cápsula + acentos*. Se guarda en el dispositivo y no cambia la puntuación.

| Prendas | Colores |
|---|---|
| Americanas | Marino, gris |
| Bomber, plumífero, parka, sobrecamisa, chaleco acolchado | Marino, antracita, gris |
| Abrigo / gabardina | Los anteriores, más camel / más beige |
| Cazadora de piel / vaquera | Los de chaqueta, más negro y marrones / más azules vaqueros |
| Jerséis, cárdigan, chaleco de punto, cuello alto, sudaderas | Marino, gris, beige, crudo |
| Camisas | Blanco, azul claro, marino (la vaquera, además azules vaqueros) |
| Polos | Marino, blanco, gris |
| Camisetas | Blanco, gris, marino |
| Pantalones | Marino, antracita, gris, camel, beige, oliva (vaqueros: además azules vaqueros y negro) |
| Calzado | Marrón, marrón oscuro, camel, negro (zapatillas y deportivas: además blanco) |
| Complementos | Negro, marrón, marrón oscuro, marino |

- **Antracita** es el «Gris marengo» de la app. El gris claro queda fuera.
- **Acentos** (burdeos, verde botella, teja): jerséis, cárdigan, chaleco de punto, cuello alto, polos, camisetas, complementos y la camisa en *Día a día* y *Cena o cita*. Un solo color de acento por conjunto, que puede repetirse.
- Un color personalizado casi idéntico a uno de la paleta cuenta como válido.
- En los estampados cuenta el color principal.
- En **¿Qué me pongo?** las prendas fijadas se respetan aunque estén fuera.
- En **Con lo que tengo** solo se usa lo que coincide. Si tienes prendas de una categoría imprescindible pero ninguna encaja, avisa.

Los colores se definen en `GROUP` y `CAPSULE`, dentro del script `motor`.

## Copia de seguridad

En **Opciones avanzadas → Copia de seguridad**:

- **Guardar copia:** descarga `combina-copia-AAAA-MM-DD.json` (en Android, en Descargas) con la lista de prendas, la paleta, el estilo, la ocasión, la temperatura y los filtros. Es texto plano, sin cifrar: trátalo como un documento personal.
- **Restaurar copia:** eliges el archivo, la app comprueba que es de Combina (si no, no cambia nada), te dice cuántas prendas trae y, al confirmar, **sustituye** lo que tienes ahora. No mezcla. Se puede deshacer. Las copias de versiones anteriores se cargan igual: lo que falte se rellena con valores por defecto.
- No es automática ni se sincroniza. Los datos están ligados a la dirección de la web y al navegador: si cambias de dirección, de navegador o de móvil, empiezas vacío hasta que restaures una copia. Guarda una antes de cambiar, y guárdala también fuera del móvil (Drive, correo).

## Versiones

Formato `principal.función`, con un tercer número para correcciones. La versión aparece al pie de la app.

### 1.6.1

- Con un aviso por el tiempo (falta abrigo o sobra ropa), la barra de Temperatura ya no muestra una cifra: dice «Falta abrigo» o «Sobra ropa». Antes un 96 junto a un aviso resultaba confuso.

### 1.6
- Copia de seguridad en Opciones avanzadas: «Guardar copia» descarga un archivo `.json` con la lista de prendas, la paleta, el estilo, la ocasión, la temperatura y los filtros; «Restaurar copia» lo carga, sustituyendo lo actual, con confirmación previa y deshacer.

### 1.5.1
- En prendas de rayas o cuadros, la descripción nombra los dos colores («Azul marino y blanco, cuadros») en la hoja de edición, en la lista de prendas, en las sugerencias y en las etiquetas de accesibilidad.

### 1.5
- Con nota por debajo de 60, el veredicto dice por qué: «Poco adecuado» o «No es adecuado» si falla la ocasión, «Flojo» o «No combina» si falla el color o los estampados, y ambos si fallan los dos. La puntuación no cambia.

### 1.4.2
- Aviso de copyright y licencia (todos los derechos reservados), `noindex` y `robots.txt`. Sin cambios de funcionamiento.

### 1.4.1
- El aviso de lo que sobra ya no muestra cómo cambiaría la nota.
- En «¿Qué me pongo?», al quitar una prenda fijada, las demás propuestas se rehacen sin ella.

### 1.4
- Con calor o templado, la capa intermedia, la prenda exterior, la bufanda y el gorro que sobran ya no bajan la nota: se muestra un aviso con un botón para quitarlos.
- La barra «Temperatura» indica «ver aviso» cuando hay uno.

### 1.3
- Con frío, la falta de abrigo o de capas ya no baja la nota: se muestra un aviso con un botón para añadir la prenda que mejor encaje.

### 1.2.1
- Los vaqueros negros entran en la paleta.

### 1.2
- Selector de paleta y avisos «Fuera de tu paleta».
- Número de versión visible.

### 1.1
- «Con lo que tengo».

### 1.0
- Primera versión: evaluador, generador, filtros y funcionamiento sin conexión.

Al publicar una versión, cambia el número en `VERSION` (`index.html`), en `CACHE` (`sw.js`) y en este historial; las pruebas comprueban que coinciden.

## Publicar en GitHub Pages

1. Crea un repositorio (por ejemplo, `combina`).
2. Sube **el contenido** de esta carpeta a la raíz, incluida la carpeta `icons`.
3. En *Settings → Pages*, elige *Deploy from a branch*, rama `main`, carpeta `/ (root)`.
4. Abre `https://TU-USUARIO.github.io/combina/` en Chrome para Android y, en el menú ⋮, elige *Instalar aplicación* o *Añadir a pantalla de inicio*.

Para usarla sin conexión basta con haberla abierto una vez con conexión.

## Archivos

| Archivo | Qué es |
|---|---|
| `index.html` | Toda la aplicación |
| `sw.js` | Funcionamiento sin conexión |
| `manifest.webmanifest`, `icons/` | Instalación en el móvil |
| `LICENSE` | Licencia: solo uso personal, todos los derechos reservados |
| `robots.txt` | Pide a los buscadores que no la indexen |
| `tests/motor.test.js` | Pruebas del motor (`node tests/motor.test.js`) |
| `tests/navegador/` | Pruebas de la pantalla en un móvil Android simulado (Playwright) |

Abrir `index.html` directamente desde el disco también funciona (sin la parte instalable).

## Pruebas

- **Motor:** `node tests/motor.test.js`.
- **Pantalla:** `python3 tests/navegador/correr_todo.py` lanza también las del motor y todas las de navegador (evaluador, generador, «Con lo que tengo», paleta, avisos de frío y de calor, veredicto, descripciones, copia de seguridad y funcionamiento sin conexión). Necesita `pip install playwright` y `playwright install chromium`. Las capturas se guardan en la carpeta indicada en la variable `CAPTURAS`.

## Cómo modificarla

`index.html` tiene tres bloques de script:

- `motor`: colores, catálogo, reglas, sugerencias y generador. No toca la página y se puede reutilizar.
- `ilustraciones`: un dibujo SVG por prenda.
- `interfaz`: pantalla y almacenamiento local.

Tareas habituales, todas en `motor`:

- **Nuevo color:** añade una línea a `COLORS`.
- **Nueva prenda:** añade una llamada `T(...)` (formalidad, penalización por calor/templado/frío, colores habituales) y su dibujo en `ilustraciones`.
- **Nueva regla:** añade una función a `RULES.color`, `.formality`, `.pattern` o `.season`:

```js
function miRegla(a, add) {
  if (a.by.shoes && a.by.shoes.p.fam === 'blanco' && a.ctx.occasion === 'formal')
    add('blancas-formal', -10, 'El calzado blanco resta formalidad.');
}
```

Las sugerencias y el generador usan las reglas automáticamente. Ejecuta las pruebas después de cambiar algo.

Si publicas cambios, la app instalada los muestra en la segunda apertura. Si añades o renombras archivos, actualiza la lista `FILES` de `sw.js` y actualiza la versión.

## Cómo se puntúa

| Apartado | Peso | Qué mira |
|---|---|---|
| Color | 45 % | Neutros, armonía de tonos, saturación, contraste, parejas clásicas, cinturón, calcetines, corbata |
| Ocasión | 27 % | Formalidad de cada prenda, mezcla de registros, incompatibilidades |
| Estampados | 13 % | Cantidad y mezcla de rayas y cuadros |
| Temperatura | 15 % | La ropa base que no va con el tiempo elegido; con frío, también las capas y complementos que abrigan poco |

**El abrigo que falta o sobra no resta nota.** Aparece un aviso junto a la puntuación:

- **Con frío**, si no hay prenda exterior (o ninguna capa), propone la mejor opción para añadir, respetando paleta, filtros y lista. En *Deporte* solo avisa si no hay ninguna capa.
- **Con calor o templado**, si sobra una capa intermedia, una prenda exterior, la bufanda o el gorro, ofrece quitarlos. La americana en *Formal* no avisa; con calor en otras ocasiones el aviso es una sugerencia.

El generador evita ambos avisos siempre que puede. Sí restan la ropa base que no va con el tiempo (por ejemplo, un cuello alto con calor o unas sandalias con frío), las prendas ligeras elegidas para el frío y la falta de americana en un evento formal.

Por debajo de 60, el veredicto distingue el motivo: si el apartado «Ocasión» es el que falla, dice «Poco adecuado» (40-59) o «No es adecuado» (menos de 40), y añade para qué ocasión; si fallan el color o los estampados, «Flojo» o «No combina». Si fallan ambos con una diferencia de 15 puntos o menos, dice los dos.

La nota no es una simple media: un apartado muy flojo la arrastra, y con un fallo serio no puede llegar a «Combina muy bien». El estilo (Clásico, Equilibrado, Atrevido) cambia la severidad.

Son convenciones de estilo con pesos elegidos a mano, no una verdad objetiva: ajústalas a tu gusto.

## Licencia

© 2026 Toni · Todos los derechos reservados. Solo se permite el uso personal; copiar, modificar o reutilizar requiere permiso previo por escrito. Texto completo en [`LICENSE`](LICENSE).
