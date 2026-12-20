# -*- coding: utf-8 -*-
"""Общи функции: четене на корпуса, признаци и четирите метода."""
import gzip, hashlib, json, os, re, sys, warnings
from collections import Counter
import numpy as np
from sklearn.svm import LinearSVC
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction import text as _tekst
from sklearn.feature_extraction.text import _document_frequency
warnings.filterwarnings('ignore')
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')   # кирилица и в конзолата на Windows

class _AzbuchenRed:
    """При еднаква честота на границата признаците се избират по азбучен ред.

    В scikit-learn изборът при равенство зависи от бързото сортиране, а то подрежда
    равните различно на различни процесори. Тук сортирането е устойчиво (stable)."""

    def _limit_features(self, X, vocabulary, high=None, low=None, limit=None):
        df = _document_frequency(X)
        maska = np.ones(len(df), bool)
        if high is not None: maska &= df <= high
        if low is not None: maska &= df >= low
        mesta = np.flatnonzero(maska)
        if limit is not None and len(mesta) > limit:
            chest = np.asarray(X.sum(axis=0)).ravel()[mesta]
            mesta = np.sort(mesta[np.argsort(-chest, kind='stable')[:limit]])
        novo = {int(m): i for i, m in enumerate(mesta)}
        for t, m in list(vocabulary.items()):
            if int(m) in novo: vocabulary[t] = novo[int(m)]
            else: del vocabulary[t]
        return X[:, mesta]


class CountVectorizer(_AzbuchenRed, _tekst.CountVectorizer): pass
class TfidfVectorizer(_AzbuchenRed, _tekst.TfidfVectorizer): pass


KOD = os.path.dirname(os.path.abspath(__file__))
DANNI = os.environ.get('DANNI') or os.path.join(KOD, '..', 'korpus')
IZHOD = os.environ.get('IZHOD') or os.path.join(KOD, 'rezultati')
AVTORI = ['Ш', 'К', 'Серафимович', 'Фурманов', 'Толстой', 'Булгаков']   # Ш = Шолохов, К = Крюков
METODI = ['n-грами', 'граматика', 'Delta', 'General Imposters']
DUMA = re.compile(r'[А-Яа-я]+(?:-[А-Яа-я]+)*')


def cheti(ime):
    """Един набор откъси от korpus/<ime>.jsonl.gz."""
    with gzip.open(os.path.join(DANNI, ime + '.jsonl.gz'), 'rt', encoding='utf-8') as f:
        return [razgarni(json.loads(r)) for r in f]


def razgarni(c):
    """От азбучните списъци с бройки прави „текст“: думите на откъса, подредени по азбучен ред.

    Репликите са на отделен ред, който започва с тире, както в изданията. Методите броят думи и буквени
    съчетания в границите на думата, затова редът на думите няма значение за тях."""
    if 'razkaz' not in c: return c
    spis = lambda d: [w for w, n in d.items() for _ in range(n)]
    raz, rep = spis(c.pop('razkaz')), spis(c.pop('repliki')); tire = lambda w: w[0] in '-–—'
    raz.sort(key=tire); rep.sort(key=lambda w: not tire(w))
    c['tekst'] = ' '.join(raz) + ('\n' + ' '.join(rep) if rep else ''); c['razbor'] = spis(c.pop('gramatika'))
    return c


DOBAVKI = {'К': 'kryukov', 'Серафимович': 'serafimovich', 'Толстой': 'tolstoj', 'Булгаков': 'bulgakov', 'Фурманов': 'furmanov'}


def fajl(psevdonim, razshirenie='', izt=None):
    """Изходен файл от личния архив по 4-буквения му псевдоним от каталога."""
    import glob
    izt = izt or os.environ.get('IZTOCHNICI') or os.path.join(DANNI, '..', 'iztochnici')
    r = [p for p in glob.glob(os.path.join(izt, '*', psevdonim + '_*')) if p.endswith(razshirenie) and (razshirenie or os.path.isdir(p))]
    if len(r) != 1: raise FileNotFoundError(f'{psevdonim}{razshirenie}: намерени са {len(r)} файла вместо един')
    return r[0]


def psevdonimi(grupa):
    """Псевдонимите на текстовете, които влизат по име: 'Крюков' или 'ранни'."""
    with open(os.path.join(DANNI, 'psevdonimi.json'), encoding='utf-8') as f:
        return {k.split('/', 1)[1]: v for k, v in json.load(f).items() if k.startswith(grupa + '/')}


def razshiren():
    """Основен корпус и добавките за Крюков и четиримата контролни автори."""
    return cheti('osnoven') + [c for f in DOBAVKI.values() for c in cheti(f)]


def imena(koi):
    """Списък с маскирани имена: 'osnoven', 'razshiren' или 'sevski'."""
    return set(json.load(open(os.path.join(DANNI, 'imena.json'), encoding='utf-8'))[koi])


_RED = None


def naj_chesti(broene, k):
    """Най-честите k признака. При еднаква честота се спазва редът от red.json.gz, а ако там го няма, азбучният.

    В първоначалните изчисления при равенство по-напред е думата, която се среща първа в текста. Азбучният списък
    не пази това, затова подредбата е записана отделно. Списъкът се приема само ако честотите в него наистина не растат."""
    global _RED
    if _RED is None:
        with gzip.open(os.path.join(DANNI, 'red.json.gz'), 'rt', encoding='utf-8') as f: _RED = json.load(f)
    azb = sorted(broene, key=lambda w: (-broene[w], w))[:k]
    q = _RED.get(hashlib.sha1('\n'.join(f'{w} {n}' for w, n in sorted(broene.items())).encode()).hexdigest()[:12] + f':{k}')
    if q is None: return azb
    assert len(set(q)) == k and [broene[w] for w in q] == [broene[w] for w in azb], 'подредбата не отговаря на честотите'
    return q


def gram_priznaci(razbor):
    """Части на речта, поредици от 2 и 3 от тях и морфологични белези."""
    if razbor and isinstance(razbor[0], str): return razbor   # готови признаци от пакета с честоти
    o = []
    for izr in razbor:
        d = [x.split('\x1f') for x in izr]
        p = [x[0] for x in d]
        o += p + ['_'.join(p[i:i + 2]) for i in range(len(p) - 1)] + ['_'.join(p[i:i + 3]) for i in range(len(p) - 2)]
        o += [x[0] + '#' + x[1] for x in d if x[1]]
    return o


class Korpus:
    def __init__(self, otkasi, maska):
        self.o = otkasi
        self.y = np.array([c['avtor'] for c in otkasi])
        self.proizv = np.array([c['proizvedenie'] for c in otkasi])
        self.kniga = np.array([c['kniga'] or 0 for c in otkasi])
        self.src = [set(c['iztochnici']) for c in otkasi]
        self.G = [gram_priznaci(c['razbor']) for c in otkasi]
        self.T = [Counter(w for w in re.findall(r'[а-я]+(?:-[а-я]+)*', c['tekst'].lower()) if w not in maska) for c in otkasi]
        self.M = [DUMA.sub(lambda m: 'Имя' if m.group().lower() in maska else m.group(), c['tekst']) for c in otkasi]
        self.L = np.array([len(DUMA.findall(c['tekst'])) for c in otkasi], float)


_ed = lambda Q: Q / (np.linalg.norm(Q, axis=-1, keepdims=True) + 1e-12)


def klasificirai(K, obuch, test, kandidati, opiti=1000, m=8):
    """Обучава върху `obuch` и отнася откъсите `test` към един от кандидатите.

    Връща (решения по метод, резултати на General Imposters по автор)."""
    y, o = K.y[obuch], {}
    svm = lambda: LinearSVC(C=1, class_weight='balanced', random_state=0)
    v = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), max_features=20000, sublinear_tf=True)
    o['n-грами'] = svm().fit(v.fit_transform([K.M[i] for i in obuch]), y).predict(v.transform([K.M[i] for i in test]))
    v = CountVectorizer(analyzer=lambda x: x, max_features=1000, min_df=3)
    B = v.fit_transform([K.G[i] for i in obuch]).toarray() / K.L[obuch][:, None]
    sc = StandardScaler().fit(B)
    o['граматика'] = svm().fit(sc.transform(B), y).predict(sc.transform(v.transform([K.G[i] for i in test]).toarray() / K.L[test][:, None]))
    vs = Counter()
    for i in obuch:
        vs.update(K.T[i])
    V = naj_chesti(vs, 1000)
    f = lambda I: np.array([[K.T[i][w] / K.L[i] for w in V] for i in I])
    Z = f(obuch); mu, sd = Z.mean(0), Z.std(0) + 1e-12
    Z, Q = (Z - mu) / sd, (f(test) - mu) / sd
    C = _ed(np.array([Z[y == a][:, :500].mean(0) for a in kandidati]))
    o['Delta'] = np.array(kandidati)[(_ed(Q[:, :500]) @ C.T).argmax(1)]
    S = {}
    for a in kandidati:
        ca, im = np.where(y == a)[0], np.where(y != a)[0]
        rng, w, k = np.random.default_rng(0), np.zeros(len(Q)), min(m, len(ca), len(im))
        for _ in range(opiti):
            F = rng.choice(1000, 500, replace=False)
            c = rng.choice(ca, k, replace=False); j = rng.choice(im, k, replace=False)
            q = _ed(Q[:, F])
            w += (q @ _ed(Z[np.ix_(c, F)]).T).max(1) > (q @ _ed(Z[np.ix_(j, F)]).T).max(1)
        S[a] = w / opiti
    o['General Imposters'] = np.array(kandidati)[np.argmax([S[a] for a in kandidati], 0)]
    return o, S


def po_knigi(K, test, resh):
    """Брой True по книги 1-4."""
    b = K.kniga[test]
    return [int(resh[b == k].sum()) for k in (1, 2, 3, 4)]


def gunki(K, I, celi=False):
    """Скриване на произведения. `celi=False`: контролните романи на половини (основен корпус)."""
    I, F = np.asarray(I), []
    for w in dict.fromkeys(K.proizv[I]):
        te = I[K.proizv[I] == w]
        if w == 'ранни':
            F += [(np.array([i]), np.array([j for j in I if not (K.proizv[j] == 'ранни' and K.src[j] & K.src[i])])) for i in te]
        elif celi or K.o[te[0]]['polovina'] < 0:
            F.append((te, I[K.proizv[I] != w]))
        else:
            for h in (0, 1):
                t = np.array([i for i in te if K.o[i]['polovina'] == h]); F.append((t, np.setdiff1d(I, t)))
    return F


def izpit(K, F, avt):
    n = len(K.y)
    R = {k: np.empty(n, object) for k in METODI}
    for te, tr in F:
        o, _ = klasificirai(K, tr, te, avt)
        for k in METODI:
            R[k][te] = o[k]
    I = np.concatenate([te for te, _ in F])
    return {k: [int((R[k][I][K.y[I] == a] == a).sum()) for a in avt] for k in METODI}


OCHAKVANI = json.load(open(os.path.join(KOD, 'ochakvani.json'), encoding='utf-8'))
_red = []


def sveri(tablica, red, polucheno):
    """Печата получения ред и го сравнява с очакваното число."""
    och = OCHAKVANI.get(tablica, {}).get(red)
    st = 'няма' if och is None else ('съвпада' if och == polucheno else 'РАЗЛИКА')
    _red.append((tablica, red, polucheno, och, st))
    print(f'{tablica} | {red}: {polucheno} | очаквано: {och} | {st}', flush=True)


def zapishi(ime):
    import csv
    os.makedirs(IZHOD, exist_ok=True)
    with open(os.path.join(IZHOD, ime + '.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['таблица', 'ред', 'получено', 'очаквано', 'сверка'])
        for a, b, c, d, e in _red:
            w.writerow([a, b, ' '.join(map(str, c)), '' if d is None else ' '.join(map(str, d)), e])
    print(ime, Counter(r[-1] for r in _red))
