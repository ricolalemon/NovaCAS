"""User-entered inverse, hyperbolic and special functions. Differentiate
the printed formulas via a separate arbitrary precision implementation."""
import re,mpmath as mp
from itertools import product
from machine import run,check_bank
from kernelcheck import verify,formula,functions,symbols
mp.mp.dps=66
functions.update(W=mp.lambertw,ASINH=mp.asinh,ACOSH=mp.acosh,ATANH=mp.atanh,
                 SINH=mp.sinh,COSH=mp.cosh,TANH=mp.tanh)
regular=['-0.21','0.19','0.41','0.67']
tests=0
prims=0
bad=[]
def check(s,points=regular,primitive=True):
    global tests,prims
    text=''.join(run(s))
    try:
        y,d,i=re.match(r'^Y=(.+?)X=.*?D=(.+?)I=(.+)$',text).groups()
        f,g,der=formula(s),formula(y),formula(d)
        for x in map(mp.mpf,points):
            assert abs(f(x)-g(x))<mp.mpf('1e-38')*(1+abs(f(x)))
            want=mp.diff(f,x)
            got=der(x)
            assert abs(got-want)<mp.mpf('1e-38')*(1+abs(want)),(got,want)
        tests+=1
        if primitive:
            verify(s,i,points)
            prims+=1
    except Exception as e:
        print('BAD',s,text[:100],str(e)[:75])
        bad.append(s)
for fn in ['ASIN','ACOS','ATAN','SINH','COSH','TANH','ASINH','ACOSH','ATANH','ABS','W','ERF','ERFI','EI',
           'SI','CI','FRESNELS','FRESNELC','SIGN','LI2']:
    for a,b in [(1,0),(-2,1),(3,-1),(2,2),(-1,-2)]:
        t=[(mp.mpf(x)+(2 if fn=='ACOSH' else 0)-b)/a for x in regular if fn!='CI' or mp.mpf(x)>0]
        check(f'{fn}({a}*X{b:+})',t)
    check(f'{fn}(SIN(X)+{2 if fn=="ACOSH" else 0})',['0.1','0.3','0.6'],False)
for fn in ['ASIN','ACOS','ATAN','TANH','ABS','W','ERF','ERFI','SI','EI']:
    for m in (1,2,-2):
        t=['.19','.27','.31']
        for f in [f'2*X*{fn}({m}*X^2)', f'{fn}({m}*X^2)*X*3',f'X*{fn}({m}*X^2)/2']:
            check(f,t)
for s in ['ASIN(X)+ACOS(X)','CL2(X)','LN(ABS(X))','ATAN(2*X)-ERF(2*X)','PI*X^3','X/PI',
          'SQRT(PI)*ERF(X)/2','W(X)+X^2','PI/2','2*SINH(X)-COSH(X)','CI(ABS(X))']:
    check(s,regular,not s.startswith(('CL2','CI(')))
for s in ['ACOS(SIN(X))','SIN(PI*X)+EXP(ASIN(X))','ASINH(ERF(X))','W(EXP(X))','ERF(ERFI(X))',
          'X^ATAN(X)','X*LN(ABS(X))-X','TANH(X)^2+1/COSH(X)^2','COS(PI*X^2/2)','W(X)/X']:
    check(s,['0.19','0.22','0.36'],False)
for s,a in [('ASIN(X)','0'),('ACOS(X)','1'),('ATAN(2X-1)','1/2'),('W(X-2)','2'),
            ('COSH(X)','NONE'),('ACOSH(2X+1)','0'),('ERF(-X)','0')]:
    assert 'X='+a in run(s),(s,run(s))
assert run('A*SIN(X)')[0]=='F=A*SIN(X)'
assert run('ASIN(X)')[0]=='Y=ASIN(X)'
assert run('ATAN(AX+Y)')==['F=ATAN(A*X+Y)','DX=A/(1+(A*X+Y)^2)','DY=1/(1+(A*X+Y)^2)','DA=X/(1+(A*X+Y)^2)']
print(tests,'functions and derivatives,',prims,'primitives and',len(bad),'failures')
assert not bad,bad[:5]
for name in ('XPARSE','XCALC'):check_bank(name,'W(X)')
