"""把能数的都数一遍，写成 stats.json，并打印一份摘要。摘要里除了几个备选标题的短词，没有聊天内容。

  python stats.py --chat 聊天.json [--voices 语音.json] --year 2026 --out stats.json

定义见 references/stats.md。摘要最后两段最要紧：「去掉最热闹的月份再算」和「解读之前先读这几天」。
"""
import argparse
import collections as co
import datetime as dt
import json
import math
import re
import statistics as st

from chat import clock, load

p = argparse.ArgumentParser()
p.add_argument('--chat', required=True); p.add_argument('--voices'); p.add_argument('--year', type=int, required=True)
p.add_argument('--out', required=True); p.add_argument('--tz', type=float, default=8)
p.add_argument('--names', default='A,B', help='本人和对方在论文里的名字，例：甲,乙')
a = p.parse_args()
rows, at = load(a.chat, a.voices), clock(a.tz)
A, B = a.names.split(',')
when = [at(r.t) for r in rows]
years = sorted({d.year for d in when}); Y = a.year
assert Y in years, f'没有 {Y} 年的记录，只有 {years}'
bare = lambda s: re.sub(r'\s', '', s)
share = lambda x, n: round(x / n, 4) if n else None
mid = lambda v: st.median(v) if v else None
avg = lambda v: round(st.mean(v), 2) if v else None


def measure(idx):
    """一段时间的主要指标。idx 为消息序号，系统提示计入总数，不计入个人。"""
    talk = [i for i in idx if rows[i].kind != 'system']
    if not talk:
        return None
    pairs = list(zip(talk, talk[1:])); gap = lambda i, j: rows[j].t - rows[i].t
    starts = [talk[0]] + [j for i, j in pairs if gap(i, j) >= 3600]
    ends = [i for i, j in pairs if gap(i, j) >= 14400 and (when[i].hour >= 21 or when[i].hour < 5)]
    reply = {w: [gap(i, j) for i, j in pairs if rows[i].me != rows[j].me and rows[j].me == w and gap(i, j) < 3600] for w in (True, False)}
    kinds = co.Counter((rows[i].kind, rows[i].me) for i in talk); hours = co.Counter(when[i].hour for i in idx)
    text = {w: [len(bare(rows[i].text)) for i in talk if rows[i].kind == 'text' and rows[i].me == w] for w in (True, False)}
    sec = {(k, w): sum(rows[i].seconds for i in talk if rows[i].kind == k and rows[i].me == w) for k in ('voice', 'voip') for w in (True, False)}
    days = sorted({when[i].date() for i in idx}); run = best = 1
    for u, v in zip(days, days[1:]):
        run = run + 1 if (v - u).days == 1 else 1; best = max(best, run)
    return dict(total=len(idx), msg=[sum(rows[i].me for i in talk), sum(not rows[i].me for i in talk)], days=len(days), per_day=round(len(idx) / len(days), 1),
                streak=best, late=share(sum(hours[h] for h in (23, 0, 1, 2, 3, 4)), len(idx)), hours=[hours[h] for h in range(24)], peak_hour=max(range(24), key=lambda h: hours[h]),
                weekday=[sum(when[i].weekday() == k for i in idx) for k in range(7)], chats=len(starts), opened=[sum(rows[i].me for i in starts), sum(not rows[i].me for i in starts)],
                nights=len(ends), last_word=[sum(rows[i].me for i in ends), sum(not rows[i].me for i in ends)], ended_by_call=sum(rows[i].kind == 'voip' for i in ends),
                reply=[mid(reply[True]), mid(reply[False])], chars=[sum(text[True]), sum(text[False])], length=[avg(text[True]), avg(text[False])],
                kinds={k: [kinds[k, True], kinds[k, False]] for k in sorted({k for k, _ in kinds})}, voice_min=[round(sec['voice', w] / 60, 1) for w in (True, False)],
                call_hours=round((sec['voip', True] + sec['voip', False]) / 3600, 1))


every = range(len(rows))
of_year = {y: [i for i in every if when[i].year == y] for y in years}
S = dict(names=[A, B], year=Y, all=measure(list(every)), years={y: measure(of_year[y]) for y in years})
by_month = co.defaultdict(list)
for i in every:
    by_month[f'{when[i]:%Y-%m}'].append(i)
S['months'] = {k: measure(v) for k, v in sorted(by_month.items())}
daily = co.Counter(d.date() for d in when)
S['daily'] = {str(k): v for k, v in sorted(daily.items())}
S['heat'] = [[sum(1 for i in of_year[Y] if when[i].weekday() == w and when[i].hour == h) for h in range(24)] for w in range(7)]

# 整条消息就是一个短词：谁独有，谁向谁学。标题和口头禅的素材多半在这里
short = co.defaultdict(lambda: {True: [], False: []})
for i in every:
    if rows[i].kind == 'text':
        s = re.sub(r'(.)\1{2,}', r'\1\1\1', re.sub(r'[\s，。！？~～…!?,.]+', '', rows[i].text)).lower()
        if 1 < len(s) <= 5:
            short[s][rows[i].me].append(when[i].date())
own = {True: [], False: []}
for s, u in short.items():
    for w in (True, False):
        if len(u[w]) >= 15 and len(u[not w]) <= len(u[w]) * .03:
            own[w].append([s, len(u[w]), len(u[not w]), len({d.year for d in u[w]})])
S['own_words'] = {'me': sorted(own[True], key=lambda x: (-x[3], -x[1]))[:40], 'ta': sorted(own[False], key=lambda x: (-x[3], -x[1]))[:40]}
near = lambda s, t: s != t and len(s) == len(t) and sum(x != y for x, y in zip(s, t)) == 1
S['near_pairs'] = sorted(([s, m, t, n] for s, m, _, _ in own[True] for t, n, _, _ in own[False] if near(s, t)), key=lambda x: -min(x[1], x[3]))[:20]
S['learned'] = sorted(({'word': s, 'from': 'me' if u[True][9] < u[False][9] else 'ta', 'days': abs((u[True][9] - u[False][9]).days), 'n': [len(u[True]), len(u[False])]}
                       for s, u in short.items() if min(len(u[True]), len(u[False])) >= 10 and abs((u[True][9] - u[False][9]).days) > 180), key=lambda x: -x['days'])[:30]

# 分词：谁更常说、哪个月更常说（带先验的对数几率比）。要装 jieba
try:
    import logging
    import jieba
    jieba.setLogLevel(logging.ERROR)
except ImportError:
    jieba = None
if jieba:
    clean = lambda s: re.sub(r'https?://\S+|\[[^\[\]\s]{1,8}\]', ' ', s)
    words = {i: {w.lower() for w in jieba.cut(clean(rows[i].text)) if len(w) > 1 and re.search(r'[\u4e00-\u9fffA-Za-z]', w)}
             for i in every if rows[i].kind in ('text', 'voice') and len(rows[i].text) <= 400}
    tally = lambda idx: co.Counter(w for i in idx for w in words.get(i, ()))

    def leaning(x, y, least=8, prior=2000):
        nx, ny, both = sum(x.values()), sum(y.values()), x + y; n = sum(both.values()); out = []
        for w, c in both.items():
            if x[w] < least:
                continue
            q = c / n * prior; f = lambda k, m: math.log((k + q) / (m + prior - k - q))
            out.append(((f(x[w], nx) - f(y[w], ny)) / math.sqrt(1 / (x[w] + q) + 1 / (y[w] + q)), w, x[w], y[w]))
        return [[w, c, d] for z, w, c, d in sorted(out, reverse=True)[:30] if z > 1.96]
    mine, theirs = tally(i for i in of_year[Y] if rows[i].me), tally(i for i in of_year[Y] if not rows[i].me)
    now, before = mine + theirs, tally(i for i in every if when[i].year < Y)
    S['words'] = {'year': now.most_common(60), 'all': (now + before + tally(i for i in every if when[i].year > Y)).most_common(60), 'me_more': leaning(mine, theirs), 'ta_more': leaning(theirs, mine),
                  'new': [[w, c] for w, c in now.most_common() if c >= 8 and not before[w]][:40], 'gone': [[w, c, now[w]] for w, c in before.most_common() if c >= 100 and now[w] <= c * .01][:20],
                  'months': {m: leaning(tally(by_month[m]), now - tally(by_month[m]), 3)[:12] for m in by_month if m.startswith(str(Y))}}

# 去掉最热闹的月份再算：一个月就能撑起来的结论，不能写成全年的结论
top = max((m for m in S['months'] if m.startswith(str(Y))), key=lambda m: S['months'][m]['total'])[5:]
rest = {y: measure([i for i in of_year[y] if f'{when[i]:%m}' != top]) for y in years}
LOOK = {'消息总数': lambda m: m['total'], '图片': lambda m: sum(m['kinds'].get('image', [0, 0])), '语音': lambda m: sum(m['kinds'].get('voice', [0, 0])), '表情包': lambda m: sum(m['kinds'].get('emoji', [0, 0])),
        '深夜占比': lambda m: m['late'], f'{B}先开口的占比': lambda m: share(m['opened'][1], m['chats']), f'夜里 {A} 说最后一句的占比': lambda m: share(m['last_word'][0], m['nights']),
        f'{A} 单条字数': lambda m: m['length'][0], f'{B}单条字数': lambda m: m['length'][1]}
S['robust'] = {'left_out_month': top, 'share_of_year': share(S['months'][f'{Y}-{top}']['total'], S['years'][Y]['total']), 'checks': []}
for name, f in LOOK.items():
    val = lambda src: [f(src[y]) if src[y] else None for y in years]
    full, part, k = val(S['years']), val(rest), years.index(Y)
    # 相差不到 3% 当作持平；按全年能说「更多」或「更少」，去掉这个月就说不成了，才算方向变了
    sign = lambda v, j: 0 if v[j] is None or v[k] is None or abs(v[k] - v[j]) <= .03 * max(abs(v[k]), abs(v[j])) else (1 if v[k] > v[j] else -1)
    flip = [years[j] for j in range(len(years)) if j != k and sign(full, j) and sign(part, j) != sign(full, j)]
    half = '占比' in name and None not in (full[k], part[k]) and (full[k] > .5) != (part[k] > .5) and abs(full[k] - part[k]) > .01
    S['robust']['checks'].append({'what': name, 'years': years, 'full': full, 'without': part, 'flips_against': flip, 'crosses_half': half})

# 解读之前先读这几天：最热闹的、断掉的、最后几天
order = sorted(daily); longest = cur = (order[0], order[0])
for u, v in zip(order, order[1:]):
    cur = (cur[0], v) if (v - u).days == 1 else (v, v)
    longest = max(longest, cur, key=lambda s: s[1] - s[0])
S['streak'] = [str(longest[0]), str(longest[1]), (longest[1] - longest[0]).days + 1]
S['read_first'] = {'最热闹的十天': [[str(d), n] for d, n in daily.most_common(10)], f'{Y} 年最热闹的五天': [[str(d), n] for d, n in co.Counter({d: n for d, n in daily.items() if d.year == Y}).most_common(5)],
                   '最长连续记录断掉前后': [str(longest[1] + dt.timedelta(k)) for k in range(-1, 4)], '最近两周': [str(order[-1] - dt.timedelta(13)), str(order[-1])]}
json.dump(S, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

m = S['years'][Y]
print(f"{Y} 年 {m['total']:,} 条，{A} {m['msg'][0]:,}，{B} {m['msg'][1]:,}；{m['chats']:,} 次聊天，{B}先开口 {m['opened'][1]:,}；{m['nights']} 个能看出结束的夜晚，{A} 说最后一句 {m['last_word'][0]}")
print(f"总计 {len(rows):,} 条，{len(daily):,} 天有记录，最长连续 {S['streak'][2]} 天（{S['streak'][0]} 至 {S['streak'][1]}）")
print('标题素材，只差一个字、各说各的：', '；'.join(f'{A} {s}×{x} / {B} {t}×{n}' for s, x, t, n in S['near_pairs'][:6]) or '没有')
print(f"\n去掉最热闹的月份（{top} 月，占全年 {S['robust']['share_of_year']:.0%}）再算：")
for c in S['robust']['checks']:
    bad = ([f"与 {'、'.join(map(str, c['flips_against']))} 年相比，方向变了"] if c['flips_against'] else []) + (['越过了一半'] if c['crosses_half'] else [])
    print(f"  {'不稳' if bad else '稳　'} {c['what']}：{c['full'][-1 if Y == years[-1] else years.index(Y)]} → {c['without'][years.index(Y)]}  {'；'.join(bad)}")
print('\n解读之前先读这几天：')
for k, v in S['read_first'].items():
    print(' ', k, v)
if not jieba:
    print('\n没有装 jieba，跳过了常用词')
