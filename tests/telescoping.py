"""Independent identities for rational sums, finite products and limits."""
from sequences import *
import mpmath as mp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations,implicit_multiplication_application,convert_xor
mp.mp.dps=55
def value(s):
    rows=run(s)
    r=''.join(rows)
    assert r.startswith('Y='),(s,rows)
    return r[2:].split('IF ')[0]
def mathval(s):
    return parse_expr(s.replace('PI','pi').replace('LN','log').replace('ZETA','zeta').replace('H(','harmonic('),
        local_dict={'A':A,'Y':Y,'X':X,'pi':sy.pi,'log':sy.log,'zeta':sy.zeta,'harmonic':sy.harmonic},
        transformations=standard_transformations+(implicit_multiplication_application,convert_xor))
def match(s,want):
    v=mathval(value(s))
    assert sy.simplify(v-want)==0,(s,run(s),want)
def finite():
    n=0
    for a in range(4):
        for b in range(a+1,a+5):
            for k in range(1,4):
                p=f'1/(X+{a})^{k}-1/(X+{b})^{k}'
                s=f'SUM({p}:1:A)'
                v=mathval(value(s))
                for t in (0,1,5,14):
                    assert sy.simplify(v.subs(A,t)-sum(poly(p).subs(X,u) for u in range(1,t+1)))==0,(s,v,t)
                    n+=1
                s=f'PROD(((X+{a})/(X+{b}))^{k}:1:A)'
                v=mathval(value(s))
                for t in (0,1,5,14):
                    want=math.prod(Q(a+u,b+u)**k for u in range(1,t+1))
                    assert sy.simplify(v.subs(A,t)-want)==0,(s,v,t,want)
                    n+=1
    for op,f in [('SUM','1/X'),('SUM','1/(X+2)^2'),('SUM','3/X-2/(X+1)'),
                 ('PROD','X'),('PROD','1/X'),('PROD','2X'),('PROD','(X+1)^2'),('PROD','1+1/X')]:
        for lo in (1,2,3):
            s=f'{op}({f}:{lo}:A)'
            v=mathval(value(s))
            for t in (lo-1,lo,8,12):
                w=(math.prod if op=='PROD' else sum)(poly(f).subs(X,j) for j in range(lo,t+1))
                assert sy.simplify(v.subs(A,t)-w)==0,(s,v,t,w)
                n+=1
    print(n,'symbolic upper limits checked by exact substitution, including empty ranges')
def infinite():
    n=0
    for i in range(1,8):
        for j in range(1,8):
            if i==j:continue
            s=f'SUM(1/((X+{i})*(X+{j})):1:INF)'
            a,b=sorted([i,j])
            match(s,sum(sy.Rational(1,x) for x in range(a+1,b+1))/(b-a))
            n+=1
    for k in range(2,9):
        for i in range(0,3):
            if i>0 and k>=6:continue
            match(f'SUM(1/(X+{i})^{k}:1:INF)',sy.zeta(k)-sy.harmonic(i,k))
            match(f'SUM(1/(2X-1)^{k}:{i+1}:INF)',(1-sy.Rational(1,2**k))*sy.zeta(k)-sum(sy.Rational(1,(2*j-1)**k) for j in range(1,i+1)))
            n+=2
    for i in range(1,7):
        for j in range(i+1,i+4):
            match(f'PROD((X^2-{i*i})/X^2:{j}:INF)',sy.factorial(j-1)**2/(sy.factorial(j-1-i)*sy.factorial(j-1+i)))
            n+=1
    for i in range(1,6):
        for inv in (0,1):
            p,q='(4X^2)','(4X^2-1)'
            if inv:p,q=q,p
            w=sy.pi/2/math.prod(sy.Rational(4*j*j,4*j*j-1) for j in range(1,i))
            match(f'PROD({p}/{q}:{i}:INF)',1/w if inv else w)
            n+=1
    for s,w in [('SUM(1/(X*(X+1)*(X+2)):1:INF)',sy.Rational(1,4)),('SUM(1/(X^2*(X+1)^2):1:INF)',sy.pi**2/3-3),
                ('SUM(1/(X*(2X+1)):1:INF)',2-2*sy.log(2)),('SUM(1/((2X-1)*(2X+1)):1:INF)',sy.Rational(1,2)),
                ('SUM(1/(X*(X+3)):A:INF)',(1/A+1/(A+1)+1/(A+2))/3),('SUM(1/X^2:A:INF)',sy.pi**2/6-sy.harmonic(A-1,2)),
                ('SUM(1/(X*(X+1)):Y:A)',1/Y-1/(A+1)),('PROD(X/(X+1):1:INF)',0)]:
        match(s,w)
        n+=1
    print(n,'exact infinite sums, product limits and parameter identities')
def edges():
    n=0
    for k in range(2,10):
        for lo in (10,21,37):
            match(f'SUM(1/X^{k}:{lo}:INF)',sy.zeta(k)-sy.harmonic(lo-1,k))
            n+=1
        for lo in (-11,12,21):
            q=abs(lo-1)
            tail=(1-sy.Rational(1,2**k))*sy.zeta(k)
            part=sy.harmonic(2*q,k)-sy.harmonic(q,k)/2**k
            match(f'SUM(1/(2X-1)^{k}:{lo}:INF)',tail+((-1)**k if lo<0 else -1)*part)
            n+=1
    for k in range(1,5):
        match(f'SUM(1/X^{k}:-600:-10)',(-1)**k*(sy.harmonic(600,k)-sy.harmonic(9,k)))
        odd=lambda m: sy.harmonic(2*m,k)-sy.harmonic(m,k)/2**k
        match(f'SUM(1/(2X-1)^{k}:-500:100)',(-1)**k*odd(501)+odd(100))
        n+=2
    for h in range(-14,-8):
        match(f'PROD(X:-600:{h})',math.prod(range(-600,h+1)))
        n+=1
    assert run('PROD(0:1:A)')==['Y=0','IF A>=1']
    assert run('PROD(X:0:A)')==['Y=0','IF A>=0']
    assert run('PROD(0:1000:-1)')==['UNDEFINED']
    assert run('PROD(2X:1:A)')==['Y=2^A*A!','IF A>=0']
    print(n,'shifted tails, negative and half-integer lattices plus zero guards')
def guards():
    for s in ('SUM(1/(X^2-1):1:INF)','SUM((X^2-1)/(X-1):1:INF)','SUM(1/(X*(X+1)):600:-10)',
             'PROD(X/(X-3):1000:-10)','PROD(X/(X-3):1:INF)','SUM(1/(X-300):500:0)'):
        assert run(s)==['UNDEFINED'],(s,run(s))
    for s in ('SUM(1/X:1:INF)','SUM(1/X+1/X^2:1:INF)','PROD((X+1)/X:1:INF)'):
        assert run(s)==['Y=DIVERGES'],(s,run(s))
    assert run('SUM(1/(X*(X+1)):Y:A)')[-2:]==['IF Y>0','IF A>=Y-1']
    assert run('SUM(1/X:A:INF)')[-1]=='IF A>0'
    for bank in ('RPSEQ','TELESCOPE','RPFACTOR'):
        check_bank(bank,'SUM(1/(X*(X+1)):1:INF)')
    print('Singular and divergent cases, conditional replies and nine damaged modules passed')
if __name__=='__main__':
    finite()
    infinite()
    edges()
    guards()
