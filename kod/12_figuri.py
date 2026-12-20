# -*- coding: utf-8 -*-
"""Фигури 1, 2 и 3 като изображения (rezultati/figura_1.png и т.н.). Пуска се след 5, 8 и 10."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 300, 'savefig.bbox': 'tight', 'axes.titlesize': 9, 'axes.titlelocation': 'left'})
SINYO, CHERVENO, SIVO = '#1f6f78', '#b5482f', '#8a8f94'
tab = lambda f: list(csv.reader(open(os.path.join(IZHOD, f), encoding='utf-8-sig')))
red = lambda f, t, r: next([float(x) for x in q[2].split()] for q in tab(f) if q[0] == t and q[1] == r)
zap = lambda x, z=2: f'{x:.{z}f}'.replace('.', ',')


def zapazi(fig, ime): fig.savefig(os.path.join(IZHOD, ime)); plt.close(fig); print('записана', ime)


# --- фигура 1
v = np.array(red('8_obemi.csv', 'Фигура 1', 'откъси: роман, Шолохов, Крюков, Краснушкин, Серафимович, Фурманов, Толстой, Булгаков; после добавените в същия ред')).reshape(2, 8)
fig, ax = plt.subplots(figsize=(7, 3.4)); im = ['„Тихият Дон“ (спорният роман)', 'Шолохов', 'Крюков (кандидат)', 'Краснушкин (кандидат)', 'Серафимович (кандидат)', 'Фурманов (контрола)', 'А. Толстой (контрола)', 'Булгаков (контрола)']
y = np.arange(8)[::-1]; cv = [CHERVENO, SINYO] + ['#8a5a12'] * 3 + [SIVO] * 3
ax.barh(y, v[0], color=cv, height=.62); ax.barh(y, v[1], left=v[0], color='white', edgecolor=cv, hatch='////', height=.62)
for a, b in zip(y, v.sum(0)): ax.text(b + 1.2, a, f'{int(b)}', va='center')
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color='#444444', label='роман и основен корпус'), Patch(facecolor='white', edgecolor='#444444', hatch='////', label='добавени текстове')], loc='upper center', bbox_to_anchor=(.5, -.17), ncol=2, frameon=False)
ax.set_yticks(y, im); ax.set_xlim(0, 108); ax.set_xlabel('Брой откъси от около 5000 думи'); zapazi(fig, 'figura_1.png')

# --- фигура 2
q = tab('figura_2.csv')[1:]; x = np.array([int(r[0]) for r in q]) / 1000 + 2.5; kn = np.array([int(r[1]) for r in q]); gr = [x[kn == k][0] - 2.5 for k in (2, 3, 4)]
fig, A = plt.subplots(3, 1, figsize=(7, 6), sharex=True)
for ax, k, t, prag, ime in zip(A, (2, 3, 4), ('Character n-grams', 'POS n-grams', 'General Imposters'), (0, 0, .8), ('Предимство на Шолохов', 'Предимство на Шолохов', 'Дял на опитите')):
    z = np.array([float(r[k]) for r in q])
    ax.fill_between(x, z, prag, where=z >= prag, interpolate=True, color=SINYO, lw=0, label='към Шолохов'); ax.fill_between(x, z, prag, where=z <= prag, interpolate=True, color=CHERVENO, lw=0, hatch='////', edgecolor='white', label='не го потвърждава')
    ax.axhline(prag, color='black', lw=.8); ax.set_title(t, pad=14 if ax is A[0] else 6); ax.set_ylabel(ime, fontsize=8); ax.margins(x=.005, y=.06); ax.yaxis.set_major_formatter(lambda y, _: zap(y, 1).replace('-', '−'))
    for g in gr: ax.axvline(g, color=SIVO, ls='--', lw=.8)
for a, b, k in zip([0] + gr, gr + [421.3], (1, 2, 3, 4)): A[0].text((a + b) / 2, 1.01, f'книга {k}', transform=A[0].get_xaxis_transform(), ha='center', va='bottom', fontsize=8)
A[2].set_xlabel('Среда на прозореца от началото на романа, хиляди думи'); fig.tight_layout(); h, l = A[0].get_legend_handles_labels(); fig.legend(h, l, loc='lower center', bbox_to_anchor=(.5, -.045), ncol=2, frameon=False); zapazi(fig, 'figura_2.png')

# --- фигура 3
v = red('5_vreme.csv', 'Таблица 19', '500 думи'); im = ['Ранни разкази (1923–1928)', '„Тихият Дон“, книга 1 (1928)', '„Тихият Дон“, книга 2 (1928)', '„Тихият Дон“, книга 3 (1929–1932)', '„Поднятая целина“, книга 1 (1932)', '„Тихият Дон“, книга 4 (1937–1940)', '„Они сражались за Родину“ (1943–1969)', '„Поднятая целина“, книга 2 (1959–1960)']
fig, ax = plt.subplots(figsize=(7, 3)); y = np.arange(8)[::-1]; t = np.array(['Тихият' in s for s in im]); ax.hlines(y, 0, v, color='#d5d8da', lw=1.2, zorder=1)
ax.scatter(np.array(v)[t], y[t], s=55, color=SINYO, zorder=3, label='„Тихият Дон“'); ax.scatter(np.array(v)[~t], y[~t], s=50, color=SIVO, marker='s', zorder=3, label='другите творби на Шолохов')
for a, b in zip(v, y): ax.text(a + .025, b, zap(a), va='center', fontsize=8)
ax.set_yticks(y, im); ax.set_xlim(-.03, 1.1); ax.xaxis.set_major_formatter(lambda a, _: zap(a, 1)); ax.set_xlabel('Място между ранните разкази (0) и втората книга на „Поднятая целина“ (1)')
fig.legend(*ax.get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(.6, -.14), ncol=2, frameon=False, fontsize=8); zapazi(fig, 'figura_3.png')
