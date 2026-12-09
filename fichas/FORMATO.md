# Formato de las fichas (fase 1)

Una **ficha** = apunte condensado de UN bloque de páginas del libro, leído una sola vez.
Sirve de materia prima para los resúmenes por tema (fase 2), que se arman leyendo fichas, no el libro.

## Reglas
- Fuente: `libros/<libro>/paginas/pNNNN.txt` (texto OCR). **No abrir los PDF.**
  Leer varias páginas por llamada, p.ej. en Bash:
  `for p in $(seq 116 123); do f=$(printf "libros/dyce/paginas/p%04d.txt" $p); echo "=== p$p"; cat "$f"; done`
- Guardar **solo lo que pide el temario** (`temario/contenidos_minimos.md`, IDs U1.1…U4.7). Omitir embriología
  (salvo descenso testicular), histología fina, clínica/cirugía, miembros, columna, aves, etc.
  Si una página no aporta nada al temario, no se menciona.
- El OCR tiene errores (letras cambiadas, números de figura sin guion): corregir por contexto.
- Cada dato lleva su cita de página PDF: `[dyce p431]`.
- Condensado pero completo: nombres de estructuras, definiciones, relaciones, orígenes/inserciones generales,
  trayectos, desembocaduras, **diferencias entre especies** (perro/gato, caballo, bovino/rumiantes, cerdo).
  Sin prosa de relleno. Objetivo: ~15–25 % del tamaño del texto leído.
- Figuras: listar las útiles del bloque. Se obtienen con
  `python -I -c "import csv,sys;[print(r[0],r[1],r[2],r[3],r[4][:220],sep=' | ') for r in csv.reader(open('libros/dyce/figuras.tsv',encoding='utf-8'),delimiter='\t') if r[0].isdigit() and A<=int(r[0])<=B]"`
  (reemplazar A y B). Usar la leyenda; **no abrir las imágenes**. Las de confianza "media" o sin figura pueden
  estar mal asociadas: mencionarlas solo si la página/leyenda lo confirma.

## Estructura del archivo `fichas/<libro>_<BLOQUE>_<slug>.md`

```markdown
# <BLOQUE> — <título> [<libro> pA-B]
Temas del temario cubiertos: U1.3, U1.4 …

## U1.3 Cavidad bucal
### <subtema del temario>
- dato condensado [dyce p118]
- **Especies**: perro … ; caballo … ; bovino … ; cerdo … [dyce p119]

## U1.4 Faringe
…

## Figuras útiles
- `libros/dyce/figuras/fig_03-05.jpg` (p120) — qué muestra, para qué tema (U1.3)

## Dudas / huecos
- lo que el temario pide para estos temas y el bloque NO trae (para buscarlo en otro libro/bloque)
- texto OCR ilegible que importe
```
