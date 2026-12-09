"""
Junta, de todas las fichas, solo la sección de un tema del temario (+ figuras de ese tema).

Uso:
    python -I tools/seccion.py U3.2              # imprime en pantalla
    python -I tools/seccion.py U3.2 --out x.md   # guarda en archivo
    python -I tools/seccion.py U1 --stats        # tamaño por ficha para toda la unidad 1

Reconoce encabezados "## U3.2 ..." (y también "## U3.2/U3.3 ..."). Las figuras se toman de la
sección "## Figuras útiles" cuando la línea menciona el ID.
"""
import argparse, glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
FICHAS = os.path.abspath(os.path.join(HERE, "..", "fichas"))

ap = argparse.ArgumentParser()
ap.add_argument("tema", help="p.ej. U3.2 o U3 (toda la unidad)")
ap.add_argument("--out")
ap.add_argument("--stats", action="store_true")
a = ap.parse_args()

tema = a.tema.upper()
pat_id = re.compile(rf"\b{re.escape(tema)}(?:\.\d+)?\b" if "." not in tema else rf"\b{re.escape(tema)}\b")

partes, stats = [], []
for f in sorted(glob.glob(os.path.join(FICHAS, "*.md"))):
    nombre = os.path.basename(f)
    if nombre.startswith("_") or nombre == "FORMATO.md":
        continue
    texto = open(f, encoding="utf-8").read()
    bloques = re.split(r"(?m)^(?=## )", texto)
    sel, figs = [], []
    for b in bloques:
        titulo = b.splitlines()[0] if b.strip() else ""
        if titulo.startswith("## ") and pat_id.search(titulo):
            sel.append(b.rstrip())
        elif titulo.lower().startswith("## figuras"):
            figs += [l for l in b.splitlines()[1:] if pat_id.search(l)]
    if sel or figs:
        cuerpo = "\n\n".join(sel)
        if figs:
            cuerpo += "\n\n### Figuras (de esta ficha)\n" + "\n".join(figs)
        partes.append(f"\n\n<!-- ===== {nombre} ===== -->\n{cuerpo}")
        stats.append((nombre, len(cuerpo.split())))

if a.stats:
    for n, w in stats:
        print(f"{w:6d} palabras  {n}")
    print(f"{sum(w for _, w in stats):6d} palabras  TOTAL ({tema})")
else:
    salida = f"# Material de fichas para {tema}\n" + "".join(partes) + "\n"
    if a.out:
        open(a.out, "w", encoding="utf-8").write(salida)
        print(a.out, len(salida.split()), "palabras")
    else:
        print(salida)
