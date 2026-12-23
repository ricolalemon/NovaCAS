"""Run the packaged program, including key entry for the five challenges.

The host only verifies results. Exact polynomial tests distinguish a
constructive solution from an obstruction. The series checks sum the
displayed moments independently of the calculator's derivative operation.
"""
from itertools import product
import mpmath as mp
import sympy as sp
from sympy.integrals.risch import NonElementaryIntegral, risch_integrate
from machine import run
from symbolic96 import output, formula, compile_math
from wave97 import replay

X = sp.Symbol('X')
OBSTRUCTION = 'NO ELEMENTARY PRIMITIVE'
CONDITIONAL = 'CONDITIONAL CONVERGENCE'
CHALLENGE = """
INT(SIN(LN(TAN(X)))/(SIN(X)*COS(X)):0:PI/2)
INT(SIN(LN(TAN(X))^3)/(SIN(X)*COS(X)):0:PI/2)
INT(SIN(LN(SIN(LN(SIN(X))))))
INT(EXP(SIN(X))*COS(LN(SIN(X))))
INT(SIN(A*LN(TAN(X)))/(SIN(X)*COS(X))^B:0:PI/2)
INT((X^4-3*X^2+6)/(X^2+1)^3*EXP(X^2))
INT((2*X^4-X^2+1)/(1+X^2)^3*EXP(X^2))
""".strip().splitlines()


def expr(v):
    return str(v).replace('**','^').replace(' ','')


def check_exact(src, g, weight):
    F = sp.sympify(formula(src, 'I'), locals={'EXP':sp.exp, 'X':X})
    assert sp.cancel(sp.diff(F, X)/sp.exp(g) - weight) == 0, (src,F)


def rational_tests():
    # Construct derivatives of U*exp(G)/D^s. Perturb only P so that
    # the poles, degree, exponential and leading coefficient stay fixed.
    count = 0
    for g,d,u,s in product((X**2,X**3,2*X**2,X**2+X),
                           (1+X,1+X**2,2+X**2), (1,X,X**2-1), (1,2)):
        p = sp.expand(d*sp.diff(u,X) + (sp.diff(g,X)*d - s*sp.diff(d,X))*u)
        def command(a):
            return f'INT(({expr(a)})*EXP({expr(g)})/({expr(d)})^{s+1})'
        check_exact(command(p), g, p/d**(s+1))
        other = (p+1)*sp.exp(g)/d**(s+1)
        _, tail = risch_integrate(other, X, separate_integral=True)
        assert isinstance(tail, NonElementaryIntegral), other
        got = output(command(p+1))
        assert got.startswith(OBSTRUCTION+'I=') and 'SUM(' in got, (other,got)
        count += 1
    weight = (2*X**4-X**2+1)/(1+X**2)**3
    check_exact(CHALLENGE[6], X**2, weight)
    check_exact('INT((2*X^4-X^2+1)/(X^6+3*X^4+3*X^2+1)*EXP(X^2))',X**2,weight)
    for f in ['EXP(A*X^2)/(X+1)', 'EXP(X^2)/(X^2+A)', 'EXP(X^2)/(X+1)^13',
              'EXP(X^2)/(X^2+1)^(3/2)', 'EXP(X^2)*SIN(X)/(X+1)']:
        assert OBSTRUCTION not in output('INT('+f+')'), f
    assert 'EI(' in output('INT(EXP(X)/(X+1))')
    print('Risch pairs verified by differentiation and independent decision', count, flush=True)


def oscillation_tests():
    cases = {
        CHALLENGE[0]: 'INT=DIVERGES',
        CHALLENGE[1]: 'INT=0'+CONDITIONAL,
        CHALLENGE[4]: 'INT=0 IF A=0 OR B<1DIVERGES OTHERWISE',
        CHALLENGE[4].replace('TAN(X))','TAN(X))^3'): 'INT=0 IF A=0 OR B<=1DIVERGES OTHERWISE',
        CHALLENGE[4].replace('A*','0*'): 'INT=0',
        CHALLENGE[4].replace('A*','2*'): 'INT=0 IF B<1DIVERGES OTHERWISE',
        CHALLENGE[4].replace('^B',''): 'INT=0 IF A=0DIVERGES OTHERWISE',
        CHALLENGE[0].replace('0:PI/2','PI/2:0'): 'INT=DIVERGES',
        CHALLENGE[0].replace('SIN(X)*COS(X)','TAN(X)*COS(X)^2'): 'INT=DIVERGES',
        CHALLENGE[0].replace('0:PI/2','0:PI'): 'CHECK INTERVAL',
        CHALLENGE[0].replace('0:PI/2','0:PI/4'): 'CHECK INTERVAL',
        CHALLENGE[0].replace('0:PI/2','(-PI/2):0'): 'CHECK INTERVAL',
        'INT(SIN(LN(TAN(2*X))^5)/(SIN(2*X)*COS(2*X)):0:PI/4)': 'INT=0'+CONDITIONAL,
        'INT(SIN(X^3):0:INF)': 'INT=GAMMA(1/3)/6'+CONDITIONAL,
        'INT(SIN(X^3):-INF:0)': 'INT=-GAMMA(1/3)/6'+CONDITIONAL,
        'INT(SIN(X^3):INF:0)': 'INT=-GAMMA(1/3)/6'+CONDITIONAL,
        'INT(SIN(X^3):-INF:INF)': 'INT=0'+CONDITIONAL,
        'INT(SIN(X):-INF:INF)': 'INT=DIVERGES',
        'INT(COS(2*X^4+1):-INF:INF)': 'INT=GAMMA(1/4)*COS(PI/8+1)/(2*2^(1/4))'+CONDITIONAL,
        'INT(SIN(LN(TAN(X))^4)/(SIN(X)*COS(X)):0:PI/2)': 'INT=GAMMA(1/4)*SIN(PI/8)/2'+CONDITIONAL,
    }
    for p in ('(SIN(X)*COS(X))^(1/2)', 'SIN(X)^(1/2)/COS(X)^(1/2)'):
        cases['INT(SIN(2*LN(TAN(X)))/'+p+':0:PI/2)'] = 'INT=0'
    for cmd,expected in cases.items():
        got = output(cmd)
        assert got == expected, (cmd,got)
    print('Endpoint, orientation and domain checks',len(cases))


def bounded_error(label, estimate, direct):
    err = abs(estimate-direct)
    print(label,mp.nstr(estimate,18),'error',mp.nstr(err,4),flush=True)
    assert err < mp.mpf('1e-30'), (estimate,direct,err)


def derivative_check(cmd, a, b):
    f = compile_math(cmd[4:-1])
    back = compile_math(formula('DER('+cmd+')','D'))
    for value in (a,(a+b)/2,b):
        assert abs(f(value)-back(value)) < mp.mpf('1e-40'), cmd
    return mp.quad(f,[a,b])


def nested_tests():
    # Sum over K first. On both chosen intervals the complementary
    # trigonometric function stays close to zero, so 22 terms suffice.
    for cmd,lo,hi,freq,shift,b,d,cosine in [
            (CHALLENGE[2],'.008','.0095',1,0,1,0,False),
            ('INT(SIN(2*LN(COS(3*LN(SIN(X))+1))+2))','.789','.814',3,1,2,2,True)]:
        text = output(cmd)
        assert 'J0(T)=2^(i*T)*(BINC(Z:P:P)-BINC(Z0:P:P))' in text
        assert 'J1(T)=SUM(N=0..INF,BIN(i*T/2:N)*(-1/4)^N*SUM(K=-N..N,BIN(2*N:N+K)*' in text
        if cosine:
            assert 'IM(EXP(i*2)*J1(2))' in text and '(-1)^K*EXP(i*2*K*1)*J0(2*K*3)' in text
        else:
            assert 'IM(J1(1))' in text and '*J0(2*K)))' in text
            assert 'WHERE SIN(X)>0WHERE SIN(LN(SIN(X)))>0' in text
        a, z = mp.mpf(lo), mp.mpf(hi)
        start, end = (1-mp.cos(a))/2, (1-mp.cos(z))/2
        moments = {}
        for k in range(-21,22):
            t = 2*k*freq
            p = (1+mp.j*t)/2
            base = 2**(mp.j*t)*mp.betainc(p,p,start,end)
            moments[k] = (-1 if cosine and k%2 else 1)*mp.exp(2*mp.j*k*shift)*base
        v = mp.mpc(0)
        for n in range(22):
            inner = mp.fsum(mp.binomial(2*n,n+k)*moments[k] for k in range(-n,n+1))
            v += mp.binomial(mp.j*b/2,n)*mp.mpf('-.25')**n*inner
        bounded_error(cmd,mp.im(mp.exp(mp.j*d)*v),derivative_check(cmd,a,z))
    deep = output('INT(COS(LN(COS(LN(COS(LN(COS(X))))))))')
    assert 'RE(J2(1))' in deep and 'J2(T)=SUM(' in deep and '*J1(2*K)' in deep
    chain = output('INT(X*COS(2*LN(COS(3*LN(SIN(X^2))+1))+2))')
    assert 'J1(2))/2+C' in chain and 'Z=(1-COS(X^2))/2' in chain


def product_tests():
    for cmd,lo,hi,trig,m,c,q,b,d,part in [
            (CHALLENGE[3],'.4','2.4','SIN',0,1,1,1,0,mp.re),
            ('INT(EXP(-3*COS(X)^2)*SIN(2*LN(COS(X))+3))','-.5','.8','COS',0,-3,2,2,3,mp.im),
            ('INT(SIN(X)^2*EXP(SIN(X))*COS(LN(SIN(X))))','.2','2','SIN',2,1,1,1,0,mp.re)]:
        text = output(cmd)
        assert 'BINC(Z:PN:PN)/N!' in text
        if trig=='SIN':
            assert '2^N*BINC(' in text and f'PN=({m+1}+i)/2+N/2' in text
            assert ('2^2*EXP(i*LN(2))' if m else 'RE(EXP(i*LN(2))') in text
            z = lambda x:(1-mp.cos(x))/2
        else:
            assert 'PN=(1+i*2)/2+N*2/2' in text and '((-3)*2^2)^N' in text
            assert 'Z=(1+SIN(X))/2' in text and 'IM(EXP(i*(2*LN(2)+3))' in text
            z = lambda x:(1+mp.sin(x))/2
        a,h = mp.mpf(lo), mp.mpf(hi)
        v = mp.mpc(0)
        for n in range(65):
            p = (1+m+mp.j*b+q*n)/2
            v += (c*2**q)**n*mp.betainc(p,p,z(a),z(h))/mp.factorial(n)
        estimate = part(2**m*mp.exp(mp.j*(d+b*mp.log(2)))*v)
        bounded_error(cmd,estimate,derivative_check(cmd,a,h))


def obstruction_tests():
    # The moment formula must continue through |x|=1. The second case
    # also checks an odd exponent, a negative base and a scaled pole.
    for cmd,poly,b,m,c,s in [
            (CHALLENGE[5],{0:6,2:-3,4:1},1,2,1,3),
            ('INT(EXP(-2*X^3)/(1+2*X^2)^2)',{0:1},-2,3,2,2)]:
        text = output(cmd)
        assert text.startswith(OBSTRUCTION+'I=SUM(N=0..INF,')
        assert f'L={m}*N+J+1,R=L/2' in text
        assert ('HYP2F1(3:R:1+R:-X^2)' if c==1 else '(-2)^N*SUM(J=0..0,PJ*X^L*HYP2F1(2:R:1+R:-2*X^2)') in text
        if c==1:
            assert 'PJ=COEF OF X^J IN-3*X^2+X^4+6' in text
            _, tail = risch_integrate((X**4-3*X**2+6)*sp.exp(X**2)/(1+X**2)**3,X,separate_integral=True)
            assert isinstance(tail,NonElementaryIntegral)
        f = compile_math(cmd[4:-1])
        for x in map(mp.mpf,('-1.2','1.2')):
            v = mp.mpf(0)
            for n in range(62):
                for j,pj in poly.items():
                    L = m*n+j+1
                    r = mp.mpf(L)/2
                    v += b**n*pj*x**L*mp.hyp2f1(s,r,1+r,-c*x*x)/(L*mp.factorial(n))
            bounded_error(cmd+' at '+str(x), v, mp.quad(f,[0,x]))
    # The local fallback gives coefficients of U in Q*U' + H*U=P.
    cmd = 'INT((X^2-2*X+1)*EXP(X^2+X)/(1+X^2)^2)'
    text = output(cmd)
    assert text.startswith(OBSTRUCTION+'I=EXP(X^2+X)*SUM(N=0..INF,UN*T^N)+C')
    assert 'P=X^2-2*X+1Q=(X^2+1)^2H=Q*(2*X+1)' in text
    assert 'U(N+1)=(PN-SUM(K=0..N,HK*UJ)-SUM(K=1..N,QK*(J+1)*U(J+1)))/((N+1)*Q0)' in text
    p,q,h = [1,-2,1], [1,0,2,0,1], [1,2,2,4,1,2]
    u = [mp.mpf(0)]
    for n in range(48):
        rhs = p[n] if n < len(p) else 0
        rhs -= mp.fsum(h[k]*u[n-k] for k in range(min(n+1,len(h))))
        rhs -= mp.fsum(q[k]*(n-k+1)*u[n-k+1] for k in range(1,min(n+1,len(q))))
        u.append(rhs/((n+1)*q[0]))
    x = mp.mpf('.15')
    bounded_error(cmd,mp.exp(x*x+x)*mp.polyval(u[::-1],x),mp.quad(compile_math(cmd[4:-1]),[0,x]))


if __name__=='__main__':
    with mp.workdps(50):
        oscillation_tests()
        nested_tests()
        product_tests()
        obstruction_tests()
        rational_tests()
        replay([dict(src=cmd,rows=run(cmd)) for cmd in CHALLENGE])
        print('Keypad replays',len(CHALLENGE))
