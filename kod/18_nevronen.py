# -*- coding: utf-8 -*-
"""Neural style embeddings (mStyleDistance): проверка върху известни автори и прилагане към романа, по векторите от nevronen_vektori.py.

Разделянето на текстовете, скриването на творбите и критерият са същите като при другите методи."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *
from sklearn.linear_model import LogisticRegression

p = [q for q in (os.path.join(IZHOD, 'nevronni_vektori.npz'), os.path.join(DANNI, 'nevronni_vektori.npz')) if os.path.exists(q)]
VEK = np.load(p[0]); osn, rom, vs = cheti('osnoven'), cheti('roman'), razshiren(); TAB = 'Neural style embeddings'


def otnesi(E, y, tr, te):
    """Стандартизиране и логистична регресия, само върху текстовете за обучение.

    Решението се търси до висока точност, за да не зависи резултатът от компютъра и от броя на ядрата."""
    sc = StandardScaler().fit(E[tr]); m = LogisticRegression(C=1, class_weight='balanced', max_iter=100000, tol=1e-9).fit(sc.transform(E[tr]), y[tr])
    return m.predict(sc.transform(E[te]))


def broene(q): return [f'{a} {b}' for a, b in sorted(Counter(map(str, q)).items(), key=lambda x: (-x[1], x[0]))]


def izpitaj(ime, E, K, F, avt):
    R = np.empty(len(K.y), object)
    for te, tr in F: R[te] = otnesi(E, K.y, tr, te)
    I = np.concatenate([te for te, _ in F]); y = K.y
    sveri(TAB, f'{ime}: разпознати откъси', [int((R[I][y[I] == a] == a).sum()) for a in avt])
    sveri(TAB, f'{ime}: всички откъси', [int((y[I] == a).sum()) for a in avt])
    for a in avt: sveri(TAB, f'{ime}: откъсите на {a} са отнесени към', broene(R[I][y[I] == a]))


def romanat(ime, E, K, tr, T):
    q = otnesi(E, K.y, tr, T)
    sveri(TAB, f'{ime}: към Шолохов по книги', po_knigi(K, T, q == 'Ш')); sveri(TAB, f'{ime}: всички решения', broene(q))
    for k in (1, 2, 3, 4): sveri(TAB, f'{ime}, книга {k}', broene(q[K.kniga[T] == k]))


# --- основен корпус
K = Korpus(osn + rom, imena('osnoven')); E = VEK['osnoven'].astype(np.float64); n = len(osn); I = np.arange(n); T = np.arange(n, n + len(rom)); bezr = lambda J: J[K.proizv[J] != 'ранни']
izpitaj('двама автори', E, K, gunki(K, I[np.isin(K.y[I], AVTORI[:2])]), AVTORI[:2])
izpitaj('основен корпус', E, K, gunki(K, I), AVTORI)
romanat('романът, основен', E, K, I, T); romanat('романът, основен без разказите', E, K, bezr(I), T)
dva = I[np.isin(K.y[I], AVTORI[:2])]; romanat('романът, само Шолохов и Крюков', E, K, dva, T); romanat('романът, само Шолохов и Крюков, без разказите', E, K, bezr(dva), T)
R = I[K.proizv[I] == 'ранни']; sveri(TAB, 'ранните разкази, скрити, основен', broene(otnesi(E, K.y, bezr(I), R)))

# --- разширен корпус
K = Korpus(vs + rom, imena('razshiren')); E = VEK['razshiren'].astype(np.float64); n = len(vs); I = np.arange(n); T = np.arange(n, n + len(rom)); old = I[:len(osn)]
N, k0 = {}, len(osn)
for a, f in DOBAVKI.items(): d = len(cheti(f)); N[a] = np.arange(k0, k0 + d); k0 += d
F = [(te, np.r_[tr, I[len(osn):]]) for te, tr in gunki(K, old, celi=True)]; blk = np.full(len(K.y), -1)      # същите групи като за таблица 13
for q, a in enumerate(N): blk[N[a]] = q * 5 + np.arange(len(N[a])) * 5 // len(N[a])
for b in range(25):
    te = I[blk[I] == b]; s = {x for x in set().union(*[K.src[i] for i in te]) if 'text_0050' not in x}
    F.append((te, np.array([j for j in I if blk[j] != b and not (blk[j] >= 0 and K.src[j] & s)])))
izpitaj('разширен корпус', E, K, F, AVTORI)
romanat('романът, разширен', E, K, I, T); romanat('романът, разширен без разказите', E, K, bezr(I), T)
sveri(TAB, 'ранните разкази, скрити, разширен', broene(otnesi(E, K.y, bezr(I), I[K.proizv[I] == 'ранни'])))
# обучение върху основния корпус, нови текстове на същите автори
for a in N: sveri(TAB, f'нови текстове на {a}, обучение само върху основния корпус', broene(otnesi(E, K.y, old, N[a])))
# скрит автор
for lab, baza in (('основен', old), ('разширен', I)):
    t = {a: otnesi(E, K.y, baza[K.y[baza] != a], old[K.y[old] == a]) for a in AVTORI[1:]}
    sveri(TAB, f'скрит автор, {lab}: към Шолохов общо и по автори (К, Сер, Фурм, Толст, Булг)', [sum(int((q == 'Ш').sum()) for q in t.values())] + [int((q == 'Ш').sum()) for q in t.values()])
romanat('романът без Шолохов сред кандидатите, разширен', E, K, I[K.y[I] != 'Ш'], T)
zapishi('18_nevronen')
