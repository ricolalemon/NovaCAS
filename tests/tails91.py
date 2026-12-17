"""Independent probes of improper real integrals produced by the Z80.
The generator never supplies an antiderivative or values to the device.
mpmath integrates the input on each of the two half-lines separately.
"""
from collections import Counter
from machine import run
from nova9_math import parse, numeric, X, A, B, T, Y, N, Z, U, sp, mp
import re,itertools
counts=Counter()
mp.mp.dps=40
def close(x,y,eps='1e-24'):
    return mp.isfinite(x) and mp.isfinite(y) and abs(x-y)<=mp.mpf(eps)*(1+abs(x))
def family():
    for n in range(7):
        p=['','X*'][n] if n<=1 else 'X^%d*'%n
        yield p+'EXP(-A*X)', '0','INF','A>0'
    for n in range(11):
        p=['','X*'][n] if n<=1 else 'X^%d*'%n
        yield p+'EXP(-A*X^2)', '0','INF','A>0'
    for n in range(1,5):
        yield 'X^%d*EXP(-A*X^2+B*X)'%n,'-INF','INF','A>0'
    for k in ('SIN','COS'):
        for sign in ('','-'):
            yield 'EXP(-A*X)*'+k+'('+sign+'B*X)','0','INF','A>0'
    for exp,lo,hi in itertools.product(('-A*X^2','-A*X^2+B*X','-A*X^2-B*X+1'),('0','B','-INF'),('INF',)):
        if exp=='-A*X^2' and lo=='0':exp='-A*X^2-B*X'
        yield 'EXP('+exp+')',lo,hi,'A>0'
    for n in range(1,5):
        p='1/(X^2+A)'+('^%d'%n if n>1 else '')
        yield p,'0','INF','A>0'
    for g in ('X+A','X^2+A*B','A*X^2+B'):
        yield '1/('+g+')^2','0','INF','A'
    for args in [
        ('EXP(A*X)','-INF','B','A>0'),
        ('EXP(-A*X^2)','INF','-INF','A>0'),
        ('EXP(-A*X)/X','1','INF','A>0'),
        ('X^(-A)','B','INF','-A+1<0'),
        ('X^(-2*A)','1','INF','<0'),
        ('A^(-X)','0','INF','A-1>0'),
        ('EXP(-A*X^2)','-INF','B','A>0'),
        ('1/(X+A)^3','B','INF','>0'),
        ('1/(X-A)^2','-INF','0','A>0'),
        ('(X+1)*EXP(-A*X)','B','INF','A>0'),
        ('B*X^2*EXP(-A*X^2)','0','INF','A>0')]:
        yield args

def value(v,ctx):
    if v=='INF':return mp.inf
    if v=='-INF':return -mp.inf
    return numeric(parse(v))(*ctx)
def ff(expr,lo,hi,dummy='',replace=None):
    cmd='INT('+expr+':'+dummy+lo+':'+hi+')'
    rows=run(cmd)
    text=''.join(rows)
    assert text.startswith('INT=') and 'F=' in text,(cmd,rows)
    val,rem=text[4:].split('F=',1)
    prim,*cond=rem.split('WHERE ')
    if replace:
        expr=expr.replace(*replace)
        prim=prim.replace(*replace)
    return cmd,parse(val),parse(prim),' '.join(cond)

def check(expr,lo,hi,need):
    cmd,val,prim,guards=ff(expr,lo,hi)
    assert need in guards,(cmd,guards)
    f=numeric(parse(expr));g=numeric(val);F=numeric(prim)
    assert X not in val.free_symbols,(cmd,val)
    for a,b in [(mp.mpf(7)/3,mp.mpf(5)/4),(mp.mpf(4),mp.mpf(2)/3)]:
        ctx=(mp.mpf(9)/4,mp.mpf(1),a,b,0,0,0,0)
        left,right=(value(z,ctx) for z in (lo,hi))
        rng=[left,right]
        if left*right<0:rng.insert(1,mp.mpf(0))
        integral=mp.quad(lambda t:f(t,*ctx[1:]),rng)
        result=g(*ctx)
        assert close(integral,result),(cmd,val,integral,result)
        x=mp.mpf(-3)/2 if hi=='0' else ctx[0]
        der=mp.diff(lambda t:F(t,*ctx[1:]),x)
        assert close(der,f(x,*ctx[1:])),(cmd,prim,der,f(x,*ctx[1:]))
        counts['quadrature and derivative probes']+=1
    counts['parameter integrals']+=1

def kernels():
    from nova9_math import check_numeric,field
    # Nonconstant phases and an independent linear shift: only g'/g
    # enters the integrand, no special token for a power or a shift.
    for n in range(2,9):
        for fun in ('SIN','COS','EXP'):
            for phase,ratio in [('A*X^%d'%n,'1/X'),('A*X^%d+B'%n,'X^%d/(A*X^%d+B)'%(n-1,n))]:
                expr=fun+'('+phase+')*'+ratio
                if ratio=='1/X':expr=fun+'('+phase+')/X'
                rows=run('INT('+expr+')')
                v=field(rows,'I')
                assert {'SIN':'SI(','COS':'CI(','EXP':'EI('}[fun] in v,(expr,v)
                check_numeric(expr,v)
                counts['logarithmic derivative primitives']+=1
        for sign in (1,-1):
            expr='SIN('+('' if sign>0 else '-')+'A*X^%d)/X'%n
            cmd,val,prim,cond=ff(expr,'0','INF')
            assert 'A<>0' in cond or 'A>0' in cond,(cmd,cond)
            assert sp.simplify(val-sign*sp.sign(A)*sp.pi/(2*n))==0,(cmd,val)
            counts['Dirichlet ray identities']+=1
        cmd,val,_,_=ff('SIN(X^%d)/X'%n,'-INF','INF')
        assert sp.simplify(val-(sp.pi/n if n%2 else 0))==0,(cmd,val)
        counts['Dirichlet ray identities']+=1
    for n in range(1,6):
        f='X^%d*EXP(A*X^2+B*X)'%n
        out=run('INT('+f+')')
        assert 'WHERE A>0' in ''.join(out) and 'ERFI(' in ''.join(out),(f,out)
        check_numeric(f,field(out,'I'))
        counts['shifted Gaussian primitives']+=1

def fixed():
    cases={
      'WITH(INT(1/(X-A)^2:B:INF):GT(A:B))':'CHECK INTERVAL',
      'WITH(INT(1/(X-A)^2:B:INF):LT(A:B))':'INT=1/(-A+B)F=-1/(X-A)IF A-B<0',
      'WITH(INT(X^(-A):1:INF):LT(A:1))':'CHECK INTERVAL',
      'WITH(INT(EXP(-A*X^2):-INF:INF):LT(A:0))':'CHECK INTERVAL',
      'WITH(INT(EXP(-A*X^2):-INF:INF):GT(A:0))':'INT=SQRT(PI)/SQRT(A)F=SQRT(PI)*ERF(X*SQRT(A))/(2*SQRT(A))IF A>0',
      'WITH(1:GT(X:2):GT(2:X))':'FALSE ASSUMPTION',
      'WITH(SIMP(SQRT((X-1)^2)):GT(1:X))':'Y=-X+1IF -X+1>0',
      'INT(2*X*SIN(X^2-1)/(X^2-1):0:2)':'INT=SI(3)+SI(1)F=SI(X^2-1)',
      'INT(2*X*COS(X^2-1)/(X^2-1):0:2)':'CHECK INTERVAL',
      'INT(EXP(-A*X^2)/X:0:INF)':'CHECK INTERVAL',
      'INT(1/X:-INF:INF)':'INT=DIVERGES',
      'INT(1/(X^2-1):0:INF)':'INT=DIVERGES',
      'INT(1/X^2:-INF:0)':'INT=DIVERGES',
      'INT(SQRT(-X):1:INF)':'INT=OUTSIDE REAL DOMAIN',
      'INT(1/(X^2+A):INF:INF)':'CHECK ENDPOINTS',
      'INT(1/(T^2+A):T:-INF:-INF)':'CHECK ENDPOINTS',
      'INT(X:0:INF+1)':'INF IS AN ENDPOINT',
      'INT(INF:1:2)':'INF IS AN ENDPOINT',
      'SIMP(INF+1)':'INF IS AN ENDPOINT',
      'INT(F(X):-INF:INF)':'NO ANTIDERIVATIVE',
      'AT(INT(1/(X^2+A):0:INF):A:4)':'Y=PI/4',
      'DER(INT(EXP(-A*T):T:0:INF):A)':'D=-1/A^2WHERE A>0',
      'LIM(ERF(X):INF)':'LIM=1',
      'LIM(FRESNELS(X):-INF)':'LIM=-1/2',
      'LIM(SI(X):INF)':'LIM=PI/2',
      'LIM((A*X^2+B)/(Y*X^2+3):INF)':'LIM=A/YWHERE Y<>0',
      'LIM(COS(X)*EXP(-A*X^2):INF)':'LIM=0WHERE A>0',
      'LIM(EXP(-A*X):INF)':'LIM=0WHERE A>0',
      'WITH(LIM(ATAN(A*X+B):INF):LT(A:0))':'LIM=-PI/2IF A<0',
      'LIM(SQRT(-X^2):0)':'AT=0LIM=NO DOMAINLEFT=NO DOMAINRIGHT=NO DOMAIN',
      'LIM(SQRT(X):0)':'AT=0LIM=RIGHT ONLYLEFT=NO DOMAINRIGHT=0',
      'LIM(SQRT(X)*SQRT(-X):0)':'AT=0LIM=NO DOMAINLEFT=NO DOMAINRIGHT=NO DOMAIN',
      'LIM(ACOS(X):1)':'AT=1LIM=LEFT ONLYLEFT=0RIGHT=NO DOMAIN',
    }
    for cmd,want in cases.items():
        got=''.join(run(cmd))
        assert got==want,(cmd,got,want)
        counts['guards, composition and limits']+=1

def main():
    samples=list(family())
    assert len(samples)==len(set(samples))==53
    for args in samples:check(*args)
    kernels()
    fixed()
    print(dict(counts))
if __name__=='__main__':main()
