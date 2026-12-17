"""Endpoint values of the extended function catalogue vs quadrature.
All actual expressions and all symbolic answers come from Z80 bytes."""
import mpmath as mp
from machine import run,check_bank
from itertools import product
import re
mp.mp.dps=52
func={'SIN':mp.sin,'COS':mp.cos,'TAN':mp.tan,'LN':mp.log,'EXP':mp.exp,'SQRT':mp.sqrt,
      'ABS':abs,'INV':lambda t:1/t,'PI':mp.pi,'ERF':mp.erf,'ERFI':mp.erfi,'W':mp.lambertw,
      'ATAN':mp.atan,'ASIN':mp.asin,'ACOS':mp.acos,'SI':mp.si,'EI':mp.ei,'CI':mp.ci,
      'ASINH':mp.asinh,'ACOSH':mp.acosh,'ATANH':mp.atanh,'SINH':mp.sinh,'COSH':mp.cosh,'TANH':mp.tanh,
      'SIGN':mp.sign,'LI2':lambda x:mp.polylog(2,x),'I':mp.j,'i':mp.j,
      'FRESNELS':mp.fresnels,'FRESNELC':mp.fresnelc,'N':mp.mpf}
def value(s,x=0):
    assert re.fullmatch(r'[A-Zi0-9()+*/^.,-]+',s),s
    s=re.sub(r'(?<![A-Z])([0-9]+(?:\.\d+)?)',r'N("\1")',s.replace('^','**'))
    return eval(s,{'__builtins__':{}},dict(func,X=x))
cases=0
bad=[]
def check(s,lo,hi,want=None):
    global cases
    expr=f'::{s}:{lo}:{hi}'
    ans=''.join(run(expr)).split('INT=')[-1]
    try:
        if want is None:want=mp.quad(lambda t:value(s,t),[value(str(lo)),value(str(hi))])
        if isinstance(want,str):assert want==ans
        else:
            got=value(ans)
            assert mp.isfinite(got) and abs(got-want)<mp.mpf('1e-34')*(1+abs(want)),got
        cases+=1
    except Exception as e:
        bad.append((expr,ans,str(want)[:34],str(e)[:60]))
        if len(bad)<=9:print('FAIL',bad[-1])
for name in ['ASIN','ACOS','ATAN','SINH','COSH','TANH','ASINH','ACOSH','ATANH','ERF','ERFI','SI','EI',
             'CI','W','FRESNELS','FRESNELC','LI2','SIGN','ABS']:
    for a in [1,2,-3,4]:
        b=2 if name=='ACOSH' else 1 if name in ('EI','CI') else 0
        s=f'{name}({a}*X{b:+})'
        lo,hi='1/29','1/13'
        if a<0:lo,hi=hi,lo
        if name=='W' and a<0:b=1
        check(s,lo,hi)
    if name not in ('CI','EI'):
        u='X^2+2' if name=='ACOSH' else 'X^2'
        check(f'2*X*{name}({u})',0,'1/2')
for n in range(-8,9):
    for f in ['SIN','COS']:
        if n:check(f'{f}({n}*PI*X)',0,'1/2')
for a,b in product([-4,-1,1,3],[-3,-1,0,1,2]):
    for name in ('ABS','SIGN'):
        prim=(lambda t:abs(t)*t/2) if name=='ABS' else abs
        check(f'{name}({a}*X{b:+})','-3','4',(prim(mp.mpf(4*a+b))-prim(mp.mpf(-3*a+b)))/a)
for s,lo,hi,want in [
    ('ASIN(X)','0','1',mp.pi/2-1),('ACOS(X)','0','1',1),('ACOS(X)','-1','1',mp.pi),
    ('ATAN(X)','0','1',mp.pi/4-mp.log(2)/2),('2*X*ASIN(X^2)',0,1,mp.pi/2-1),
    ('I*X',0,1,mp.j/2),('PI',0,2,2*mp.pi),('COS(PI*X/2)',0,1,2/mp.pi),
    ('W(X)','-1/3',0,None),('ACOSH(X)',1,2,None),('ERF(-X)',-2,2,0)]:
    check(s,lo,hi,want)
for s in ('ASIN(X):0:2','ACOS(3*X):0:1','W(-X):0:1','ATANH(X):-2:2','LN(X)*PI:-1:1',
          '1/(X-2)+SINH(X):0:4','1/ABS(X):-2:1','ASIN(PI*X):0:1','ATANH(X^2):0:2'):
    answer=''.join(run('::'+s)).split('INT=')[-1]
    assert answer in ('CHECK INTERVAL','OUTSIDE REAL DOMAIN','DIVERGES'),(s,answer)
print(cases,'extended integrals with reversed intervals, new primitives and domains,',len(bad),'failures')
assert not bad,bad[:2]
check_bank('XCALC','::ACOS(X):0:1')
from fractions import Fraction as Rat
from random import Random
rng=Random(191318)
for _ in range(280):
    a,b,c,d=[rng.randrange(1,32768) for i in range(4)]
    if rng.randrange(2):a=-a
    if rng.randrange(2):c=-c
    want=abs(Rat(c,d))-abs(Rat(a,b))
    s=f'::SIGN(X):{a}/{b}:{c}/{d}'
    ans=''.join(run(s))
    assert ans.split('INT=')[-1]==str(want),(s,ans,want)
print('280 randomized 32-bit endpoint differences verified as fully reduced fractions')
for n in [-4,-3,-2,-1,1,2,3,4]:
    check(f'ATANH({n}*X)',0,'1/'+str(n),mp.log(2)/n)
    check(f'ATANH({n}*X)','-1/'+str(n),'1/'+str(n),0)
    check(f'LI2({n}*X)',0,'1/'+str(n),(mp.pi**2/6-1)/n)
    check(f'EI({n}*X)','-INF' if n>0 else 'INF',0,-mp.mpf(1)/n)
    check(f'CI({n}*X)',0,'INF' if n>0 else '-INF',0)
    check(f'LN(ABS({n}*X))',-1,2,2*mp.log(abs(2*n))+mp.log(abs(n))-3)
    check(f'LN(ABS({n}*X-1))',0,'1/'+str(n),-mp.mpf(1)/n)
    for f in ['ERF','SINH','COSH','ATAN','FRESNELC','SIGN','SI']:
        check(f'{f}({n}*X)',0,'INF','DIVERGES')
for s in ('::EI(X):-INF:0','::CI(X):0:INF'):
    text=''.join(run(s))
    assert 'FROM,TO=' in text and 'INF' in text and 'UNSOLVED' not in text,text
check_bank('XLIMIT','::ATANH(X):0:1')
print(cases,'total extended interval and convergence checks,',len(bad),'failures')
assert not bad,bad[:3]
