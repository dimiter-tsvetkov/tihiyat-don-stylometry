# -*- coding: utf-8 -*-
"""Числа от статията „Стилометрията като свидетелство за авторството на „Тихият Дон““, които другите части не показват."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

al, rom, vs = cheti('osnoven'), cheti('roman'), razshiren(); OT = 'Статията'
# --- раздел 2: примери за признаци на стила (основен корпус)
gr = {a: [c for c in al if c['avtor'] == a] for a in AVTORI}; gr['роман'] = rom
D = {a: [w.lower() for c in q for w in DUMA.findall(c['tekst'])] for a, q in gr.items()}; B = {a: Counter(w) for a, w in D.items()}
for w in ('совсем', 'никогда', 'наконец', 'нету'): sveri(OT, f'раздел 2, „{w}“ на 10 000 думи: Шолохов, Крюков, Серафимович, Фурманов, Толстой, Булгаков, романът', [round(1e4 * B[a][w] / len(D[a]), 2) for a in gr])
sveri(OT, 'раздел 2, прилагателно след препинателен знак на 1000 думи: Крюков, Шолохов, романът', [round(1000 * sum(sum(x == 'PUNCT_ADJ' for x in c['razbor']) for c in gr[a]) / len(D[a]), 1) for a in ('К', 'Ш', 'роман')])
# --- раздел 4: думи, присъщи на хрониката
LEX = re.compile(r'^(полк(?!ан)|дивизи|корпус|штаб|генерал|офицер|эшелон|батаре|наступлен|отступлен|фронт|позици|арми|правительств|революци|большевик|комитет|съезд|советск|делегат|резолюци|отряд|пулемет|красногвард|красноарм|атаман|корнилов|каледин|керенск|подтелков|войсков|митинг|ревком|декрет)')
hr = lambda q: (lambda w: round(1000 * sum(bool(LEX.match(x.lower())) for x in w) / len(w), 1))([w for c in q for w in DUMA.findall(c['tekst'])])
sveri(OT, 'раздел 4, думи на хрониката на 1000 думи: втората книга, „Восемнадцатый год“, другите текстове на Шолохов', [hr([c for c in rom if c['kniga'] == 2]), hr(gr['Толстой']), hr(gr['Ш'])])
K = Korpus(al + rom, imena('osnoven')); n = len(al); I = np.arange(n); T = np.arange(n, n + len(rom))
p = klasificirai(K, I, T, AVTORI, opiti=1)[0]['граматика'][K.kniga[T] == 3]
sveri(OT, 'раздел 4, трета книга, основен корпус, граматика: към Шолохов, Толстой, Серафимович', [int((p == a).sum()) for a in ('Ш', 'Толстой', 'Серафимович')])
# --- раздел 5: Краснушкин (Севски) като седми автор, без ранните разкази
v7 = vs + cheti('sevski'); K = Korpus(v7 + rom, imena('sevski')); n = len(v7); I = np.arange(n)
o, S = klasificirai(K, I[K.proizv[I] != 'ранни'], np.arange(n, n + len(rom)), AVTORI + ['Севский'])
sveri(OT, 'раздел 5, седем автори, без ранните разкази, към Шолохов: Delta, General Imposters над 0.8', [int((o['Delta'] == 'Ш').sum()), int((S['Ш'] > .8).sum())])
# --- раздел 7: проверка със скрит автор, разширен корпус, без ранните разкази
K = Korpus(vs, imena('razshiren')); I = np.arange(len(vs)); J = I[K.proizv != 'ранни']; st = I[:len(al)]; t = Counter()
for a in AVTORI[1:]:
    o, S = klasificirai(K, J[K.y[J] != a], st[K.y[st] == a], [x for x in AVTORI if x != a])
    for m in ('Delta', 'граматика', 'n-грами'): t[m] += int((o[m] == 'Ш').sum())
    t['General Imposters над 0.8'] += int((S['Ш'] > .8).sum())
for m in ('Delta', 'граматика', 'n-грами', 'General Imposters над 0.8'): sveri(OT, f'раздел 7, скрит автор, без ранните разкази, към Шолохов от 86 чужди откъса: {m}', [t[m]])
zapishi('19_statiya')
