# Instrucciones para escribir un resumen de tema (fase 2)

Proyecto: C:\anatomia — resumen de Anatomía II (veterinaria) para estudiar.

## Pasos
1. Leer el temario del tema en `temario/contenidos_minimos.md` (sección del ID). **El orden y la cobertura los manda el temario.**
2. Leer el **modelo de formato**: `resumenes/U3.2_estomago.md` (imitar estructura, nivel de detalle y estilo).
3. Juntar el material: `python -I tools/seccion.py <ID> --out resumenes/_material_<ID>.md` y leer ese archivo
   (ruta con `/`: desde bash, `\` sin comillas genera archivos mal nombrados en la raíz).
   (Opcional: `tools/seccion.py <ID> --stats` para ver qué fichas aportan.)
4. Si el temario pide algo que el material no trae o es dudoso: buscar con
   `python -I tools/buscar.py "término" [--libro dyce|getty] --top 8` y leer **solo** las páginas necesarias
   (`libros/<libro>/paginas/pNNNN.txt`, máximo ~12 páginas por tema). No abrir PDFs ni imágenes.
5. Escribir `resumenes/<ID>_<slug>.md`. Borrar el archivo `_material_<ID>.md` al terminar.

## Formato (igual que el modelo)
- Encabezado: `# <ID> — <Título>`, unidad, fuentes (rangos de páginas usados), fichas.
- `## Ideas clave` (6–10 puntos numerados, lo esencial para el examen).
- Desarrollo en secciones **en el orden del temario**, con viñetas concisas, negritas en los términos clave y
  cita de página al final de cada bloque: `[dyce p123]`, `[getty p456]`.
- **Tabla comparativa por especie** cuando el temario pide diferencias (perro/gato, cerdo, caballo, rumiantes).
- `## Figuras para estudiar`: solo rutas que EXISTEN (las que aparecen en el material); qué mirar en cada una.
- `## Preguntas de repaso`: 8–12 preguntas con respuesta breve.
- Extensión orientativa: 1.500–4.000 palabras según el peso del tema.

## Reglas de contenido
- **No inventar.** Todo dato sale del material o de páginas leídas. Si dos fuentes difieren, dar ambas con su cita.
- Si el temario pide algo que no está en ninguna fuente, ponerlo igual como ítem con la marca
  `⚠ No encontrado en las fuentes procesadas` (no rellenar de memoria).
- El texto viene de OCR: corregir errores evidentes por contexto; no copiar texto roto.
- Lenguaje claro, español rioplatense neutro, orientado a estudiar (no copiar párrafos del libro).
- No modificar ningún archivo fuera de `resumenes/` (no tocar fichas, temario ni tools).

## Nombres de archivo
U1.1_esplacnocraneo · U1.2_cavidad_nasal · U1.3_cavidad_bucal · U1.4_faringe · U1.5_laringe ·
U1.6_irrigacion_inervacion_cabeza · U2.1_cavidad_toracica · U2.2_visceras_toracicas · U2.3_topografia_toracica ·
U2.4_cuello_ventral · U3.1_cavidad_abdominal · U3.2_estomago (hecho) · U3.3_intestinos · U3.4_higado_pancreas_bazo ·
U3.5_topografia_abdominal · U4.1_cavidad_pelviana · U4.2_organos_urogenitales_abdominales ·
U4.3_visceras_pelvianas_genitales · U4.4_topografia_pelviana · U4.5_sna_organizacion · U4.6_simpatico · U4.7_parasimpatico
