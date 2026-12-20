# -*- coding: utf-8 -*-
"""Таблици 2 и 2а: брой думи и откъси."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stil import *

duma = lambda t: len(DUMA.findall(t))
cisto = lambda t: re.sub(r'\s*\{[^}]*\}\.?', '', t)   # без бележките в скоби, както в откъсите
dok = cheti('dokumenti'); D = Counter(); B = Counter()
for d in dok: D[d['grupa']] += d['dumi']; B[d['grupa']] += 1
osn, rom = cheti('osnoven'), cheti('roman')
ot = Counter(c['chast'] if c['avtor'] == 'Ш' else c['avtor'] for c in osn) + Counter(f"ТД{c['kniga']}" for c in rom)
for g, o, ime in (('ТД1', 'ТД1', '„Тихият Дон“, книга 1'), ('ТД2', 'ТД2', '„Тихият Дон“, книга 2'), ('ТД3', 'ТД3', '„Тихият Дон“, книга 3'), ('ТД4', 'ТД4', '„Тихият Дон“, книга 4'),
                  ('ранни', 'ранни', 'Шолохов, 22 ранни разказа'), ('ПЦ1', 'ПЦ1', '„Поднятая целина“, книга 1'), ('ПЦ2', 'ПЦ2', '„Поднятая целина“, книга 2'), ('ОСР', 'ОСР', '„Они сражались за Родину“'),
                  ('Крюков', 'К', 'Крюков, 17 разказа и повести'), ('ЖП', 'Серафимович', 'Серафимович'), ('Ч', 'Фурманов', 'Фурманов'), ('18', 'Толстой', 'А. Толстой'), ('БГ', 'Булгаков', 'Булгаков')):
    sveri('Таблица 2', ime + ': думи, откъси', [D[g], ot[o]])
br = Counter(c['avtor'] for c in osn); A8 = ['Ш', 'К', 'Севский', 'Серафимович', 'Фурманов', 'Толстой', 'Булгаков']
dob = {'Севский': len(cheti('sevski'))} | {a: len(cheti(f)) for a, f in DOBAVKI.items()}
sveri('Фигура 1', 'откъси: роман, Шолохов, Крюков, Краснушкин, Серафимович, Фурманов, Толстой, Булгаков; после добавените в същия ред', [len(rom)] + [br[a] for a in A8] + [0] + [dob.get(a, 0) for a in A8])
sveri('Таблица 2', 'думи в откъсите общо', [5000 * (len(osn) + len(rom))])
for g, f, ime in (('Крюков, проза', 'kryukov', 'Крюков, разкази и очерци'), ('Крюков, статии', 'kryukov_publicistika', 'Крюков, статии и фейлетони'), ('Серафимович, добавка', 'serafimovich', 'Серафимович'),
                  ('Толстой, добавка', 'tolstoj', 'А. Толстой'), ('Булгаков, добавка', 'bulgakov', 'Булгаков'), ('Фурманов, добавка', 'furmanov', 'Фурманов')):
    sveri('Таблица 2а', ime + ': творби, думи, откъси', [B[g], D[g], len(cheti(f))])
sv = cheti('sevski'); kor = [c['iztochnici'] == ['К'] for c in sv]
for k, ime in ((False, 'Краснушкин, „Дон на костылях“ и други'), (True, 'Краснушкин, „Генерал Корнилов“')):
    q = [c for c, z in zip(sv, kor) if z == k]; sveri('Таблица 2а', ime + ': думи, откъси', [sum(duma(c['tekst']) for c in q), len(q)])
q = cheti('oktyabr_skan'); sveri('Таблица 2а', '„Октябрь“: думи, откъси', [sum(duma(c['tekst']) for c in q), len(q)])
zapishi('8_obemi')
