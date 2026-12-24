# -*- coding: utf-8 -*-
"""Краснушкин (Виктор Севски) като седми кандидат: таблица 17."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

al = cheti('osnoven'); vs = razshiren() + cheti('sevski'); rom = cheti('roman')
K = Korpus(vs + rom, imena('sevski')); n = len(vs); I = np.arange(n); T = np.arange(n, n + len(rom)); S7 = AVTORI + ['Севский']
br = lambda o, S: {'Delta': int((o['Delta'] == 'Севский').sum()), 'General Imposters, праг 0,8': int((S['Севский'] > .8).sum()), 'n-грами': int((o['n-грами'] == 'Севский').sum()), 'граматика': int((o['граматика'] == 'Севский').sum())}
t = Counter()
for g in ('СК', 'СД', 'СР'): t.update(br(*klasificirai(K, I[K.proizv[I] != g], I[K.proizv[I] == g], S7)))
for m in t: sveri('Таблица 17', 'негови текстове: ' + m, [t[m]])
for lab, tr in (('романът', I), ('без „Генерал Корнилов“', I[K.proizv[I] != 'СК']), ('без ранните разкази', I[K.proizv[I] != 'ранни']), ('без ранните разкази и без „Генерал Корнилов“', I[(K.proizv[I] != 'ранни') & (K.proizv[I] != 'СК')])):
    o, S = klasificirai(K, tr, T, S7); r = br(o, S)
    for m in r: sveri('Таблица 17', f'{lab}: {m}', [r[m]])
sveri('Таблица 17', f'{lab}: към Шолохов, Delta', [int((o['Delta'] == 'Ш').sum())])
# същата проверка, когато Шолохов е изваден от сравнението
r = br(*klasificirai(K, I[K.y[I] != 'Ш'], T, S7[1:]))
for m in r: sveri('Таблица 17', f'романът, без Шолохов сред авторите: {m}', [r[m]])
t = Counter()
for a in AVTORI[1:]: t.update(br(*klasificirai(K, I[K.y[I] != a], np.arange(len(al))[K.y[:len(al)] == a], [x for x in S7 if x != a])))
for m in ('Delta', 'General Imposters, праг 0,8', 'n-грами', 'граматика'): sveri('Таблица 17', 'чужди, скрит автор: ' + m, [t[m]])
zapishi('3_krasnushkin')
