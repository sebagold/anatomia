"""Genera resumenes/INDICE.md: tabla de temas + lista de puntos marcados con ⚠."""
import glob, os, re, sys
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resumenes")
UNI = {"U1": "Unidad I · Cabeza", "U2": "Unidad II · Tórax y cuello ventral",
       "U3": "Unidad III · Digestivo intraabdominal", "U4": "Unidad IV · Genitourinario y SNA"}
rows, huecos, uni = [], [], None
for f in sorted(glob.glob(os.path.join(base, "U*.md")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))[:2]]):
    name = os.path.basename(f)
    txt = open(f, encoding="utf-8").read()
    m = re.search(r"^#\s*(U\d\.\d)\s*[—-]\s*(.+)$", txt, re.M)
    tid, title = (m.group(1), m.group(2).strip()) if m else (name.split("_")[0], name)
    words = len(txt.split())
    warn = [l.strip() for l in txt.split("\n") if "⚠" in l]
    rows.append((tid, title, name, words, len(warn)))
    for w in warn:
        huecos.append((tid, re.sub(r"\s+", " ", w)[:220]))
out = ["# Índice de resúmenes — Anatomía II", "",
       "Cada resumen: ideas clave · desarrollo según el temario · tablas por especie · figuras · preguntas de repaso.",
       "`⚠` = el temario lo pide pero no está (o es dudoso) en las fuentes procesadas: completar con la cátedra.", ""]
for tid, title, name, words, nw in rows:
    u = tid.split(".")[0]
    if u != uni:
        uni = u; out += ["", f"## {UNI.get(u, u)}", "", "| Tema | Archivo | Palabras | ⚠ |", "|---|---|---|---|"]
    out.append(f"| **{tid}** {title} | [{name}]({name}) | {words:,} | {nw or ''} |".replace(",", "."))
total = sum(r[3] for r in rows)
out += ["", f"**Total:** {len(rows)} temas, {total:,} palabras.".replace(",", "."), "", "## Puntos ⚠ a completar", ""]
for tid, w in huecos:
    out.append(f"- **{tid}** — {w.lstrip('-*| ')}")
open(os.path.join(base, "INDICE.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(rows), "temas,", total, "palabras,", len(huecos), "puntos a completar")
