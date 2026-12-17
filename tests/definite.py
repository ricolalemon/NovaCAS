"""Independent endpoint and convergence checks for the packaged Z80.
The CPU receives only keystroke text. Expected values are never flashed.
"""
from fractions import Fraction
from itertools import product
from machine import run,check_bank
from ui import Calc
import mpmath as mp
import re
mp.mp.dps=48
env={'SIN':mp.sin,'COS':mp.cos,'TAN':mp.tan,'LN':mp.log,'EXP':mp.exp,'SQRT':mp.sqrt,
     'ABS':abs,'INV':lambda t:1/t,'PI':mp.pi,'ERF':mp.erf,'ERFI':mp.erfi,
     'ATAN':mp.atan,'ASIN':mp.asin,'SI':mp.si,'EI':mp.ei,'CI':mp.ci,
     'FRESNELS':mp.fresnels,'FRESNELC':mp.fresnelc,'N':mp.mpf}
def exact(s,x=0):
    assert re.fullmatch(r'[A-Z0-9()+*/^.,-]+',s),s
    s=re.sub(r'(?<![A-Z])(\d+(?:\.\d+)?)',r'N("\1")',s.replace('^','**'))
    return eval(s,{'__builtins__':{}},dict(env,X=x))
def cards(s):
    rows=run(s)
    return ''.join(rows)
def answer(s):
    lines=cards(s)
    assert 'INT=' in lines,(s,lines)
    return lines.split('INT=')[-1]
def close(a,b,desc):
    assert mp.isfinite(a) and abs(a-b)<mp.mpf('1e-33')*(1+abs(b)),(desc,a,b)
def check(s,want):
    val=answer(s)
    if isinstance(want,str):
        assert val==want,(s,want,val)
    else:
        try:got=exact(val)
        except Exception:raise AssertionError((s,val,want)) from None
        close(got,want,(s,val))
    tested.add(s)
tested=set()
cases={
    '::SIN(X):0:PI':'2','::SIN(X):PI:0':'-2','::COS(X):0:PI/2':'1',
    '::SIN(X)^2:0:2PI':'PI','::COS(X)^2:-PI:PI':'PI',
    '::X*COS(X):0:PI/2':'PI/2-1','::EXP(X):0:1':'EXP(1)-1',
    '::EXP(-X):0:INF':'1','::EXP(-3X):0:INF':'1/3','::EXP(X):-INF:0':'1',
    '::EXP(-X^2):-INF:INF':'SQRT(PI)','::EXP(-X^2):0:INF':'SQRT(PI)/2',
    '::LN(X):0:1':'-1','::LN(X):1:0':'1','::1/X:-2:-1':'-LN(2)',
    '::SQRT(X):0:4':'16/3','::1/SQRT(X):0:1':'2','::1/SQRT(1-X^2):-1:1':'PI',
    '::1/(1+X^2):0:1':'PI/4','::1/(1+X^2):-INF:INF':'PI',
    '::1/X^2:1:INF':'1','::1/X^2:INF:1':'-1','::1/X^2:-INF:-1':'1',
    '::SIN(X)/X:0:INF':'PI/2','::SIN(X)/X:-INF:INF':'PI',
    '::EXP(SIN(X))*COS(X):0:PI/2':'EXP(1)-1',
    '::COS(X)/(1+SIN(X)^2):0:PI/2':'PI/4',
    '::2X/(X^2+1):0:2':'LN(5)','::2X*COS(X^2):1:2':'SIN(4)-SIN(1)',
    '::X^2:0:PI':'PI^3/3','::COS(X):(-PI)/2:PI/2':'2',
    '::SIN(X):0:0':'0','::COS(X):0:33PI/2':'1',
}
for s,expected in cases.items():check(s,expected)
for s in ['1/X:-1:1','1/X:0:1','1/X:1:INF','1/X^2:-INF:INF','INV(X):1:0','1/(X-1):0:2',
          '1/(X-1)^2:0:2','1/(2X-3):1:2','X^(-2):-1:1','TAN(X):0:PI/2','TAN(X):-PI:PI',
          'TAN(2X):0:PI/4','TAN(X):0:2','EXP(X):0:INF','EXP(X^2):0:INF','EXP(-X):-INF:2']:
    check('::'+s,'DIVERGES')
for s in ['::LN(X):-1:2','::SQRT(X):-1:2','::1/SQRT(1-X^2):-2:1','::1/SQRT(X):-1:2']:
    check(s,'OUTSIDE REAL DOMAIN')
for s in ['::1/(X^2-1):-2:2','::SIN(LN(X))^2+COS(LN(X))^2:-2:-1','::LN(1-X^2):-2:2',
          '::X/X:-1:1','::1/SIN(X):0:PI','::1/(1-X*X):-2:2']:
    assert answer(s) in ('CHECK INTERVAL','DIVERGES','OUTSIDE REAL DOMAIN'),(s,answer(s))
assert run('::SIN(X):X:2')==['INT=COS(X)-COS(2)','F=-COS(X)']
assert run('::COS(X):0:Y')==['INT=SIN(Y)','F=SIN(X)']
for s in ['::EXP(X):0:INF+1','::COS(X):0:PI+1','::EXP(X):INF:INF',
          '::COS(X):0:PI/P','::COS(X):0:PI:', '::EXP(X):1/0:2']:
    assert 'INT=' not in cards(s),(s,cards(s))
print(len(tested),'basic closed and improper integrals, invalid bounds and real-domain checks passed')
for fn,prim in [('SIN',lambda x:-mp.cos(x)),('COS',mp.sin)]:
    for a in (-3,-1,1,2,5):
        for n,d in product((-11,-4,-2,1,3,7,10),(1,2,3,4,6,12)):
            s=f'::{fn}({a}*X):0:{n}PI/{d}'
            check(s,(prim(mp.pi*a*n/d)-prim(0))/a)
print(len(tested),'including all quadrants and signed, nonunit frequencies')
for a in (-3,-1,1,2,4):
    for b in (-2,0,1,3):
        for f in ('SIN','COS','EXP'):
            s=f'::{f}({a}*X{b:+}):1/3:5/4'
            check(s,mp.quad(lambda x:env[f](a*x+b),[mp.mpf(1)/3,mp.mpf(5)/4]))
        for c in (1,2,4):
            check(f'::EXP(-{c}*({a}*X{b:+})^2):-INF:INF',mp.sqrt(mp.pi/c)/abs(a))
            check(f'::1/({c}+({a}*X{b:+})^2):-INF:INF',mp.pi/abs(a)/mp.sqrt(c))
        for n in (2,3,4):
            if a>0 and b>=0:
                check(f'::1/({a}X{b:+})^{n}:1:INF',mp.mpf(1)/(a*(n-1)*(a+b)**(n-1)))
            check(f'::1/({a}X{b:+})^{n}:-4:4','DIVERGES')
    check(f'::SIN({a}X)/X:0:INF',mp.sign(a)*mp.pi/2)
    check(f'::SIN({a}X)/X:-3:2',mp.si(2*a)-mp.si(-3*a))
for a,b in product((1,2,3,4),(0,1,2,3)):
    u=f'({a}*X+{b})'
    for f in ['LN','SQRT','INV']:
        if f=='INV' and b==0:continue
        check(f'::{f}({u}):0:1',mp.quad(lambda x:env[f](a*x+b),[0,1]))
print(len(tested),'definite integrals through the packaged Z80 verified')
c=Calc().type('::').press('sin').type('X):0:').press('pi')
assert c.expr=='::SIN(X):0:PI'
c.press('enter')
from machine import extract
assert extract(c.m)==run(c.expr)
c.press('clear').type('::').press('exp').type('-X):0:').press('inf').press('enter')
assert extract(c.m)[-1]=='INT=1'
for b,s in [('C','::SIN(X):0:PI'),('I','::1/X:-1:1'),('K','::EXP(X):0:1'),
            ('L','::SQRT(X):0:4'),('O','::1/X:-1:1'),('V','::SIN(X)/X:0:INF')]:
    check_bank(b,s)
print('PI and INF key sequences plus 18 compressed module corruption checks passed')
