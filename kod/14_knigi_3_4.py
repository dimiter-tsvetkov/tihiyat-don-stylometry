# -*- coding: utf-8 -*-
"""Първата публикация на книги 3 и 4 („Октябрь“ 1929-1932, „Новый мир“ 1937-1940): таблица 18а."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

vs = razshiren()
t = [c for c in cheti('roman') if c['kniga'] > 2] + cheti('spisaniya34_redakciya') + cheti('spisaniya34_skan')   # 3 пъти по 21 + 25 откъса
K = Korpus(vs + t, imena('razshiren')); n = len(vs); I = np.arange(n); T = np.arange(n, n + len(t)); O = np.arange(len(cheti('osnoven')))
gr = [(s, s + d) for b in (0, 46, 92) for s, d in ((b, 21), (b + 21, 25))]
for lab, tr in (('разширен, с разказите', I), ('разширен, без разказите', I[K.proizv[I] != 'ранни']), ('основен, с разказите', O), ('основен, без разказите', O[K.proizv[O] != 'ранни'])):
    o, S = klasificirai(K, tr, T, AVTORI)
    R = {m: o[m] == 'Ш' for m in ('граматика', 'n-грами', 'Delta')}; R['General Imposters, праг 0,8'] = S['Ш'] > .8
    for m, q in R.items(): sveri('Таблица 18а', f'{lab}: {m}', [int(q[a:b].sum()) for a, b in gr])
    for m in ('граматика', 'n-грами', 'Delta'): sveri('Таблица 18а', f'{lab}: {m}, към Крюков', [int((o[m][a:b] == 'К').sum()) for a, b in gr])
    sveri('Таблица 18а', f'{lab}: General Imposters, Крюков над 0,8', [int((S['К'][a:b] > .8).sum()) for a, b in gr])

# --- таблица 2а
q = cheti('spisaniya34_skan'); sveri('Таблица 2а', 'Списания, книги 3 и 4: думи, откъси', [sum(len(DUMA.findall(c['tekst'])) for c in q), len(q)])
sveri('Таблица 2а', 'Списания, книги 3 и 4: най-къс и най-дълъг откъс', [f([len(DUMA.findall(c['tekst'])) for c in q + cheti('spisaniya34_redakciya')]) for f in (min, max)])
zapishi('14_knigi_3_4')
