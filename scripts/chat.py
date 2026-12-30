"""读入聊天记录，给其他脚本共用。格式见 references/data.md。"""
import datetime as dt
import json
import sys
from collections import namedtuple

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding='utf-8', errors='replace')  # Windows 默认编码打不出部分字符

Row = namedtuple('Row', 't me kind text seconds')  # t 秒级时间戳；me 是否为用户本人；seconds 语音或通话时长


def load(chat, voices=None):
    msgs = json.load(open(chat, encoding='utf-8'))
    msgs = msgs['messages'] if isinstance(msgs, dict) else msgs
    said = {}
    if voices:
        doc = json.load(open(voices, encoding='utf-8'))
        for v in (doc['voices'] if isinstance(doc, dict) else doc):
            said[(v['create_time'], bool(v['is_sender']))] = (v.get('text') or v.get('wechat_text') or '', v.get('seconds') or 0)
    lack = {'create_time', 'is_sender', 'kind'} - set(msgs[0])
    assert not lack, f'聊天记录缺少字段 {lack}，先按 references/data.md 转换'
    rows = []
    for m in msgs:
        t, me, kind = m['create_time'], bool(m['is_sender']), m['kind']
        text, sec = m.get('text') or '', m.get('seconds') or 0
        if kind == 'voice':
            text, sec = said.get((t, me), ('', sec))
        rows.append(Row(t, me, kind, text, sec))
    return sorted(rows, key=lambda r: r.t)


def clock(tz_hours=8):
    tz = dt.timezone(dt.timedelta(hours=tz_hours))
    return lambda t: dt.datetime.fromtimestamp(t, tz)
