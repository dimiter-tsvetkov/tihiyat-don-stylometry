# -*- coding: utf-8 -*-
"""Разширен корпус: таблици 7 (последна колона), 13, 14, 15 и 16."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

al, dob = cheti('osnoven'), {a: cheti(f) for a, f in DOBAVKI.items()}
rom = cheti('roman'); vs = al + [c for a in dob for c in dob[a]]
K = Korpus(vs + rom, imena('razshiren'))
n = len(vs); I = np.arange(n); old = I[:len(al)]; T = np.arange(n, n + len(rom))
N, k0 = {}, len(al)
for a in dob: N[a] = np.arange(k0, k0 + len(dob[a])); k0 += len(dob[a])
E = I[K.proizv[I] == 'ранни']; bezr = lambda J: J[K.proizv[J] != 'ранни']


def roman(tr):
    o, S = klasificirai(K, tr, T, AVTORI)
    return {'граматика': po_knigi(K, T, o['граматика'] == 'Ш'), 'General Imposters': po_knigi(K, T, S['Ш'] > .8), 'Delta': po_knigi(K, T, o['Delta'] == 'Ш'), 'n-грами': po_knigi(K, T, o['n-грами'] == 'Ш')}, max(int((q == 'К').sum()) for q in o.values())


o, _ = klasificirai(K, bezr(I), E, AVTORI)
for m in METODI: sveri('Таблица 7', 'разширен корпус: ' + m, [int((o[m] == 'Ш').sum())])
rng = np.random.default_rng(3); podb = []
for r in range(5):
    tr = old
    for a in N: tr = np.r_[tr, rng.choice(N[a], 12, replace=False)]
    podb.append(tr)
for tab, f in (('Таблица 14', lambda J: J), ('Таблица 15', bezr)):
    r, kr = roman(f(I))
    for m in r: sveri(tab, 'всичко: ' + m, r[m])
    sveri(tab, 'Крюков, най-много от един метод', [kr])
    R = [roman(f(tr))[0] for tr in podb]
    for m in r: A = np.array([q[m] for q in R]); sveri(tab, 'по 12, най-малко: ' + m, A.min(0).tolist()); sveri(tab, 'по 12, най-много: ' + m, A.max(0).tolist())
HO = {a: old[K.y[old] == a] for a in AVTORI[1:]}
M16 = ('граматика', 'General Imposters, праг 0,8', 'Delta', 'n-грами')


def skrit(baza):
    """Колко откъса на всеки скрит автор отиват при Шолохов."""
    t = {m: [] for m in M16}
    for a in AVTORI[1:]:
        o, S = klasificirai(K, baza[K.y[baza] != a], HO[a], [x for x in AVTORI if x != a])
        for m in ('граматика', 'Delta', 'n-грами'): t[m].append(int((o[m] == 'Ш').sum()))
        t['General Imposters, праг 0,8'].append(int((S['Ш'] > .8).sum()))
    return t


t = skrit(old)
for m in M16: sveri('Таблица 16', f'основен: {m}', [sum(t[m])])
R = [skrit(tr) for tr in podb]
for m in M16: q = [sum(r[m]) for r in R]; sveri('Таблица 16', f'по 12, от-до: {m}', [min(q), max(q)])
t = skrit(I)
for m in M16: sveri('Таблица 16', f'всичко: {m}', [sum(t[m])]); sveri('Таблица 16', f'всичко, по автори (К, Сер, Фурм, Толст, Булг): {m}', t[m])
# изпит: цели произведения на стария корпус, пет последователни групи от всяка добавка
F = gunki(K, old, celi=True); F = [(te, np.r_[tr, I[len(al):]]) for te, tr in F]
blk = np.full(len(K.y), -1)
for q, a in enumerate(N): blk[N[a]] = q * 5 + np.arange(len(N[a])) * 5 // len(N[a])
for b in range(25):
    te = I[blk[I] == b]; s = {x for x in set().union(*[K.src[i] for i in te]) if 'text_0050' not in x}   # „Мятеж“ е във всички групи
    F.append((te, np.array([j for j in I if blk[j] != b and not (blk[j] >= 0 and K.src[j] & s)])))
r = izpit(K, F, AVTORI)
for m in METODI: sveri('Таблица 13', m, r[m])
zapishi('2_razshiren')
