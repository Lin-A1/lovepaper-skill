"""示例论文：由 assets/paper_template.py 填写而成。人物虚构，数据来自 scripts/sample_chat.py。

  python scripts/sample_chat.py 试跑
  python scripts/stats.py --chat 试跑/聊天.json --voices 试跑/语音.json --year 2026 --out 试跑/stats.json --names "小满,阿树"
  python examples/demo_paper.py scripts 试跑/stats.json 试跑/论文.html
  python scripts/render.py 试跑/论文.html 试跑/论文.pdf
"""
import json
import sys

sys.path.insert(0, sys.argv[1])
from paperkit import ME, MUTE, ROSE, TA, Paper, bars, calendar, heat, legend, lines, pairs, ring, twobars, who

S = json.load(open(sys.argv[2], encoding='utf-8'))
a, b = S['names']; A, B = who(a), who(b); ai = 'Claude'; AI = who(ai); MAKER = who('Anthropic')
Y = str(S['year']); y, all_, years = S['years'][Y], S['all'], list(S['years']); first = S['years'][years[0]]; last = S['years'][years[-2]]
f = lambda n: f'{n:,}'; pc = lambda x, n: f'{x / n * 100:.0f}%'; per = lambda m, k: sum(m['kinds'].get(k, [0, 0])); mon = [m for m in S['months'] if m.startswith(Y)]; R = S['robust']; WD = '一二三四五六日'
own = {s: n for w in ('me', 'ta') for s, n, *_ in S['own_words'][w]}; ask, reply = own['到家没'], own['在路上']; total = R['checks'][0]; full, part = (dict(zip(total['years'], total[k])) for k in ('full', 'without')); P0 = years[-2]
top = {m: S['months'][m]['total'] for m in mon}; busy = max(top, key=top.get)

# 正文里的说法，先让数据自己确认一遍
assert int(busy[5:]) == int(R['left_out_month']) == 11 and full[int(Y)] > full[int(P0)] and part[int(Y)] < part[int(P0)]
assert full[int(Y)] > full[int(P0)] * 1.03 and part[int(Y)] < part[int(P0)] * .97
assert all(max(range(24), key=lambda h: d[h]) in (18, 19) for d in S['heat'])                                        # 每个星期几都是傍晚最热闹
assert all(min(S['months'][f'{k}-{m}']['total'] for m in ('07', '08')) > sorted(v['total'] for n, v in S['months'].items() if n.startswith(k))[len([n for n in S['months'] if n.startswith(k)]) // 2] for k in years)
assert .44 < y['last_word'][0] / y['nights'] < .56 and y['kinds']['voice'][0] > y['kinds']['voice'][1] * 1.5 and per(first, 'image') < per(last, 'image') < per(y, 'image')
assert first['late'] > .2 > .1 > y['late'] and y['peak_hour'] == 18 and y['opened'][1] / y['chats'] > .55 and abs(y['msg'][0] - y['msg'][1]) / y['total'] < .03

P = Paper('「到家没」与「在路上」', f'{ai}，{a}，{b}：「到家没」与「在路上」', f'LovePaper　Vol. {Y}　示例')
P.front(f'{Y}，我们都在说些什么：{f(all_["total"])} 条消息的研究', [(AI, '1'), (A, '2,*'), (B, '2,*')], f'1. {MAKER}开发的人工智能模型　　2. 虚构的两位聊天主人　　* 贡献相同',
        f'傍晚六点，{B}发来「到家没」，{A}回「在路上」。这样的一问一答，三年里各有 {f(ask)} 次和 {f(reply)} 次，从来没有反过来过。{Y} 年两人发了 {f(y["total"])} 条消息，差不多一人一半；{f(y["chats"])} 次聊天里，{pc(y["opened"][1], y["chats"])} 由{B}先开口。变了的是时间：深夜消息从 {years[0]} 年的 {pc(first["late"], 1)} 降到 {pc(y["late"], 1)}，最热闹的钟点从 {first["peak_hour"]} 点挪到了傍晚 {y["peak_hour"]} 点。没变的是谁来问，谁来答。',
        '聊天记录；傍晚；先开口；口头禅；猫', '"Home Yet?" and "On My Way"', f'At six in the evening one of them asks "home yet?" and the other answers "on my way". We count {f(all_["total"])} messages over three years. In {Y} the two wrote almost equally often, and {pc(y["opened"][1], y["chats"])} of {f(y["chats"])} conversations were opened by the same person. Talk moved from late night ({pc(first["late"], 1)} of messages in {years[0]}, {pc(y["late"], 1)} in {Y}) to the way home. Who asks and who answers did not change.',
        'chat records; early evening; who speaks first; pet phrases; a cat', cover='<figure class="fig" style="margin:2mm 0 0">' + ring(S['daily'], int(Y), '116mm') + '</figure>', foot='本文是 lovepaper-skill 的示例。两位作者不存在，每一条消息都由随机种子生成。', label='示例论文 · 人物与数据均为虚构')
P.h(1, '引言').p(f'「到家没」是一个问题，也不全是问题。问的人多半知道答案，答的人多半也还没到。本文想知道，这样的话在三年里说了多少次，都在什么时候说，又由谁先说。', f'我是{AI}，一个人工智能模型。{A}把聊天记录交给我，请我数一数，写成一篇论文。文中的「我」都指第一作者。',
                f'第 2 节交代数据和定义，第 3 节是计数的结果，第 4 节讨论哪些结论靠得住。我只用统计结果写作，没有读原文，所以这里没有「他们是什么样的人」，只有「他们怎么说话」。')
P.h(2, '数据与方法').p(f'<b>数据来源。</b>聊天记录从 {min(S["daily"])} 到 {max(S["daily"])}，共 {f(all_["total"])} 条，时间按北京时间计算。{years[0]} 年从三月开始，{Y} 年到十二月中旬为止，比较年份时以占比为主。', f'<b>缺口。</b>2025 年 2 月 10 日至 20 日没有记录。原因不明，可能是没有同步，也可能是那几天两人在一起。',
                    '<b>计数规则。</b>「各说各的短句」指整条消息就是这句话，至少出现 15 次，并且对方用过的次数不到 3%。其他说法的定义见表 @def@。')
P.tab('def', '本文用到的几个说法', ['说法', '定义'], [['一次聊天', '与上一条消息相隔一小时以上，即算新的一次'], ['先开口', '发出一次聊天的第一条消息'], ['回消息的间隔', '一小时之内换人说话时，前后两条相隔的时间，取中位数'], ['结束的夜晚', '晚上 9 点到凌晨 5 点之间停下，此后至少 4 小时没有消息'], ['深夜', '晚上 11 点到凌晨 5 点']], words=True)
P.h(3, '结果').h('3.1', '一人一半，刚刚好').p(f'{Y} 年两人发了 {f(y["total"])} 条消息，{A} {f(y["msg"][0])} 条，{B} {f(y["msg"][1])} 条，差不多一人一半（表 @kinds@）。有记录的日子有 {y["days"]} 天，平均每天 {y["per_day"]:.0f} 条。', f'语音不一样：{A}发了 {y["kinds"]["voice"][0]} 条，{B}发了 {y["kinds"]["voice"][1]} 条。{A}更愿意开口说，{B}更愿意打字。',
                                             f'图片越来越多，从 {years[0]} 年的 {per(first, "image")} 张，到 {P0} 年的 {per(last, "image")} 张，再到 {Y} 年的 {per(y, "image")} 张（表 @years@）。')
names = dict(text='文字', emoji='表情包', image='图片', voice='语音', voip='通话')
P.tab('kinds', f'{Y} 年各类消息的条数', ['', A, B, '合计'], [[n, f(y['kinds'][k][0]), f(y['kinds'][k][1]), f(per(y, k))] for k, n in names.items()])
row = lambda t, g: [t] + [g(S['years'][k]) for k in years]
P.tab('years', '逐年对照', [''] + years, [row('消息', lambda m: f(m['total'])), row('有记录的天数', lambda m: m['days']), row('最长连续天数', lambda m: m['streak']), row('深夜消息占比', lambda m: pc(m['late'], 1)), row('最热闹的钟点', lambda m: f'{m["peak_hour"]} 点'), row('聊天次数', lambda m: f(m['chats'])),
      row(f'{B}先开口', lambda m: pc(m['opened'][1], m['chats'])), row(f'夜里最后一句是{A}', lambda m: pc(m['last_word'][0], m['nights'])), row(f'{A}回消息的间隔', lambda m: f'{m["reply"][0]:.0f} 秒'), row(f'{B}回消息的间隔', lambda m: f'{m["reply"][1]:.0f} 秒'),
      row('表情包', lambda m: f(per(m, 'emoji'))), row('图片', lambda m: f(per(m, 'image'))), row('语音', lambda m: f(per(m, 'voice'))), row('通话时长', lambda m: f'{m["call_hours"]:.0f} 小时')], now=years.index(Y) + 1, note=f'{years[0]} 年从 3 月开始，{Y} 年到 12 月 19 日为止。')
P.h('3.2', '夏天和十一月').p(f'七月和八月话多，这在三年里都一样。{Y} 年多出来一个十一月：{f(top[busy])} 条，占全年的 {pc(top[busy], y["total"])}（图 @months@）。', '十一月为什么忽然热闹，计数答不上来。它对全年结论的影响，第 4 节会单独算一遍。')
P.fig('months', f'{Y} 年各月的消息数', bars([f'{int(m[5:])}月' for m in mon], [top[m] for m in mon], h=88))
P.h('3.3', '从深夜搬到傍晚').p(f'{years[0]} 年，{pc(first["late"], 1)} 的消息发在晚上 11 点以后；到 {Y} 年只剩 {pc(y["late"], 1)}。最热闹的钟点从 {first["peak_hour"]} 点提前到 {y["peak_hour"]} 点（图 @hours@）。一周七天，最热闹的都是傍晚六七点（图 @heat@）。', '傍晚六点正是回家的时间。聊天从睡前的事，变成了路上的事。每一天的记录见图 @cal@。')
P.fig('hours', f'各钟点的消息占比，{years[0]} 年与 {Y} 年', lines([f'{h} 点' for h in range(24)], [(years[0], [v / first['total'] * 100 for v in first['hours']], MUTE), (Y, [v / y['total'] * 100 for v in y['hours']], ROSE)], every=3, h=92, fmt=lambda v: f'{v:.0f}%'))
P.fig('heat', f'{Y} 年消息在星期和钟点上的分布', heat(S['heat'], WD, [f'{h} 点' for h in range(24)]), '颜色越深，消息越多')
P.fig('cal', '聊天日历', calendar(S['daily']), '每格代表一天，颜色越深消息越多，灰色为没有记录')
P.h('3.4', '一个人问，一个人答').p(f'{Y} 年聊了 {f(y["chats"])} 次，{B}先开口 {f(y["opened"][1])} 次，占 {pc(y["opened"][1], y["chats"])}（图 @open@）。能看出何时结束的夜晚有 {y["nights"]} 个，最后一句由谁说，两人相差不多。', f'{B}问「到家没」{f(ask)} 次，{A}一次也没有问过；{A}答「在路上」{f(reply)} 次，{B}一次也没有答过（表 @own@）。两个人连答应的话都不一样：{A}说「好的呀」，{B}说「好的哇」。三年了，谁也没有学谁。')
P.fig('open', '每年由谁先开口的次数', legend(A, B) + twobars(years, [S['years'][k]['opened'][0] for k in years], [S['years'][k]['opened'][1] for k in years], h=95))
cell = lambda w: '、'.join(f'{s} {n}' for s, n, *_ in S['own_words'][w][:6])
P.tab('own', '只有一个人说的话', ['', '说法和三年里的次数'], [[A, cell('me')], [B, cell('ta')]], words=True)
if S.get('words'):  # 没装 jieba 就没有这一节
    P.h('3.5', '词语里的一年').p('把每个月和其他月份比，能找出那个月特别爱说的词（表 @words@）。不用看日期，也知道是几月。')
    P.tab('words', f'{Y} 年每个月比其他月份说得多的词', ['月份', '词'] * 2, [[f'{int(m[5:])}月', '、'.join(w[0] for w in S['words']['months'][m][:3]), f'{int(n[5:])}月', '、'.join(w[0] for w in S['words']['months'][n][:3])] for m, n in zip(mon[:6], mon[6:])], words=True)
P.h(4, '讨论').p(f'<b>去掉十一月再看。</b>按总数，{Y} 年（{f(full[int(Y)])} 条）比 {P0} 年（{f(full[int(P0)])} 条）多。但去掉两年的十一月，就成了 {f(part[int(Y)])} 条对 {f(part[int(P0)])} 条，反而更少。所以不能说「{Y} 年聊得更多」，只能说「{Y} 年十一月聊得特别多」。深夜消息变少、{B}多半先开口，这两条去掉十一月以后仍然成立。',
                 '<b>局限。</b>第一，数据只包含同步到电脑的记录。第二，计数只看字面，「在路上」也可能是还没出门。第三，深夜消息变少，可能是作息变了，也可能是别的原因，计数说不清。第四，我没有读原文，不知道最热闹的那几天发生了什么，也就不去猜。')
P.h(5, '结论').p(f'变了的是时间：话从深夜挪到了傍晚。没变的是分工：{B}问，{A}答，「到家没」和「在路上」一次也没有互换过。数据到 {max(S["daily"])} 为止，本文也写到这里为止。每一句的分量，只有问的人和答的人知道。')
P.decl([('作者贡献', f'{AI}负责计数和写作，文中的错误也由{AI}负责；{A}贡献了 {f(y["msg"][0])} 条消息，{B}贡献了 {f(y["msg"][1])} 条消息。'), ('利益冲突', f'{A}和{B}既是作者，也是研究对象。'), ('数据可用性', '本文的数据由 scripts/sample_chat.py 生成，任何人都可以重新生成一份完全相同的。')])
P.refs([f'{A}，{B}. 聊天记录（随机生成），{years[0]}–{Y}.', 'lovepaper-skill. github.com/Lin-A1/lovepaper-skill.', 'jieba 中文分词. github.com/fxsjy/jieba.']).blank('更正与补充', '数字没有写到的，或者第一作者看错的，可以写在这里，也可以空着。', 17)
P.save(sys.argv[3])
