# -*- coding: utf-8 -*-
"""Ръкописът на първите две книги (транскрипция, 2011): таблица 18б. Първоначален текст (без добавките, със задрасканото) и краен текст на черновите."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

vs = razshiren(); na, kr, rom = cheti('rakopis_nachalen'), cheti('rakopis_kraen'), [c for c in cheti('roman') if c['kniga'] < 3]
t = na + kr + rom; K = Korpus(vs + t, imena('razshiren')); n = len(vs); I = np.arange(n); T = np.arange(n, n + len(t)); O = np.arange(len(cheti('osnoven')))
a = len(na); b = a + len(kr); gr = [('първоначален', [(0, 17), (17, 26)]), ('краен', [(a, a + 17), (a + 17, a + 26)]), ('препис на част 5', [(a + 26, a + 34)]), ('вариант 1925', [(26, 27)]), ('издание, книги 1 и 2', [(b, b + 18), (b + 18, b + 36)])]
for lab, tr in (('разширен, с разказите', I), ('разширен, без разказите', I[K.proizv[I] != 'ранни']), ('основен, с разказите', O), ('основен, без разказите', O[K.proizv[O] != 'ранни'])):
    o, S = klasificirai(K, tr, T, AVTORI)
    for g, q in gr:
        for m in ('граматика', 'n-грами', 'Delta'): sveri('Таблица 18б', f'{lab}; {g}: {m}, Шолохов и Крюков', [int((o[m][x:y] == z).sum()) for z in 'ШК' for x, y in q])
        sveri('Таблица 18б', f'{lab}; {g}: General Imposters над 0,8, Шолохов и Крюков', [int((S[z][x:y] > .8).sum()) for z in 'ШК' for x, y in q])
    print(lab, 'други:', {g: {m: dict(Counter(map(str, np.concatenate([o[m][x:y] for x, y in q])))) for m in ('граматика', 'n-грами', 'Delta')} for g, q in gr}, flush=True)

# --- обем, поправки и съвпадение с изданието (раздел 4.9)
duma = lambda t: len(DUMA.findall(t)); cher = [c for c in na if c['kniga']]; kcher = [c for c in kr if c['chast'] != 'част 5, препис']
sveri('Таблица 2а', 'Ръкопис, чернови на части 1-4, първоначален текст: думи, откъси, най-къс и най-дълъг откъс', [sum(duma(c['tekst']) for c in cher), len(cher), min(duma(c['tekst']) for c in cher), max(duma(c['tekst']) for c in cher)])
sveri('Раздел 4.9', 'вариант 1925: думи', [duma(na[-1]['tekst'])])
zapishi('15_rakopis')
