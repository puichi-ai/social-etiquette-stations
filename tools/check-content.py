# -*- coding: utf-8 -*-
"""
check-content.py — 內容自查：題庫完整性 + 同場景題目重覆 + 選項太接近

用法： python tools/check-content.py
"""
import collections
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'social-etiquette-stations.html')

c = io.open(HTML, encoding='utf-8').read()
js = re.search(r'(?s)<script>(.*?)</script>', c).group(1)

print('=== 語法 ===')
print('U+FFFD        :', c.count('\ufffd'))
print('外部資源      :', len(re.findall(r'(src|href)="https?://', c)))
print('大括號 { }    :', js.count('{'), '/', js.count('}'))
print('小括號 ( )    :', js.count('('), '/', js.count(')'))
print('反引號 `      :', js.count('`'))

# ---- 抽題庫 ----
block = re.search(r'(?s)const QUESTIONS = \[(.*?)\n\];', js).group(1)
qs = []
for m in re.finditer(r'\{id:"([a-z]\d)".*?(?=\{id:"|\Z)', block, re.S):
    raw = m.group(0)
    q = {'id': m.group(1)}
    for k in ('station', 'target', 'scene', 'type', 'prompt', 'ans', 'hint'):
        mm = re.search(k + r':"([^"]*)"', raw)
        q[k] = mm.group(1) if mm else ''
    q['hard'] = 'hard:true' in raw
    mm = re.search(r'wrong:\[([^\]]*)\]', raw)
    q['wrong'] = re.findall(r'"([^"]*)"', mm.group(1)) if mm else []
    qs.append(q)

print('\n=== 題庫 ===')
print('題數:', len(qs))
dup = [k for k, v in collections.Counter(q['id'] for q in qs).items() if v > 1]
print('重複 id:', dup if dup else '冇')
noans = [q['id'] for q in qs if not q['ans']]
print('冇答案:', noans if noans else '冇')
few = [q['id'] for q in qs if len(q['wrong']) < 3]
print('干擾項少於 3 個:', few if few else '冇')

print('\n=== 同場景題目 ===')
by_station = collections.defaultdict(list)
for q in qs:
    by_station[q['station']].append(q)
for st, items in by_station.items():
    print(' [%s] %s' % (st, ' '.join(i['id'] for i in items)))
    for a in items:
        for b in items:
            if a['id'] < b['id'] and a['ans'] == b['ans'] and a['type'] == b['type']:
                print('    ⚠ %s / %s 答案同型一樣：%s' % (a['id'], b['id'], a['ans']))

print('\n=== 每題摘要 ===')
for q in qs:
    flag = ' [hard]' if q['hard'] else ''
    print(' %-3s %-6s %-10s ans=%-10s wrong=%s%s' % (
        q['id'], q['type'], q['scene'], q['ans'], '|'.join(q['wrong']), flag))
