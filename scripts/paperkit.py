"""论文排版：A4、双栏正文、自动编号的图表、几种常用的图。用法见 references/writing.md 末尾的例子。

正文里用 @id@ 引用图表（写成「图 @hours@」「表 @years@」），保存时换成编号。没有被正文提到的图表、不存在的编号都会报错。
"""
import datetime as dt
import html
import math
import re
import sys

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding='utf-8', errors='replace')  # Windows 默认编码打不出部分字符

INK, MUTE, RULE, ROSE = '#2b2127', '#6b5f66', '#ecd5dc', '#b8456f'
ME, TA = '#7a5bb5', '#df7196'                       # 本人、对方，全文固定，不随排名变化
STEPS = ['#f8dfe7', '#efb3c8', '#df7ba0', '#b8456f', '#7d1f45']
esc = lambda s: html.escape(str(s))
who = lambda n: f'{n}'                    # 正文里的人名都用它包一下，保存时按中英文决定要不要空格
num = lambda n: f'{n:,}' if isinstance(n, int) else f'{n:g}'


# ---------- 画图 ----------
def T(x, y, s, size=11, fill=MUTE, at='start', w=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{at}" font-weight="{w}">{esc(s)}</text>'


def R(x, y, w, h, c, r=2):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" rx="{r}" fill="{c}"/>'


def svg(w, h, body, width='100%'):
    return f'<svg viewBox="0 0 {w} {h:.0f}" style="width:{width};margin:0 auto">{"".join(body)}</svg>'


def legend(a, b):
    return f'<p class="lg"><i style="background:{ME}"></i>{esc(a)}<i style="background:{TA}"></i>{esc(b)}</p>'


def bars(labels, values, now=None, h=150, every=1, width='100%'):
    """一组柱子。now 为要强调的那一根；every 每隔几根标一个标签。只标最高的一根和 now。"""
    n, W = len(values), 700; step = W / n; top = max(values) or 1; peak = values.index(max(values)); o = []
    for i, v in enumerate(values):
        bh = v / top * h; hot = i == now or (now is None and i == peak)
        o.append(R(i * step + step * .12, 20 + h - bh, step * .76, bh, ROSE if hot else '#e39ab4'))
        if i in (peak, now) or n <= 12:
            o.append(T(i * step + step / 2, 15 + h - bh, num(v), 11, INK, 'middle', 700))
        if i % every == 0:
            o.append(T(i * step + step / 2, 36 + h, labels[i], 11, INK if hot else MUTE, 'middle'))
    return svg(W, h + 42, o, width)


def twobars(labels, mine, theirs, h=130, width='100%'):
    """每组两根，本人在左、对方在右。"""
    W = 700; step = W / len(labels); top = max(mine + theirs) or 1; o = []; bw = step * .36
    for i, l in enumerate(labels):
        for k, (v, c) in enumerate(((mine[i], ME), (theirs[i], TA))):
            x = i * step + step * .13 + k * (bw + 2); bh = v / top * h
            o += [R(x, 20 + h - bh, bw, bh, c), T(x + bw / 2, 15 + h - bh, num(v), 10, INK, 'middle', 700)]
        o.append(T(i * step + step / 2, 36 + h, l, 11, MUTE, 'middle'))
    return svg(W, h + 42, o, width)


def pairs(rows, unit=''):
    """每行一项，左右分别是两个人的数量，条的长度是各自的占比。rows: [(名称, 本人, 对方), ...]"""
    o = []
    for i, (l, x, y) in enumerate(rows):
        t, w = 14 + i * 26, 430; a = w * x / ((x + y) or 1)
        o += [f'<line x1="0" y1="{t - 14}" x2="700" y2="{t - 14}" stroke="{RULE}"/>', T(0, t + 4, l, 12, INK, w=700), T(160, t + 4, num(x), 12, INK, 'end'),
              R(172, t - 4, a - 1, 8, ME), R(172 + a + 1, t - 4, w - a - 1, 8, TA), T(614, t + 4, num(y), 12, INK), T(700, t + 4, f'共 {num(x + y)}{unit}', 10.5, MUTE, 'end')]
    return svg(700, len(rows) * 26 + 4, o)


def lines(labels, series, h=170, every=1, fmt=num):
    """折线，最多三条。series: [(名称, 数值, 颜色), ...]；名称直接写在线的右端。"""
    W, L = 700, 620; top = max(v for _, vs, _ in series for v in vs if v is not None) or 1; x = lambda i: 10 + i * (L - 20) / max(1, len(labels) - 1); y = lambda v: 24 + h - v / top * h
    o = [f'<line x1="0" y1="{24 + h}" x2="{L}" y2="{24 + h}" stroke="#cdbcc4"/>']
    for n, vs, c in series:
        pts = [(x(i), y(v)) for i, v in enumerate(vs) if v is not None]; k = vs.index(max(v for v in vs if v is not None))
        o += [f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>',
              f'<circle cx="{x(k):.1f}" cy="{y(vs[k]):.1f}" r="4" fill="{c}" stroke="#fff" stroke-width="2"/>', T(x(k), y(vs[k]) - 9, fmt(vs[k]), 11, INK, 'middle', 700), T(pts[-1][0] + 10, pts[-1][1] + 4, n, 11.5, INK, w=700)]
    o += [T(x(i), 42 + h, l, 11, MUTE, 'middle') for i, l in enumerate(labels) if i % every == 0]
    return svg(W, h + 48, o)


def shade(v, cuts):
    return STEPS[sum(v > c for c in cuts)] if v else '#f1eae8'


def cuts_of(vs):
    vs = sorted(v for v in vs if v); return [vs[int(len(vs) * q)] for q in (.2, .4, .6, .8)] if vs else [0] * 4


def heat(grid, rows, cols, every=3):
    """热力表，例如星期 × 钟点。"""
    c = cuts_of([v for r in grid for v in r]); cw = 660 / len(grid[0]); o = []
    for j, r in enumerate(grid):
        o.append(T(30, 13 + j * 17, rows[j], 11, MUTE, 'end')); o += [R(38 + i * cw, 2 + j * 17, cw - 2, 15, shade(v, c)) for i, v in enumerate(r)]
    o += [T(38 + i * cw + cw / 2, 16 + len(grid) * 17, cols[i], 10.5, MUTE, 'middle') for i in range(0, len(cols), every)]
    return svg(700, len(grid) * 17 + 22, o)


def calendar(daily, last=None):
    """每格一天，每行一年。daily: {'2026-01-01': 条数}。不要替最热闹的一天画爱心，那天可能在吵架。"""
    c = cuts_of(daily.values()); ys = range(int(min(daily)[:4]), int(max(daily)[:4]) + 1); last = last or max(daily); o = []; w = 12.1
    for k, y in enumerate(ys):
        top, d = 18 + k * 108, dt.date(y, 1, 1); off = d.weekday(); o.append(T(0, top + 44, y, 14, INK, w=700))
        while d.year == y and str(d) <= last:
            i = (d - dt.date(y, 1, 1)).days + off; x, yy = 56 + i // 7 * w, top + i % 7 * w
            if d.day == 1:
                o.append(T(x, top - 5, f'{d.month}月', 9))
            o.append(R(x, yy, w - 1.6, w - 1.6, shade(daily.get(str(d), 0), c))); d += dt.timedelta(1)
    o.append(T(560, 18 + len(ys) * 108, '少', 10, at='end')); o += [R(566 + i * 14, 9 + len(ys) * 108, 12, 10, s) for i, s in enumerate(STEPS)]; o.append(T(640, 18 + len(ys) * 108, '多', 10))
    return svg(700, 24 + len(ys) * 108, o)


def ring(daily, year, width='98mm'):
    """首页的圆图：一根线一天，从顶端顺时针走完一年。"""
    o, r0, start = [], 128, dt.date(year, 1, 1); n = (dt.date(year + 1, 1, 1) - start).days; mine = {k: v for k, v in daily.items() if k.startswith(str(year))}; top = max(mine.values()); stop = max(mine)
    for i in range(n):
        d = start + dt.timedelta(i); a = -math.pi / 2 + 2 * math.pi * (i + .5) / n; v = mine.get(str(d), 0)
        if str(d) > stop:
            break
        r1 = r0 + 6 + math.sqrt(v / top) * 146; p = lambda r: (300 + r * math.cos(a), 300 + r * math.sin(a))
        o.append(f'<line x1="{p(r0)[0]:.1f}" y1="{p(r0)[1]:.1f}" x2="{p(r1)[0]:.1f}" y2="{p(r1)[1]:.1f}" stroke="{ROSE if d.month % 2 else TA}" stroke-width="1.7" stroke-linecap="round"/>' if v else f'<circle cx="{p(r0 + 2)[0]:.1f}" cy="{p(r0 + 2)[1]:.1f}" r="1" fill="#cdb6bf"/>')
    for m in range(12):
        a = -math.pi / 2 + 2 * math.pi * (m + .5) / 12; o.append(T(300 + 111 * math.cos(a), 304.5 + 111 * math.sin(a), f'{m + 1}月', 12, at='middle'))
    return svg(600, 600, o + [T(300, 298, f'{sum(mine.values()):,}', 42, INK, 'middle', 700), T(300, 324, '条消息', 14, at='middle'), T(300, 346, f'{len(mine)} 天有记录', 13, at='middle')], width)


# ---------- 排版 ----------
CSS = '''@page{size:210mm 297mm;margin:21mm 18mm 17mm;@top-left{content:"%(vol)s";font:7.6pt %(serif)s;color:#6b5f66;border-bottom:.2mm solid #8d7f87;padding-bottom:1.4mm;margin-bottom:4mm;vertical-align:bottom;white-space:pre}@top-center{content:"";border-bottom:.2mm solid #8d7f87;margin-bottom:4mm}@top-right{content:"%(running)s";font:7.6pt %(serif)s;color:#6b5f66;border-bottom:.2mm solid #8d7f87;padding-bottom:1.4mm;margin-bottom:4mm;vertical-align:bottom;white-space:pre}@bottom-center{content:"· " counter(page) " ·";font:8pt %(serif)s;color:#6b5f66}}
@page:first{margin-top:13mm;@top-left{content:none;border:0}@top-center{content:none;border:0}@top-right{content:none;border:0}}
*{box-sizing:border-box;margin:0;padding:0}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{font:9.7pt/1.72 %(serif)s;color:#2b2127;background:#fff}
svg{display:block;height:auto;font-family:%(sans)s}sup{font-size:.68em;line-height:0;vertical-align:super}
.mast{display:flex;justify-content:space-between;align-items:center;border-top:1mm solid #2b2127;border-bottom:.25mm solid #2b2127;padding:2.2mm 0 2mm;font-size:8.8pt;color:#6b5f66}.mark{font:italic 700 20pt/1 %(serif)s;color:#2b2127}.mark i{color:#b8456f}
h1{font:700 21pt/1.35 %(serif)s;text-align:center;margin-top:7mm}.sub{text-align:center;font-size:12.5pt;margin-top:.6mm}.au{text-align:center;font-size:12pt;margin-top:3mm}.af{text-align:center;font-size:8.4pt;color:#5b4e55}
.abs{margin:4mm 7mm 0;font-size:8.9pt;line-height:1.66;text-align:justify}.en{margin-top:3mm;line-height:1.45}.et{font-weight:700;font-size:10pt;text-align:center;margin-bottom:1mm}.abs b,.tx b,.decl b,figcaption b,.note b,h2,h3,h4{font-family:%(sans)s;font-weight:700}
.foot{border-top:.2mm solid #8d7f87;font-size:7.8pt;color:#5b4e55;margin-top:2mm;padding-top:1.2mm;break-after:page}
h2{font-size:13pt;line-height:1.4;margin:7mm 0 2mm;break-after:avoid}h3{font-size:10.8pt;line-height:1.4;margin:5.5mm 0 1.6mm;break-after:avoid}h2 span,h3 span{margin-right:3mm}h2+h3{margin-top:2mm}
.tx{column-count:2;column-gap:8mm;text-align:justify;break-inside:avoid;orphans:2;widows:2}.tx.one{column-count:1}.tx p{text-indent:2em}
figure{margin:4.5mm 0 5mm;break-inside:avoid}figcaption{font-size:8.3pt;line-height:1.6;color:#3d3238;text-align:center}.fig figcaption{margin-top:2mm}.tab figcaption{margin-bottom:1.4mm;break-after:avoid}.note{font-size:7.7pt;line-height:1.6;color:#5b4e55;margin-top:1.2mm}
.lg{font:7.8pt %(sans)s;margin-bottom:1mm}.lg i{display:inline-block;width:2.6mm;height:2.6mm;border-radius:50%%;margin:0 1.4mm 0 5mm}.lg i:first-child{margin-left:0}
table{width:100%%;border-collapse:collapse;border-top:.45mm solid #2b2127;border-bottom:.45mm solid #2b2127;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:.95mm 3mm;font-size:8.8pt;line-height:1.4}th{border-bottom:.22mm solid #2b2127;font:700 8.8pt/1.4 %(sans)s}th:first-child,td:first-child,.words th,.words td{text-align:left}.now{background:#fdf1f5;font-weight:700}
.decl{margin-top:6mm;border-top:.2mm solid #8d7f87;padding-top:2mm;font-size:8.8pt;line-height:1.7}.refs{padding-left:7mm;font-size:8.5pt;line-height:1.65}.refs li{overflow-wrap:anywhere}.refs li::marker{content:"[" counter(list-item) "] "}
.blank{break-inside:avoid;margin-top:7mm;border:.3mm solid #2b2127;padding:0 6mm 7mm}.blank h2{margin-top:4mm}.blank div{height:10.5mm;border-bottom:.2mm solid #b9a9b1}'''
FONT = dict(serif='"Liberation Serif","Times New Roman","Noto Serif CJK SC","Songti SC","SimSun",serif', sans='"Liberation Sans","Arial","Noto Sans CJK SC","Microsoft YaHei",sans-serif')


def _spaced(doc):
    """人名两边的空格：英文名挨着汉字要空，中文名不空，挨着数字和字母都空。"""
    def f(m):
        n = m[2]

        def gap(c, had):
            if '\u4e00' <= c <= '\u9fff':
                return ' ' if n.isascii() else ''
            return ' ' if c.isascii() and (c.isalnum() or had) else ''
        return gap(doc[m.start() - 1:m.start()], m[1]) + n + gap(doc[m.end():m.end() + 1], m[3])
    return re.sub('( ?)\ue000([^\ue001]+)\ue001( ?)', f, doc)


class Paper:
    def __init__(self, title, running, vol):
        self.title, self.look, self.o, self.ids = title, dict(FONT, running=running, vol=vol), [], []

    def add(self, s):
        self.o.append(s); return self

    def front(self, sub, authors, affils, zh, zh_keys, en_title, en, en_keys, cover='', foot='', label='年度论文'):
        """authors: [('名字', '1'), ...]，第二项是上标。cover 放首页的大图。"""
        au = '，'.join(f'{n}<sup>{m}</sup>' for n, m in authors)
        return self.add(f'<div class="mast"><div class="mark"><i>Love</i>Paper</div><div>{label}</div></div><h1>{self.title}</h1><p class="sub">{sub}</p><p class="au">{au}</p><p class="af">{affils}</p>'
                        f'<div class="abs"><p><b>摘　要：</b>{zh}</p><p><b>关键词：</b>{zh_keys}</p></div><div class="abs en"><p class="et">{en_title}</p><p><b>Abstract: </b>{en}</p><p><b>Keywords: </b>{en_keys}</p></div>{cover}<p class="foot">{foot}</p>')

    def h(self, no, title):
        k = 3 if '.' in str(no) else 2
        return self.add(f'<h{k}>{f"<span>{no}</span>" if no else ""}{title}</h{k}>')

    def p(self, *paras, cols=2):
        return self.add(f'<div class="tx{"" if cols == 2 else " one"}">' + ''.join(f'<p>{x}</p>' for x in paras) + '</div>')

    def _new(self, kind, i):
        assert i not in [x for _, x in self.ids], f'编号重复：{i}'
        self.ids.append((kind, i))

    def fig(self, i, title, body, note=''):
        self._new('图', i)
        return self.add(f'<figure class="fig">{body}<figcaption><b>图 @{i}@　{title}</b>{"。" + note if note else ""}</figcaption></figure>')

    def tab(self, i, title, head, rows, note='', now=None, words=False):
        """now 为要强调的那一列；words=True 时全部左对齐。"""
        self._new('表', i); c = lambda k: ' class="now"' if k == now else ''; row = lambda r, t: '<tr>' + ''.join(f'<{t}{c(k)}>{x}</{t}>' for k, x in enumerate(r)) + '</tr>'
        return self.add(f'<figure class="tab"><figcaption><b>表 @{i}@　{title}</b></figcaption><table{" class=words" if words else ""}>{row(head, "th")}{"".join(row(r, "td") for r in rows)}</table>{f"<p class=note>注：{note}</p>" if note else ""}</figure>')

    def decl(self, items):
        return self.add('<div class="decl">' + ''.join(f'<p><b>{k}：</b>{v}</p>' for k, v in items) + '</div>')

    def refs(self, items):
        return self.h('', '参考文献').add('<ol class="refs">' + ''.join(f'<li>{x}</li>' for x in items) + '</ol>')

    def blank(self, title, text, lines=8):
        return self.add(f'<div class="blank"><h2>{title}</h2><p>{text}</p>' + '<div></div>' * lines + '</div>')

    def save(self, path):
        doc = ''.join(self.o); seen = {'图': 0, '表': 0}; no = {}
        for k, i in self.ids:
            seen[k] += 1; no[i] = seen[k]
        prose = re.sub(r'<figcaption>.*?</figcaption>', '', doc, flags=re.S); used = set(re.findall(r'[图表] @(\w+)@', prose))
        assert not used - set(no), f'正文提到了不存在的图表：{used - set(no)}'
        assert not set(no) - used, f'这些图表正文没有提到：{set(no) - used}'
        for k, i in self.ids:
            assert not re.search(rf'{"表" if k == "图" else "图"} @{i}@', doc), f'{i} 是{k}，正文写反了'
        doc = re.sub(r'@(\w+)@', lambda m: str(no[m[1]]), doc)
        doc = _spaced(doc)
        css = CSS % {k: (v if k in FONT else v.replace('"', '\\"')) for k, v in self.look.items()}
        open(path, 'w', encoding='utf-8').write(f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{re.sub("<[^>]+>", "", self.title)}</title><style>{css}</style><body>{doc}</body></html>')
        print('图', seen['图'], '表', seen['表'])
