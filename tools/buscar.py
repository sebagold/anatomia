"""
Buscador sobre el texto OCR (sin tildes, sin mayúsculas). Devuelve las páginas más relevantes
con un fragmento, para leer SOLO esas páginas.

Uso:
    python -I tools/buscar.py "senos paranasales" equino [--libro dyce] [--top 15] [--ctx 120] [--todas]

- Cada argumento es un término (puede tener espacios = frase).
- Por defecto exige que la página contenga TODOS los términos; --todas lo desactiva (OR).
- Ranking = suma de apariciones (las frases pesan doble).
"""
import argparse, os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "libros"))


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s)


def load_pages_meta(slug):
    meta = {}
    p = os.path.join(ROOT, slug, "pages.tsv")
    if os.path.exists(p):
        for line in list(open(p, encoding="utf-8"))[1:]:
            c = line.rstrip("\n").split("\t")
            meta[int(c[0])] = (c[1], c[2])
    return meta


ap = argparse.ArgumentParser()
ap.add_argument("terminos", nargs="+")
ap.add_argument("--libro", default="")
ap.add_argument("--top", type=int, default=15)
ap.add_argument("--ctx", type=int, default=110)
ap.add_argument("--todas", action="store_true", help="OR en vez de AND")
a = ap.parse_args()

terms = [norm(t) for t in a.terminos]
libros = [a.libro] if a.libro else sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d, "paginas")))
results = []
for slug in libros:
    pdir = os.path.join(ROOT, slug, "paginas")
    pmeta = load_pages_meta(slug)
    for fn in os.listdir(pdir):
        txt = norm(open(os.path.join(pdir, fn), encoding="utf-8").read())
        counts = [txt.count(t) for t in terms]
        if (not a.todas and not all(counts)) or not any(counts):
            continue
        score = sum(c * (2 if " " in t else 1) for c, t in zip(counts, terms))
        best = max((t for t, c in zip(terms, counts) if c), key=len)
        i = txt.find(best)
        snip = txt[max(0, i - a.ctx // 2): i + a.ctx].strip()
        pno = int(fn[1:5])
        printed, head = pmeta.get(pno, ("", ""))
        results.append((score, slug, pno, printed, head, counts, snip))

results.sort(key=lambda r: (-r[0], r[1], r[2]))
print(f"{len(results)} páginas coinciden; mostrando {min(a.top, len(results))}")
for score, slug, pno, printed, head, counts, snip in results[: a.top]:
    print(f"[{slug} p{pno:04d}] impresa={printed or '?'} | {head[:50]} | hits={counts}")
    print(f"    …{snip}…")
