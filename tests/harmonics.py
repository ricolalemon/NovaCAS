"""Exercise the reduced and printed Z80 integral, including mixed
negative powers. No table of primitives or calculator differentiation
is used in this oracle."""
from itertools import product
from math import comb
from fractions import Fraction
from machine import run,check_bank
from kernelcheck import verify,formula
import mpmath as mp
seen=set()
failures=[]
samples=0
def test(expr):
    global samples
    if expr in seen:return
    seen.add(expr)
    prim=''.join(run(expr)).split('I=')[-1]
    try:
        samples+=verify(expr,prim,('-1.13','-0.41','0.34','1.9'))
    except Exception as e:
        failures.append((expr,prim,str(e)))
        print('BAD',expr,prim[:86],str(e)[-95:])
def pw(f,n):
    if n==1:return f
    if n<0:return f+'^('+str(n)+')'
    return f+'^'+str(n)
for n in [*range(-8,0),*range(1,11)]:
    for fn in ('SIN','COS','TAN'):
        for arg in ('X','-2*X+1','X/2-1'):
            test(pw(fn+'('+arg+')',n))
        if n>0:test('1/'+pw(fn+'(X)',n))
for a,b in product(range(-5,7),repeat=2):
    if a*b==0:continue
    test(pw('SIN(X)',a)+'*'+pw('COS(X)',b))
    if b<0:
        test(pw('SIN(X)',a)+'/'+pw('COS(X)',-b))
    if a>0 and b>0:
        test('1/('+pw('SIN(X)',a)+'*'+pw('COS(X)',b)+')')
        test(pw('COS(2*X-1)',b)+'*'+pw('SIN(2*X-1)',a))
for f,g in product(('COS','SIN'),repeat=2):
    for m,n in product((-3,-1,1,2,3),repeat=2):
        test(f'{f}({m}*X-1)*{g}({n}*X+2)')
        test(f'{f}({m}*X)*{g}({n}*X)')
for a,b in product((1,2,3,4),('SIN','COS','EXP')):
    for u in ('-2*X+1','X/2','-X'):
        test(f'X^{a}*{b}({u})')
for expr in ('3*COS(X)^4','2*SIN(X)^5+COS(X)^4','SIN(X)^6-COS(X)^6','1/(SIN(X)*COS(X))',
             'INV(TAN(X))','SIN(X)^(-2)/COS(X)^(-4)','2*SIN(X)/COS(X)^3',
             'SIN(X/2+3)*COS(3*X/4-2)','SIN(2*X)^3*TAN(2*X)^2','SIN(X)^8*COS(X)^8'):
    test(expr)
print(len(seen),'integrals',samples,'derivative comparisons,',len(failures),'failures')
assert not failures,failures[:1]
for n in range(1,7):
    for f in ('SIN','COS'):
        s=f'::{f}(X)^{2*n}:0:PI'
        result=''.join(run(s)).split('INT=')[-1]
        expected=mp.pi*comb(2*n,n)/4**n
        assert abs(formula(result)(0)-expected)<mp.mpf('1e-43'),(s,result)
for expr in ('SIN(X^2)^3','COS(EXP(X))^5','SIN(X^2)*COS(X+1)','SIN(X)^(-1/2)*COS(2*X)'):
    text=''.join(run(expr)).split('I=')[-1]
    assert 'LOCAL' in text or 'UNSOLVED' in text,(expr,text)
check_bank('TRIG','COS(X)^4')
print('Wallis integrals and rejected nonlinear phases passed')
