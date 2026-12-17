"""Independent arithmetic and local Taylor expectations on the packaged Z80.
No expressions from this file are used by the calculator build.
"""
from collections import Counter
from fractions import Fraction as Q
from math import factorial
from machine import run
from nova9_ui import Calc,command

checks=Counter()
undef="UNDEFINED IN REALS"

def check(family,s,expected,c=None):
    assert len(s)<=69,s
    got=command(c,s) if c else ''.join(run(s))
    assert got==expected,(s,expected,got)
    checks[family]+=1

def affine(p):
    return 'X' if p==0 else '(X%+d)'%(-p)

def powers():
    # Independently transform the variables before evaluating the reference.
    for x in range(-4,4):
        for y in range(-3,5):
            b,n=x+1,1-y
            z=undef if not b and n<=0 else 'Y='+str(Q(b)**n)
            for bindings in (f'X:{x}:Y:{y}',f'Y:{y}:X:{x}'):
                check('compound powers',f'AT((X+1)^(1-Y):{bindings})',z)
    for root in (-3,-2,-1,0,1,2):
        for n in (-4,-2,-1,1,2,4):
            z=undef if not root and n<0 else 'Y='+str(Q(root)**n)
            check('odd denominators',f'AT(({root**3})^X:X:{n}/3)',z)
    for s,y in [('AT((-3)^X:X:1/2)',undef),('AT(0^X:X:PI)','Y=0'),
                ('AT(0^X:X:-1/2)',undef),('AT(0^X:X:0)',undef),
                ('AT(0^(1/(X-1)):X:1)',undef),('AT((-8)^X:X:2/6)','Y=-2'),
                ('AT(X^Y:X:Y:Y:2)','Y=Y^2'),('SIMP(0^X)','Y=0WHERE X>0'),
                ('AT(SIMP(X^Y):X:-2:Y:3)','Y=-8')]:
        check('scope and domain',s,y)

def smoothness():
    # At h=0, h^m |h| agrees with +/- h^(m+1) on the two sides.
    # Check even the orders ABOVE the failed order, not just the first kink.
    for p in (-3,-1,0,2,4):
        h=affine(p)
        for m in (1,2,3,4):
            for n in range(1,m+3):
                f=f'{h}^{m}*ABS({h})+2*{h}^2-3*{h}'
                expected='Y='+str({1:-3,2:4}.get(n,0)) if n<=m else undef
                check('translated derivatives',f'AT(DER({f}:{n}):X:{p})',expected)
                check('DIFF point',f'DIFF({f}:{n}:{p})',expected)
        for m in (1,2,3,4):
            for n in (1,m,m+1):
                z='Y=0' if n<m else undef
                check('jump products',f'AT(DER({h}^{m}*SIGN({h}):{n}):X:{p})',z)
        for k in (-3,-1,1,2):
            for d in (-1,0,1):
                # derivative of u |u| is 2 |u| u', u=k(X-p).
                f=f'{k}*{h}*ABS({k}*{h})'
                check('scaled',f'AT(DER({f}):X:{p+d})','Y='+str(2*abs(k*d)*k))
    for m in (2,3,4,5):
        for n in range(1,6):
            z='Y='+str(factorial(m) if n==m else 0)
            if m%2 and n>=m:z=undef
            check('contact order',f'AT(DER(ABS(X^{m}):{n}):X:0)',z)
    for s,z in [
        ('DER(X*ABS(X))','D=2*ABS(X)'),('DER(ABS(X)^3)','D=3*X*ABS(X)'),
        ('DER(X^2*SIGN(X))','D=2*ABS(X)'),('DIFF(X*ABS(X))','Y=2*ABS(X)'),
        ('AT(DER(Y*ABS(Y):Y):Y:0)','Y=0'),
        ('AT(DER((X-A)*ABS(X-A)):X:3:A:3)','Y=0'),
        ('AT(DER(ABS(SIN(X))*X):X:0)','Y=0'),
        ('AT(DER(ABS(X)-ABS(-X)):X:0)','Y=0'),
        ('AT(DER(ABS(X*ABS(X))):X:0)','Y=0'),
        ('AT(DER(ABS(X^2-1)*ABS(X-1)):X:1)','Y=0'),
        ('AT(DER(X*ABS(X))+1:X:0)','Y=1'),('AT(SIMP(DER(X*ABS(X))):X:0)','Y=0'),
        ('WITH(DER(X*ABS(X)):EQ(X:0))','D=0IF X=0'),
        ('AT(DER(ABS(X^2-1)):X:1)',undef),('AT(DER(ABS(X)+X*ABS(X)):X:0)',undef),
        ('AT(DER(SIGN(X)^2):X:0)',undef),('AT(DER(X*ABS(X)/X):X:0)',undef),
        ('AT(DER(ABS(A*X)):X:0)','CHECK POINT')]:
        check('branch checks',s,z)

def domains():
    for p in range(-5,6):
        h=affine(p)
        g=h.strip('()')
        expr=h+'^0-1'
        cond=f'WHERE {g}<>0'
        for s in (expr,'SCAN('+expr+')'):
            check('scan',s,'Y=0'+cond+'X=ALL IN DOMAIND=0I=0+C')
        check('simplify','SIMP('+expr+')','Y=0'+cond)
        check('solve','SOLVE('+expr+')','X=ALL IN DOMAIN'+cond)
        for s in ('GE('+h+'^0)','EQ('+h+'^0:1)'):
            check('sets',s,f'X=(-INF,{p})U({p},INF)')
        for x in (p-1,p,p+1):
            check('holes',f'AT({expr}:X:{x})',undef if x==p else 'Y=0')
    for exponent in ('X-X','2*X-X-X','0*X','0/X','2-2','SIN(X)^2+COS(X)^2-1'):
        check('folded zero',f'X^({exponent})-1','Y=0WHERE X<>0X=ALL IN DOMAIND=0I=0+C')
    check('rational','GE(((X-2)/(X-3))^0)','X=(-INF,2)U(2,3)U(3,INF)')
    for x in (1,2,3,4):
        check('rational',f'AT(((X-2)/(X-3))^0:X:{x})',undef if x in (2,3) else 'Y=1')

def stored():
    c=Calc(apd=0)
    for s,z in [('DEF(F:(X-3)^Y)','F(X)=(X-3)^Y'),('AT(F(2):Y:3)','Y=-1'),
                ('DEF(G:X:Y:X^Y)','G(X:Y)=X^Y'),('AT(G(-2:2):Y:3)','Y=4'),
                ('DEF(H:(X-2)*ABS(X-2))','H(X)=(X-2)*ABS(X-2)'),
                ('AT(DER(H(X)):X:2)','Y=0')]:
        check('definitions',s,z,c)
    for x in range(-3,3):
        for y in range(-2,4):
            z=undef if not x and y<=0 else 'Y='+str(Q(x)**y)
            check('function calls',f'AT(G(Y:X):X:{y}:Y:{x})',z,c)

if __name__=='__main__':
    powers()
    smoothness()
    domains()
    stored()
    print('9.5 Beta',sum(checks.values()),dict(checks))
