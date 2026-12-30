"""分段读原文，并记下读过哪些条，论文里要如实写读了多少。

  python read.py --chat 聊天.json [--voices 语音.json] --log 已读/ 2026-06-01 2026-06-01 [--max 6000]
  python read.py --chat 聊天.json --log 已读/ --count

A 是用户本人，B 是对方；连续的消息用 / 连接，🎙 是语音转写。先取得用户授权再用（references/privacy.md）。
"""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

from chat import clock, load

p = argparse.ArgumentParser()
p.add_argument('--chat', required=True); p.add_argument('--voices'); p.add_argument('--log', required=True)
p.add_argument('--max', type=int, default=6000); p.add_argument('--tz', type=float, default=8); p.add_argument('--count', action='store_true')
p.add_argument('span', nargs='*', help='起止日期或时刻，止日包含当天')
a = p.parse_args()
rows, at, log = load(a.chat, a.voices), clock(a.tz), Path(a.log)

if a.count:
    seen = set()
    for f in log.glob('*.json'):
        seen |= set(json.loads(f.read_text('utf-8')))
    days = {at(rows[i].t).date() for i in seen}
    print(json.dumps({'read': len(seen), 'total': len(rows), 'share': round(len(seen) / len(rows), 4), 'days': len(days),
                      'months': sorted({f'{d:%Y-%m}' for d in days})}, ensure_ascii=False))
    raise SystemExit

zone = dt.timezone(dt.timedelta(hours=a.tz))
stamp = lambda s: dt.datetime.fromisoformat(s).replace(tzinfo=zone).timestamp()
lo, hi = stamp(a.span[0]), stamp(a.span[-1]) + (86400 if len(a.span[-1]) == 10 else 0)
MARK = {'emoji': '', 'image': '[图]', 'video': '[视频]', 'system': ''}
out, seen, last, prev, day, size = [], [], None, 0, None, 0
for i, r in enumerate(rows):
    if not lo <= r.t < hi:
        continue
    seen.append(i); d = at(r.t)
    if d.date() != day:
        day, last = d.date(), None; out.append(f'\n## {day}')
    s = MARK.get(r.kind, ('🎙' if r.kind == 'voice' else '') + re.sub(r'https?://\S+', '[链接]', re.sub(r'\s+', ' ', r.text)).strip()[:200])
    if s:
        if last != r.me or r.t - prev > 1800:
            out.append((f'{d:%H:%M} ' if last is None or r.t - prev > 1800 else '') + ('A ' if r.me else 'B ') + s)
        else:
            out[-1] += ' / ' + s
        last = r.me; size += len(s) + 3
    prev = r.t
    if size > a.max:
        out.append(f'……读到 {d:%Y-%m-%d %H:%M:%S} 为止'); break
log.mkdir(parents=True, exist_ok=True)
(log / (re.sub(r'\W', '', ''.join(a.span)) + '.json')).write_text(json.dumps(seen), 'utf-8')
print('\n'.join(out)); print(f'[这次读了 {len(seen)} 条]')
