# -*- coding: utf-8 -*-
"""Пуска всички скриптове подред и накрая показва обща сверка. Употреба: python pusni_vsichko.py [номера, например 0 8 9]"""
import csv, glob, os, re, subprocess, sys, time

KOD = os.path.dirname(os.path.abspath(__file__))
IZHOD = os.environ.get('IZHOD') or os.path.join(KOD, 'rezultati')
SKRIPTOVE = ['1_osnoven', '2_razshiren', '3_krasnushkin', '4_oktyabr', '5_vreme', '6_proverki', '7_dopalnitelni', '8_obemi', '9_zaemki', '10_prozorci', '11_drugi', '12_figuri', '13_serafimovich', '14_knigi_3_4', '15_rakopis', '17_gi_povtoreniya', '18_nevronen', '19_statiya']


def pusni(ime, tiho=False):
    """Пуска един скрипт и показва редовете му, докато работи."""
    t = time.time(); print(f'=== {ime}.py', flush=True); sreda = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1')
    p = subprocess.Popen([sys.executable, os.path.join(KOD, ime + '.py')], cwd=KOD, env=sreda, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace'); posledni = []
    for red in p.stdout:
        posledni = (posledni + [red])[-15:]
        if not tiho: print(red, end='', flush=True)
    if p.wait():
        if tiho: print(''.join(posledni))
        raise RuntimeError(f'{ime}.py спря с грешка')
    print(f'--- готово за {(time.time() - t) / 60:.1f} мин.', flush=True)


def sverka():
    """Връща (файл, съвпадащи, разлики, без очаквано) за всеки резултат и списък с разликите."""
    R, razl = [], []
    for f in sorted(glob.glob(os.path.join(IZHOD, '*.csv')), key=lambda x: int((re.match(r'\d+', os.path.basename(x)) or ['99'])[0])):
        q = list(csv.reader(open(f, encoding='utf-8-sig')))
        if not q or q[0][-1] != 'сверка': continue
        s = [r[4] for r in q[1:]]; R.append((os.path.basename(f), s.count('съвпада'), s.count('РАЗЛИКА'), s.count('няма'))); razl += [r for r in q[1:] if r[4] == 'РАЗЛИКА']
    return R, razl


if __name__ == '__main__':
    izb = set(sys.argv[1:])
    for s in SKRIPTOVE:
        if not izb or s.split('_')[0] in izb: pusni(s)
    R, razl = sverka(); print('\nОбща сверка')
    for f, a, b, c in R: print(f'{f}: съвпадат {a}, разлики {b}' + (f', без очаквано число {c}' if c else ''))
    print('Общо съвпадат', sum(r[1] for r in R), 'реда, разлики', len(razl))
    for r in razl: print('РАЗЛИКА:', r)
