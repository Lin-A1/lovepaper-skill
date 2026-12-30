"""造一份假的聊天记录，用来试跑整套流程，也是 examples/ 里示例论文和封面的数据。

  python sample_chat.py 输出文件夹 [--who 恋人|时差|妈妈|老友]

所有人都是虚构的，每条消息都由固定的随机种子生成，和任何真人无关。
"""
import argparse
import datetime as dt
import json
import random
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding='utf-8', errors='replace')  # Windows 默认编码打不出部分字符

EVERYDAY = ['吃饭了吗', '刚开完会', '周末去哪', '这个好看', '猫又把杯子推下去了', '晚点说', '电影几点', '帮我拿个快递', '今天好累', '你看这个', '下次带你去', '早点睡', '猫睡着了', '我也想吃', '地铁好挤', '笑死', '带伞没有', '真的假的']
SEASON = {'春': ['樱花开了', '去放风筝吗', '花粉过敏了', '春笋真鲜', '楼下樱花全落了'], '夏': ['买了半个西瓜', '台风天', '空调坏了', '西瓜好甜', '蚊子好多'],
          '秋': ['桂花好香', '螃蟹到了', '换了厚被子', '捡了一片银杏叶', '桂花糕买到了'], '冬': ['下雪了', '今晚火锅', '围巾丢了', '火锅排队两小时', '手套破了']}
# hours：各年在哪些钟点聊、各占多少；busy：十二个月的热闹程度；ask：对方问、本人答的一对话，以及在哪些钟点说
WHO = {
    '恋人': dict(seed=8, mine=['在路上', '好的呀', '马上', '妙啊', '稍等'], theirs=['到家没', '好的哇', '来啦', '晓得', '冲呀'], daily=EVERYDAY, ask=('到家没', '在路上', (18, 19)), me_opens=.41, skip=.13, more=.32, long=2.2,
               hours={2024: ([8, 12, 18, 21, 22, 23, 0, 1], [2, 4, 6, 8, 8, 6, 4, 2]), 2025: ([8, 12, 18, 20, 21, 22, 23, 0], [2, 4, 6, 6, 7, 6, 4, 1]), 2026: ([7, 8, 12, 18, 19, 20, 21, 22, 23], [2, 5, 7, 10, 7, 6, 6, 3, 2])},
               busy=[1, .8, .9, .9, 1, 1.3, 2.1, 1.9, 1, .9, 1, .9], level={2024: 1, 2025: 1.05, 2026: 1.0}),
    '时差': dict(seed=3, mine=['刚天亮', '先睡了', '想吃家里的面', '收到'], theirs=['你那边几点', '早点休息', '寄给你了', '月亮好圆'], daily=['图书馆关门了', '今天又下雨', '还有几天回来', '这边的面包好硬', '刚下课', '论文写完了', '机票好贵', '倒计时', '视频吗', '你那边冷吗'],
               ask=('你那边几点', '刚天亮', (6, 7, 14, 15, 22, 23)), me_opens=.5, skip=.05, more=.5, long=2.0, hours={y: (list(range(24)), [7, 5, 3, 2, 2, 4, 7, 8, 7, 4, 3, 3, 4, 5, 7, 7, 4, 3, 3, 4, 5, 7, 9, 8]) for y in (2024, 2025, 2026)},
               busy=[1, 1.1, 1, 1, 1, .8, .5, .5, 1.3, 1.4, 1.2, 1.1], level={2024: .9, 2025: 1, 2026: 1.1}),
    '妈妈': dict(seed=5, mine=['吃啦', '知道啦', '在忙', '好的妈'], theirs=['吃饭没', '多穿点', '钱够不够', '妈给你寄'], daily=['家里的花开了', '你爸又买鱼了', '什么时候回来', '天气预报说要降温', '寄了腊肉', '早点睡', '楼下阿姨问你好', '快递到了没'], ask=('吃饭没', '吃啦', (7, 8, 12, 18, 19, 20)), me_opens=.22, skip=.1, more=.3, long=1.5,
               hours={y: ([7, 8, 12, 18, 19, 20], [5, 4, 6, 5, 8, 6]) for y in (2024, 2025, 2026)}, busy=[1.8, 2.6, .7, 1, .9, 1, .8, .9, 1.6, 1.8, .9, 1.2], level={2024: .8, 2025: 1, 2026: 1.2}),
    '老友': dict(seed=11, mine=['哈哈哈哈', '不至于', '速来', '绝了绝了'], theirs=['救命', '展开说说', '我请', '离谱'], daily=['今晚有空没', '老地方', '你听这首', '又加班', '票抢到了', '演唱会几点', '我到了', '你人呢', '下周约', '笑出声了', '帮我看看这件'], ask=('你人呢', '两分钟', (19, 20)), me_opens=.52, skip=.3, more=.38, long=2.7,
               hours={y: ([12, 15, 19, 20, 21, 22, 23, 0, 1], [2, 2, 3, 5, 7, 9, 8, 5, 3]) for y in (2024, 2025, 2026)}, busy=[1, .7, 1, 1.2, 1.5, 1.1, 1.6, 1.4, .9, 1.3, .8, 1.2], level={2024: .9, 2025: 1, 2026: 1.1}),
}
p = argparse.ArgumentParser()
p.add_argument('out'); p.add_argument('--who', default='恋人', choices=WHO)
a = p.parse_args(); w = WHO[a.who]
g = random.Random(w['seed']); tz = dt.timezone(dt.timedelta(hours=8)); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); M, V = [], []


def put(t, me, kind, text='', **more):
    M.append(dict(create_time=int(t.timestamp()), is_sender=me, kind=kind, text=text, **more))


day, end = dt.datetime(2024, 3, 1, tzinfo=tz), dt.datetime(2026, 12, 20, tzinfo=tz)
while day < end:
    y, m = day.year, day.month; november = a.who == '恋人' and (y, m) == (2026, 11)   # 2026 年的增长全靠 11 月，用来检验「去掉最热闹的月份」
    level = w['busy'][m - 1] * w['level'][y] * (3.6 if november else 1)
    away = a.who == '恋人' and dt.date(2025, 2, 10) <= day.date() <= dt.date(2025, 2, 20)
    talks = 0 if away or g.random() < w['skip'] else 1 + sum(g.random() < level * w['more'] for _ in range(7 if november else 4))
    for hour in g.choices(*w['hours'][y], k=talks):
        t = day + dt.timedelta(hours=hour, minutes=g.randrange(60)); me = g.random() < w['me_opens']; pool = SEASON['冬春夏秋'[m % 12 // 3]]; ritual = hour in w['ask'][2] and g.random() < .55
        for k in range(int(g.lognormvariate(w['long'], .6)) + 2):
            t += dt.timedelta(seconds=int(g.expovariate(1 / 22)) + 2)
            if ritual and k < 2:
                put(t, k == 1, 'text', w['ask'][k]); me = True; continue
            me = me if g.random() < .38 else not me
            kind = g.choices(['text', 'emoji', 'image', 'voice', 'voip'], [80, 9 + 3 * (y - 2024), 4 + 2 * (y - 2024), 5 if me else 2, .5])[0]
            if kind == 'text':
                r = g.random(); mine = w['mine'] if me else w['theirs']; s = g.choices(mine, [4, 3, 2, 2, 1][:len(mine)])[0] if r < .16 else g.choice(pool) if r < .34 else g.choice(w['daily'])
                put(t, me, kind, s)
            elif kind == 'voice':
                sec = g.randrange(2, 34); put(t, me, kind); V.append(dict(create_time=M[-1]['create_time'], is_sender=me, seconds=sec, text=g.choice(w['daily'] + pool)))
            elif kind == 'voip':
                sec = g.randrange(60, 4200); put(t, me, kind, seconds=sec); t += dt.timedelta(seconds=sec)
            else:
                put(t, me, kind)
    day += dt.timedelta(1)
json.dump({'count': len(M), 'messages': M}, open(out / '聊天.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({'voices': V}, open(out / '语音.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(M), '条假消息，写在', out)
