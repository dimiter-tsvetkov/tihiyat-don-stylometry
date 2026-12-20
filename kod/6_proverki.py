# -*- coding: utf-8 -*-
"""Таблици 8, 9, 10 и 12, публицистиката на Крюков и чувствителност към настройките (таблица 21)."""
import os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *
from stil import _ed
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings('ignore')

al, rom, gl = cheti('osnoven'), cheti('roman'), cheti('glavi')
K = Korpus(al + rom, imena('osnoven')); n = len(al); I = np.arange(n); T = np.arange(n, n + len(rom))

# --- таблица 8: разстояние Delta между средните профили; нормировка по 500-те най-чести думи в целия основен корпус и романа
vs = Counter()
for t in K.T: vs.update(t)
V = naj_chesti(vs, 500); X = np.array([[t[w] / l for w in V] for t, l in zip(K.T, K.L)]); X = (X - X.mean(0)) / X.std(0)
ch = np.array([c['chast'] if c['avtor'] == 'Ш' else c['avtor'] for c in K.o[:n]]); C = {a: X[I[ch == a]].mean(0) for a in dict.fromkeys(ch)}
raz = lambda a, b: round(float(1 - a @ b / np.linalg.norm(a) / np.linalg.norm(b)), 2)
for k in (1, 2, 3, 4):
    m = X[T[K.kniga[T] == k]].mean(0); d = {a: raz(m, C[a]) for a in C}; dr = min((v, a) for a, v in d.items() if a in AVTORI[2:])
    sveri('Таблица 8', f'книга {k}', [d['ранни'], d['ПЦ1'], d['ПЦ2'], d['К'], dr[0]]); print('   най-близък друг автор:', dr[1])

# --- глави: хроникални и семейни
LEX = re.compile(r'^(полк(?!ан)|дивизи|корпус|штаб|генерал|офицер|эшелон|батаре|наступлен|отступлен|фронт|позици|арми|правительств|революци|большевик|комитет|съезд|советск|делегат|резолюци|отряд|пулемет|красногвард|красноарм|атаман|корнилов|каледин|керенск|подтелков|войсков|митинг|ревком|декрет)')
hr = np.array([(lambda w: 1000 * sum(bool(LEX.match(x.lower())) for x in w) / len(w))(DUMA.findall(c['tekst'])) for c in gl])
kn = np.array([c['kniga'] for c in gl]); N = np.array([len(DUMA.findall(c['tekst'])) for c in gl]); ida = [c['iztochnici'][0] for c in gl]; med = np.median(hr)


def slej(nomera):
    """Съединява глави в откъси от около 5000 думи."""
    b, cur = [], []
    for i in nomera:
        cur.append(i)
        if N[cur].sum() >= 4500: b.append(cur); cur = []
    if cur and N[cur].sum() >= 2500: b.append(cur)
    return [dict(avtor='?', proizvedenie='ТД', kniga=int(kn[q[0]]), iztochnici=[ida[i] for i in q], tekst='\n'.join(gl[i]['tekst'] for i in q), razbor=[s for i in q for s in gl[i]['razbor']]) for q in b]


grupi = [(k, v, slej([i for i in range(len(gl)) if kn[i] == k and (hr[i] >= med) == (v == 'хроникални')])) for k in (1, 2, 3, 4) for v in ('хроникални', 'семейни')]
ZAEM = {'4/XI', '4/XII', '4/XIII', '4/XV', '4/XX', '5/XV', '5/XVIII'}   # намерени заемки във втората книга
IZV = {'4/XIII', '4/XVI', '4/XVII', '4/XVIII', '4/XX', '5/III', '5/VII', '5/IX', '5/XI', '5/XII', '5/XV', '5/XVIII', '5/XIX', '5/XX', '5/XXV', '5/XXVI', '5/XXVII', '5/XXVIII'}
v2 = [i for i in range(len(gl)) if kn[i] == 2]
zag = [('цялата', slej(v2)), ('без 4/XI', None), ('без намерени', slej([i for i in v2 if ida[i] not in ZAEM - {'5/XVIII'}])), ('без всички', slej([i for i in v2 if ida[i] not in ZAEM | IZV]))]
zag = [z for z in zag if z[1]]
for korp in ('основен', 'разширен'):
    zn = al if korp == 'основен' else razshiren(); q = [c for _, _, g in grupi for c in g]; r = [c for _, g in zag for c in g]
    Q = Korpus(zn + q + r + gl, imena('osnoven' if korp == 'основен' else 'razshiren')); a, b, c = len(zn), len(zn) + len(q), len(zn) + len(q) + len(r)
    o, S = klasificirai(Q, np.arange(a), np.arange(a, len(Q.y)), AVTORI); g = o['граматика'] == 'Ш'; s = S['Ш'] > .8
    et = np.array([f'{k} {v}' for k, v, G in grupi for _ in G]); p = len(q)
    for ime, z in (('граматика', g), ('General Imposters', s)):
        f = lambda m: [int(z[:p][m].sum()), int(m.sum())]
        for v in ('хроникални', 'семейни'):
            sveri('Таблица 9', f'{korp}, втора книга, {ime}, {v}', f(et == '2 ' + v)); sveri('Таблица 9', f'{korp}, целият роман, {ime}, {v}', f(np.char.endswith(et, v)))
        k = p
        for lab, G in zag: sveri('Таблица 12', f'{korp}, {lab}: {ime}', [int(z[k:k + len(G)].sum()), len(G)]); k += len(G)
    y = Q.y[:a]; v = CountVectorizer(analyzer=lambda x: x, max_features=1000, min_df=3); B = v.fit_transform(Q.G[:a]).toarray() / Q.L[:a, None]; sc = StandardScaler().fit(B)
    m = LinearSVC(C=1, class_weight='balanced', random_state=0).fit(sc.transform(B), y); d = m.decision_function(sc.transform(v.transform(Q.G[c:]).toarray() / Q.L[c:, None])); j = list(m.classes_).index('Ш'); mg = d[:, j] - np.delete(d, j, 1).max(1)
    for ime, z in (('граматика', mg), ('General Imposters', S['Ш'][c - a:])):
        R = [spearmanr(hr[(N >= 1000) & (kn == k)], z[(N >= 1000) & (kn == k)]) for k in (1, 2, 3, 4)]
        sveri('Таблица 10', f'{korp}, {ime}', [round(float(x[0]), 2) for x in R]); print('   p', [round(float(x[1]), 4) for x in R])

# --- чувствителност към настройките
vsi = razshiren(); pub = cheti('kryukov_publicistika'); Q = Korpus(vsi + rom + pub, imena('razshiren')); a = len(vsi); T = np.arange(a, a + len(rom)); U = np.arange(a + len(rom), len(Q.y)); J = np.arange(a)
o, S = klasificirai(Q, J, U, AVTORI)
for m in METODI: sveri('Публицистика на Крюков', m + ', всички решения', [f'{a} {b}' for a, b in sorted(Counter(map(str, o[m])).items())]); sveri('Публицистика на Крюков', m, [int((o[m] == 'К').sum()), len(U)])
OB = {'основен': J[:len(al)], 'основен без разказите': np.array([i for i in J[:len(al)] if Q.proizv[i] != 'ранни']), 'разширен': J, 'разширен без разказите': np.array([i for i in J if Q.proizv[i] != 'ранни'])}
OB0 = K   # основният корпус е с маската на първоначалния анализ
for lab, ob in OB.items():
    KK, te = (Q, T) if lab.startswith('разширен') else (K, np.arange(n, n + len(rom)))
    y = KK.y[ob]; res = {}
    for nf in (1000, 300, 2000):
        v = CountVectorizer(analyzer=lambda x: x, max_features=nf, min_df=3); B = v.fit_transform([KK.G[i] for i in ob]).toarray() / KK.L[ob][:, None]; sc = StandardScaler().fit(B); A = sc.transform(v.transform([KK.G[i] for i in te]).toarray() / KK.L[te][:, None]); B = sc.transform(B)
        res[f'граматика, SVM, {nf} признака'] = LinearSVC(C=1, class_weight='balanced', random_state=0).fit(B, y).predict(A)
        if nf == 1000:
            res['граматика, логистична регресия'] = LogisticRegression(C=1, max_iter=3000, class_weight='balanced').fit(B, y).predict(A)
            res['граматика, SVM, C = 0,01'] = LinearSVC(C=.01, class_weight='balanced', random_state=0).fit(B, y).predict(A)
    v = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), max_features=20000, sublinear_tf=True); B = v.fit_transform([KK.M[i] for i in ob]); A = v.transform([KK.M[i] for i in te])
    res['n-грами, SVM'] = LinearSVC(C=1, class_weight='balanced', random_state=0).fit(B, y).predict(A); res['n-грами, логистична регресия'] = LogisticRegression(C=10, max_iter=3000, class_weight='balanced').fit(B, y).predict(A)
    vs = Counter()
    for i in ob: vs.update(KK.T[i])
    V = naj_chesti(vs, 1000); f = lambda q: np.array([[KK.T[i][w] / KK.L[i] for w in V] for i in q]); Z = f(ob); mu, sd = Z.mean(0), Z.std(0) + 1e-12; Z, W = (Z - mu) / sd, (f(te) - mu) / sd
    for k in (150, 500, 1000):
        C = np.array([Z[y == a_][:, :k].mean(0) for a_ in AVTORI]); res[f'Delta, косинусова, {k} думи'] = np.array(AVTORI)[(_ed(W[:, :k]) @ _ed(C).T).argmax(1)]
        if k == 500: res['Delta на Бъроус, 500 думи'] = np.array(AVTORI)[np.abs(W[:, None, :k] - C[None]).mean(2).argmin(1)]
    for m, p in res.items(): sveri('Таблица 21', f'{lab}: {m}', [int((p == 'Ш').sum()), int((p == 'К').sum())]); sveri('Раздел 4.11', f'{lab}: {m}, към Шолохов по книги', po_knigi(KK, te, p == 'Ш'))
    ca, im = np.where(y == 'Ш')[0], np.where(y != 'Ш')[0]; t = []
    for s in range(20):
        rng = np.random.default_rng(s); w = np.zeros(len(te))
        for _ in range(100):
            F = rng.choice(1000, 500, replace=False); c = rng.choice(ca, 8, replace=False); j = rng.choice(im, 8, replace=False); q = _ed(W[:, F]); w += (q @ _ed(Z[np.ix_(c, F)]).T).max(1) > (q @ _ed(Z[np.ix_(j, F)]).T).max(1)
        t.append(int((w / 100 > .8).sum()))
    sveri('Таблица 21', f'{lab}: General Imposters, 20 начала по 100 опита, от-до', [min(t), max(t)])
zapishi('6_proverki')
