# -*- coding: utf-8 -*-
"""Числа от текста на статията, които не са в таблици."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

R = cheti('roman'); al = cheti('osnoven'); n = len(al)
K = Korpus(al + R, imena('osnoven')); I = np.arange(n); T = np.arange(n, n + len(R)); E = I[K.proizv[I] == 'ранни']; bez = I[K.proizv[I] != 'ранни']
br = lambda p: [f'{a} {b}' for a, b in sorted(Counter(map(str, p)).items(), key=lambda x: (-x[1], x[0]))]


def pechat(red, o, S=None, k=None):
    t, r = red.split(' ', 1) if red[0] == '4' else ('4.7', red)
    for m in METODI:
        sveri('Раздел ' + t, f'{r}: {m}', br(o[m]))
        if k is not None: sveri('Раздел ' + t, f'{r}: {m}, втора книга', br(o[m][k == 2]))
    if S: sveri('Раздел ' + t, f'{r}: General Imposters над 0,8', [f'{a} {int((s > .8).sum())}' for a, s in S.items()])


kn = K.kniga[T]
pechat('4.3 романът, основен', *klasificirai(K, I, T, AVTORI), kn)
dv = lambda J: J[(K.y[J] == 'Ш') | (K.y[J] == 'К')]
for l, J in (('с разказите', dv(I)), ('без', dv(bez))): pechat('4.3 само Ш и К, ' + l, klasificirai(K, J, T, AVTORI[:2])[0])
# праг 0,8 при скрито произведение: свои и чужди (когато истинският автор липсва)
s, c = 0, 0
for te, tr in gunki(K, I):
    if K.y[te[0]] == 'Ш': s += int((klasificirai(K, tr, te, AVTORI)[1]['Ш'] > .8).sum())
for a in AVTORI[1:]: c += int((klasificirai(K, I[K.y[I] != a], I[K.y[I] == a], [x for x in AVTORI if x != a])[1]['Ш'] > .8).sum())
sveri('Раздел 4.2', 'праг 0,8: свои от 67, чужди от 86', [s, c])
pechat('4.4 разказите, основен', *klasificirai(K, bez, E, AVTORI))
vs = razshiren(); Q = Korpus(vs + R, imena('razshiren')); a = len(vs); J = np.arange(a); U = np.arange(a, a + len(R)); EQ = J[Q.proizv[J] == 'ранни']; bq = J[Q.proizv[J] != 'ранни']; st = J[:n]
pechat('4.4 разказите, разширен', *klasificirai(Q, bq, EQ, AVTORI))
N, k = {}, n
for x, f in DOBAVKI.items(): m = len(cheti(f)); N[x] = np.arange(k, k + m); k += m
rng = np.random.default_rng(3)
for r in range(5):
    tr = st
    for x in N: tr = np.r_[tr, rng.choice(N[x], 12, replace=False)]
    o, _ = klasificirai(Q, tr[Q.proizv[tr] != 'ранни'], EQ, AVTORI); pechat(f'4.4 разказите, по 12, подбор {r + 1}', o)
for x in N: o, S = klasificirai(Q, st, N[x], AVTORI); pechat(f'4.7 нови текстове на {x} ({len(N[x])})', o, S)
pechat('4.7 романът, разширен', *klasificirai(Q, J, U, AVTORI), kn); pechat('4.7 романът, разширен без разказите', *klasificirai(Q, bq, U, AVTORI), kn)
tri = np.array([i for i in J if not any(s.endswith(('text_0200', 'text_0220')) for s in Q.src[i])]); pechat('4.7 без „Сестры“ и „Хмурое утро“', *klasificirai(Q, tri, U, AVTORI))
pechat('без Шолохов сред кандидатите', *klasificirai(Q, J[Q.y[J] != 'Ш'], U, AVTORI[1:]), kn)
pechat('откъси на Шолохов, когато е скрит', *klasificirai(Q, J[Q.y[J] != 'Ш'], J[Q.y[J] == 'Ш'], AVTORI[1:]))
v7 = vs + cheti('sevski'); Z = Korpus(v7 + R, imena('sevski')); b = len(v7); L = np.arange(b); S7 = AVTORI + ['Севский']; EZ = L[Z.proizv[L] == 'ранни']; bz = L[Z.proizv[L] != 'ранни']
o, S = klasificirai(Z, L, np.arange(b, b + len(R)), S7); pechat('4.8 романът, седем', o, S, kn); sveri('Раздел 4.8', 'романът, седем: над 0,8 за Севски и от тях над 0,8 и за Шолохов', [int((S['Севский'] > .8).sum()), int(((S['Севский'] > .8) & (S['Ш'] > .8)).sum())]); pechat('4.8 разказите, седем', *klasificirai(Z, bz, EZ, S7))
d2 = bz[np.isin(Z.y[bz], ['Ш', 'Севский'])]; pechat('4.8 разказите, Ш и Севски', *klasificirai(Z, d2, EZ, ['Ш', 'Севский'])); pechat('4.8 Крюков, Ш и Севски', *klasificirai(Z, d2, np.arange(n)[Z.y[:n] == 'К'], ['Ш', 'Севский']))
o, S = klasificirai(Z, L[Z.y[L] != 'Толстой'], np.arange(n)[Z.y[:n] == 'Толстой'], [x for x in S7 if x != 'Толстой']); pechat('4.8 скрит Толстой', o, S)
ok = [c for c in R if c['kniga'] < 3] + cheti('oktyabr_redakciya') + cheti('oktyabr_skan'); O = Korpus(al + ok, imena('osnoven')); w = np.arange(n, n + len(ok)); o, S = klasificirai(O, I, w, AVTORI)
for j, lab in enumerate(('издание', 'редакция', 'скан')): pechat(f'4.9 основен корпус, {lab}, първа книга', {m: o[m][36 * j:36 * j + 18] for m in METODI}); pechat(f'4.9 основен корпус, {lab}, втора книга', {m: o[m][36 * j + 18:36 * j + 36] for m in METODI})
Y = Korpus(vs + ok, imena('razshiren')); o, S = klasificirai(Y, np.array([i for i in J if Y.proizv[i] != 'ранни']), np.arange(a, a + len(ok)), AVTORI)
for j, lab in enumerate(('издание', 'редакция', 'скан')): pechat(f'4.9 разширен без разказите, {lab}', {m: o[m][36 * j:36 * j + 36] for m in METODI})
zapishi('7_dopalnitelni')
