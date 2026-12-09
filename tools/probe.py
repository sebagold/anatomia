"""Inspección rápida de un PDF: páginas, TOC, si tiene capa de texto, imágenes por página."""
import sys, pymupdf

path = sys.argv[1]
d = pymupdf.open(path)
print("archivo:", path)
print("paginas:", d.page_count, "| metadata:", d.metadata.get("title"), d.metadata.get("producer"))
toc = d.get_toc()
print("entradas TOC:", len(toc))
for lvl, title, pg in toc[:80]:
    print("  " * (lvl - 1) + f"- {title} (p{pg})")
n = d.page_count
sample = sorted(set([0, 5, 20, 50, 100, n // 4, n // 2, 3 * n // 4, n - 10]))
for i in sample:
    if i >= n:
        continue
    p = d[i]
    t = p.get_text()
    imgs = p.get_images(full=True)
    print(f"\n--- p{i+1}: {len(t)} chars, {len(imgs)} imgs, size={p.rect.width:.0f}x{p.rect.height:.0f}")
    for im in imgs[:3]:
        print("    img", im[2], "x", im[3], im[5])
    print(t[:400].replace("\n", " | "))
