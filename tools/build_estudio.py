"""Empaqueta los resúmenes para la app de estudio (estudio/index.html, sin servidor).

Genera:
  estudio/data.js     window.DATA  = temas (markdown), preguntas, figuras
  estudio/pages.js    window.PAGES = texto OCR de las páginas citadas (se carga al abrir una fuente)
  estudio/figuras/    copia de las figuras citadas (la carpeta estudio/ queda autocontenida)

Uso: python -I tools/build_estudio.py
"""
import collections, json, os, re, shutil, unicodedata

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
            num = c[2].strip() if len(c) > 2 else ""
            m = re.match(r"0*(\d+)-0*(\d+)$", num)
            idx[(b, name)] = {"page": int(c[0]), "cap": cap, "num": f"{m.group(1)}-{m.group(2)}" if m else "",
                              "conf": c[3].strip() if len(c) > 3 else ""}
    return idx


def printed_pages():
    """Página impresa de cada página del PDF. El número detectado por OCR a veces falta o está mal leído:
    se toma la diferencia (PDF - impresa) más común del tramo, se descartan valores raros y los huecos
    heredan la diferencia de la última página confiable (las láminas sin numerar corren la diferencia)."""
    pp = {}
    for b in BOOKS:
        rows = [(int(c[0]), c[1].strip()) for c in load_tsv(os.path.join(ROOT, "libros", b, "pages.tsv"))]
        det = {p: p - int(n) for p, n in rows if n.isdigit()}
        common = collections.Counter(det.values())
        good = {}
        for p, off in det.items():
            if common[off] < 5:
                continue  # número mal leído (diferencia que casi no se repite)
            near = [det[q] for q in range(p - 12, p + 13) if q in det and q != p and common[det[q]] >= 5]
            if near and off not in near:
                continue  # no coincide con ningún vecino
            good[p] = off
        if not good:
            continue
        first = min(good)
        last_off = None
        for p, _ in sorted(rows):
            if p in good:
                last_off = good[p]
            if p < first or last_off is None:
                continue
            n = p - last_off
            if n >= 1:
                pp[(b, p)] = str(n)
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


FIGMENTION = re.compile(r"\b[Ff]ig(?:ura)?s?\.?\s*(\d{1,2})-(\d{1,2})((?:/\d{1,2})*)")
NARROW = 3      # una cita "puntual" abarca hasta 3 páginas
PER_LINE = 3    # máximo de figuras por renglón


def cite_spans(line):
    """[(book, [(desde, hasta)], texto_cita)] de las citas del renglón."""
    out = []
    for m in CITE.finditer(line):
        book, groups = None, {}
        for tok in re.finditer(r"(dyce|getty)|p\.?\s?(\d+)(?:\s*[-–]\s*p?(\d+))?", m.group(1)):
            if tok.group(1):
                book = tok.group(1)
            elif book and tok.group(2):
                a = int(tok.group(2)); z = int(tok.group(3)) if tok.group(3) else a
                if z < a:
                    z = int(str(a)[: len(str(a)) - len(str(z))] + str(z))
                groups.setdefault(book, []).append((a, z))
        for b, rngs in groups.items():
            out.append((b, rngs, m.group(1)))
    return out


STOP = set("""entre desde hasta sobre parte partes donde cuando tiene tienen forma formas lado lados vista vistas
figura figuras izquierdo izquierda derecho derecha craneal caudal dorsal ventral medial lateral rostral proximal
distal perro perra perros gato gatos caballo yegua caballos bovino bovinos vaca vacuno rumiante rumiantes cerdo cerda
cerdos ovino oveja cabra caprino equino canino porcino especie especies animal animales general principal
principales mayor menor grande grandes pequeño pequeña externo externa interno interna superficie superficial
profundo profunda region regiones porcion porciones segun tambien algunos algunas mismo misma otros otras
izquierdos derechos esquema esquematica diagrama seccion corte transversal sagital nivel""".split())


def _stems(text):
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return {w[:6] for w in re.findall(r"[a-z]{5,}", t) if w not in STOP}


def add_inline_figs(md, figs):
    """Agrega [[figs:...]] al final de cada renglón con las figuras que nombra o de las páginas que cita.
    Las figuras que entran por página citada solo se aceptan si su leyenda comparte un término con el renglón."""
    by_page, by_num = {}, {}
    for (b, n), f in figs.items():
        if not f["num"] or f["conf"] not in ("alta", "media"):
            continue
        by_page.setdefault((b, f["page"]), []).append(n)
        by_num.setdefault((b, f["num"]), []).append(n)
    shown, out, sec, started = set(), [], "", False
    for line in md.split("\n"):
        h = re.match(r"^(#{1,6})\s+(.*)", line)
        if h:
            if len(h.group(1)) == 2:
                started = True
                sec = h.group(2).lower()
            out.append(line)
            continue
        if (not started or not line.strip() or sec.startswith(("figuras", "preguntas", "ideas"))
                or re.match(r"^\s*\|?\s*:?-{2,}", line)):
            out.append(line)
            continue
        spans = cite_spans(line)
        books = [b for b, _, _ in spans] or ["dyce"]
        cand = []
        # a) figuras nombradas ("fig. 3-37", "figura 28-11/12")
        for m in FIGMENTION.finditer(line):
            pre = line[: m.start()]
            bk = None
            if pre.rfind("[") > pre.rfind("]"):
                mb = re.findall(r"(dyce|getty)", pre[pre.rfind("["):])
                bk = mb[-1] if mb else None
            nums = [m.group(2)] + [x for x in m.group(3).split("/") if x]
            order = [bk] if bk else books + [x for x in ("dyce", "getty") if x not in books]
            for b in order:
                hit = False
                for n2 in nums:
                    for nm in sorted(by_num.get((b, f"{int(m.group(1))}-{int(n2)}"), [])):
                        cand.append((b, nm)); hit = True
                if hit:
                    break
        # b) figuras de las páginas citadas puntualmente
        for b, rngs, _ in spans:
            if sum(z - a + 1 for a, z in rngs) > NARROW:
                continue
            ls = _stems(CITE.sub("", line))
            for a, z in rngs:
                for pg in range(a, z + 1):
                    for nm in sorted(by_page.get((b, pg), [])):
                        if ls & _stems(figs[(b, nm)]["cap"]):
                            cand.append((b, nm))
        keys = []
        for b, nm in cand:
            k = f"{b}/{nm}"
            if k in shown or k in keys:
                continue
            keys.append(k)
            if len(keys) >= PER_LINE:
                break
        if keys:
            shown.update(keys)
            tok = "[[figs:" + ",".join(keys) + "]]"
            r = line.rstrip()
            if r.lstrip().startswith("|") and r.endswith("|"):
                line = r[:-1].rstrip() + " " + tok + " |"
            else:
                line = r + " " + tok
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
        md2 = add_inline_figs(resolve_figs(md, figs, used), figs)
        for grp in re.findall(r"\[\[figs:([^\]]+)\]\]", md2):
            for kk in grp.split(","):
                b, n = kk.split("/", 1)
                used.add((b, n))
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
        path = os.path.join(ROOT, "libros", b, "paginas_limpias", f"p{p:04d}.txt")
        if not os.path.exists(path):
            path = os.path.join(ROOT, "libros", b, "paginas", f"p{p:04d}.txt")
        if os.path.exists(path):
            pages[f"{b}:{p}"] = {"t": open(path, encoding="utf-8").read().strip(), "imp": pp.get((b, p), "")}

    printed = {b: {str(p): n for (bb, p), n in pp.items() if bb == b} for b in BOOKS}
    data = {"units": UNITS, "books": BOOKS, "topics": topics, "figs": fig_out, "pp": printed}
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
