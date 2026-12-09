# Plan — Resumen de Anatomía II a partir de los libros

## 1. Qué hay

| Archivo | Páginas | Tipo | Figuras |
|---|---|---|---|
| `pdf/…-DYCE.pdf` — Dyce, *Anatomía Veterinaria* 4ª ed. | 848 | **Escaneo** (sin texto) | ~1420 figuras a color **ya separadas** como imágenes dentro del PDF → se extraen directo |
| `pdf/…-Getty.pdf` — Sisson/Getty, *Anatomía de los animales domésticos* Tomo 1, 5ª ed. | 1418 | **Escaneo** (sin texto, ABBYY) | Figuras incrustadas en el escaneo de la página (gris) → hay que recortarlas o referenciar la página |
| `conte minimos ana2.pdf` | 6 | Texto | — ya pasado a `temario/contenidos_minimos.md` con IDs U1.1 … U4.7 |

Conclusión: **hace falta OCR** antes de poder buscar nada. Sin OCR, cada consulta obligaría a la IA
a "mirar" imágenes de páginas (~1.500 tokens por página), que es justo lo que queremos evitar.

### Qué libro para qué
- **Dyce = libro principal.** Está organizado como la materia: una parte general por sistemas y luego
  regiones por especie (perro/gato, equino, rumiantes, cerdo: cabeza y cuello, tórax, abdomen, pelvis).
  Cubre todas las especies que pide el temario y tiene figuras a color fáciles de extraer.
- **Getty Tomo 1 = complemento de detalle.** El Tomo 1 cubre generalidades, **equino** y **rumiantes**
  (el Tomo 2, con cerdo, carnívoros y aves, no está). Lo usamos para ampliar lo que el temario pide en
  detalle para equino/bovino (senos paranasales, sacos guturales, rumen, colon mayor, etc.).

## 2. Estructura de carpetas (destino)

```
anatomia/
  CLAUDE.md                 reglas para la IA: nunca abrir los PDF; usar índice/búsqueda; qué leer
  PLAN.md                   este archivo
  pdf/                      originales (no se tocan)
  temario/
    contenidos_minimos.md   temario con IDs (hecho)
    mapa.md                 tema ID → libro + páginas a leer (se arma tras el OCR)
  libros/
    dyce/  getty/
      meta.json             páginas, offset entre nº impreso y nº de página del PDF
      toc.md                índice del libro (transcrito del índice impreso, con páginas del PDF)
      paginas/p0001.txt     texto OCR de cada página (≈1k tokens c/u)
      figuras/              imágenes extraídas (dyce: directas; getty: recortes)
      figuras.tsv           página → archivo → nº de figura → leyenda
  tools/
    extract.py              extracción de páginas/figuras (hecho, falta sumar OCR)
    ocr.py                  OCR en paralelo (20 núcleos) con Tesseract español
    buscar.py               "¿en qué páginas se habla de X?" → lista de páginas con fragmento
  resumenes/
    U1.1_esplacnocraneo.md …  un archivo por tema, con citas [Dyce p.123] y figuras enlazadas
```

## 3. Pasos

1. **Instalar OCR**: Tesseract 5.4 (UB-Mannheim, vía `winget`) + modelo de idioma español.
2. **OCR de ambos libros** en paralelo (estimado 10–25 min en esta PC). Salida: 1 `.txt` por página.
   Se guarda también la posición de los bloques para detectar dónde hay figuras.
3. **Figuras**: Dyce → extraer las ~1420 imágenes y asociarlas a su leyenda ("Figura 12-3 …") por
   proximidad en la página. Getty → recortar las zonas sin texto (figuras) o, como mínimo, indexar
   "Fig. 15-50 → página X".
4. **Índices**: transcribir el índice impreso de cada libro (pocas páginas) a `toc.md` y calcular el
   offset página-impresa ↔ página-PDF. Generar `buscar.py` (grep con ranking por cantidad de aciertos).
5. **Mapa temario → páginas** (`temario/mapa.md`): para cada tema U1.1…U4.7, las páginas de Dyce
   (y de Getty si aplica). Es la pieza que hace que todo sea barato: cada resumen lee solo ~10–25 páginas.
6. **Resúmenes por tema**: un archivo por ID, estructura fija (conceptos → estructuras → diferencias
   entre especies en tabla → figuras clave → preguntas de repaso). Se puede paralelizar por unidad.
7. **(Después)** Versión visual/interactiva para estudiar: página con navegación por unidad, figuras,
   tablas comparativas por especie y autoevaluación, construida sobre `resumenes/` + `figuras/`.

## 4. Costo estimado en tokens
- OCR y extracción: **0 tokens** (todo local).
- Armar el mapa: leer el índice impreso (~15 páginas) + búsquedas puntuales.
- Resúmenes: ~25 temas × ~15 páginas × ~1k tokens ≈ **400k tokens de lectura** en total, repartidos.
  Comparado con leer los PDF como imagen (~2.266 páginas × 1,5k ≈ 3,4M tokens por pasada).
