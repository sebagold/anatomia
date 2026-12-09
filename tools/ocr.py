"""
OCR en paralelo de un PDF escaneado -> 1 archivo de texto por página.

Uso:
    python -I tools/ocr.py <pdf> <slug> [--pages 1-50] [--workers 18] [--dpi 300]

Salida en libros/<slug>/:
    paginas/p0001.txt   texto limpio (guiones de corte de línea unidos)
    ocr_tsv/p0001.tsv   cajas de palabras de Tesseract (para ubicar figuras/leyendas)
    ocr_log.tsv         página, segundos, confianza media, nº palabras

Reanudable: saltea páginas que ya tienen .txt (usar --force para rehacer).
"""
import argparse, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
TESS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSDATA = os.path.join(HERE, "tessdata")
ROOT = os.path.abspath(os.path.join(HERE, "..", "libros"))


def parse_range(s, n):
    if not s:
        return list(range(1, n + 1))
    out = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return [p for p in out if 1 <= p <= n]


def clean(text):
    text = text.replace("\f", "")
    text = re.sub(r"(\w)[-\u00ad]\n(\w)", r"\1\2", text)   # une palabras cortadas con guion
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def mean_conf(tsv_path):
    confs, words = [], 0
    with open(tsv_path, encoding="utf-8") as f:
        next(f, None)
        for line in f:
            c = line.rstrip("\n").split("\t")
            if len(c) == 12 and c[11].strip():
                words += 1
                try:
                    confs.append(float(c[10]))
                except ValueError:
                    pass
    return (sum(confs) / len(confs) if confs else 0.0), words


def work(pdf, out, pno, dpi):
    import pymupdf
    t0 = time.time()
    doc = pymupdf.open(pdf)
    pix = doc[pno - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    with tempfile.TemporaryDirectory() as td:
        img = os.path.join(td, "p.png")
        pix.save(img)
        base = os.path.join(td, "o")
        env = dict(os.environ, TESSDATA_PREFIX=TESSDATA, OMP_THREAD_LIMIT="1")
        subprocess.run([TESS, img, base, "-l", "spa", "--psm", "3", "txt", "tsv"],
                       env=env, check=True, capture_output=True)
        with open(base + ".txt", encoding="utf-8") as f:
            txt = clean(f.read())
        tsv_dst = os.path.join(out, "ocr_tsv", f"p{pno:04d}.tsv")
        os.replace(base + ".tsv", tsv_dst)
    with open(os.path.join(out, "paginas", f"p{pno:04d}.txt"), "w", encoding="utf-8") as f:
        f.write(txt)
    conf, words = mean_conf(tsv_dst)
    return pno, time.time() - t0, conf, words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("slug")
    ap.add_argument("--pages", default="")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 4) - 2))
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    import pymupdf
    n = pymupdf.open(a.pdf).page_count
    out = os.path.join(ROOT, a.slug)
    for d in ("paginas", "ocr_tsv"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    pages = [p for p in parse_range(a.pages, n)
             if a.force or not os.path.exists(os.path.join(out, "paginas", f"p{p:04d}.txt"))]
    print(f"{a.slug}: {len(pages)} páginas a procesar de {n}, {a.workers} procesos", flush=True)

    log = open(os.path.join(out, "ocr_log.tsv"), "a", encoding="utf-8")
    t0, done = time.time(), 0
    with ProcessPoolExecutor(a.workers) as ex:
        futs = [ex.submit(work, a.pdf, out, p, a.dpi) for p in pages]
        for fu in as_completed(futs):
            try:
                pno, secs, conf, words = fu.result()
                log.write(f"{pno}\t{secs:.1f}\t{conf:.1f}\t{words}\n"); log.flush()
            except Exception as e:
                print("ERROR:", e, file=sys.stderr, flush=True)
            done += 1
            if done % 50 == 0 or done == len(pages):
                el = time.time() - t0
                print(f"{a.slug}: {done}/{len(pages)}  {el/60:.1f} min  (~{el/done*(len(pages)-done)/60:.1f} min restantes)", flush=True)
    log.close()


if __name__ == "__main__":
    main()
