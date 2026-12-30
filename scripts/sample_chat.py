"""造一份假的聊天记录，用来试跑整套流程。全部随机生成，和任何真人无关。

  python sample_chat.py 输出文件夹
"""
import datetime as dt
import json
import random
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding='utf-8', errors='replace')  # Windows 默认编码打不出部分字符

g = random.Random(7); tz = dt.timezone(dt.timedelta(hours=8)); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); M, V = [], []
COMMON = '吃饭了吗 今天好热 我在路上 晚点说 周末去哪 这个好看 哈哈哈 刚下班 明天开会 看电影吗 买了西瓜 到家了 下雨了 带伞没有 早点睡'.split()
MINE, THEIRS = ['好滴', '收到', '在的'], ['好嘀', '晓得', '来了']
day = dt.datetime(2024, 3, 1, tzinfo=tz)
while day < dt.datetime(2026, 12, 20, tzinfo=tz):
    late = day.year == 2024; busy = 4 if (day.year, day.month) == (2026, 11) else 1
    for _ in range(g.choice([0, 1, 1, 2]) * busy):
        t = day + dt.timedelta(hours=g.choice([0, 1, 22, 23] if late else [9, 12, 18, 21]), minutes=g.randrange(60)); me = g.random() < .45
        for _ in range(g.randrange(3, 16)):
            t += dt.timedelta(seconds=g.randrange(3, 90)); me = me if g.random() < .4 else not me; k = g.choices(['text', 'emoji', 'image', 'voice', 'voip'], [80, 10, 5, 4, 1])[0]; m = dict(create_time=int(t.timestamp()), is_sender=me, kind=k, text='')
            if k == 'text':
                m['text'] = g.choice(MINE if me else THEIRS) if g.random() < .2 else g.choice(COMMON)
            if k == 'voip':
                m['seconds'] = g.randrange(30, 3000)
            if k == 'voice':
                V.append(dict(create_time=m['create_time'], is_sender=me, seconds=g.randrange(2, 30), text=g.choice(COMMON)))
            M.append(m)
    day += dt.timedelta(1)
json.dump({'count': len(M), 'messages': M}, open(out / '聊天.json', 'w', encoding='utf-8'), ensure_ascii=False); json.dump({'voices': V}, open(out / '语音.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(M), '条假消息，写在', out)
