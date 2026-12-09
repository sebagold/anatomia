"""Reacomoda el texto OCR de las páginas: une líneas cortadas en párrafos, junta palabras partidas
y separa encabezado, leyendas y notas. Sin IA: reglas + un vocabulario armado con los dos libros.

Lee   libros/<libro>/paginas/pNNNN.txt          (no se modifica)
Escribe libros/<libro>/paginas_limpias/pNNNN.txt

Uso:
  python -I tools/limpiar_ocr.py                 # ambos libros, todas las páginas
  python -I tools/limpiar_ocr.py dyce --pages 140-142 --print
"""
import argparse, collections, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BOOKS = ["dyce", "getty"]
WORD = re.compile(r"[a-záéíóúüñ]+", re.I)
LOWER0 = re.compile(r"^[a-záéíóúüñ]")
CAPTION = re.compile(r"^(fig(ura)?s?\.?\s*\d|cuadro\s+\d|tabla\s+\d)", re.I)
LEGEND = re.compile(r"^(\d{1,2}|[A-Z])[,.]\s+\S")           # "1, borde cortado..." / "A, Cara visceral"
BULLET = re.compile(r"^\s*([•·▪■●\-–—*]|\d{1,2}[.)])\s+")
TERMINAL = re.compile(r"[.:;!?)\]»”\"]$")
SHORT_PREP = {"y", "o", "e", "u", "ni", "a", "de", "en", "la", "el", "los", "las", "con", "por", "del", "al"}


def build_vocab():
    cnt = collections.Counter()
    for b in BOOKS:
        d = os.path.join(ROOT, "libros", b, "paginas")
        for fn in os.listdir(d):
            with open(os.path.join(d, fn), encoding="utf-8") as f:
                cnt.update(w.lower() for w in WORD.findall(f.read()))
    return cnt


class Cleaner:
    def __init__(self, vocab):
        self.v = vocab

    def known(self, w, n=2):
        return self.v.get(w.lower(), 0) >= n

    # ---- unión de dos trozos de palabra
    def join_hyphen(self, a, b):
        """a termina en 'pala-' y b empieza con 'bra...'. Devuelve el texto unido."""
        m1 = re.search(r"([A-Za-záéíóúüñÁÉÍÓÚÑ]+)-$", a)
        m2 = re.match(r"([a-záéíóúüñ]+)", b)
        if m1 and m2:
            whole = m1.group(1) + m2.group(1)
            # palabra compuesta legítima (p. ej. "gastro-esofágico") se deja con guion si solo existe así
            if not self.known(whole, 1) and self.known(m1.group(1) + "-" + m2.group(1), 1):
                return a + b
            return a[:-1] + b
        return a + " " + b

    def join_lines(self, a, b):
        a = a.rstrip(); b = b.lstrip()
        if not a:
            return b
        if re.search(r"[A-Za-záéíóúüñ]-$", a) and LOWER0.match(b):
            return self.join_hyphen(a, b)
        # guion leído como punto: "tie." + "ne" -> "tiene" (solo si la palabra unida existe)
        m1 = re.search(r"(?:^|\s)([a-záéíóúüñ]{1,12})\.$", a)
        m2 = re.match(r"([a-záéíóúüñ]{1,14})\b", b)
        if m1 and m2:
            frag, rest = m1.group(1), m2.group(1)
            if self.dotjoin(frag, rest):
                return a[: -len(frag) - 1] + frag + rest + b[len(rest):]
        return a + " " + b

    def dotjoin(self, frag, rest):
        whole = frag + rest
        return self.known(whole, 3) and (not self.known(frag, 30) or not self.known(rest, 10))

    def hyphen_ok(self, a, b):
        m1 = re.search(r"([A-Za-záéíóúüñ]+)-$", a); m2 = re.match(r"([a-záéíóúüñ]+)", b)
        return bool(m1 and m2) and self.known(m1.group(1) + m2.group(1), 1)

    def fix_inline(self, s):
        # "pel- vis" dentro de una línea (no "pre- y post-")
        def rep(m):
            w1, w2 = m.group(1), m.group(2)
            if w2.lower() in SHORT_PREP:
                return m.group(0)
            if self.known(w1 + w2, 1):
                return w1 + w2
            return m.group(0)
        s = re.sub(r"([A-Za-záéíóúüñ]{2,})- ([a-záéíóúüñ]{2,})", rep, s)
        s = re.sub(r"\b([a-záéíóúüñ]{1,12})\. ([a-záéíóúüñ]{1,14})\b",
                   lambda m: m.group(1) + m.group(2) if self.dotjoin(m.group(1), m.group(2)) else m.group(0), s)
        s = re.sub(r"[ \t]{2,}", " ", s)
        return s.strip()

    # ---- página
    def clean(self, text):
        lines = [l.rstrip() for l in text.replace("\r", "").split("\n")]
        # bloques separados por líneas en blanco
        blocks, cur = [], []
        for l in lines:
            if l.strip():
                cur.append(l.strip())
            elif cur:
                blocks.append(cur); cur = []
        if cur:
            blocks.append(cur)
        if not blocks:
            return ""

        header = None
        first = blocks[0][0]
        if len(first) < 80 and (re.match(r"^\d{1,4}\s+\S", first) or re.search(r"\S\s+\d{1,4}$", first)):
            header = first
            blocks[0] = blocks[0][1:]
            # encabezado en dos renglones: 'Capítulo 35' + 'Título ... 775'
            nxt = blocks[0][0] if blocks[0] else (blocks[1][0] if len(blocks) > 1 else '')
            if re.match(r'^(Cap[ií]tulo|CAP[ÍI]TULO)\s*\d+$', first) and nxt and len(nxt) < 90 and re.search(r'\s\d{1,4}\s', ' ' + nxt[:90] + ' '):
                m = re.match(r'^(.{3,80}?\s\d{1,4})(?:\s+(.*))?$', nxt)
                if m and not blocks[0]:
                    blocks.pop(0)
                if m:
                    header = first + ' · ' + m.group(1)
                    tgt = blocks[0]
                    if m.group(2):
                        tgt[0] = m.group(2)
                    else:
                        tgt.pop(0)
                        if not tgt:
                            blocks.pop(0)
            if not blocks[0]:
                blocks.pop(0)

        # cada bloque -> lista de párrafos
        paras = []  # (kind, text)
        for blk in blocks:
            kind = self.kind(blk[0])
            lens = sorted(len(l) for l in blk)
            med = lens[len(lens) // 2]
            tabular = len(blk) >= 3 and ((med < 32 and kind == "body") or re.match(r'^(Cuadro|Tabla)\s+\d', blk[0]))
            if tabular:
                paras.append(("table", "\n".join(self.fix_inline(l) for l in blk)))
                continue
            p = blk[0]
            for i in range(1, len(blk)):
                prev, nxt = blk[i - 1], blk[i]
                brk = False
                if BULLET.match(nxt) or CAPTION.match(nxt):
                    brk = True
                elif TERMINAL.search(prev) and len(prev) < 0.72 * max(med, 40) and not LOWER0.match(nxt):
                    brk = True  # línea corta que cierra un párrafo
                if brk:
                    paras.append((kind, self.fix_inline(p)))
                    kind = self.kind(nxt)
                    p = nxt
                else:
                    p = self.join_lines(p, nxt)
            paras.append((kind, self.fix_inline(p)))

        # descartar renglones que son solo rayas/símbolos
        paras = [(k, t) for k, t in paras if re.search(r"[A-Za-z0-9áéíóúñ]{2,}", t)]
        # 1) leyendas/epígrafes partidos: absorben la continuación inmediata
        i = 0
        while i < len(paras) - 1:
            k, t = paras[i]; k2, t2 = paras[i + 1]
            if k in ("caption", "legend") and ((k2 == "cont" and (not TERMINAL.search(t) or re.search(r"[;,]\s?\d{1,2},", t2))) or (k2 == "legend" and t.rstrip()[-1:] in ";,")):
                paras[i] = (k, self.join_lines(t, t2)); del paras[i + 1]; continue
            i += 1
        # 2) texto partido entre columnas, saltando epígrafes/leyendas/notas intercaladas
        i = 0
        while i < len(paras):
            k, t = paras[i]
            if k in ("body", "cont") and not TERMINAL.search(t):
                hy = bool(re.search(r"[A-Za-záéíóúüñ]-$", t))
                for j in range(i + 1, min(i + 6, len(paras))):
                    k2, t2 = paras[j]
                    if k2 in ("caption", "legend", "note"):
                        continue
                    if k2 == "cont" and (not hy or self.hyphen_ok(t, t2)):
                        paras[i] = (k, self.join_lines(t, t2)); del paras[j]
                    break
                if paras[i][1] != t:
                    continue
            i += 1
        out = paras

        res = []
        if header:
            res.append("[" + header + "]")
        for kind, txt in out:
            res.append(txt)
        return "\n\n".join(res).strip() + "\n"

    @staticmethod
    def kind(first_line):
        if CAPTION.match(first_line):
            return "caption"
        if first_line.startswith("*"):
            return "note"
        if LEGEND.match(first_line):
            return "legend"
        if LOWER0.match(first_line):
            return "cont"
        return "body"


def chapters(book):
    cap = {}
    with open(os.path.join(ROOT, 'libros', book, 'pages.tsv'), encoding='utf-8') as f:
        for line in f.read().splitlines()[1:]:
            c = line.split(chr(9))
            if len(c) > 2:
                m = re.search(r'(\d+)', c[2])
                if m:
                    cap[int(c[0])] = m.group(1)
    return cap


FIGREF = re.compile(r'\b((?:[Ff]iguras?|[Ff]igs?\.)\s?)(\d{2,4})\b(?!-)')


def fix_figrefs(txt, chap):
    """'figura 335' -> 'figura 3-35' cuando el número empieza con el capítulo de la página."""
    if not chap:
        return txt
    def rep(m):
        n = m.group(2)
        if n.startswith(chap) and 1 <= len(n) - len(chap) <= 2:
            return m.group(1) + chap + '-' + n[len(chap):]
        return m.group(0)
    return FIGREF.sub(rep, txt)


def parse_range(s):
    out = set()
    for part in s.split(","):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("libros", nargs="*", default=BOOKS)
    ap.add_argument("--pages")
    ap.add_argument("--print", action="store_true")
    a = ap.parse_args()
    c = Cleaner(build_vocab())
    sel = parse_range(a.pages) if a.pages else None
    for b in a.libros:
        src = os.path.join(ROOT, "libros", b, "paginas")
        dst = os.path.join(ROOT, "libros", b, "paginas_limpias")
        os.makedirs(dst, exist_ok=True)
        n = 0
        caps = chapters(b)
        for fn in sorted(os.listdir(src)):
            p = int(fn[1:5])
            if sel and p not in sel:
                continue
            with open(os.path.join(src, fn), encoding="utf-8") as f:
                txt = fix_figrefs(c.clean(f.read()), caps.get(p))
            with open(os.path.join(dst, fn), "w", encoding="utf-8", newline="\n") as f:
                f.write(txt)
            n += 1
            if a.print:
                sys.stdout.buffer.write(f"===== {b} p{p}\n{txt}\n".encode("utf-8"))
        print(f"{b}: {n} páginas -> {dst}".encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
