"""造一份假的聊天记录，用来试跑整套流程，也是 examples/ 里示例论文的数据。

  python sample_chat.py 输出文件夹

两个人都是虚构的，每条消息都由固定的随机种子生成，和任何真人无关。
"""
import datetime as dt
import json
import random
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding='utf-8', errors='replace')  # Windows 默认编码打不出部分字符

g = random.Random(8); tz = dt.timezone(dt.timedelta(hours=8)); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); M, V = [], []
SEASON = {'春': ['樱花开了', '去放风筝吗', '花粉过敏了', '春笋真鲜', '楼下樱花全落了'], '夏': ['买了半个西瓜', '台风天', '空调坏了', '西瓜好甜', '蚊子好多'],
          '秋': ['桂花好香', '螃蟹到了', '换了厚被子', '捡了一片银杏叶', '桂花糕买到了'], '冬': ['下雪了', '今晚火锅', '围巾丢了', '火锅排队两小时', '手套破了']}
DAILY = ['吃饭了吗', '刚开完会', '周末去哪', '这个好看', '猫又把杯子推下去了', '晚点说', '电影几点', '帮我拿个快递', '今天好累', '你看这个', '下次带你去', '早点睡', '猫睡着了', '我也想吃', '地铁好挤', '笑死', '带伞没有', '真的假的']
MINE, THEIRS = ['在路上', '好的呀', '马上', '妙啊', '稍等'], ['到家没', '好的哇', '来啦', '晓得', '冲呀']   # 各说各的短句，本人和对方
HOURS = {2024: ([8, 12, 18, 21, 22, 23, 0, 1], [2, 4, 6, 8, 8, 6, 4, 2]), 2025: ([8, 12, 18, 20, 21, 22, 23, 0], [2, 4, 6, 6, 7, 6, 4, 1]), 2026: ([7, 8, 12, 18, 19, 20, 21, 22, 23], [2, 5, 7, 10, 7, 6, 6, 3, 2])}
BUSY = [1, .8, .9, .9, 1, 1.3, 2.1, 1.9, 1, .9, 1, .9]   # 夏天话多


def put(t, me, kind, text='', **more):
    M.append(dict(create_time=int(t.timestamp()), is_sender=me, kind=kind, text=text, **more))


day, end, n = dt.datetime(2024, 3, 1, tzinfo=tz), dt.datetime(2026, 12, 20, tzinfo=tz), 0
while day < end:
    y, m = day.year, day.month; level = BUSY[m - 1] * {2024: 1, 2025: 1.05, 2026: 1.0}[y] * (3.6 if (y, m) == (2026, 11) else 1)   # 2026 年的增长全靠 11 月
    away = dt.date(2025, 2, 10) <= day.date() <= dt.date(2025, 2, 20)
    talks = 0 if away or g.random() < .13 else 1 + sum(g.random() < level * .32 for _ in range(7 if (y, m) == (2026, 11) else 4))
    for hour in g.choices(*HOURS[y], k=talks):
        t = day + dt.timedelta(hours=hour, minutes=g.randrange(60)); me = g.random() < .41; pool = SEASON['冬春夏秋'[m % 12 // 3]]; home = hour in (18, 19) and g.random() < .55
        for k in range(int(g.lognormvariate(2.2, .6)) + 2):
            t += dt.timedelta(seconds=int(g.expovariate(1 / 22)) + 2)
            if home and k < 2:
                put(t, k == 1, 'text', ['到家没', '在路上'][k]); me = True; continue
            me = me if g.random() < .38 else not me
            kind = g.choices(['text', 'emoji', 'image', 'voice', 'voip'], [80, 9 + 3 * (y - 2024), 4 + 2 * (y - 2024), 5 if me else 2, .5])[0]
            if kind == 'text':
                r = g.random(); s = g.choices(MINE if me else THEIRS, [4, 3, 2, 2, 1])[0] if r < .16 else g.choice(pool) if r < .34 else g.choice(DAILY)
                put(t, me, kind, s)
            elif kind == 'voice':
                sec = g.randrange(2, 34); put(t, me, kind); V.append(dict(create_time=M[-1]['create_time'], is_sender=me, seconds=sec, text=g.choice(DAILY + pool)))
            elif kind == 'voip':
                sec = g.randrange(60, 4200); put(t, me, kind, seconds=sec); t += dt.timedelta(seconds=sec)
            else:
                put(t, me, kind)
    day += dt.timedelta(1)
json.dump({'count': len(M), 'messages': M}, open(out / '聊天.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({'voices': V}, open(out / '语音.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(M), '条假消息，写在', out)
