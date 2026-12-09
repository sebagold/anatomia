"""
Después del OCR: arma libros/<slug>/pages.tsv y meta.json.

pages.tsv: pagina_pdf, pagina_impresa, encabezado (título corriente del libro: capítulo/parte),
           palabras, confianza_ocr
meta.json: offset más frecuente (pagina_pdf - pagina_impresa) para convertir citas del índice impreso.

Uso: python -I tools/indexar.py <slug>
"""
import collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "libros"))
slug = sys.argv[1]
out = os.path.join(ROOT, slug)

conf = {}
logp = os.path.join(out, "ocr_log.tsv")
if os.path.exists(logp):
    for line in open(logp, encoding="utf-8"):
        c = line.split("\t")
        if len(c) >= 4:
            conf[int(c[0])] = (c[2], c[3].strip())

NUM_START = re.compile(r"^\s*(\d{1,4})\s+(.{3,80})$")
NUM_END = re.compile(r"^(.{3,80}?)\s+(\d{1,4})\s*$")

CAP_RE = re.compile(r"^(?:\d{1,4}\s+)?(?:[Cc]ap[ií]tulo|CAP[ÍI]TULO)\s*(\d{1,2})\s*[:.\-]?\s*([A-ZÁÉÍÓÚÑ].*)")
CAP_ONLY_RE = re.compile(r"^(?:[Cc]ap[ií]tulo|CAP[ÍI]TULO)\s*(\d{1,2})\s*$")
HEADING_RE =re.compile(r"^[A-ZÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ0-9 ,;:()\-/y]{5,70}$")

rows, offsets = [], collections.Counter()
cap_actual, toc = "", []   # toc: (pno, nivel, texto)
files = sorted(f for f in os.listdir(os.path.join(out, "paginas")) if f.endswith(".txt"))
RUIDO = re.compile(r"Fotocopiar sin autori|Editorial El Manual Moderno", re.I)

for fn in files:
    pno = int(fn[1:5])
    fp = os.path.join(out, "paginas", fn)
    raw = open(fp, encoding="utf-8").read().splitlines()
    limpio = [l for l in raw if not RUIDO.search(l)]
    if len(limpio) != len(raw):  # quitar marca de agua repetida
        open(fp, "w", encoding="utf-8").write("\n".join(limpio).strip() + "\n")
    lines = [l.strip() for l in limpio if l.strip()]
    for i, l in enumerate(lines[:6]):
        num, titulo = None, ""
        m = CAP_RE.match(l)
        if m and m.group(2).strip():
            num, titulo = int(m.group(1)), m.group(2)
        else:
            m = CAP_ONLY_RE.match(l)  # "Capítulo 11" y el título en la línea siguiente
            if m:
                num = int(m.group(1))
                sig = lines[i + 1] if i + 1 < len(lines) else ""
                titulo = sig if re.match(r"^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]", sig) else ""
        if num is None:
            continue
        titulo = re.sub(r"[\s—\-]+\d{0,4}$", "", titulo.strip(" ,.:—")).strip(" ,.:—")
        nuevo = f"Capítulo {num}: {titulo}"
        if not cap_actual.startswith(f"Capítulo {num}:"):
            cap_actual = nuevo
            toc.append((pno, 1, nuevo))
        elif titulo and cap_actual.endswith(": "):  # completar título si antes faltaba
            old = cap_actual
            cap_actual = nuevo
            toc[:] = [(p, lv, nuevo if (lv == 1 and t == old) else t) for p, lv, t in toc]
        break
    for l in lines[1:]:
        if HEADING_RE.match(l) and sum(ch.isalpha() for ch in l) >= 6 and not CAP_RE.match(l):
            toc.append((pno, 2, l.title() if l.isupper() else l))
    printed, header = "", ""
    for l in [x for x in lines[:3] if not CAP_ONLY_RE.match(x)][:2]:
        m = NUM_START.match(l) or NUM_END.match(l)
        if m:
            a, b = m.groups()
            num, head = (a, b) if a.isdigit() else (b, a)
            if 0 < int(num) <= pno + 5:
                printed, header = int(num), head.strip()
                offsets[pno - printed] += 1
                break
    c = conf.get(pno, ("", ""))
    rows.append([pno, printed, cap_actual, header, c[1], c[0]])

off = offsets.most_common(3)
with open(os.path.join(out, "pages.tsv"), "w", encoding="utf-8") as f:
    f.write("pagina_pdf\tpagina_impresa\tcapitulo\tencabezado\tpalabras\tconfianza_ocr\n")
    for r in rows:
        f.write("\t".join(map(str, r)) + "\n")

# toc.md: capítulos con rango de páginas y subtítulos detectados (MAYÚSCULAS) con su página
caps = [(p, t) for p, lvl, t in toc if lvl == 1]

cap_file = os.path.join(out, "capitulos.tsv")  # tabla manual de capítulos (tiene prioridad)
if os.path.exists(cap_file):
    caps = []
    for line in list(open(cap_file, encoding="utf-8"))[1:]:
        p, _, t = line.rstrip("\n").partition("\t")
        if p.strip().isdigit():
            caps.append((int(p), t.strip()))
    for i, (p, t) in enumerate(caps):
        fin = caps[i + 1][0] - 1 if i + 1 < len(caps) else 10**6
        for r in rows:
            if p <= r[0] <= fin:
                r[2] = t
    with open(os.path.join(out, "pages.tsv"), "w", encoding="utf-8") as f:
        f.write("pagina_pdf\tpagina_impresa\tcapitulo\tencabezado\tpalabras\tconfianza_ocr\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
elif "--por-encabezado" in sys.argv:
    # Libros sin "Capítulo N" en el encabezado (Getty): la sección es el título corriente temático
    # ("Miología de los equinos"), ignorando los encabezados de parte ("Equinos", "General"...).
    import difflib
    STOP = {"general", "equinos", "rumiantes", "capitulo", "porcinos", "carnivoros", "aves"}
    caps, cur, prev_parte = [], "", ""
    for r in rows:
        h = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúñÑ ]", "", str(r[3])).strip()
        key = re.sub(r"\s+", " ", h.lower())
        if not key or len(key) < 5:
            continue
        if key.split()[0] in STOP and len(key.split()) <= 2:
            prev_parte = h
            continue
        if cur and difflib.SequenceMatcher(None, key, cur).ratio() > 0.8:
            continue
        cur = key
        caps.append((max(1, r[0] - 1), h))
    for i, (p, t) in enumerate(caps):  # escribir la sección en pages.tsv
        fin = caps[i + 1][0] - 1 if i + 1 < len(caps) else 10**6
        for r in rows:
            if p <= r[0] <= fin:
                r[2] = t
    with open(os.path.join(out, "pages.tsv"), "w", encoding="utf-8") as f:
        f.write("pagina_pdf\tpagina_impresa\tcapitulo\tencabezado\tpalabras\tconfianza_ocr\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
last = rows[-1][0] if rows else 0
with open(os.path.join(out, "toc.md"), "w", encoding="utf-8") as f:
    f.write(f"# Índice automático de {slug}\n\nPáginas = páginas del PDF (= archivo paginas/pNNNN.txt). "
            "Subtítulos detectados por OCR (pueden tener algún error o faltar alguno).\n\n")
    for i, (p, t) in enumerate(caps):
        fin = caps[i + 1][0] - 1 if i + 1 < len(caps) else last
        f.write(f"\n## {t} — p{p}-{fin}\n")
        for q, lvl, h in toc:
            if lvl == 2 and p <= q <= fin:
                f.write(f"- p{q} {h}\n")
    pre = [(q, h) for q, lvl, h in toc if lvl == 2 and (not caps or q < caps[0][0])]
    if pre:
        f.write("\n## (antes del primer capítulo)\n" + "".join(f"- p{q} {h}\n" for q, h in pre))

meta_p = os.path.join(out, "meta.json")
meta = json.load(open(meta_p, encoding="utf-8")) if os.path.exists(meta_p) else {}
meta.update({"slug": slug, "paginas_ocr": len(rows),
             "offset_pdf_menos_impresa": off[0][0] if off else None,
             "offsets_frecuentes": off,
             "nota": "pagina_pdf = pagina_impresa + offset (puede variar en láminas/secciones sin numerar; ver pages.tsv)"})
json.dump(meta, open(meta_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(meta, ensure_ascii=False))
