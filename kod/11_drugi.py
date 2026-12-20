# -*- coding: utf-8 -*-
"""Останалите числа от текста: предварителният опит (3.5), вариантът със служебни думи (4.2), маскираните думи (2.3) и сравнението на изданията (4.9)."""
import difflib, gzip, html, shutil, subprocess, sys, tempfile, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

al, rom = cheti('osnoven'), cheti('roman'); n = len(al); I = np.arange(n)

# --- n-грами само от служебни думи и препинателни знаци
K = Korpus(al, imena('osnoven')); X = cheti('sluzhebni'); R = np.empty(n, object)
for te, tr in gunki(K, I):
    v = TfidfVectorizer(analyzer=lambda d: [g for g, k in d.items() for _ in range(k)], max_features=20000, sublinear_tf=True)
    R[te] = LinearSVC(C=1, class_weight='balanced', random_state=0).fit(v.fit_transform([X[i] for i in tr]), K.y[tr]).predict(v.transform([X[i] for i in te]))
sveri('Раздел 4.2', 'n-грами само от служебни думи: познати по автори', [int((R[K.y == a] == a).sum()) for a in AVTORI])
sveri('Раздел 4.2', 'откъси по автори', [int((K.y == a).sum()) for a in AVTORI])
mk = imena('osnoven'); W = [w.lower() for c in al + rom for w in DUMA.findall(c['tekst'])]
sveri('Раздел 2.3', 'маскирани думи, проценти', [round(100 * sum(w in mk for w in W) / len(W), 1)])

# Сравнението на изданията (4.9) и предварителният опит (3.5) искат пълните текстове и не са в този пакет.
zapishi('11_drugi')
