"""Check the actual Z80 output, including phases, normalizations and branches.

Read the printed formula with mpmath, differentiate it independently, and
also evaluate the expression returned by the on-device differentiator.
Integrals with singular endpoints are checked by independent quadrature.
"""
from symbolic96 import compile_math, formula, output
from machine import run
import mpmath as mp

CHALLENGE = """
INT(COS(X)*SIN(LN(SIN(X))))
INT(SIN(LN(TAN(X)))/(SIN(X)*COS(X)))
INT(SIN(LN(TAN(X))))
INT(SIN(LN(1+SIN(X))))
INT(SIN(LN(SIN(X)))*COS(LN(COS(X))))
INT(LN(SIN(X))*SIN(LN(SIN(X))))
INT(SIN(LN(LN(X))))
INT(SIN(LN(SIN(X))+2*X))
INT(SIN(LN(SIN(X)))^2)
INT(SIN(LN(ABS(SIN(X)))))
INT(SIN(LN(TAN(X))):0:PI/2)
INT(COS(LN(TAN(X))):0:PI/2)
INT(SIN(LN(SIN(X)))*COS(X)/(1+SIN(X)^2))
INT(SIN(LN(SIN(X)))/SIN(X)^2)
INT(X^2*COS(3*LN(SIN(X^3))+1))
INT(SIN(LN(TAN(X)))*COS(X))
INT(SIN(LN(SIN(X)))*SIN(X)^3)
INT(SIN(LN(SIN(X)))*SIN(2*X))
""".strip().splitlines()

# Different compositions, frequencies, weights, signs and quadrants.
EXTRA = [
    ('X*COS(2*LN(TAN(X^2))+3)', '.4 .9 2'),
    ('SIN(LN(1-COS(2*X)))', '-.2 1 2 4'),
    ('SIN(LN(ABS(COS(3*X))))', '-1 .2 .8 2'),
    ('SIN(LN(X))/(1+2*X^3)^2', '.4 1 2'),
    ('COS(2*LN(LN(X))+1)', '1.1 2 4'),
    ('SIN(3*LN(COS(X))-1)*SIN(2*LN(SIN(X)))', '.2 .7 1.2'),
    ('COS(2*LN(SIN(X))-X)', '.2 .8 2'),
    ('COS(3*LN(SIN(X)))*LN(SIN(X))^2', '.4 1'),
    ('SIN(LN(1-SIN(X)))', '-2 -1 .2 2 5'),
    ('SIN(LN(1+COS(X)))', '-2 .8 4'),
    ('SIN(LN(SIN(X)))/SIN(X)', '.1 1 2.3'),
    ('SIN(LN(COS(X))+3*X)', '-.5 0 .5'),
    ('X*COS(LN(X^2+1))', '-2 .4 3'),
    ('EXP(X)*SIN(LN(X))', '.2 1 2'),
    ('SIN(LN(ABS(SIN(X))))*LN(ABS(SIN(X)))', '-.5 .5 4'),
    ('COS(2*LN(COS(X)))^2', '.7 1.2'),
    ('SIN(LN(SIN(X)))*LN(SIN(X))^3', '.5'),
    ('TAN(X)^2*COS(LN(TAN(X)))*COS(X)^3', '.8 3.7'),
    ('COS(LN(X))/X^2', '.17 2'),
    ('SIN(2*LN(COS(X))-3*LN(SIN(X))+1)', '.2 .8 1.4'),
    ('X*COS(LN(SIN(X^2))+2*LN(COS(X^2)))', '.5 .9 1.2'),
    ('COS(LN(2*SIN(X))+X)', '.21 1 2.6'),
]

def primitive(cmd, integrand, pts):
    text = formula(cmd, 'D' if cmd.startswith('DER') else 'I')
    assert 'SUM(' not in text and 'UNSOLVED' not in text, (cmd,text)
    f = compile_math(integrand)
    F = compile_math(text)
    back = compile_math(formula('DER('+cmd+')', 'D'))
    errors = []
    for value in pts.split():
        x = mp.mpf(value)
        assert mp.im(f(x)) == 0
        error = max(abs(mp.diff(F,x)-f(x)), abs(back(x)-f(x)))
        assert error < mp.mpf('1e-32'), (cmd, text, value, error)
        errors.append(error)
    return len(errors), max(errors)

def definite(cmd):
    src, lo, hi = cmd[4:-1].split(':')
    f = compile_math(src)
    a, b = [mp.inf if s=='INF' else compile_math(s)(0) for s in (lo, hi)]
    direction = 1 if a < b else -1
    a, b = sorted((a,b))
    # Avoid evaluating logs of a trigonometric function at its zeros,
    # including zeros displaced slightly by finite-precision pi.
    cuts = [a, (a+b)/2 if b != mp.inf else mp.mpf(1), b]
    expected = direction * mp.quad(f,cuts)
    value = compile_math(formula(cmd, 'INT'))(0)
    err = abs(value-expected)
    assert err < mp.mpf('1e-32'), (cmd,expected,value,err)
    return 1, err

def challenge():
    data = []
    for k, cmd in enumerate(CHALLENGE,1):
        pts = '.15 .42 .82 1.32'
        if k in (1,6,8,9,10,13,14,17,18):
            pts += ' 2.3 3'
        if k in (2,3,10,16):
            pts += ' 3.5 4.3'
        if k==7:
            pts = '1.01 1.3 2.7 6'
        if k==10:
            pts += ' -2 -.55'
        if k==4:
            pts += ' -1.4 -.73 2 4.9'
        count, err = definite(cmd) if ':' in cmd else primitive(cmd, cmd[4:-1], pts)
        data.append(dict(src=cmd, rows=run(cmd), checks=count, error=mp.nstr(err,4)))
    assert len(data)==18
    return data

def variants():
    checks = []
    for src, pts in EXTRA:
        checks.append(primitive('INT('+src+')', src, pts))
    w = 'SIN(A*LN(SIN(X))+B)'
    for cmd, reference in [
        ('DER(INT('+w+'):A)', 'LN(SIN(X))*COS(A*LN(SIN(X))+B)'),
        ('DER(INT('+w+'):B)', 'COS(A*LN(SIN(X))+B)'),
        ('DER(DER(INT('+w+'):A):A)', '-LN(SIN(X))^2*'+w),
        ('DER(INT(SIN(X)^A*COS(LN(SIN(X)))):A)', 'SIN(X)^A*LN(SIN(X))*COS(LN(SIN(X)))'),
    ]:
        checks.append(primitive(cmd, reference, '.43 1'))
    for arg in [
        'SIN(2*LN(TAN(2*X))+1):0:PI/4',
        'COS(LN(SIN(X))):0:PI',
        'COS(LN(TAN(X))):PI/2:0',
        'SIN(LN(COS(X))):0:PI/2',
        'COS(LN(2*TAN(X))):0:PI/2',
        'COS(A*LN(TAN(X))+B):0:PI/2',
        'COS(LN(X))/(1+X^2):0:INF',
        'COS(LN(X))/(1+X^2):INF:0',
        'SIN(LN(X))/(1+2*X^3)^2:0:INF',
        'COS(LN(SIN(X)))*COS(X)^2:0:PI/2',
    ]:
        checks.append(definite('INT('+arg+')'))
    return checks

def guards():
    bad = ['COS(LN(TAN(X))):0:PI', 'COS(LN(X))/(X*(1+X^2)):0:INF',
           'X*COS(LN(X))/(1+X^2):0:INF', 'COS(LN(X))/(1-X^2):0:INF',
           'COS(LN(SIN(X)))/SIN(X)^2:0:PI/2', 'COS(LN(TAN(X))):0:2',
           'COS(LN(X))*(X-2)/((X-2)*(1+X^2)):0:INF']
    for src in bad:
        got = output('INT('+src+')')
        assert 'CHECK INTERVAL' in got or 'DIVERGES' in got, (src,got)
    return len(bad)

def grid():
    """Vary the phase, angle, polynomial weights and denominator independently."""
    from itertools import product
    cases = []
    for trig, wave, j in product(('SIN','COS'), ('SIN','COS'), (-3,-2,-1,1,2,3)):
        b = 2 if (trig==wave)==(j>0) else 3
        cases.append((f'{wave}({b}*LN({trig}(X)){j:+}*X)', '.3 .7'))
    for first, second, j in product(('SIN','COS'), ('SIN','COS'), (1,2)):
        cases.append((f'{first}({j}*LN(SIN(X))+1)*{second}(3*LN(COS(X))-2)', '.23 1.1'))
    for b, n in product((1,2,3), repeat=2):
        cases.append((f'X^{b}*COS(2*LN(X)+3)/(1+{b}*X^{n})^2', '.5 1.3'))
        cases.append((f'X^{n-1}*SIN(2*LN(1-COS({b}*X^{n})))', '.2 .7'))
    for trig, sign, m in product(('SIN','COS'), ('','-'), (-3,-1,2,3)):
        cases.append((f'COS({sign}3*LN({trig}(X))+2)*{trig}(X)^({m})', '.35 .85'))
    return [primitive('INT('+src+')',src,pts) for src,pts in cases]


def replay(data):
    """Use physical key sequences, scroll through results, exit with MODE."""
    import compare90 as ui
    import re
    original, token = ui.LOOKUP, ui.TOKEN
    try:
        ui.LOOKUP = {**original, 'TAN(': ['tan']}
        for page in range(5):
            for digit in '123456789':
                c = ui.Calc().press('clear').press('catalog')
                for _ in range(page):
                    c.press('right')
                c.press(digit)
                if c.expr:
                    ui.LOOKUP.setdefault(c.expr, ['catalog']+['right']*page+[digit])
        ui.TOKEN = re.compile('|'.join(map(re.escape, sorted(ui.LOOKUP, key=len, reverse=True)))+r'|.')
        for case in data:
            ui.CASES['wave97'] = case['src']
            got = ui.runkey('wave97')
            assert got['evaluated']==case['src'] and got['rows']==case['rows'], case
    finally:
        ui.LOOKUP, ui.TOKEN = original, token
        ui.CASES.pop('wave97', None)


if __name__=='__main__':
    with mp.workdps(44):
        data = challenge()
        print('original set',len(data),'checks',sum(d['checks'] for d in data),flush=True)
        extra = variants() + grid()
        print('variants',len(extra),'checks',sum(n for n,e in extra),'max error',mp.nstr(max(e for n,e in extra),3))
        print('rejected unsafe intervals',guards())
        replay(data)
        print('keypad replays',len(data))
