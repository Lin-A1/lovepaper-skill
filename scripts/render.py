"""HTML 转 PDF，再把每页存成图，并指出版面问题。要装 pymupdf 和一个 Chrome / Chromium / Edge。

  python render.py 论文.html 论文.pdf [--cover 封面.pdf] [--pages 页面图/] [--sheet 1 2 3 --sheet-out 拼图.png]

--cover 把 cover.py 画的封面装订在最前面。封面不占页码，下面报告和 --sheet 里的页码都从封面后第一页算起，封面是 0。
"""
import argparse
import os
import re
import sys
from pathlib import Path

import pymupdf

from browser import shoot

p = argparse.ArgumentParser()
p.add_argument('html'); p.add_argument('pdf'); p.add_argument('--cover'); p.add_argument('--pages'); p.add_argument('--sheet', nargs='*', type=int); p.add_argument('--sheet-out', default='sheet.png')
a = p.parse_args()
for f in filter(None, (a.html, a.cover)):
    if not os.path.exists(f):
        sys.exit(f'没有找到 {f}，先把它生成出来')
shoot(a.html, a.pdf)
if a.cover:
    with pymupdf.open(a.cover) as book, pymupdf.open(a.pdf) as inside:   # 先关上再写，Windows 才让覆盖
        assert len(book) == 1, '封面应当只有一页'
        book.insert_pdf(inside); whole = book.tobytes(garbage=3, deflate=True)
    Path(a.pdf).write_bytes(whole)
skip = 1 if a.cover else 0
d = pymupdf.open(a.pdf); print('共', len(d) - skip, '页' + ('，另有封面' if skip else ''))
for i, page in enumerate(d, 1 - skip):
    if i == 0:
        if a.pages:
            Path(a.pages).mkdir(parents=True, exist_ok=True); page.get_pixmap(dpi=110).save(str(Path(a.pages) / '00.png'))
        continue
    H = page.rect.height; blocks = [b for b in page.get_text('blocks') if H * .085 < b[1] < H * .94]
    low = max([b[3] for b in blocks] + [r['rect'].y1 for r in page.get_drawings() if r['rect'].y1 < H * .945 and r.get('fill') != (1.0, 1.0, 1.0)] + [r['bbox'][3] for r in page.get_image_info()], default=0)
    first = re.sub(r'\s+', ' ', min(blocks, key=lambda b: b[1])[4]) if blocks else ''; warn = []
    if low < H * .15:
        warn.append('几乎是空页，上一页多半溢出了一点')
    elif low < H * .62 and i < len(d) - skip:
        warn.append('下面空了一大块')
    if re.match(r'图 \d+　?', first) and i > 1:
        warn.append('图的标题单独落到了这一页')
    print(f'{i:>3}  内容到 {low / H * 297:.0f} mm  {"；".join(warn)}')
    if a.pages:
        Path(a.pages).mkdir(parents=True, exist_ok=True); page.get_pixmap(dpi=110).save(str(Path(a.pages) / f'{i:02}.png'))
a.sheet = [n for n in a.sheet or [] if 1 - skip <= n <= len(d) - skip]
if a.sheet:
    w, h = d[0].rect.width, d[0].rect.height; s = pymupdf.open(); q = s.new_page(width=w * len(a.sheet), height=h)
    for k, n in enumerate(a.sheet):
        q.show_pdf_page(pymupdf.Rect(k * w, 0, (k + 1) * w, h), d, n - 1 + skip)
    q.get_pixmap(dpi=110).save(a.sheet_out); print('拼图', a.sheet_out)
