"""找到本机的浏览器，用它把网页印成 PDF 或存成图。"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding='utf-8', errors='replace')  # Windows 默认编码打不出部分字符

KNOWN = [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']


def shoot(page, out, size=None, scale=1):
    """page 是网页文件。out 以 .png 结尾就截图（要给 size），否则印成 PDF。"""
    exe = os.environ.get('CHROME') or next(filter(None, map(shutil.which, ('chromium', 'chromium-browser', 'google-chrome', 'chrome', 'msedge'))), None) or next((k for k in KNOWN if os.path.exists(k)), None)
    if not exe:
        sys.exit('没找到浏览器，请用环境变量 CHROME 指定路径')
    out = Path(out).resolve()
    how = [f'--screenshot={out}', f'--window-size={size[0]},{size[1]}', f'--force-device-scale-factor={scale}', '--hide-scrollbars'] if out.suffix == '.png' else ['--no-pdf-header-footer', f'--print-to-pdf={out}']
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        subprocess.run([exe, '--headless', '--no-first-run', '--disable-gpu', f'--user-data-dir={tmp}', *how, Path(page).resolve().as_uri()], check=True, timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
