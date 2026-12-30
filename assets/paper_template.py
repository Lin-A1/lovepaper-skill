"""论文骨架：复制到工作目录，把【】里的话换成自己写的。数字一律从 stats.json 里取，不要手打。

  python paper_template.py <skill 的 scripts 目录> stats.json 论文.html [已读.json]

已读.json 是 read.py --count 打印的那一行。没有读原文就不要写第 4 节，也不要写读过。
"""
import json
import sys

sys.path.insert(0, sys.argv[1])
from paperkit import ME, MUTE, ROSE, TA, Paper, bars, calendar, heat, legend, lines, pairs, ring, twobars, who

S = json.load(open(sys.argv[2], encoding='utf-8')); seen = json.load(open(sys.argv[4], encoding='utf-8')) if len(sys.argv) > 4 else None
a, b = S['names']; A, B = who(a), who(b); Y = str(S['year']); y, all_, years = S['years'][Y], S['all'], list(S['years']); f = lambda n: f'{n:,}'; pc = lambda a, b: f'{a / b * 100:.0f}%'
kind = lambda m, k: m['kinds'].get(k, [0, 0]); per = lambda m, k: sum(kind(m, k)); mon = [m for m in S['months'] if m.startswith(Y)]; R = S['robust']; WD = '一二三四五六日'
APP = '微信'  # 换成实际用的软件
SYS = '，包含系统提示，因此略多于两人消息之和' if all_['total'] > sum(all_['msg']) else ''
shaky = [c['what'] for c in R['checks'] if c['flips_against'] or c['crosses_half']]

# 如实写：谁写的这篇论文就署谁，不要照抄例子
ai = '【写这篇论文的 AI，例如 Claude、GPT、Gemini】'
MAKER = who('【开发它的公司或团队】')
SERVICE = MAKER  # 实际处理文字的服务。经第三方转接就写全；模型跑在用户自己的电脑上就写 None
AI = who(ai); VIA = f'经过{SERVICE}的服务处理' if SERVICE else '只在本机处理'

P = Paper('【标题：从两个人自己的话里来】', f'{ai}，{a}，{b}：【标题】', f'LovePaper　Vol. {Y}')
P.front(f'{Y}，我们都在说些什么：{f(all_["total"])} 条消息的研究', [(AI, '1'), (A, '2,*'), (B, '2,*')], f'1. {MAKER}开发的人工智能模型　　2. 聊天记录的两位主人　　* 贡献相同',
        f'【两三句把人带进来】{Y} 年有 {f(y["total"])} 条，{A} {f(y["msg"][0])} 条，{B} {f(y["msg"][1])} 条；{f(y["chats"])} 次聊天里，{pc(y["opened"][1], y["chats"])} 由{B}先开口。【变了什么，什么没变】', '【五到七个词】', '【English title】', '【English abstract】', '【keywords】',
        cover='<figure class="fig" style="margin:2mm 0 0">' + ring(S['daily'], int(Y)) + '</figure>', foot=f'收稿日期：{min(S["daily"])}（第一条消息）　　定稿日期：{max(S["daily"])}　　通讯方式：{APP}')
P.h(1, '引言').p('【从一个具体的问题或一对词开始】', f'我是{AI}，一个人工智能模型。【谁把记录交给我，请我做什么】文中的「我」都指第一作者。', '【先数后读，各节写什么】')
P.h(2, '数据与方法').p(f'<b>数据来源。</b>【怎么导出】时间按北京时间计算。总数 {f(all_["total"])} 条{SYS}。【哪些没有同步到】', '<b>计数规则。</b>【分词、比较用词的方法】其他说法的定义见表 @def@。',
                    *([f'<b>阅读。</b>计数之外，我读了 {f(seen["read"])} 条原文，约占 {seen["share"] * 100:.0f}%，分布在 {seen["days"]} 天里。读哪些天由我挑选，不是随机抽样，所以第 4 节是印象，不是统计结果。【谁授权】【哪些内容读到了也不写】'] if seen else []))
P.tab('def', '本文用到的几个说法', ['说法', '定义'], [['一次聊天', '与上一条消息相隔一小时以上，即算新的一次'], ['先开口', '发出一次聊天的第一条消息'], ['回消息的间隔', '一小时之内换人说话时，前后两条相隔的时间，取中位数'], ['结束的夜晚', '晚上 9 点到凌晨 5 点之间停下，此后至少 4 小时没有消息'], ['深夜', '晚上 11 点到凌晨 5 点']], words=True)
P.h(3, '结果').h('3.1', '【说了多少】').p(f'{Y} 年共有 {f(y["total"])} 条消息（表 @kinds@），有记录的日子 {y["days"]} 天。逐年对照见表 @years@，逐月见图 @months@。【一句解释】')
names = dict(text='文字', emoji='表情包', image='图片', voice='语音', voip='通话', video='视频', quote='引用')
P.tab('kinds', f'{Y} 年各类消息的条数', ['', A, B, '合计'], [[n, f(kind(y, k)[0]), f(kind(y, k)[1]), f(per(y, k))] for k, n in names.items() if per(y, k)])
row = lambda t, g: [t] + [g(S['years'][k]) if S['years'][k] else '–' for k in years]
P.tab('years', '逐年对照', [''] + years, [row('消息', lambda m: f(m['total'])), row('有记录的天数', lambda m: m['days']), row('深夜消息占比', lambda m: f'{m["late"] * 100:.0f}%'), row('最热闹的钟点', lambda m: f'{m["peak_hour"]} 点'), row('聊天次数', lambda m: f(m['chats'])),
      row(f'{B}先开口', lambda m: pc(m['opened'][1], m['chats'])), row(f'夜里最后一句是{A}', lambda m: pc(m['last_word'][0], m['nights']) if m['nights'] else '–'), row(f'{A} 回消息的间隔', lambda m: f'{m["reply"][0]:.0f} 秒'), row(f'{B}回消息的间隔', lambda m: f'{m["reply"][1]:.0f} 秒'),
      row('表情包', lambda m: f(per(m, 'emoji'))), row('图片', lambda m: f(per(m, 'image'))), row('语音', lambda m: f(per(m, 'voice')))], now=years.index(Y) + 1)
P.fig('months', f'{Y} 年各月的消息数', bars([f'{int(m[5:])}月' for m in mon], [S['months'][m]['total'] for m in mon]))
P.h('3.2', '【谁先开口，谁来接话】').p(f'{Y} 年聊了 {f(y["chats"])} 次，{B}先开口 {f(y["opened"][1])} 次。能看出何时结束的夜晚有 {y["nights"]} 个，{A} 说最后一句的有 {y["last_word"][0]} 个。【一句解释】')
P.h('3.3', '【什么时候在说话】').p(f'最热闹的钟点是 {y["peak_hour"]} 点（图 @hours@），星期和钟点的分布见图 @heat@，每一天见图 @cal@。【一句解释】')
first = years[0]
P.fig('hours', f'各钟点的消息占比，{first} 年与 {Y} 年', lines([f'{h} 点' for h in range(24)], [(first, [v / S['years'][first]['total'] * 100 for v in S['years'][first]['hours']], MUTE), (Y, [v / y['total'] * 100 for v in y['hours']], ROSE)], every=3, fmt=lambda v: f'{v:.0f}%'))
P.fig('heat', f'{Y} 年消息在星期和钟点上的分布', heat(S['heat'], WD, [f'{h} 点' for h in range(24)]), '颜色越深，消息越多')
P.fig('cal', '聊天日历', calendar(S['daily']), '每格代表一天，颜色越深消息越多，灰色为没有记录')
P.h('3.4', '【怎么说话】').p('两人各说各的短句见表 @own@。【哪些是学来的，哪些一直没有混】')
cell = lambda w: '、'.join(f'{s} {n}' for s, n, *_ in S['own_words'][w][:12]) or '–'
P.tab('own', '只有一个人爱说的话', ['', '说法和次数'], [[A, cell('me')], [B, cell('ta')]], '整条消息就是这个说法才计数；对方用过的次数不到 3%。', words=True)
if S.get('words'):
    P.p('两人用词的差别见图 @say@。【一句解释】')
    both = {w: c for w, c in S['words']['year']}; P.fig('say', f'{Y} 年两人更常说的词', legend(A, B) + pairs([(w, c, d) for w, c, d in S['words']['me_more'][:6]] + [(w, d, c) for w, c, d in S['words']['ta_more'][:6]], ' 条'))
if seen:
    P.h(4, '我读到的两个人').p('【只写读过原文才知道的事。引用要短、无害、两个人都有，并写进 引用.json】', '【计数会看错的地方：最热闹的一天、断掉的那几天，原来是怎么回事】', '【我不知道的】')
n = 5 if seen else 4
P.h(n, '讨论').p(f'<b>去掉 {int(R["left_out_month"])} 月再看。</b>这个月占全年的 {R["share_of_year"] * 100:.0f}%，因此去掉它又算了一遍。' + (f'{"、".join(shaky)}的结论会因此改变，不能写成全年的结论。【写清楚怎么变】' if shaky else '主要结论没有改变。'), '<b>局限。</b>【没有同步到的记录；转写误差；只看字面；第一作者只能从文字认识这两个人】')
P.h(n + 1, '结论').p(f'【变了的，没变的】数据到 {max(S["daily"])} 为止，本文也写到这里为止。每一条的分量，只有说的人和听的人知道。')
P.decl([('作者贡献', f'{AI}负责计数和写作，文中的错误也由{AI}负责；{A} 贡献了 {f(y["msg"][0])} 条消息，{B}贡献了 {f(y["msg"][1])} 条消息。'), ('利益冲突', f'{A} 和{B}既是作者，也是研究对象。第一作者受其中一方之托写作，若有偏向，责任在第一作者。'), ('数据可用性', '原始聊天记录不对外公开。' + (f'第一作者读到的内容{VIA}。' if seen else f'第一作者没有读原文，只看到统计结果，统计结果{VIA}。'))])
P.refs([f'{A}，{B}. {APP}聊天记录，{first}–{Y}. 未公开.', '【用到的工具和方法】']).blank('更正与补充', '数字没有写到的，或者第一作者看错的，可以写在这里，也可以空着。')
P.save(sys.argv[3])
