"""
Extrae figuras y las asocia a su leyenda ("Figura 12-3 ..." / "Fig. 15-50 ...").
Requiere haber corrido antes tools/ocr.py (usa ocr_tsv/ para ubicar las leyendas).

Uso:
    python -I tools/figuras.py <pdf> <slug> --modo embedded   # Dyce: imágenes color incrustadas
    python -I tools/figuras.py <pdf> <slug> --modo crop       # Getty: recorta del escaneo
    [--pages 100-120]

Salida en libros/<slug>/:
    figuras/<fig>.jpg      p.ej. fig_12-03.jpg (o p0425_img2.jpg si no tiene leyenda)
    figuras.tsv            pagina, archivo, figura, leyenda
"""
import argparse, csv, os, re, sys
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "libros"))
OCR_DPI = 300
CAP_RE = re.compile(r"^\s*(Figura|Fig\.?|FIG\.?|Figs?\.)\s*(\d{1,2})\s*[-–.]\s*(\d{1,3})", re.I)
CAP_NOSEP_RE = re.compile(r"^\s*(Figura|Fig\.?|FIG\.?)\s*(\d{2,4})\b", re.I)  # OCR perdió el guion: "Figura 124"
LAST_CHAPTER = [None]


def parse_caption(line):
    m = CAP_RE.match(line)
    if m:
        LAST_CHAPTER[0] = m.group(2)
        return f"{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = CAP_NOSEP_RE.match(line)
    if m:
        d, ch = m.group(2), LAST_CHAPTER[0]
        if ch and d.startswith(ch) and len(d) > len(ch):
            return f"{int(ch):02d}-{int(d[len(ch):]):02d}"
        return f"{int(d[:-1] if len(d) <= 3 else d[:2]):02d}-{int(d[-1] if len(d) <= 3 else d[2:]):02d}"
    return None

csv.field_size_limit(10**7)


def load_blocks(tsv):
    """Devuelve bloques [{bbox:(x0,y0,x1,y1) en pts, words:int, text:str}] a partir del TSV de Tesseract."""
    blocks = {}
    with open(tsv, encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))[1:]
    k = 72 / OCR_DPI
    lines = {}
    for r in rows:
        if len(r) < 12:
            continue
        lvl, b = r[0], int(r[2])
        x, y, w, h = (int(v) * k for v in r[6:10])
        if lvl == "2":
            blocks[b] = {"bbox": (x, y, x + w, y + h), "words": 0, "lines": []}
        elif lvl == "5" and r[11].strip() and b in blocks:
            blocks[b]["words"] += 1
            key = (b, r[3], r[4])
            lines.setdefault(key, []).append(r[11])
    for (b, _, _), ws in lines.items():
        blocks[b]["lines"].append(" ".join(ws))
    out = []
    for b in blocks.values():
        b["text"] = "\n".join(b["lines"])
        out.append(b)
    return out


def captions_in(blocks):
    caps = []
    for b in blocks:
        ls = b["lines"]
        for i, l in enumerate(ls):
            fig = parse_caption(l)
            if fig:
                txt = " ".join(ls[i:])
                caps.append({"fig": fig, "text": re.sub(r"\s+", " ", txt)[:700], "bbox": b["bbox"]})
                break
    return caps


def dist(a, b):
    dx = max(0, max(a[0], b[0]) - min(a[2], b[2]))
    dy = max(0, max(a[1], b[1]) - min(a[3], b[3]))
    return (dx * dx + dy * dy) ** 0.5


def hoverlap(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0]))


def crop_region(cap, blocks, page_rect):
    """Getty: zona de figura = desde el último bloque de texto denso arriba de la leyenda hasta la leyenda."""
    cx0, cy0, cx1, cy1 = cap["bbox"]
    dense = [b for b in blocks if b["words"] >= 12 and not CAP_RE.match(b["lines"][0] if b["lines"] else "")]
    above = [b for b in dense if b["bbox"][3] <= cy0 + 2 and hoverlap(b["bbox"], cap["bbox"]) > 20]
    top = max([b["bbox"][3] for b in above], default=page_rect.y0 + 20)
    # ancho: unión de bloques no densos en la franja vertical, que se solapen con la leyenda
    band = [b for b in blocks if b["bbox"][1] >= top - 2 and b["bbox"][3] <= cy0 + 2
            and b not in dense and hoverlap(b["bbox"], cap["bbox"]) > 0]
    x0 = min([cx0] + [b["bbox"][0] for b in band]); x1 = max([cx1] + [b["bbox"][2] for b in band])
    r = pymupdf.Rect(x0 - 4, top + 2, x1 + 4, cy1 + 4) & page_rect
    return r if r.height > 60 and r.width > 60 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("slug")
    ap.add_argument("--modo", choices=["embedded", "crop"], required=True)
    ap.add_argument("--pages", default="")
    ap.add_argument("--min", type=int, default=200, help="lado mínimo (px) de imagen incrustada")
    a = ap.parse_args()

    doc = pymupdf.open(a.pdf)
    out = os.path.join(ROOT, a.slug)
    fdir = os.path.join(out, "figuras"); os.makedirs(fdir, exist_ok=True)
    if a.pages:
        lo, _, hi = a.pages.partition("-"); pages = range(int(lo), int(hi or lo) + 1)
    else:
        pages = range(1, doc.page_count + 1)

    rows, used = [], set()
    for pno in pages:
        tsv = os.path.join(out, "ocr_tsv", f"p{pno:04d}.tsv")
        if not os.path.exists(tsv):
            continue
        page = doc[pno - 1]
        blocks = load_blocks(tsv)
        caps = captions_in(blocks)

        if a.modo == "embedded":
            k = 0
            for im in page.get_images(full=True):
                xref, w, h, cs = im[0], im[2], im[3], im[5]
                if cs != "DeviceRGB" or min(w, h) < a.min:
                    continue
                rects = page.get_image_rects(xref)
                if not rects:
                    continue
                k += 1
                rect = rects[0]
                # las leyendas suelen ir debajo; al costado es posible; arriba casi nunca
                def score(c):
                    cb = c["bbox"]
                    pen = 0 if cb[1] >= rect.y1 - 10 else (300 if cb[3] <= rect.y0 + 5 else 60)
                    return dist(cb, rect) + pen
                cap = min(caps, key=score, default=None)
                sc = score(cap) if cap else 999
                if sc > 150:
                    cap = None
                conf = "alta" if sc <= 40 else ("media" if sc <= 150 else "")
                base = f"fig_{cap['fig']}" if cap else f"p{pno:04d}_img{k}"
                name, n = base + ".jpg", 2
                while name in used:
                    name = f"{base}_{n}.jpg"; n += 1
                used.add(name)
                pix = pymupdf.Pixmap(doc, xref)
                if pix.n - pix.alpha >= 4:
                    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                pix.save(os.path.join(fdir, name), jpg_quality=82)
                rows.append([pno, name, cap["fig"] if cap else "", conf, cap["text"] if cap else ""])
        else:
            for cap in caps:
                r = crop_region(cap, blocks, page.rect)
                if r is None:
                    continue
                name, n = f"fig_{cap['fig']}.jpg", 2
                while name in used:
                    name = f"fig_{cap['fig']}_{n}.jpg"; n += 1
                used.add(name)
                page.get_pixmap(dpi=170, clip=r, colorspace=pymupdf.csGRAY).save(
                    os.path.join(fdir, name), jpg_quality=80)
                rows.append([pno, name, cap["fig"], "media", cap["text"]])
        if pno % 100 == 0:
            print(f"{a.slug}: p{pno} — {len(rows)} figuras", flush=True)

    with open(os.path.join(out, "figuras.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["pagina_pdf", "archivo", "figura", "confianza", "leyenda"])
        w.writerows(rows)
    sin = sum(1 for r in rows if not r[2])
    print(f"{a.slug}: {len(rows)} figuras ({sin} sin leyenda detectada)")


if __name__ == "__main__":
    main()
