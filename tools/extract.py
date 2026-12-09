"""
Extrae un PDF a una estructura de archivos chica y navegable por una IA.

Uso:
    python -I tools/extract.py <pdf> <slug> [--img-min 150] [--no-img]

Genera en libros/<slug>/:
    meta.json            info general (páginas, offset de numeración, etc.)
    toc.md               índice (marcadores del PDF) con rango de páginas
    paginas/p0001.txt    texto de cada página (1 archivo por página del PDF)
    img/p0001_1.jpg      imágenes de la página (filtradas por tamaño mínimo)
    img_index.tsv        página -> imágenes + ancho/alto + leyenda detectada
    pages.tsv            página -> nº de caracteres, nº imágenes, 1ra línea

La idea: nunca leer el PDF entero. Se busca con grep sobre paginas/ y se leen
solo las páginas necesarias.
"""
import argparse, json, os, re, sys
import pymupdf

ap = argparse.ArgumentParser()
ap.add_argument("pdf")
ap.add_argument("slug")
ap.add_argument("--root", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "libros"))
ap.add_argument("--img-min", type=int, default=150, help="lado mínimo en px para guardar una imagen")
ap.add_argument("--no-img", action="store_true")
ap.add_argument("--render-dpi", type=int, default=0,
                help="si >0, además renderiza cada página completa a PNG (útil si las figuras son vectoriales)")
args = ap.parse_args()

out = os.path.abspath(os.path.join(args.root, args.slug))
os.makedirs(os.path.join(out, "paginas"), exist_ok=True)
if not args.no_img:
    os.makedirs(os.path.join(out, "img"), exist_ok=True)
if args.render_dpi:
    os.makedirs(os.path.join(out, "render"), exist_ok=True)

doc = pymupdf.open(args.pdf)
N = doc.page_count

CAPTION_RE = re.compile(r"^\s*(Fig(ura)?\.?|FIGURA|Figura|Lámina|Tabla|Cuadro)\s*[\dIVXL]+[\-\.\d]*", re.I)

pages_rows, img_rows = [], []
for i in range(N):
    p = doc[i]
    text = p.get_text("text", sort=True)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    with open(os.path.join(out, "paginas", f"p{i+1:04d}.txt"), "w", encoding="utf-8") as f:
        f.write(text + "\n")

    captions = [l.strip() for l in text.splitlines() if CAPTION_RE.match(l)]
    n_img = 0
    if not args.no_img:
        for k, im in enumerate(p.get_images(full=True), 1):
            xref, w, h = im[0], im[2], im[3]
            if min(w, h) < args.img_min:
                continue
            try:
                pix = pymupdf.Pixmap(doc, xref)
                if pix.n - pix.alpha >= 4:  # CMYK -> RGB
                    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                name = f"p{i+1:04d}_{k}.jpg"
                pix.save(os.path.join(out, "img", name), jpg_quality=80)
                n_img += 1
                img_rows.append([i + 1, name, w, h, " / ".join(captions)[:300]])
            except Exception as e:
                print(f"  p{i+1} img {k}: {e}", file=sys.stderr)
    if args.render_dpi:
        p.get_pixmap(dpi=args.render_dpi).save(os.path.join(out, "render", f"p{i+1:04d}.png"))

    first = next((l.strip() for l in text.splitlines() if len(l.strip()) > 3), "")
    pages_rows.append([i + 1, len(text), n_img, first[:100]])
    if (i + 1) % 100 == 0:
        print(f"{args.slug}: {i+1}/{N}", flush=True)

with open(os.path.join(out, "pages.tsv"), "w", encoding="utf-8") as f:
    f.write("pagina_pdf\tchars\timgs\tprimera_linea\n")
    for r in pages_rows:
        f.write("\t".join(map(str, r)) + "\n")
if img_rows:
    with open(os.path.join(out, "img_index.tsv"), "w", encoding="utf-8") as f:
        f.write("pagina_pdf\tarchivo\tw\th\tleyendas_en_pagina\n")
        for r in img_rows:
            f.write("\t".join(map(str, r)) + "\n")

toc = doc.get_toc()
with open(os.path.join(out, "toc.md"), "w", encoding="utf-8") as f:
    f.write(f"# Índice de {args.slug} (páginas = páginas del PDF)\n\n")
    for j, (lvl, title, pg) in enumerate(toc):
        nxt = next((t[2] for t in toc[j + 1:] if t[0] <= lvl), N + 1)
        f.write("  " * (lvl - 1) + f"- {title.strip()} — p{pg}-{max(pg, nxt - 1)}\n")

empty = sum(1 for r in pages_rows if r[1] < 50)
meta = {"pdf": os.path.basename(args.pdf), "slug": args.slug, "paginas": N,
        "toc_entradas": len(toc), "paginas_sin_texto": empty, "imagenes_guardadas": len(img_rows)}
with open(os.path.join(out, "meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print(json.dumps(meta, ensure_ascii=False))
