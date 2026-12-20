# -*- coding: utf-8 -*-
"""General Imposters с 20 различни случайни начала по 1000 опита: колко откъса от романа преминават прага 0,8 за Шолохов (таблица 21, резюме)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

rom = cheti('roman'); vs = razshiren(); no = len(cheti('osnoven')); ed = lambda Q: Q / (np.linalg.norm(Q, axis=-1, keepdims=True) + 1e-12)
for korp, baza in (('основен', vs[:no]), ('разширен', vs)):
    K = Korpus(baza + rom, imena('osnoven' if korp == 'основен' else 'razshiren')); n = len(baza); T = np.arange(n, n + len(rom))
    for lab, J in (('с разказите', np.arange(n)), ('без разказите', np.arange(n)[K.proizv[:n] != 'ранни'])):
        y = K.y[J]; b = Counter()
        for i in J: b.update(K.T[i])
        V = naj_chesti(b, 1000); f = lambda I: np.array([[K.T[i][w] / K.L[i] for w in V] for i in I])
        Z = f(J); mu, sd = Z.mean(0), Z.std(0) + 1e-12; Z, Q = (Z - mu) / sd, (f(T) - mu) / sd
        ca, im = np.where(y == 'Ш')[0], np.where(y != 'Ш')[0]; R = []
        for nach in range(20):
            rng, w = np.random.default_rng(nach), np.zeros(len(Q))
            for _ in range(1000):
                F = rng.choice(1000, 500, replace=False); c = rng.choice(ca, 8, replace=False); j = rng.choice(im, 8, replace=False); q = ed(Q[:, F])
                w += (q @ ed(Z[np.ix_(c, F)]).T).max(1) > (q @ ed(Z[np.ix_(j, F)]).T).max(1)
            R.append(int((w / 1000 > .8).sum()))
        print(korp, lab, R, flush=True)
        sveri('Таблица 21', f'{korp}, {lab}: General Imposters, 20 начала по 1000 опита, от-до', [min(R), max(R)])
zapishi('17_gi_povtoreniya')
