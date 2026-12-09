"""Junta las secciones 'Dudas / huecos' de las fichas en fichas/_huecos_<libro>.md"""
import glob, os, re, sys

libro = sys.argv[1] if len(sys.argv) > 1 else "dyce"
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fichas")
out = [f"# Huecos reportados por las fichas de {libro}\n"]
for f in sorted(glob.glob(os.path.join(d, f"{libro}_*.md"))):
    t = open(f, encoding="utf-8").read()
    m = re.search(r"^## Dudas[^\n]*\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    out.append(f"\n## {os.path.basename(f)}\n" + (m.group(1).strip() if m else "(sin sección)") + "\n")
p = os.path.join(d, f"_huecos_{libro}.md")
open(p, "w", encoding="utf-8").write("".join(out))
print(p, len("".join(out).split()), "palabras")
