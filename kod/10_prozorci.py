# -*- coding: utf-8 -*-
"""Фигура 2: прозорци от 5000 думи през 1000 думи по хода на целия роман (основен корпус)."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

al, bl = cheti('osnoven'), cheti('prozorci'); n = len(al)
w = [dict(avtor='?', proizvedenie='ТД', kniga=bl[i]['kniga'], iztochnici=[], tekst='\n'.join(b['tekst'] for b in bl[i:i + 5]), razbor=[s for b in bl[i:i + 5] for s in b['razbor']]) for i in range(len(bl) - 4)]
K = Korpus(al + w, imena('osnoven')); I = np.arange(n); T = np.arange(n, len(K.y)); y = K.y[:n]


def predimstvo(A, B):
    """Предимство на Шолохов пред най-близкия друг автор и избраният автор."""
    m = LinearSVC(C=1, class_weight='balanced', random_state=0).fit(A, y); d = m.decision_function(B); j = list(m.classes_).index('Ш')
    return d[:, j] - np.delete(d, j, 1).max(1), m.classes_[d.argmax(1)]


v = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), max_features=20000, sublinear_tf=True); R = {'n-грами': predimstvo(v.fit_transform(K.M[:n]), v.transform(K.M[n:]))}
v = CountVectorizer(analyzer=lambda x: x, max_features=1000, min_df=3); B = v.fit_transform(K.G[:n]).toarray() / K.L[:n, None]; sc = StandardScaler().fit(B)
R['граматика'] = predimstvo(sc.transform(B), sc.transform(v.transform(K.G[n:]).toarray() / K.L[n:, None]))
S = klasificirai(K, I, T, AVTORI)[1]['Ш']
for m, (d, p) in R.items():
    sveri('Фигура 2', f'{m}: отнесени към Шолохов, към Крюков, всички прозорци', [int((p == 'Ш').sum()), int((p == 'К').sum()), len(T)]); sveri('Фигура 2', f'{m}: най-малко и най-голямо предимство', [round(float(d.min()), 2), round(float(d.max()), 2)])
sveri('Фигура 2', 'General Imposters: над 0,8, всички прозорци', [int((S > .8).sum()), len(T)])
# същите прозорци при другите сравнения: отнесени към Крюков
for red, vs, ime, bez in (('основен корпус, без разказите', al, 'osnoven', True), ('разширен корпус, с разказите', razshiren(), 'razshiren', False), ('разширен корпус, без разказите', razshiren(), 'razshiren', True)):
    Q = Korpus(vs + w, imena(ime)); a = len(vs); J = np.arange(a); J = J[Q.proizv[J] != 'ранни'] if bez else J
    sveri('Фигура 2', f'граматика, {red}: към Крюков, всички прозорци', [int((klasificirai(Q, J, np.arange(a, len(Q.y)), AVTORI, opiti=1)[0]['граматика'] == 'К').sum()), len(T)])
zapishi('10_prozorci')
with open(os.path.join(IZHOD, 'figura_2.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    c = csv.writer(f); c.writerow(['начало (думи)', 'книга', 'n-грами', 'граматика', 'General Imposters'])
    for i in range(len(T)): c.writerow([i * 1000, w[i]['kniga'], round(float(R['n-грами'][0][i]), 2), round(float(R['граматика'][0][i]), 2), round(float(S[i]), 2)])
