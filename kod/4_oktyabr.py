# -*- coding: utf-8 -*-
"""Първата публикация в „Октябрь“, 1928: таблица 18."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

vs = razshiren()
t = [c for c in cheti('roman') if c['kniga'] < 3] + cheti('oktyabr_redakciya') + cheti('oktyabr_skan')
K = Korpus(vs + t, imena('razshiren')); n = len(vs); I = np.arange(n); T = np.arange(n, n + len(t))
for lab, tr in (('с разказите', I), ('без разказите', I[K.proizv[I] != 'ранни'])):
    o, S = klasificirai(K, tr, T, AVTORI); R = {m: o[m] == 'Ш' for m in ('граматика', 'n-грами', 'Delta')}; R['General Imposters, праг 0,8'] = S['Ш'] > .8
    for m, q in R.items(): sveri('Таблица 18', f'{lab}: {m}', [int(q[s:s + 18].sum()) for s in range(0, 108, 18)])
# основен корпус: откъси от първата публикация, отнесени към Крюков
vs = cheti('osnoven'); K = Korpus(vs + t, imena('osnoven')); n = len(vs); I = np.arange(n); T = np.arange(n + 36, n + len(t))
for lab, tr in (('с разказите', I), ('без разказите', I[K.proizv[I] != 'ранни'])):
    q = klasificirai(K, tr, T, AVTORI)[0]['граматика'] == 'К'
    sveri('Таблица 18', f'основен корпус, {lab}, към Крюков от 36 (приведена пунктуация, сканиран текст): граматика', [int(q[:36].sum()), int(q[36:].sum())])
zapishi('4_oktyabr')
