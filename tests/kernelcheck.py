"""Numerically differentiate printed Z80 primitives, independent of Nova's derivative engine."""
import ast
import operator
import re
from functools import lru_cache
import mpmath as mp
from machine import run

mp.mp.dps = 60
MARKERS = ('LI2(', 'HYP2F1(', 'CL2(', 'ELLIPTICE(', 'SIGN(', 'HYP1F1(', 'FRESNEL', 'ERF', 'EI(', 'SI(', 'CI(', 'PHI(')

def phi(z, s, a):
    assert s == 1
    # Evaluating the equivalent 2F1 is faster for hundreds of derivative samples.
    return mp.hyp2f1(1, a, a+1, z) / a

functions = dict(SIN=mp.sin, COS=mp.cos, TAN=mp.tan, LN=mp.log, EXP=mp.exp,
                 SQRT=mp.sqrt, ATAN=mp.atan, ABS=abs, ASIN=mp.asin, ACOS=mp.acos,
                 INV=lambda z: 1/z, RE=mp.re, IM=mp.im, EI=mp.ei, SI=mp.si, CI=mp.ci,
                 ERF=mp.erf, ERFI=mp.erfi, FRESNELS=mp.fresnels, FRESNELC=mp.fresnelc,
                 HYP1F1=mp.hyp1f1, PHI=phi, HYP2F1=mp.hyp2f1, SIGN=mp.sign, LI2=lambda x: mp.polylog(2,x),
                 CL2=lambda x: mp.clsin(2,x), ELLIPTICE=mp.ellipe)
binary = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
          ast.Div: operator.truediv, ast.Pow: operator.pow}
symbols = dict(PI=mp.pi, i=mp.j, C=mp.mpf(0))

@lru_cache(None)
def formula(s):
    text = re.sub(r'(?<=[0-9])(?<!HYP1F1)(?<!HYP2F1)(?<!CL2)(?<!LI2)(?=X|\(|LN|SQRT|ATAN|SIN|COS|EXP|TAN)', '*', s).replace('^', '**')
    def compile_node(t):
        if isinstance(t, ast.Name):
            if t.id == 'X':
                return lambda x: x
            v = symbols[t.id]
            return lambda x: v
        if isinstance(t, ast.Constant):
            v = mp.mpf(ast.get_source_segment(text, t))
            return lambda x: v
        if isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.USub):
            f = compile_node(t.operand)
            return lambda x: -f(x)
        if isinstance(t, ast.BinOp):
            f, g, op = compile_node(t.left), compile_node(t.right), binary[type(t.op)]
            return lambda x: op(f(x), g(x))
        assert isinstance(t, ast.Call) and not t.keywords
        op = functions[t.func.id]
        args = list(map(compile_node, t.args))
        return lambda x: op(*(f(x) for f in args))
    return compile_node(ast.parse(text, mode='eval').body)

def verify(expr, primitive, points):
    assert primitive.endswith('+C'), (expr, primitive)
    f, F = formula(expr), formula(primitive)
    h = mp.mpf('1e-19')
    for point in points:
        x = mp.mpf(point)
        value = f(x)
        lo, hi = F(x-h), F(x+h)
        diff = (hi-lo)/(2*h)
        assert all(mp.isfinite(v) and abs(mp.im(v)) < mp.mpf('1e-28')
                   for v in [value, lo, hi, diff]), (expr, primitive, x, value, lo, hi)
        assert abs(value-diff) < mp.mpf('1e-17')*(1+abs(value)), (expr, primitive, x, value, diff)
    return len(points)

def cases():
    small = ('-0.41', '-0.13', '0.17', '0.46')
    pos = ('1.2', '1.75', '2.63')
    yield 'LN(LN(X))-2', ('1.00001', *pos)
    yield 'SQRT(EXP(2X)-1)-3', ('0.00001', *pos)
    yield 'SIN(EXP(X))-1/2', small
    yield 'TAN(LN(2X+1))', [(mp.exp(mp.pi*(k+mp.mpf('.5'))+side*mp.mpf('.03'))-1)/2
                           for k in (-1,0,1) for side in (-1,1)]
    yield '1/LN(X)', ('.25', '.99', '1.01', '2')
    for a in (-3,-1,2,4):
        for func in ('SIN','COS','EXP'):
            yield f'{func}({a}*EXP(2*X-1)+1)', small
            yield f'{func}({a}*X+2)/(3*X-1)', small
            yield f'{func}({a}*X-1)/(-2*X+1)', small
        yield f'EXP({a}*X+1)*LN(2*X+3)', small
        yield f'LN(3*X+2)*EXP({a}*X-1)', small
        yield f'TAN({a}*LN(2*X+1)-1)', small
        yield f'EXP({a}*X-1)*TAN(3*X+1)', small
        yield f'TAN({a}*X-1)*EXP(2*X+1)', small
        yield f'LN(2*LN({a}*X+6)+1)', small
    for s in ('EXP(2*X-1)', 'EXP(-X+2)', '3*X-1'):
        for b in ('-1', '+2', ''):
            for pre in ('', '1/'):
                yield f'{pre}SQRT({s}{b})', ('.62', '.75', '1.24') if s.startswith('EXP') else pos
    for b in ('-5','+2',''):
        yield f'SQRT(3*X{b})/X', ('1.8','2.1','3.0')
        yield f'1/(X*SQRT(3*X{b}))', ('1.8','2.1','3.0')
    yield 'SQRT(5-2*X)/(3*X-1)', small
    yield '1/((3*X-1)*SQRT(5-2*X))', small
    yield 'LN(2*LN(3*X+5)-3)', pos
    yield 'SIN(EXP(X))+COS(EXP(X))', small
    for f in ('SIN','COS','EXP'):
        for a in ('', '-', '-3*', '2*'):
            yield f'{f}({a}X^2)', small
            yield f'{f}({a}(1-2*X)^2)', ('-.1', '.13', '.65')
        for n in (2,3,4,7):
            for m in (0,1,2,4):
                monomial = '' if m==0 else 'X*' if m==1 else f'X^{m}*'
                for a in ('2', '-3'):
                    yield f'{monomial}{f}({a}*X^{n}+1)', small
            yield f'(2*X+1)^2*{f}((2*X+1)^{n}-1)', ('-.8','-.31','-.05')
            if n != 2: yield f'{f}((1-2*X)^{n})', ('-.1', '.13', '.65')
    for n in (2,3,4):
        jacobian = 'X' if n == 2 else f'X^{n-1}'
        yield f'{jacobian}*LN(LN(X^{n}+3))', small
        yield f'{jacobian}*TAN(LN(X^{n}+1))', small
        yield f'{jacobian}*SQRT(EXP(X^{n})-1)', ('0.11', '.46', '.81')
        yield f'{jacobian}*SIN(EXP(3*X^{n}-1)+2)', small
    yield 'COS(X^2)-SIN(X^2)-SIN(X^2)', small
    yield 'SIN(X^2)+X', small
    yield 'EXP(-X^2)+COS(X^3)', small
    yield '3*X^2*SIN(-2*X^4+1)', small

    # Signed fractional slopes and phases, including points on both
    # sides of a denominator zero. Vary each parameter independently.
    fractions = ('-1/2', '1/3', '-2/3', '3/2', '5/4')
    points = ('.31', '.67', '1.09')
    for a in fractions:
        yield f'SQRT(EXP({a}*X)+2)', points
        yield f'1/SQRT(EXP({a}*X)+2)', points
        yield f'LN({a}*LN(2*X+1)+5)', points
        for b in fractions:
            yield f'SIN({a}*EXP(X)+{b})', points
            yield f'COS({a}*EXP(-X)-({b}))', points
            yield f'EXP({a}*X+{b})/(X-1)', points
            yield f'TAN({a}*LN(2*X+1)+{b})', points
            yield f'LN({a}*LN(2*X+1)+5+{b})', points
            yield f'EXP({a}*X)*LN(4+{b}*X)', points
            yield f'X^2*SIN({a}*X^4+{b})', points
            yield f'EXP({a}*X^2+{b})', points

if __name__ == '__main__':
    for b, r in [('.55', 1), ('2.1', -2)]:
        z, a = -mp.exp(2*mp.j*mp.mpf(b)), r/(2*mp.j)
        assert abs(phi(z,1,a)-mp.lerchphi(z,1,a)) < mp.mpf('1e-48')
    tested, samples, seen = set(), 0, set()
    for expr, points in cases():
        assert expr not in tested, expr
        tested.add(expr)
        primitive = ''.join(run(expr)).split('I=')[-1]
        samples += verify(expr, primitive, points)
        seen.update(name for name in functions if name+'(' in primitive)
    assert (len(tested), samples) == (465, 1586)
    assert {'EI','SI','CI','PHI','ERF','ERFI','FRESNELS','FRESNELC','HYP1F1'} <= seen
    # Do not treat a variable derivative as a constant slope, or a failed
    # change of variable as a solution for the original integral.
    for expr in ['TAN(LN(X^2+1))', 'LN(LN(X^2+1))', 'EXP(X)*TAN(X^2)',
                 'EXP(1/X)*LN(X)', 'EXP(X^2)*TAN(X)', 'COS(EXP(X^2))',
                 'X^2*SIN(3/X^2)', 'SIN(X^2)+EXP(SIN(X))']:
        assert 'I=C+SUM(N=0..INF,FN*T^(N+1)/(N+1))LOCAL' in ''.join(run(expr)), expr
    print(len(tested), 'integrals with', samples, 'real derivative checks including both sides of tangent poles')
