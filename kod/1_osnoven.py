# -*- coding: utf-8 -*-
"""Основен корпус: таблици 3, 4, 5, 6 и 7 (без невронния модел)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

al, rom = cheti('osnoven'), cheti('roman')
K = Korpus(al + rom, imena('osnoven'))
n = len(al); I = np.arange(n); T = np.arange(n, n + len(rom))
bez = I[K.proizv[I] != 'ранни']; E = I[K.proizv[I] == 'ранни']
dv = lambda J: J[(K.y[J] == 'Ш') | (K.y[J] == 'К')]

r = izpit(K, gunki(K, dv(I)), AVTORI[:2])
for m in ('Delta', 'n-грами', 'граматика'): sveri('Таблица 3', m, r[m])
r = izpit(K, gunki(K, I), AVTORI)
for m in METODI: sveri('Таблица 4', m, r[m])
for tab, obuch in (('Таблица 5', I), ('Таблица 6', bez)):
    o, S = klasificirai(K, obuch, T, AVTORI)
    for m in ('n-грами', 'граматика', 'Delta'): sveri(tab, m, po_knigi(K, T, o[m] == 'Ш'))
    sveri(tab, 'General Imposters, праг 0,8', po_knigi(K, T, S['Ш'] > .8))
    sveri(tab, 'Крюков, най-много от един метод', [max(int((o[m] == 'К').sum()) for m in ('n-грами', 'граматика', 'Delta'))])
o, _ = klasificirai(K, dv(bez), E, AVTORI[:2])
for m in METODI: sveri('Таблица 7', 'срещу Крюков: ' + m, [int((o[m] == 'Ш').sum())])
o, _ = klasificirai(K, bez, E, AVTORI)
for m in METODI: sveri('Таблица 7', 'основен корпус: ' + m, [int((o[m] == 'Ш').sum())])
zapishi('1_osnoven')
