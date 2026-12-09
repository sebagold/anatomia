"""Empaqueta los resúmenes para la app de estudio (estudio/index.html, sin servidor).

Genera:
  estudio/data.js     window.DATA  = temas (markdown), preguntas, figuras
  estudio/pages.js    window.PAGES = texto OCR de las páginas citadas (se carga al abrir una fuente)
  estudio/figuras/    copia de las figuras citadas (la carpeta estudio/ queda autocontenida)

Uso: python -I tools/build_estudio.py
"""
import json, os, re, shutil

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
RES = os.path.join(ROOT, "resumenes")
OUT = os.path.join(ROOT, "estudio")
UNITS = {
    "U1": "Cabeza",
    "U2": "Tórax y cuello ventral",
    "U3": "Digestivo intraabdominal",
    "U4": "Genitourinario y SNA",
}
BOOKS = {"dyce": "Dyce · Anatomía Veterinaria 4ª ed.", "getty": "Getty · Anatomía de los animales domésticos T.1"}
MAX_RANGE = 20


def load_tsv(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f.read().split("\n")[1:]:
            c = line.split("\t")
            if len(c) >= 2 and c[0].strip():
                rows.append(c)
    return rows


def fig_index():
    idx = {}
    for b in BOOKS:
        for c in load_tsv(os.path.join(ROOT, "libros", b, "figuras.tsv")):
            name = c[1]
            cap = c[4].strip() if len(c) > 4 else ""
            cap = re.sub(r"(\w)- (\w)", r"\1\2", cap)  # une cortes "pel- vis"
            idx[(b, name)] = {"page": int(c[0]), "cap": cap}
    return idx


def printed_pages():
    pp = {}
    for b in BOOKS:
        for c in load_tsv(os.path.join(ROOT, "libros", b, "pages.tsv")):
            pp[(b, int(c[0]))] = c[1].strip()
    return pp


FIG_FULL = re.compile(r"`?libros/(dyce|getty)/figuras/(fig_[\w\-]+\.jpg)`?")
FIG_BARE = re.compile(r"`(fig_[\w\-]+\.jpg)`")
CITE = re.compile(r"\[((?:dyce|getty)\b[^\]]*)\]")


def resolve_figs(md, figs, used):
    """Reemplaza rutas de figuras por tokens [[fig:libro/archivo]]."""
    out = []
    for line in md.split("\n"):
        last_book = None

        def full(m):
            nonlocal last_book
            b, n = m.group(1), m.group(2)
            last_book = b
            if (b, n) in figs:
                used.add((b, n))
                return f"[[fig:{b}/{n}]]"
            return m.group(0)

        line = FIG_FULL.sub(full, line)

        def bare(m):
            n = m.group(1)
            order = [last_book] if last_book else []
            order += [b for b in BOOKS if b not in order]
            for b in order:
                if (b, n) in figs:
                    used.add((b, n))
                    return f"[[fig:{b}/{n}]]"
            return m.group(0)

        line = FIG_BARE.sub(bare, line)
        out.append(line)
    return "\n".join(out)


def cited_pages(md):
    pages = set()
    for m in CITE.finditer(md):
        book = None
        for tok in re.finditer(r"(dyce|getty)|p\.?\s?(\d+)(?:\s*[-–]\s*p?(\d+))?", m.group(1)):
            if tok.group(1):
                book = tok.group(1)
            elif book and tok.group(2):
                a = int(tok.group(2))
                z = int(tok.group(3)) if tok.group(3) else a
                if z < a:  # p1019-21 -> p1019-1021
                    z = int(str(a)[: len(str(a)) - len(str(z))] + str(z))
                if z - a > MAX_RANGE:
                    z = a
                for p in range(a, z + 1):
                    pages.add((book, p))
    return pages


def parse_questions(md):
    m = re.search(r"^##\s*Preguntas[^\n]*\n(.*?)(?=^##\s|\Z)", md, re.M | re.S)
    if not m:
        return []
    qs, cur = [], None
    for line in m.group(1).split("\n"):
        q = re.match(r"^\s*\d+\.\s*\*\*(.+?)\*\*\s*(.*)$", line)
        if q:
            if cur:
                qs.append(cur)
            cur = {"q": q.group(1).strip(), "a": q.group(2).strip()}
        elif cur and line.strip():
            cur["a"] = (cur["a"] + "\n" + line.strip()).strip()
    if cur:
        qs.append(cur)
    return qs


def parse_ideas(md):
    m = re.search(r"^##\s*Ideas clave[^\n]*\n(.*?)(?=^##\s|^---|\Z)", md, re.M | re.S)
    if not m:
        return []
    return [re.sub(r"^\s*(\d+\.|[-*])\s*", "", l).strip()
            for l in m.group(1).split("\n") if re.match(r"^\s*(\d+\.|[-*])\s+", l)]


def main():
    figs = fig_index()
    pp = printed_pages()
    files = sorted(
        [f for f in os.listdir(RES) if re.match(r"U\d\.\d+_.+\.md$", f)],
        key=lambda f: [int(x) for x in re.findall(r"\d+", f)[:2]],
    )
    topics, used, all_pages = [], set(), set()
    for f in files:
        md = open(os.path.join(RES, f), encoding="utf-8").read()
        h = re.search(r"^#\s*(U\d\.\d+)\s*[—-]\s*(.+)$", md, re.M)
        tid, title = (h.group(1), h.group(2).strip()) if h else (f.split("_")[0], f)
        all_pages |= cited_pages(md)
        md2 = resolve_figs(md, figs, used)
        topic_figs = list(dict.fromkeys(re.findall(r"\[\[fig:([^\]]+)\]\]", md2)))
        topics.append({
            "id": tid, "unit": tid.split(".")[0], "title": title, "file": f,
            "md": md2, "words": len(md.split()), "warn": md.count("⚠"),
            "ideas": parse_ideas(md), "questions": parse_questions(md), "figs": topic_figs,
        })

    # figuras: copiar las usadas
    fig_out = {}
    for b, n in sorted(used):
        dst_dir = os.path.join(OUT, "figuras", b)
        os.makedirs(dst_dir, exist_ok=True)
        src = os.path.join(ROOT, "libros", b, "figuras", n)
        dst = os.path.join(dst_dir, n)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            try:  # re-encodar más liviano (máx. 1600 px)
                from PIL import Image
                im = Image.open(src)
                im.thumbnail((1600, 1600))
                if im.mode not in ("RGB", "L"):
                    im = im.convert("RGB")
                im.save(dst, "JPEG", quality=82, optimize=True, progressive=True)
            except ImportError:
                shutil.copy2(src, dst)
        info = figs[(b, n)]
        fig_out[f"{b}/{n}"] = {"src": f"figuras/{b}/{n}", "book": b, "page": info["page"], "cap": info["cap"]}
        all_pages.add((b, info["page"]))

    # páginas citadas (texto OCR)
    pages = {}
    for b, p in sorted(all_pages):
        path = os.path.join(ROOT, "libros", b, "paginas", f"p{p:04d}.txt")
        if os.path.exists(path):
            pages[f"{b}:{p}"] = {"t": open(path, encoding="utf-8").read().strip(), "imp": pp.get((b, p), "")}

    data = {"units": UNITS, "books": BOOKS, "topics": topics, "figs": fig_out}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "data.js"), "w", encoding="utf-8") as fh:
        fh.write("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")
    with open(os.path.join(OUT, "pages.js"), "w", encoding="utf-8") as fh:
        fh.write("window.PAGES = " + json.dumps(pages, ensure_ascii=False) + ";\n")

    nq = sum(len(t["questions"]) for t in topics)
    size = sum(os.path.getsize(os.path.join(OUT, "figuras", k)) for k in [v["src"][8:] for v in fig_out.values()])
    print(f"{len(topics)} temas | {nq} preguntas | {len(fig_out)} figuras ({size/1e6:.1f} MB) | {len(pages)} páginas fuente"
          .encode("ascii", "replace").decode())
    for t in topics:
        if not t["questions"]:
            print("  sin preguntas:", t["id"])


if __name__ == "__main__":
    main()
