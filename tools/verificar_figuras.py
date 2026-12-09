"""
Verifica que las figuras citadas en fichas/ y resumenes/ existan.
Si una ruta no existe pero hay una variante (fig_12-04_2.jpg) o la figura está en el otro libro, lo sugiere.

Uso: python -I tools/verificar_figuras.py [--fix]
  --fix: reemplaza en los .md las rutas inexistentes cuando hay UNA sola variante obvia.
"""
import glob, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REF = re.compile(r"libros/(dyce|getty)/figuras/([\w\-]+\.jpg)")
fix = "--fix" in sys.argv

existentes = {lib: set(os.listdir(os.path.join(ROOT, "libros", lib, "figuras")))
              for lib in ("dyce", "getty") if os.path.isdir(os.path.join(ROOT, "libros", lib, "figuras"))}
tot = malas = arregladas = 0
for f in sorted(glob.glob(os.path.join(ROOT, "fichas", "*.md")) + glob.glob(os.path.join(ROOT, "resumenes", "*.md"))):
    txt = open(f, encoding="utf-8").read()
    nuevo = txt
    faltan = []
    for lib, name in sorted(set(REF.findall(txt))):
        tot += 1
        if name in existentes.get(lib, ()):
            continue
        base = name[:-4]
        m = re.fullmatch(r"fig_(\d+)-(\d+)(_\d+)?", base)
        norm = f"fig_{int(m.group(1)):02d}-{int(m.group(2)):02d}{m.group(3) or ''}" if m else base
        variantes = sorted(n for n in existentes.get(lib, ())
                           if n == norm + ".jpg" or n.startswith(norm + "_") or n.startswith(base + "_"))
        otro = "getty" if lib == "dyce" else "dyce"
        en_otro = name in existentes.get(otro, ())
        malas += 1
        if fix and len(variantes) >= 1:
            nuevo = nuevo.replace(f"libros/{lib}/figuras/{name}", f"libros/{lib}/figuras/{variantes[0]}")
            arregladas += 1
        else:
            faltan.append(f"{lib}/{name}" + (f"  (variantes: {', '.join(variantes[:3])})" if variantes else "")
                          + ("  (existe en " + otro + ")" if en_otro else ""))
    if nuevo != txt:
        open(f, "w", encoding="utf-8").write(nuevo)
    if faltan:
        print(f"\n{os.path.basename(f)}: {len(faltan)} sin archivo")
        for x in faltan:
            print("   ", x)
print(f"\nTotal referencias: {tot} | sin archivo exacto: {malas} | arregladas con variante: {arregladas}")
