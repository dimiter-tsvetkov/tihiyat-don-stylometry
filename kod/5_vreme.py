# -*- coding: utf-8 -*-
"""Промяна на стила на Шолохов във времето: таблици 19 и 20."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *
from scipy.stats import rankdata

SLUZH = """и в не на а с что как но к у за по из от то же бы о ли до под над при без для через перед между около возле сквозь ни да или либо если чтобы хотя когда пока будто словно ведь вот уж уже еще даже только лишь так там тут здесь где куда откуда потом теперь тогда опять снова вдруг очень совсем почти все этот это тот чем потому поэтому зато однако ну разве именно во со ко об обо изо подо нет""".split()
GOD = {'ранни': 1925.5, 'ТД1': 1928, 'ТД2': 1928, 'ТД3': 1930.5, 'ПЦ1': 1932, 'ТД4': 1938.5, 'ОСР': 1950, 'ПЦ2': 1959.5}
RED = list(GOD)
znam, rom = razshiren(), cheti('roman')
K = Korpus(znam + rom, imena('razshiren')); n = len(znam)
ed = np.array([c['chast'] if c['avtor'] == 'Ш' or i >= n else c['avtor'] for i, c in enumerate(K.o)])
god = np.full(len(ed), np.nan)
for i, c in enumerate(K.o):
    if ed[i] in ('Толстой', 'Серафимович'):
        g = [int(m.group()) for s in c['iztochnici'] for m in [re.search(r'(18|19)\d\d', s)] if m]
        god[i] = c['godina'] if 'godina' in c else np.mean(g) if g else {'Толстой': 1928, 'Серафимович': 1924}[ed[i]]
dumi = lambda t: Counter(re.findall(r'[а-я]+(?:-[а-я]+)*', t.lower()))
razkaz = lambda t: '\n'.join(r for r in t.split('\n') if not re.match(r'\s*[-–—]', r))   # без абзаците, които започват с тире
vsi, R, G = [dumi(c['tekst']) for c in K.o], [dumi(razkaz(c['tekst'])) for c in K.o], [Counter(g) for g in K.G]
nch = lambda C, k: naj_chesti(sum((C[i] for i in range(n)), Counter()), k)
V, N = nch(K.T, 500), nch(G, 1000)


def matrica(C, beleg, L):
    X = np.array([[c[w] / l for w in beleg] for c, l in zip(C, L)])
    return (X - X[:n].mean(0)) / (X[:n].std(0) + 1e-12)


Z = {'500 думи': matrica(K.T, V, K.L), 'служебни думи': matrica(vsi, SLUZH, K.L), 'граматика': matrica(G, N, K.L),
     '500 думи, само разказ': matrica(R, V, np.array([sum(x.values()) for x in R], float))}
raz = lambda a, b: 1 - a @ b / np.linalg.norm(a) / np.linalg.norm(b)
I = lambda u: np.where(ed == u)[0]
iu = np.triu_indices(8, 1)
st = lambda v: (lambda q: (q - q.mean()) / q.std())(rankdata(v))
PERM = list(itertools.permutations(range(8)))
for ime, X in Z.items():
    M = np.array([X[I(u)].mean(0) for u in RED]); os_ = M[-1] - M[0]
    sveri('Таблица 19', ime, [round(float(x), 2) for x in (M - M[0]) @ os_ / (os_ @ os_)])
    D = np.array([[raz(a, b) for b in M] for a in M]); d = st(D[iu])
    for osr in (1944, 1950, 1956):
        Y = np.array([osr if u == 'ОСР' else GOD[u] for u in RED]); Q = np.zeros((8, 8)); Q[iu] = st(np.abs(Y[:, None] - Y)[iu]); Q += Q.T
        r = float((d * Q[iu]).mean()); p = np.mean([(d * Q[np.ix_(q, q)][iu]).mean() >= r - 1e-9 for q in PERM])
        sveri('Раздел 4.10', f'връзка разстояние – години, {ime}, „Они сражались“ = {osr}: rho, p', [round(r, 2), round(float(p), 5)])
GR = {'Шолохов': (I('ранни'), I('ПЦ2')), 'Толстой': (np.where((ed == 'Толстой') & (god <= 1913))[0], np.where((ed == 'Толстой') & (god >= 1936))[0]),
      'Серафимович': (np.where((ed == 'Серафимович') & (god <= 1903.5))[0], np.where((ed == 'Серафимович') & (god >= 1918))[0])}
A = [np.concatenate([I(u) for u in ('ранни', 'ПЦ1', 'ОСР', 'ПЦ2')])] + [I(a) for a in AVTORI[1:]]


def sredno(X, a, b, k=8, opiti=1000):
    """Средно разстояние между две групи, по 8 случайни откъса от всяка."""
    rng = np.random.default_rng(0)
    return np.mean([raz(X[rng.choice(a, k, False)].mean(0), X[rng.choice(b, k, False)].mean(0)) for _ in range(opiti)])


for ime, X in Z.items():
    for a, (x, y) in GR.items():
        sveri('Таблица 20', f'{a}: {ime}', [round(float(sredno(X, x, y)), 2)])
    d = [sredno(X, a, b) for a, b in itertools.combinations(A, 2)]
    sveri('Таблица 20', f'двама различни автори: {ime}', [round(float(np.mean(d)), 2)])
    sveri('Раздел 4.10', f'двойки различни автори, от – до: {ime}', [round(float(min(d)), 2), round(float(max(d)), 2)])
# един автор, един период: средно разстояние между две различни осморки (по-малките групи се делят на две)
for ime, X in Z.items():
    v = []
    for g in [I('ранни'), I('ПЦ1'), I('ПЦ2')] + [q for a in ('Толстой', 'Серафимович') for q in GR[a]]:
        rng = np.random.default_rng(0); k = min(8, len(g) // 2); q = []
        for _ in range(1000): p = rng.permutation(g); q.append(raz(X[p[:k]].mean(0), X[p[k:2 * k]].mean(0)))
        v.append(np.mean(q))
    sveri('Таблица 20', f'един автор, един период: {ime}', [round(float(np.mean(v)), 2)]); print('   от', round(float(min(v)), 2), 'до', round(float(max(v)), 2))
# устойчивост на реда: повторен подбор на откъсите (bootstrap)
for ime, X in Z.items():
    rng = np.random.default_rng(1); red = nad = 0; P = []
    for _ in range(2000):
        M = np.array([X[rng.choice(I(u), len(I(u)))].mean(0) for u in RED]); o = M[-1] - M[0]; p = (M - M[0]) @ o / (o @ o); P.append(p)
        red += bool(p[3] > max(p[1], p[2]) and p[4] > p[3] and p[5] > p[4] and p[6] > p[5] and p[7] > p[6] and min(p[1], p[2]) > 0); nad += bool(p[5] > p[4])
    P = np.array(P); sveri('Таблица 19', f'ред запазен, % от подборите: {ime}', [round(red / 20)]); sveri('Таблица 19', f'ТД4 след ПЦ1, %: {ime}', [round(nad / 20)])
    print('   95% граници', {u: (round(float(a), 2), round(float(b), 2)) for u, a, b in zip(RED, np.percentile(P, 2.5, 0), np.percentile(P, 97.5, 0))})
    U = np.array([X[I(u)].mean(0) for u in RED]); U = U - U.mean(0); pc = U @ np.linalg.svd(U, full_matrices=False)[2][0]
    from scipy.stats import spearmanr
    sveri('Раздел 4.10', f'първа главна компонента и години, rho: {ime}', [round(abs(float(spearmanr(pc, list(GOD.values()))[0])), 2)])
# дял на репликите: думи в абзаци, които започват с тире
dial = np.array([100 * sum(len(DUMA.findall(r)) for r in c['tekst'].split('\n') if re.match(r'\s*[-–—]', r)) for c in K.o]) / K.L
sveri('Раздел 4.10', 'дял на репликите в %, по реда на творбите: ' + ', '.join(RED), [round(float(dial[I(u)].mean())) for u in RED])
zapishi('5_vreme')
