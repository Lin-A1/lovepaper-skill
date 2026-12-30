"""HTML 转 PDF，再把每页存成图，并指出版面问题。要装 pymupdf 和一个 Chrome / Chromium / Edge。

  python render.py 论文.html 论文.pdf [--pages 页面图/] [--sheet 1 2 3 --sheet-out 拼图.png]
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding='utf-8', errors='replace')  # Windows 默认编码打不出部分字符

p = argparse.ArgumentParser()
p.add_argument('html'); p.add_argument('pdf'); p.add_argument('--pages'); p.add_argument('--sheet', nargs='*', type=int); p.add_argument('--sheet-out', default='sheet.png')
a = p.parse_args()
if not os.path.exists(a.html):
    sys.exit(f'没有找到 {a.html}，先生成论文的网页文件')
WIN = [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']
exe = os.environ.get('CHROME') or next(filter(None, map(shutil.which, ('chromium', 'chromium-browser', 'google-chrome', 'chrome', 'msedge'))), None) or next((w for w in WIN if os.path.exists(w)), None)
if not exe:
    sys.exit('没找到浏览器，请用环境变量 CHROME 指定路径')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    subprocess.run([exe, '--headless', '--no-first-run', '--disable-gpu', f'--user-data-dir={tmp}', '--no-pdf-header-footer', f'--print-to-pdf={Path(a.pdf).resolve()}', Path(a.html).resolve().as_uri()],
                   check=True, timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
d = pymupdf.open(a.pdf); print('共', len(d), '页')
for i, page in enumerate(d, 1):
    H = page.rect.height; blocks = [b for b in page.get_text('blocks') if H * .085 < b[1] < H * .94]
    low = max([b[3] for b in blocks] + [r['rect'].y1 for r in page.get_drawings() if r['rect'].y1 < H * .945 and r.get('fill') != (1.0, 1.0, 1.0)] + [r['bbox'][3] for r in page.get_image_info()], default=0)
    first = re.sub(r'\s+', ' ', min(blocks, key=lambda b: b[1])[4]) if blocks else ''; warn = []
    if low < H * .15:
        warn.append('几乎是空页，上一页多半溢出了一点')
    elif low < H * .62 and i < len(d):
        warn.append('下面空了一大块')
    if re.match(r'图 \d+　?', first) and i > 1:
        warn.append('图的标题单独落到了这一页')
    print(f'{i:>3}  内容到 {low / H * 297:.0f} mm  {"；".join(warn)}')
    if a.pages:
        Path(a.pages).mkdir(parents=True, exist_ok=True); page.get_pixmap(dpi=110).save(str(Path(a.pages) / f'{i:02}.png'))
a.sheet = [n for n in a.sheet or [] if 1 <= n <= len(d)]
if a.sheet:
    w, h = d[0].rect.width, d[0].rect.height; s = pymupdf.open(); q = s.new_page(width=w * len(a.sheet), height=h)
    for k, n in enumerate(a.sheet):
        q.show_pdf_page(pymupdf.Rect(k * w, 0, (k + 1) * w, h), d, n - 1)
    q.get_pixmap(dpi=110).save(a.sheet_out); print('拼图', a.sheet_out)
