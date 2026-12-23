"""Algebra, rational jets and complex beta projections in the shipped Z80 code.

The integration check evaluates the *displayed* expression independently.
In particular it would catch an incorrect phase or a missing factor of two
even if the calculator's own derivative rule still gave the right answer.
"""
from collections import Counter
import ast
import operator
from math import factorial
import re
import mpmath as mp
import sympy as sp
from machine import run

counts = Counter()

def output(s):
    return ''.join(run(s))

def formula(s, label):
    text = output(s)
    assert text.startswith(label+'='), (s, text)
    return text[len(label)+1:].split('WHERE')[0].split('THROUGH')[0].removesuffix('+C')

def compile_math(text, **parameters):
    # Small independent reader for the tested subset of the display syntax.
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.Pow: operator.pow}
    fn = dict(SQRT=mp.sqrt, SIN=mp.sin, COS=mp.cos, EXP=mp.exp, LN=mp.log, RE=mp.re, IM=mp.im,
              TAN=mp.tan, COSH=mp.cosh, SINH=mp.sinh, TANH=mp.tanh,
              GAMMA=mp.gamma, PSI=mp.digamma, ABS=abs, SIGN=mp.sign, KUM=mp.hyp1f1, BETA=mp.beta,
              DBINC=lambda z, a, b, n: mp.diff(lambda t: mp.betainc(a+t, b+t, 0, z), 0, int(n)),
              BINC=lambda z, a, b: mp.betainc(a, b, 0, z, regularized=False))
    def visit(t):
        if isinstance(t, ast.Constant) and type(t.value) is int:
            return lambda x: mp.mpf(t.value)
        if isinstance(t, ast.Name):
            if t.id in parameters:
                return lambda x: parameters[t.id]
            if t.id == 'X':
                return lambda x: x
            return lambda x: {'A':mp.mpf('1.7'), 'B':mp.mpf('0.6'), 'i':mp.j, 'PI':mp.pi}[t.id]
        if isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.USub):
            arg = visit(t.operand)
            return lambda x: -arg(x)
        if isinstance(t, ast.BinOp):
            op, a, b = ops[type(t.op)], visit(t.left), visit(t.right)
            return lambda x: op(a(x), b(x))
        if isinstance(t, ast.Call):
            f, args = fn[t.func.id], list(map(visit, t.args))
            return lambda x: f(*(arg(x) for arg in args))
        raise ValueError(text)
    return visit(ast.parse(text.replace(':', ',').replace('^', '**'), mode='eval').body)

def projections():
    with mp.workdps(60):
        mid = mp.pi / 2
        sine = [mp.mpf('.04'), 1, mid, 2, mp.pi-1/10, 2*mp.pi+1]
        cosine = [-1, 0, 1]
        cases = [
            ('SIN(LN(SIN(X)))', sine),
            ('COS(LN(SIN(X)))', sine),
            ('SIN(3*LN(COS(X))-2)', cosine),
            ('COS(1-LN(SIN(X)))', sine),
            ('COS(LN(COS(3*X+1)))', [-mp.mpf(1)/3, 0]),
            ('SIN(X)^2*COS(LN(SIN(X)))', sine),
            ('SIN(X)^(-1/2)*SIN(LN(SIN(X)))', sine),
            ('SIN(X)^(1/2)*SIN(LN(SIN(X)))', sine),
            ('COS(X)^3*SIN(3*LN(2*COS(X))+1)', cosine),
            ('X*SIN(LN(COS(X^2)))', cosine),
            ('EXP(X)*COS(2*LN(SIN(EXP(X)))+3)', [-1, 0, 1]),
            ('SIN(A*LN(SIN(X))+B)', sine),
            ('SIN(LN(SIN(X)))+COS(LN(COS(X)))', [mp.mpf('.3'), 1]),
        ]
        for source, points in cases:
            cmd = 'INT('+source+')'
            text = formula(cmd, 'I')
            assert 'BINC(' in text and 'WHERE' in output(cmd), (cmd, text)
            f, primitive = compile_math(source), compile_math(text)
            back = compile_math(formula('DER('+cmd+')', 'D'))
            for x in points:
                err = max(abs(mp.diff(primitive, x)-f(x)), abs(back(x)-f(x)))
                assert err < mp.mpf('1e-48'), (source, text, x, err)
                counts['derivative pairs'] += 1
            if source == cases[0][0]:
                assert 'WHERE SIN(X)>0' in output(cmd)
                exact = primitive(2)-primitive(1)
                err = abs(exact-mp.quad(f, [1, mid, 2]))
                assert err < mp.mpf('1e-50'), err
                print('F(2)-F(1)', mp.nstr(exact, 45), 'quadrature error', mp.nstr(err, 3))
        for s in ['SIN(LN(2+SIN(X)))', 'COS(LN(SIN(X^2)))',
                  'X^2*SIN(LN(COS(X^2)))', 'SIN(LN(SIN(X)))/(X+1)']:
            assert 'BINC(' not in output('INT('+s+')'), s
        assert formula('INT(COS(X)*SIN(LN(SIN(X)))/SIN(X))', 'I') == '-COS(LN(SIN(X)))'

def equations():
    def check(expr, expect, var='X'):
        text = output('SOLVE('+expr+')')
        values = set()
        for line in text.split(var+'='):
            if not line:
                continue
            value = line.split('WHERE')[0]
            if value != 'NONE IN REALS':
                values.update(sp.Rational(t) for t in value.split(','))
        assert text.startswith(var+'=') and values == set(expect), (expr, text, expect)
        counts['equations'] += 1

    # Both signs, no roots, spurious roots and coincident branches.
    for a in (-3, -1, 1, 2, 4):
        for b, c in [(-2, 1), (2, -1), (3, 4)]:
            candidates = [sp.Rational(a+s*c, 1-s*b) for s in (-1, 1)]
            check(f'ABS(X{-a:+}):{b}*X{c:+}', [x for x in candidates if b*x+c >= 0])
    check('ABS(2*X+3)+ABS(X-1):6', [sp.Rational(-8, 3), sp.Rational(4, 3)])
    check('ABS(2*X+1):ABS(X-3)', [-4, sp.Rational(2, 3)])
    check('ABS(Y-2):2*Y-1:Y', [1], 'Y')
    assert output('SOLVE(ABS(X-2):X-2)') == 'X=ALL IN DOMAINWHERE X-2>=0'
    # (x-a)(x-b)=k always has a second root outside the original domain.
    for a, b in [(0, 2), (1, 4), (-1, 1), (-4, -1), (2, 5)]:
        t = b+1
        check(f'LN(X{-a:+})+LN(X{-b:+}):LN({t-a})', [t])
    for expr, roots in [
        ('LN(X)+LN(X-2):LN(3)', [3]),
        ('LN(X+1)-LN(X-1):LN(2)', [3]),
        ('LN(X)-LN(X+1):LN(2)', []),
        ('LN(X)+LN(3-X):LN(2)', [1, 2]),
        ('LN(X)+LN(3-X):LN(4)', []),
        ('LN(X-1)+LN(X+1):LN(X-3)', []),
        ('LN(2*X+3)+LN(X-1):LN(7)', [2]),
        ('2*LN(X)+2*LN(X-1):2*LN(2)', [2]),
        ('LN(X)/2+LN(X-1)/2:LN(2)/2', [2]),
        ('2*LN(X)+2*LN(X-2):LN(9)', [3]),
    ]:
        check(expr, roots)
    check('LN(Y-1)+LN(Y+1):LN(8):Y', [3], 'Y')

def jets():
    X = sp.Symbol('X')
    samples = [
        ('LN(COS(X))', 8, 0), ('LN(COS(X))', 10, 0),
        ('LN(COS(3*X))', 8, 0), ('LN(COS(7*X))', 8, 0),
        ('LN(COS(X-1))', 8, 1), ('LN(COSH(X))', 8, 0),
        ('EXP(SIN(X))', 8, 0), ('LN(1+SIN(X))', 9, 0),
        ('LN(2-COS(X))', 8, 0), ('SIN(X)/X', 8, 0),
        ('EXP(X)', 10, 0), ('COS(X)', 10, 0),
    ]
    names = dict(SIN=sp.sin, COS=sp.cos, LN=sp.log, COSH=sp.cosh, EXP=sp.exp, X=X)
    for src, n, center in samples:
        expected = sp.sympify(src, locals=names).series(X, center, n+1).removeO()
        for command in ['SER', 'TAY']:
            s = f'{command}({src}:{n}' + (f':{center}' if center else '') + ')'
            got = output(s)
            if command == 'TAY' and src == 'SIN(X)/X':
                # Only SER extends a removable hole. TAY requires the point itself.
                assert got == 'UNDEFINED', got
                continue
            assert 'P=' in got, (s, got)
            expr = got.split('P=')[1].split('THROUGH')[0].split('+O(')[0]
            expr = re.sub(r"(\d{1,2})!", lambda m: str(factorial(int(m[1]))), expr)
            assert re.fullmatch(r'[-XT0-9+^*()/]+', expr), (s, got)
            resolved = sp.sympify(expr, locals={'X': X, 'T': X-center})
            assert sp.expand(resolved-expected)==0, (s, got, expected)
            counts['polynomials'] += 1
    for s in ('SER(LN(X):8)', 'TAY(ABS(X):8)', 'TAY(1/X:8)', 'SER(LN(COS(X)):8:PI/2)'):
        assert 'P=' not in output(s), s


def routes():
    # An implicit zero, an explicit EQ and the normal SOLVE must all
    # see the same candidates. Preserve the original editor buffer.
    from compare90 import CASES,runkey
    for left, right, root in [('ABS(X-2)', '2*X-1', '1'), ('LN(X)+LN(X-2)', 'LN(3)', '3')]:
        for s in [f'EQ({left}:{right})', f'SOLVE({left}:{right})', f'{left}-({right})']:
            assert 'X='+root in run(s), (s, run(s))
    body = 'SIN(LN(SIN(X)))'
    for s in [body, 'COS(LN(COS(3*X+1)))']:
        CASES['wave'] = s
        outcome = runkey('wave')
        text = ''.join(outcome['rows'])
        assert outcome['evaluated']==s and 'J,K INTEGER' in text and 'I=' in text
        assert 'BINC(' in text and 'D=' in text and 'UNSOLVED' not in text
        assert outcome['rows']==run('SCAN('+s+')')
    assert output('DER(INT('+body+'))') == 'D='+body+'WHERE SIN(X)>0'
    # The two indices of a nested inverse are independent. Verify both
    # displayed branches at multiple periods on the allowed side of K.
    roots = output('SOLVE('+body+':0)').split('J,K INTEGER')[0][2:].split(',')
    assert len(roots)==2
    for k in [-2, -1, 0]:
        for j in [-2, 0, 1]:
            for expr in roots:
                x = sp.sympify(expr, locals={'K':k, 'J':j, 'PI':sp.pi, 'ASIN':sp.asin, 'EXP':sp.exp})
                assert sp.simplify(sp.sin(x)-sp.exp(k*sp.pi)) == 0
                counts['periodic substitutions'] += 1


if __name__ == '__main__':
    routes()
    equations()
    jets()
    projections()
    print(counts)
