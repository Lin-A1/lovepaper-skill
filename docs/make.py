"""重做 README 里的图。数据全部来自 scripts/sample_chat.py，人物虚构。另外要装 pillow。

  python docs/make.py 临时文件夹 [--keep-hero]      # 不重做开花的动图，快很多
"""
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent; tmp = Path(sys.argv[1]).resolve(); tmp.mkdir(parents=True, exist_ok=True); sys.path.insert(0, str(ROOT / 'scripts'))
from browser import shoot
from chat import clock, load
from cover import SANS, SERIF, Year, flower

import pymupdf

run = lambda *c: subprocess.run([sys.executable, *map(str, c)], check=True, stdout=subprocess.DEVNULL)
pool = ThreadPoolExecutor(4); D = ROOT / 'docs'; K = ROOT / 'scripts'
SHOW = [('恋人', '小满,阿树', '花', '「到家没」与「在路上」', '2026，我们都在说些什么', 'flower'), ('时差', '南星,十七', '星轨', '你那边几点', '隔着七个小时，聊了一整年', 'trail'),
        ('妈妈', '小禾,妈妈', '群山', '吃饭没', '妈妈问了一年，我答了一年', 'mountain'), ('老友', '阿周,胖达', '唱片', '你人呢', '老朋友的年度精选', 'vinyl')]


def cover(x):
    who, names, style, title, sub, f = x; run(K / 'sample_chat.py', tmp / who, '--who', who)
    run(K / 'cover.py', '--chat', tmp / who / '聊天.json', '--year', 2026, '--names', names, '--style', style, '--title', title, '--sub', sub, '--out', tmp / f'{f}.png')
    Image.open(tmp / f'{f}.png').convert('RGB').resize((1050, 1485), Image.LANCZOS).save(D / f'{f}.webp', quality=86, method=6)


list(pool.map(cover, SHOW))

# 示例论文，装上封面
L = tmp / '恋人'; run(K / 'stats.py', '--chat', L / '聊天.json', '--voices', L / '语音.json', '--year', 2026, '--out', L / 'stats.json', '--names', '小满,阿树'); run(ROOT / 'examples/demo_paper.py', K, L / 'stats.json', L / 'p.html')
run(K / 'cover.py', '--chat', L / '聊天.json', '--year', 2026, '--names', '小满,阿树', '--title', SHOW[0][3], '--sub', SHOW[0][4], '--out', L / 'c.pdf'); run(K / 'render.py', L / 'p.html', L / 'p.pdf', '--cover', L / 'c.pdf')
d = pymupdf.open(L / 'p.pdf'); d.set_metadata({'title': '「到家没」与「在路上」（示例，人物与数据均为虚构）'}); d.subset_fonts(); d.save(ROOT / 'examples/demo.pdf', garbage=4, deflate=True)
for n in (0, 3, 4):
    d[n].get_pixmap(dpi=170).save(tmp / f'in{n}.png')

# 开花的动图
y = Year(load(L / '聊天.json'), clock(8), 2026); FRAMES = 54; until = lambda t: sum(y.day[:t + 1])


def frame(k):
    e = k / (FRAMES - 1); t = (1 - (1 - e) ** 1.6) * (y.last + 16); art = flower(y, lambda day: max(0, min(1, (t - day) / 16)) ** .6)[0].replace('<rect width="2100" height="2970"', '<rect x="-2060" width="4200" height="2970"')
    day = min(int(t), y.last); date = y.first.fromordinal(y.first.toordinal() + day)
    say = lambda x, z, s, size, fill, w=400, fam=SERIF, sp=0: f'<text x="{x}" y="{z}" font-size="{size}" fill="{fill}" font-weight="{w}" font-family=\'{fam}\' letter-spacing="{sp}">{s}</text>'
    words = [say(-1690, 1010, '你们的聊天记录，', 196, '#fff4ec', 900), say(-1690, 1270, '登上期刊封面了。', 196, '#fff4ec', 900), say(-1682, 1440, '封面由每一次聊天画成，翻开是一篇真的论文。', 66, '#e3bfd0'), say(-1682, 1545, '第一作者是 AI，你们是共同二作。', 66, '#e3bfd0'),
             say(-1682, 1890, f'{date.month} 月 {date.day} 日', 72, '#ff8fb0', 700), say(-1230, 1890, f'第 {until(day):,} 条', 72, '#fff4ec', 700)]
    (tmp / f'f{k}.html').write_text(f'<!doctype html><meta charset="utf-8"><style>*{{margin:0}}svg{{display:block;width:100vw;height:100vh}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="-1964 330 4000 2000">{art}{"".join(words)}</svg>', 'utf-8')
    shoot(tmp / f'f{k}.html', tmp / f'f{k}.png', (1400, 700), 1); return Image.open(tmp / f'f{k}.png').convert('RGB')


if '--keep-hero' not in sys.argv:
    reel = list(pool.map(frame, range(FRAMES))); reel.insert(0, reel[-1])   # 先亮出整朵花，不播放动画的地方也好看
    reel[0].save(D / 'hero.webp', save_all=True, append_images=reel[1:], duration=[1500] + [70] * (FRAMES - 1) + [6000], loop=0, quality=80, method=4)

# 摊开的杂志
(tmp / 'open.html').write_text('''<!doctype html><meta charset="utf-8"><style>*{margin:0;box-sizing:border-box}body{width:1600px;height:940px;background:radial-gradient(1100px 700px at 62% 40%,#fff9f3,#f1e2da 70%,#e6d2cc);position:relative;overflow:hidden}
.book{position:absolute;left:470px;top:70px;width:1080px;height:764px;transform:rotate(2deg);box-shadow:0 50px 90px rgba(70,30,45,.28),0 10px 24px rgba(70,30,45,.16)}.book div{position:absolute;top:0;width:540px;height:764px;background-size:cover}
.l{left:0;background:linear-gradient(90deg,transparent 80%,rgba(60,30,40,.20)),url(in3.png)}.r{left:540px;background:linear-gradient(270deg,transparent 84%,rgba(60,30,40,.24)),url(in4.png)}
.c{position:absolute;left:64px;top:118px;width:500px;transform:rotate(-7deg);box-shadow:0 46px 80px rgba(40,10,40,.45),0 10px 22px rgba(40,10,40,.3)}</style><div class="book"><div class="l"></div><div class="r"></div></div><img class="c" src="flower.png">''', 'utf-8')
shoot(tmp / 'open.html', tmp / 'open.png', (1600, 940), 1); Image.open(tmp / 'open.png').convert('RGB').save(D / 'open.webp', quality=88, method=6)
