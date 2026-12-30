"""交付前的检查，有一项不过就以非零退出。只打印问题，不打印聊天内容。

  python check.py 新论文.pdf [--old 旧版/] [--explained 说明.json] [--ban 不能出现的词.txt]
                  [--chat 聊天.json --quotes 引用.json [--section 起始标题 结束标题]]

说明.json   {"旧数字": "为什么新版没有"}
引用.json   [{"date": "2026-06-01", "who": "me 或 ta", "text": "原话"}]
"""
import argparse
import json
import re
import sys
from pathlib import Path

import pymupdf

from chat import clock, load

p = argparse.ArgumentParser()
p.add_argument('pdf'); p.add_argument('--old'); p.add_argument('--explained'); p.add_argument('--ban'); p.add_argument('--chat'); p.add_argument('--voices')
p.add_argument('--quotes'); p.add_argument('--section', nargs=2); p.add_argument('--tz', type=float, default=8)
a = p.parse_args(); bad = 0
squeeze = lambda s: re.sub(r'\s', '', s)
doc = pymupdf.open(a.pdf); pages = [x.get_text() for x in doc]; text = squeeze(''.join(pages))


def say(name, problems):
    global bad
    bad += len(problems); print(f'{"不过" if problems else "通过"}  {name}', *problems[:30], sep='\n        ' if problems else '')


numbers = lambda s: set(re.findall(r'\d+(?:\.\d+)?%?', re.sub(r'(?<=\d),(?=\d{3})', '', s)))
if a.old:
    have = set().union(*map(numbers, pages)); why = json.load(open(a.explained, encoding='utf-8')) if a.explained else {}
    for f in sorted(Path(a.old).glob('*.pdf')):
        lost = [f'第 {i} 页 {n}：{re.sub(chr(10), " ", b[4])[:50]}' for i, q in enumerate(pymupdf.open(f), 1) for b in q.get_text('blocks') for n in sorted(numbers(b[4]) - have - set(why))]
        say(f'旧版的数字都还在：{f.name}', lost)
if a.ban:
    say('没有不该出现的词', [w for w in Path(a.ban).read_text('utf-8').split() if w in text])
SECRET = {'身份证号': r'(?<!\d)\d{17}[\dXx](?!\d)', '手机号': r'(?<!\d)1[3-9]\d{9}(?!\d)', '密钥': r'\b(?:sk|ghp|AKIA)[-_]?[A-Za-z0-9]{16,}', '微信号': r'wxid_\w+'}
say('没有证件号、手机号和密钥', [k for k, v in SECRET.items() if any(re.search(v, x) for x in pages)])
quoted = ''.join(squeeze(q['text']) for q in json.load(open(a.quotes, encoding='utf-8'))) if a.quotes else ''
say('没有留下模板的占位文字', [m for m in sorted(set(re.findall('【[^】]*】?', text))) if m not in quoted])
cover = not re.search(r'·\s*1\s*·', pages[0])   # 第一页没有页码，就是封面
say('页码连续', [f'第 {i} 页' for i, x in enumerate(pages[cover:], 1) if not re.search(rf'·\s*{i}\s*·', x)])
if a.quotes:
    if not a.chat:
        sys.exit('核对引用要同时给 --chat')
    at = clock(a.tz); said = {}
    for r in load(a.chat, a.voices):
        said.setdefault((f'{at(r.t):%Y-%m-%d}', r.me), []).append(r.text)
    Q = json.load(open(a.quotes, encoding='utf-8'))
    say('引用的原话，日期、说话人和文字都对得上', [f"{q['date']} {q['who']} {q['text']}" for q in Q if not any(q['text'] in t for t in said.get((q['date'], q['who'] == 'me'), []))])
    say('列出的引用都印了', [q['text'] for q in Q if squeeze(q['text']) not in text])
    if a.section:
        i = text.index(squeeze(a.section[0])); j = text.index(squeeze(a.section[1]), i)
        extra = set(re.findall('「(.+?)」', text[i:j])) - {squeeze(q['text']) for q in Q}
        print('请人工确认，这一节里带引号、但不在引用清单里的：', '、'.join(sorted(extra)) or '没有')
sys.exit(bad > 0)
