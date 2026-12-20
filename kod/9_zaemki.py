# -*- coding: utf-8 -*-
"""Редът за n-грамите в таблица 10. Търсенето на заемки (таблица 11, раздел 4.6) иска пълните текстове и не е в този пакет."""
import difflib, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *
from scipy.stats import spearmanr


gl = cheti('glavi'); kn = np.array([c['kniga'] for c in gl])

# --- таблица 10, n-грами: рангова корелация между хроникалността на главата и предимството на Шолохов
LEX = re.compile(r'^(полк(?!ан)|дивизи|корпус|штаб|генерал|офицер|эшелон|батаре|наступлен|отступлен|фронт|позици|арми|правительств|революци|большевик|комитет|съезд|советск|делегат|резолюци|отряд|пулемет|красногвард|красноарм|атаман|корнилов|каледин|керенск|подтелков|войсков|митинг|ревком|декрет)')
hr = np.array([(lambda w: 1000 * sum(bool(LEX.match(x.lower())) for x in w) / len(w))(DUMA.findall(c['tekst'])) for c in gl])
al = cheti('osnoven'); n = len(al); K = Korpus(al + gl, imena('osnoven')); v = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), max_features=20000, sublinear_tf=True)
m = LinearSVC(C=1, class_weight='balanced', random_state=0).fit(v.fit_transform(K.M[:n]), K.y[:n]); d = m.decision_function(v.transform(K.M[n:])); j = list(m.classes_).index('Ш')
mg = d[:, j] - np.delete(d, j, 1).max(1); ok = K.L[n:] >= 1000
sveri('Таблица 10', 'основен, n-грами', [round(float(spearmanr(hr[ok & (kn == k)], mg[ok & (kn == k)])[0]), 2) for k in (1, 2, 3, 4)])
sveri('Таблица 10', 'глави с поне 1000 думи', [int((ok & (kn == k)).sum()) for k in (1, 2, 3, 4)])
zapishi('9_zaemki')
