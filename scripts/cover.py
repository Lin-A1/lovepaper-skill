"""用聊天数据画一张期刊封面。画面里的每一笔都来自真实的时间和条数，没有贴图。

  python cover.py --chat 聊天.json --year 2026 --names 小满,阿树 --style 花 --title "「到家没」与「在路上」" --out 封面.pdf
  python render.py 论文.html 论文.pdf --cover 封面.pdf        # 把封面装订到论文前面

四种画法（--style）：
  花    一次聊天是一根花蕊，从一月顺时针转到十二月，越长聊得越多，颜色是当时的天色
  星轨  一圈是一天二十四小时，越靠外越接近年底，一道弧是一次聊天。适合有时差的两个人
  群山  一重山是一个月，由远到近，山峰是话最多的几天。适合家人
  唱片  一整年刻成一圈圈沟槽，一圈是一周，起伏是说话的多少。适合老朋友

输出 .pdf 用来装订，.png 用来分享。只在本机画，不联网。
"""
import argparse
import collections as co
import datetime as dt
import html
import math
import sys

from chat import clock, load
from browser import shoot
from paperkit import LOVE, MAST, PAPER

W, H = 2100, 2970
SERIF = '"Noto Serif CJK SC","Noto Serif SC","Source Han Serif SC","Songti SC","STZhongsong","SimSun",serif'
SANS = '"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif'
esc = html.escape
polar = lambda cx, cy, r, a: (cx + r * math.cos(a), cy + r * math.sin(a))


def mix(a, b, t):
    p, q = (([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in (a, b))
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(p, q))


def ramp(stops, t):
    """stops: [(位置, 颜色), ...]，按位置插值。"""
    for (p, a), (q, b) in zip(stops, stops[1:]):
        if t <= q:
            return mix(a, b, max(0, (t - p) / (q - p)))
    return stops[-1][1]


def smooth(v, s):
    """高斯平滑，让山峰和沟槽不扎手。"""
    k = [math.exp(-(i / s) ** 2 / 2) for i in range(-int(3 * s) - 1, int(3 * s) + 2)]; m = len(k) // 2
    return [sum(v[min(max(i + j - m, 0), len(v) - 1)] * c for j, c in enumerate(k)) / sum(k) for i in range(len(v))]


SKY = [(0, '#6a5cff'), (5, '#8f7bff'), (7, '#ffb08a'), (12, '#ffe08a'), (17, '#ff9a6b'), (19, '#ff5f8f'), (22, '#b06cff'), (24, '#6a5cff')]


class Year:
    def __init__(self, rows, at, year):
        dated = [(d, r) for d, r in ((at(r.t), r) for r in rows) if d.year == year]; talk = [(d, r) for d, r in dated if r.kind != 'system']
        assert talk, f'没有 {year} 年的记录'
        self.year, self.first = year, dt.date(year, 1, 1); self.n = (dt.date(year + 1, 1, 1) - self.first).days
        self.total = len(dated); self.day = [0] * self.n; self.hour = [0] * 24; self.week = [[0] * 168 for _ in range(53)]; self.chats = []
        prev = None
        for d, r in talk:
            i = (d.date() - self.first).days; self.day[i] += 1; self.hour[d.hour] += 1; self.week[(i + self.first.weekday()) // 7][d.weekday() * 24 + d.hour] += 1
            if prev is None or r.t - prev >= 3600:
                self.chats.append(dict(day=i, hour=d.hour + d.minute / 60, n=0, me=r.me))
            self.chats[-1]['n'] += 1; prev = r.t
        ns = sorted(c['n'] for c in self.chats); self.big = ns[int(len(ns) * .97)]
        self.last = max(i for i, v in enumerate(self.day) if v); self.peak = max(range(24), key=lambda h: self.hour[h]); self.days = sum(1 for v in self.day if v); self.opened = sum(not c['me'] for c in self.chats) / len(self.chats)


# ---------- 四种画法，各返回 (背景与画面, 说明, 配色) ----------
def flower(y, grown=lambda day: 1):
    """grown(第几天) 返回 0 到 1，做开花动画时用，平时都是 1。"""
    cx, cy = 1050, 1330; o = ['<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="1050" cy="1330" r="1750"><stop offset="0" stop-color="#5a1c4a"/><stop offset=".38" stop-color="#2a1030"/><stop offset="1" stop-color="#0c0714"/></radialGradient>'
                              '<radialGradient id="c"><stop offset="0" stop-color="#ffd9a8" stop-opacity=".55"/><stop offset=".5" stop-color="#ff6f9f" stop-opacity=".18"/><stop offset="1" stop-color="#ff6f9f" stop-opacity="0"/></radialGradient></defs>',
                              f'<rect width="{W}" height="{H}" fill="url(#g)"/><circle cx="{cx}" cy="{cy}" r="620" fill="url(#c)"/><g style="mix-blend-mode:screen" fill="none" stroke-linecap="round">']
    for c in sorted(y.chats, key=lambda c: -c['n']):
        a = -math.pi / 2 + 2 * math.pi * (c['day'] + c['hour'] / 24) / y.n; s = min(c['n'] / y.big, 1); r = 330 + 600 * s ** .75; w = grown(c['day']); col = ramp(SKY, c['hour'])
        if w <= 0:
            continue
        r = 175 + (r - 175) * w; p, q, e = polar(cx, cy, 175, a - .1), polar(cx, cy, r * .62, a - .04), polar(cx, cy, r, a + .3 * r / 930); d = f'M{p[0]:.0f} {p[1]:.0f}Q{q[0]:.0f} {q[1]:.0f} {e[0]:.0f} {e[1]:.0f}'
        o += [f'<path d="{d}" stroke="{col}" stroke-width="13" opacity=".09"/>', f'<path d="{d}" stroke="{col}" stroke-width="{2 + 1.6 * s:.1f}" opacity=".85"/>',
              f'<circle cx="{e[0]:.0f}" cy="{e[1]:.0f}" r="{12 + 22 * s:.0f}" fill="{col}" opacity=".16"/>', f'<circle cx="{e[0]:.0f}" cy="{e[1]:.0f}" r="{4 + 8 * s:.1f}" fill="{mix(col, "#ffffff", .45)}"/>']
    top = max(y.day)   # 花心：一天一粒，照向日葵的排法，越大说得越多
    for i, v in enumerate(y.day):
        if v and grown(i) > 0:
            p = polar(cx, cy, 9.4 * math.sqrt(i + .5), i * math.pi * (3 - math.sqrt(5))); o.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{2 + 6 * math.sqrt(v / top):.1f}" fill="{ramp([(0, "#fff3d6"), (.5, "#ffc27a"), (1, "#ff7d9c")], i / y.n)}"/>')
    return ''.join(o) + '</g>', f'一根花蕊是一次聊天，从一月顺时针转到十二月；越长聊得越多，颜色是当时的天色。花心一粒是一天。', dict(fg='#fff4ec', soft='#e3bfd0', accent='#ff8fb0')


def trail(y):
    cx, cy = 1050, 1220; o = ['<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050a1c"/><stop offset=".45" stop-color="#0d2148"/><stop offset=".68" stop-color="#2b5078"/><stop offset=".8" stop-color="#d98a6a"/><stop offset=".86" stop-color="#f6c48e"/></linearGradient></defs>',
                              f'<rect width="{W}" height="{H}" fill="url(#g)"/><g style="mix-blend-mode:screen" fill="none" stroke-linecap="round">']
    for c in y.chats:
        s = min(c['n'] / y.big, 1); r = 60 + 1500 * (c['day'] / y.n) ** .86; a = -math.pi / 2 + 2 * math.pi * c['hour'] / 24; b = a + math.radians(7 + 46 * s ** .7); p, q = polar(cx, cy, r, a), polar(cx, cy, r, b)
        col = mix('#ffd8a0' if c['me'] else '#9fd0ff', '#ffffff', .35 * s); d = f'M{p[0]:.0f} {p[1]:.0f}A{r:.0f} {r:.0f} 0 0 1 {q[0]:.0f} {q[1]:.0f}'
        o += [f'<path d="{d}" stroke="{col}" stroke-width="12" opacity=".07"/>', f'<path d="{d}" stroke="{col}" stroke-width="{2 + 3 * s:.1f}" opacity="{.45 + .55 * s:.2f}"/>']
    o.append('</g>')
    o.append(f'<linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050a1c" stop-opacity=".86"/><stop offset=".7" stop-color="#050a1c" stop-opacity=".62"/><stop offset="1" stop-color="#050a1c" stop-opacity="0"/></linearGradient><rect width="{W}" height="760" fill="url(#d)"/>')
    v = smooth(y.day[:y.last + 1], 5); top = max(v)
    for k, (base, amp, col) in enumerate(((2330, 330, '#1c2f4e'), (2440, 260, '#070d1d'))):
        w = v if k == 0 else v[::-1]; o.append(f'<path d="M0 {H}L' + ' '.join(f'{W * i / (len(w) - 1):.0f} {base - amp * u / top:.0f}' for i, u in enumerate(w)) + f'L{W} {H}Z" fill="{col}"/>')
    return ''.join(o), '一道弧是一次聊天。角度是钟点，正上方是零点；越靠外越接近年底，越长聊得越久。暖色由{A}先开口，冷色由{B}先开口。', dict(fg='#f7f3ea', soft='#b9c8de', accent='#ffcf96')


def mountain(y):
    o = ['<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7e4cf"/><stop offset=".3" stop-color="#fbd0b0"/><stop offset=".55" stop-color="#f6a98f"/></linearGradient>']; body = []
    mean = sum(h * v for h, v in enumerate(y.hour)) / sum(y.hour) + .5; v = smooth([float(x) for x in y.day[:y.last + 1]], 1.5); v += [v[-1]] * (y.n - len(v)); top = max(v); start = [(dt.date(y.year, m, 1) - y.first).days for m in range(1, 13)]; start += [max(y.last + 1, start[-1] + 1)]
    fine = lambda x: v[min(int(x), y.n - 1)] + (v[min(int(x) + 1, y.n - 1)] - v[min(int(x), y.n - 1)]) * (x - int(x))
    for m in range(12):
        t = m / 11; col = ramp([(0, '#f2b7a2'), (.35, '#d9788a'), (.7, '#7d3f6d'), (1, '#24163a')], t); base = 1240 + 1060 * t ** 1.05; amp = 300 + 240 * t; lo, hi = start[m], start[m + 1]
        pts = [(W * i / 160, base - amp * fine(max(0, min(y.n - 1, lo + (hi - lo) * i / 160))) / top) for i in range(161)]; pts = list(zip([p[0] for p in pts], smooth([p[1] for p in pts], 2.2)))
        o.append(f'<linearGradient id="m{m}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{base - amp:.0f}" y2="{base + 150:.0f}"><stop offset="0" stop-color="{col}"/><stop offset="1" stop-color="{mix(col, "#fbd3bd", .42 * (1 - t))}"/></linearGradient>')
        body.append(f'<path d="M0 {H}L' + ' '.join(f'{x:.0f} {z:.0f}' for x, z in pts) + f'L{W} {H}Z" fill="url(#m{m})"/>')
    sx = 300 + 1500 * mean / 24
    return ''.join(o) + f'</defs><rect width="{W}" height="{H}" fill="url(#g)"/><circle cx="{sx:.0f}" cy="960" r="290" fill="#e8502f"/>' + ''.join(body), f'一重山是一个月，由远到近，山峰是话最多的几天。太阳的位置是平均的聊天时刻，{int(mean)} 点 {int(mean % 1 * 60):02d} 分。', dict(fg='#fff1e4', soft='#e9bfc0', accent='#ffb48a', mast='#3a1c3a', love='#d8432a')


def vinyl(y):
    cx, cy = 1050, 1425; R1, R0 = 775, 320; o = [f'<rect width="{W}" height="{H}" fill="#f4b52e"/><circle cx="{cx + 26}" cy="{cy + 40}" r="{R1 + 30}" fill="#c9861a" opacity=".55"/><circle cx="{cx}" cy="{cy}" r="{R1 + 30}" fill="#15110f"/>']
    for a, u in ((a, u) for a in (-.95, 2.19) for u in (.1, .17, .24, .31, .38)):
        p, q = polar(cx, cy, R1 + 24, a - u), polar(cx, cy, R1 + 24, a + u); o.append(f'<path d="M{cx} {cy}L{p[0]:.0f} {p[1]:.0f}A{R1 + 24} {R1 + 24} 0 0 1 {q[0]:.0f} {q[1]:.0f}Z" fill="#fff" opacity=".022"/>')
    flat = [v for w in y.week for v in w]; used = [i for i, w in enumerate(y.week) if any(w)]; lo, hi = used[0], used[-1]; v = smooth(flat[lo * 168:(hi + 1) * 168], 2.2); top = sorted(v)[int(len(v) * .995)]; step = (R1 - R0) / (hi - lo + 1); seg = []
    for i, u in enumerate(v):
        s = min(u / top, 1); r = R1 - step * i / 168 + step * 1.9 * s; p = polar(cx, cy, r, -math.pi / 2 + 2 * math.pi * (i % 168) / 168); seg.append((p, s))
    for i in range(len(seg) - 1):   # 一截一截画，热闹的地方亮
        part = seg[i:i + 2]; s = sum(x for _, x in part) / len(part); o.append('<polyline points="' + ' '.join(f'{p[0]:.1f},{p[1]:.1f}' for p, _ in part) + f'" fill="none" stroke="{ramp([(0, "#4a4038"), (.45, "#c8b9a4"), (1, "#ffdf8c")], s)}" stroke-width="{1.4 + 1.8 * s:.1f}" stroke-linecap="round"/>')
    o += [f'<circle cx="{cx}" cy="{cy}" r="272" fill="#e8432f"/><circle cx="{cx}" cy="{cy}" r="250" fill="none" stroke="#fff3dc" stroke-width="3"/><circle cx="{cx}" cy="{cy}" r="26" fill="#f4b52e"/>',
          f'<g font-family=\'{SERIF}\' fill="#fff3dc" text-anchor="middle"><text x="{cx}" y="{cy - 110}" font-size="86" font-weight="900">{y.year}</text><text x="{cx}" y="{cy + 112}" font-size="40" font-weight="700">{{A}} × {{B}}</text><text x="{cx}" y="{cy + 172}" font-size="32">A 面　{y.total:,} 条</text></g>']
    return ''.join(o), '一圈沟槽是一周，从外圈的一月刻到内圈的十二月，起伏和亮度是那一小时说了多少。', dict(fg='#1d1512', soft='#6d4a12', accent='#c9301c', mast='#1d1512', love='#c9301c')


STYLES = {'花': flower, '星轨': trail, '群山': mountain, '唱片': vinyl}


def T(x, y, s, size, fill, w=400, at='start', fam=SERIF, sp=0):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{at}" font-family=\'{fam}\' letter-spacing="{sp}">{s}</text>'


def draw(y, a, b, style, title, sub, facts):
    art, note, c = STYLES[style](y); say = lambda s: s.replace('{A}', esc(a)).replace('{B}', esc(b)); k = 1860 / MAST; wide = sum(1 if ch > '\u2000' else .55 for ch in title); size = min(236, 1860 / wide); left = 120 - size * .45 * (title[0] in '「《“（')
    o = [say(art), f'<g transform="translate(116 520) scale({k:.4f})"><path d="{LOVE}" fill="{c.get("love", c["accent"])}"/><path d="{PAPER}" fill="{c.get("mast", c["fg"])}"/></g>']
    top = c.get('mast', c['fg']); o += [T(120, 170, f'{y.year} 年刊', 38, top, 700, sp=6), T(1050, 170, '只为两个人出版', 38, top, 400, 'middle', sp=6), T(1980, 170, '非卖品', 38, top, 700, 'end', sp=6)]
    o += [T(f'{left:.0f}', 2470, esc(title), f'{size:.0f}', c['fg'], 900), T(124, 2560, esc(sub), 46, c['soft'], 400, sp=1), f'<rect x="120" y="2610" width="1860" height="3" fill="{c["fg"]}" opacity=".35"/>']
    for i, (n, s) in enumerate(facts[:3]):
        o += [T(120 + i * 470, 2725, esc(n), 92, c['accent'], 900), T(122 + i * 470, 2785, esc(s), 34, c['fg'])]
    tail = y.day[max(0, y.last - 59):y.last + 1]; m = max(tail); x = 1600; o.append('<rect x="1572" y="2640" width="408" height="190" fill="#fff"/>')   # 条形码：最近 60 天，一天一条
    for v in tail:
        w = 1.4 + 4.6 * v / m; o.append(f'<rect x="{x:.1f}" y="2658" width="{w:.1f}" height="122" fill="#111"/>' if v else ''); x += 5.9
    o += [T(1776, 2815, f'{y.year} · {y.total:,}', 28, '#111', 700, 'middle', SANS, 4), T(120, 2880, say(note), 28, c['soft'], fam=SANS)]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{"".join(o)}</svg>'


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--chat', required=True); p.add_argument('--year', type=int, required=True); p.add_argument('--names', default='A,B'); p.add_argument('--style', choices=STYLES, default='花')
    p.add_argument('--title', required=True); p.add_argument('--sub', default=''); p.add_argument('--fact', nargs=2, action='append', metavar=('数字', '说明'), help='封面上的三个数字，不写就自动选')
    p.add_argument('--out', required=True, help='.pdf 用来装订，.png 用来分享，.svg 是原图'); p.add_argument('--tz', type=float, default=8)
    a = p.parse_args(); y = Year(load(a.chat), clock(a.tz), a.year); A, B = a.names.split(',')
    facts = a.fact or [(f'{y.total:,}', '条消息'), (f'{y.opened:.0%}', f'的聊天，{B}先开口'), (f'{y.peak} 点', '话最多')]
    pic = draw(y, A, B, a.style, a.title, a.sub or f'{a.year}，我们都在说些什么', facts)
    if a.out.endswith('.svg'):
        open(a.out, 'w', encoding='utf-8').write(pic); sys.exit()
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        png = a.out.endswith('.png'); size = '100vw;height:100vh' if png else '210mm;height:297mm'
        open(tmp + '/c.html', 'w', encoding='utf-8').write(f'<!doctype html><meta charset="utf-8"><style>@page{{size:210mm 297mm;margin:0}}*{{margin:0;-webkit-print-color-adjust:exact}}svg{{display:block;width:{size}}}</style>{pic}')
        shoot(tmp + '/c.html', a.out, (1050, 1485), 2)
    print('封面', a.out)
