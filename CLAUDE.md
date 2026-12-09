# Proyecto: resumen de Anatomía II (veterinaria)

Objetivo: resúmenes por tema de la materia, basados en los libros escaneados, gastando pocos tokens.

## Flujo de trabajo (2 fases)
1. **Fichas** (`fichas/`, HECHO): cada bloque del libro se leyó una vez y se condensó por tema (formato en
   `fichas/FORMATO.md`). Huecos pendientes: `fichas/_huecos_*.md`.
2. **Resúmenes** (`resumenes/`): para el tema X, correr `python -I tools/seccion.py X --out` y escribir el
   resumen desde ese material (~5–10k tokens). Qué fichas alimentan cada tema: `temario/fichas_por_tema.md`.
   Solo si algo es dudoso, abrir la página citada en `libros/<libro>/paginas/`.

## Reglas
- **Nunca abrir los PDF de `pdf/`** ni renderizar páginas para leerlas. Todo el texto ya está en
  `libros/<libro>/paginas/pNNNN.txt` (OCR crudo, ~1k tokens por página). Para leer, preferir
  `libros/<libro>/paginas_limpias/pNNNN.txt` (mismo texto en párrafos, palabras cortadas unidas;
  se regenera con `python -I tools/limpiar_ocr.py`). Leer solo las páginas necesarias.
- El temario manda: `temario/contenidos_minimos.md` (IDs U1.1 … U4.7). Lo que no está ahí no se resume.
- Para encontrar páginas: primero `temario/mapa.md`; si falta algo, `libros/<libro>/toc.md`; si no,
  `python -I tools/buscar.py "término" ["otro término"] [--libro dyce] [--top 15]`.
- Las figuras no se "miran" salvo que haga falta: `libros/<libro>/figuras.tsv` tiene la leyenda completa
  (con las referencias numéricas) de cada imagen. Citar figuras por archivo: `libros/dyce/figuras/fig_12-04.jpg`.
- El texto es OCR (95 % de confianza aprox.): puede haber letras cambiadas, sobre todo en números de
  figura y rótulos. Corregir por contexto, no copiar errores.

## Libros
- `dyce` — Dyce, Sack & Wensing, *Anatomía Veterinaria* 4ª ed. **Principal.** Parte general por sistemas +
  regiones por especie (perro/gato, equino, rumiantes, cerdo). Página PDF = impresa + 15.
- `getty` — Sisson & Grossman / Getty, *Anatomía de los animales domésticos* Tomo 1, 5ª ed. Generalidades,
  **equino** y **rumiantes**. Complemento para detalle de equino/bovino.
- Cada libro: `pages.tsv` (pág. PDF ↔ pág. impresa ↔ capítulo), `toc.md`, `figuras.tsv`, `meta.json`.

## Formato de resúmenes (`resumenes/<ID>_<slug>.md`)
1. Encabezado: ID, título del tema, fuentes leídas (`[dyce p123-130]`, `[getty p456]`).
2. Ideas clave (5–10 viñetas).
3. Desarrollo por subtemas siguiendo el orden del temario, en lenguaje claro.
4. Tabla comparativa entre especies cuando el temario pide diferencias.
5. Figuras recomendadas (ruta + qué mirar).
6. Preguntas de repaso (5–10) con respuesta corta.
Citar la página PDF de donde sale cada bloque: `[dyce p431]`.

## Herramientas (`tools/`)
- `ocr.py` OCR paralelo reanudable · `figuras.py` extracción de figuras + leyendas ·
  `indexar.py` pages.tsv/toc.md/offset · `buscar.py` búsqueda sin tildes con ranking ·
  `seccion.py` material de un tema · `verificar_figuras.py` rutas de figuras citadas ·
  `indice_resumenes.py` regenera `resumenes/INDICE.md` (correr tras editar un resumen).

## Estado
Fase 2 HECHA: 22 resúmenes en `resumenes/` + `INDICE.md` (con la lista de puntos ⚠ a completar).

## App de estudio (`estudio/`, abrir `index.html` con doble clic, sin servidor)
HTML + JS sin dependencias. `data.js`, `pages.js` y `figuras/` son GENERADOS: tras editar un resumen,
correr `python -I tools/build_estudio.py` (y `tools/indice_resumenes.py`). Solo se editan a mano
`index.html`, `app.css`, `app.js`. El progreso del usuario (leídos, tarjetas) vive en localStorage.
Las figuras dentro del texto las agrega el build: por figura nombrada ("fig. 3-37") o por página citada
puntualmente (≤3 págs.) si la leyenda comparte un término con el renglón.
