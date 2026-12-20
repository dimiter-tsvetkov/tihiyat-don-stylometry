# -*- coding: utf-8 -*-
"""Отделна проверка на Серафимович: избор само между него и Шолохов."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

al, rom, dob = cheti('osnoven'), cheti('roman'), {a: cheti(f) for a, f in DOBAVKI.items()}
vs = al + [c for a in dob for c in dob[a]]; n = len(vs); DV = ['Ш', 'Серафимович']; TAB = 'Серафимович'
# годината е по думите в откъса, когато файлът е сборник от разказа с различни години (поле godina); иначе е по заглавията на източниците
god = lambda c: c['godina'] if 'godina' in c else np.mean([int(m.group()) for s in c['iztochnici'] for m in [re.search(r'(18|19)\d\d', s)] if m] or [1924])
KO = Korpus(vs + rom, imena('osnoven')); KR = Korpus(vs + rom, imena('razshiren')); T = np.arange(n, n + len(rom)); kn = KR.kniga[T]
I = np.arange(n); y = KR.y; dva = I[np.isin(y[I], DV)]; E = I[KR.proizv[I] == 'ранни']; bez = lambda J: J[KR.proizv[J] != 'ранни']
osn = dva[dva < len(al)]; kasen = np.array([i for i in dva if y[i] == 'Ш' or god(vs[i]) >= 1918])
OB = {'основен корпус': (KO, osn), 'разширен корпус': (KR, dva), 'разширен корпус, Серафимович само от 1918 г. нататък': (KR, kasen)}
for lab, (K, J) in OB.items():
    br = {a: int((y[J] == a).sum()) for a in DV}; print('##', lab, br, flush=True)
    sveri(TAB, f'{lab}: откъси на Шолохов и на Серафимович', [br[a] for a in DV])
    # проверка: произведението, от което е откъсът, не участва в обучението
    if lab != 'основен корпус':
        r = izpit(K, gunki(K, J, celi=True), DV)
        for m in METODI: sveri(TAB, f'{lab}, познати при скрито произведение: {m}', r[m])
    else:
        r = izpit(K, gunki(K, J), DV)
        for m in METODI: sveri(TAB, f'{lab}, познати при скрито произведение: {m}', r[m])
    for l2, Q in (('с ранните разкази', J), ('без ранните разкази', bez(J))):
        o, S = klasificirai(K, Q, T, DV)
        for m in METODI: sveri(TAB, f'{lab}, {l2}, романът към Серафимович по книги: {m}', po_knigi(K, T, o[m] == 'Серафимович'))
        sveri(TAB, f'{lab}, {l2}, General Imposters над 0,8: Шолохов', po_knigi(K, T, S['Ш'] > .8)); sveri(TAB, f'{lab}, {l2}, General Imposters над 0,8: Серафимович', po_knigi(K, T, S['Серафимович'] > .8))
    o, _ = klasificirai(K, bez(J), E, DV)
    for m in METODI: sveri(TAB, f'{lab}, ранните разкази (15), когато са скрити, към Серафимович: {m}', [int((o[m] == 'Серафимович').sum())])
    # чужди откъси: какво избира методът, когато истинският автор липсва
    ch = np.array([i for i in I[:len(al)] if y[i] not in DV]); o, _ = klasificirai(K, J, ch, DV)
    for m in METODI: sveri(TAB, f'{lab}, чужди откъси към Серафимович (Крюков 31, Фурманов 16, Толстой 17, Булгаков 14): {m}', [int(((o[m] == 'Серафимович') & (y[ch] == a)).sum()) for a in ('К', 'Фурманов', 'Толстой', 'Булгаков')])
# времето или количеството: същият брой негови откъси, но от други години, по пет случайни подбора
br = int((y[kasen] == 'Серафимович').sum())
Sh = dva[y[dva] == 'Ш']; zp = osn[y[osn] == 'Серафимович']; rani = np.array([i for i in dva if y[i] == 'Серафимович' and i >= len(al) and god(vs[i]) < 1918]); rng = np.random.default_rng(3)
for lab, f in ((f'„Железный поток“ и {br - len(zp)} случайни откъса отпреди 1918 г.', lambda: np.r_[Sh, zp, rng.choice(rani, br - len(zp), replace=False)]), (f'{br} случайни откъса отпреди 1918 г.', lambda: np.r_[Sh, rng.choice(rani, br, replace=False)])):
    R = {m: [] for m in METODI}
    for _ in range(5):
        J = f()
        for l2, Q in (('с', J), ('без', bez(J))):
            o, S = klasificirai(KR, Q, T, DV, opiti=200)
            for m in METODI: R[m].append((l2, int((o[m] == 'Серафимович').sum())))
    for l2 in ('с', 'без'):
        for m in METODI: q = [v for a, v in R[m] if a == l2]; sveri(TAB, f'{lab}, {l2} ранните разкази, романът към Серафимович, от – до: {m}', [min(q), max(q)])
zapishi('13_serafimovich')
