"""Certify exp(linear/quadratic) times a rational polynomial on the
actual CPU, with derivatives, independent quadrature, and exact moments."""
from kernelcheck import verify, formula
from machine import run,check_bank
import random
import mpmath as mp
from itertools import product
mp.mp.dps=56
seed=random.Random(842005)
primitives=set()
intervals=set()
bad=[]
def test(f):
    if f in primitives:return
    primitives.add(f)
    card=''.join(run(f)).split('I=')[-1]
    try:verify(f,card,('-0.891','0.13','0.326','1.087'))
    except Exception as e:
        print('FAIL dx',f,card[:100],str(e)[-65:])
        bad.append(f)
def check(s,v):
    if s in intervals:return
    intervals.add(s)
    value=''.join(run('::'+s)).split('INT=')[-1]
    try:
        if isinstance(v,str):assert value==v
        else:assert abs(formula(value)(0)-v)<mp.mpf('1e-37')*(1+abs(v)),(s,value,v)
    except Exception as err:
        print('FAIL int',s,value[:100],v)
        bad.append(s)
for n,a in product(range(8),(1,2,3)):
    f=f'X^{n}*EXP(-{a}*X)'
    val=mp.factorial(n)/a**(n+1)
    check(f+':0:INF',val)
    check(f+':INF:0',-val)
    check(f'X^{n}*EXP({a}*X):-INF:0',val*(-1)**n)
    check(f+':-INF:INF','DIVERGES')
    f=f'X^{n}*EXP(-{a}*X^2)'
    check(f'X^{n}*EXP({a}*X^2):-INF:INF','DIVERGES')
    val=mp.gamma(mp.mpf(n+1)/2)/(2*mp.power(a,mp.mpf(n+1)/2))
    check(f+':0:INF',val)
    check(f+':-INF:0',val*(-1)**n)
    check(f+':-INF:INF',val*(1+(-1)**n))
    check(f'X^{n}/EXP({a}*X^2):0:INF',val)
    if n:test(f)
print(len(intervals),'half- and whole-axis convergence checks')
for a,b,c in product((-2,-1,1,2),(-2,-1,0,1,2),(-1,0,1)):
    coeff=[seed.randrange(-3,4) for _ in range(3)]
    p=f'({coeff[0]}*X^2{coeff[1]:+}*X{coeff[2]:+})'
    if not any(coeff):p='(X+2)'
    f=f'{p}*EXP({a}*X^2{b:+}*X{c:+})'
    test(f)
    if a<0:
        # Translate the independent Gaussian integral to its true mean.
        mu=-mp.mpf(b)/(2*a)
        total=mp.sqrt(mp.pi/abs(a))*mp.exp(c-a*mu*mu)
        expect=total*(formula(p)(mu)+coeff[0]/mp.mpf(-2*a))
        check(f+':-INF:INF',expect)
        check(f+':INF:-INF',-expect)
    if c==0:
        check(f+':-1:1',mp.quad(formula(f),[-1,0,1]))
for p,q in product(['(X+1)^3','(3*X^2-2*X+1)/2','(X+1)*(X-3)','X^5','X^2+2*X','X^2-1'],
                   ['-(X-2)^2/2','-X*X+X','3*X^2+X-1','1-X^2','(X+2)^2','-X/2']):
    f=f'({p})*EXP({q})'
    test(f)
    test(f'EXP({q})*({p})')
for s in ['X^2*EXP(-X^2):1:INF','(X^2+X+1)*EXP(-X^2):0:INF','EXP(-X^2+2*X-1):0:INF',
          'X^2*EXP(-X)*EXP(-X^2):0:INF','X^2/EXP(2*X):0:INF']:
    check(s,mp.quad(formula(s.split(':')[0]),[0 if ':0:' in s else 1,mp.inf]))
for s in ['EXP(X^3+X):0:INF','EXP(-X^2)/X:-1:1','EXP(-X^2)/(X-1):0:INF','X^(-1)*EXP(-X):0:INF',
          'X^2*EXP(1/X):-1:2']:
    card=''.join(run('::'+s))
    assert any(m in card for m in ('CHECK INTERVAL','DIVERGES','OUTSIDE REAL DOMAIN','NO CLOSED FORM')),(s,card)
print(len(primitives),'primitives',len(intervals),'integrals',len(bad),'failures')
assert not bad,bad[:3]
check_bank('MOMENTS','X^3*EXP(-X^2)')
