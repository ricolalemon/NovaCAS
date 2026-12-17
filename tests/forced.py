"""Differentiate the Z80's complete real solution. Check every forced term,
the independence of the arbitrary constants and both initial conditions.
The independent algebra uses SymPy exponential rewriting and expansion.
"""
from fractions import Fraction as F
from machine import run,check_bank,extract
from ui import Calc
from collections import Counter
from functools import lru_cache
import random,re,sympy as s
x,k,j=s.symbols('X C1 C2',real=True)
env=dict(X=x,C1=k,C2=j,EXP=s.exp,COS=s.cos,SIN=s.sin,COSH=s.cosh,SINH=s.sinh,SQRT=s.sqrt,INV=lambda z:1/z)
rng=random.Random(838410)
@lru_cache(None)
def parse(v):
    v=re.sub(r'√(\d+)',r'SQRT(\1)',v)
    v=re.sub(r'(?<=\d)(?=X|SQRT|EXP|SIN|COS)', '*', v)
    return s.sympify(v.replace('^','**'),locals=env)
def zero(z):
    if not z:return True
    a=s.expand(z)
    if not a:return True
    a=s.expand(a.rewrite(s.exp))
    return a==0 or s.simplify(a)==0
@lru_cache(None)
def homogeneous(h,a,b,c,iv):
    v=parse(h)
    assert zero(a*s.diff(v,x,2)+b*s.diff(v,x)+c*v), (a,b,c,v)
    if not iv:
        assert v.has(k) and v.has(j)==bool(a),(v,a)
        if a:
            u,w=v.diff(k),v.diff(j)
            assert not zero((u*w.diff(x)-w*u.diff(x)).subs(x,0)),v
    else:assert not v.has(k,j)
    return v
def values(r):
    t={}
    for line in r:
        if line[:2] in ['P=','H=','Y=','A=','B=']:
            key=line[0]
            t[key]=line[2:]
        elif t:t[key]+=line
    return t
done=Counter()
skipped=Counter()
def trial(a,b,c,p,iv=(),short=False,required=True):
    if short:assert not a and b==1 and not iv
    f=(f':{-c}:{p}' if short else f':{a}:{b}:{c}:{p}')+''.join(':'+str(v) for v in iv)
    r=run(f)
    t=values(r)
    if not required and len(r)==1 and r[0] in ['RANGE >32767','ODE LIMIT','ODE OUTPUT LIMIT']:
        skipped[r[0]]+=1
        return
    if 'A' in t:
        assert iv and ('B' in t)==bool(a),(f,r)
        for key in ('A','B'):
            if key in t:
                v=t.pop(key)
                assert parse(v).is_Rational,(f,r)
                t['H']=re.sub(r'\b'+key+r'\b','('+v+')',t['H'])
    assert t.get('Y')=='H+P' and t.keys()=={'P','H','Y'},(f,r)
    a,b,c=map(s.Rational,(a,b,c))
    w=parse(t['P'])
    assert zero(a*w.diff(x,2)+b*w.diff(x)+c*w-parse(p)),(f,r,w)
    h=homogeneous(t['H'],a,b,c,bool(iv))
    if iv:
        y=h+w
        assert zero(y.subs(x,0)-s.Rational(iv[0])),(f,r,y)
        if a:assert zero(y.diff(x).subs(x,0)-s.Rational(iv[1])),(f,r,y)
    done['ivp' if iv else 'general']+=1
if __name__=='__main__':
    for q in [-3,-2,-1,1,2,3]:
        for factor in ['','X*','X^2*','(X+1)*']:
            p=f'{factor}EXP({q}X)'
            trial(1,-2*q,q*q,p)
            trial(1,-2*q,q*q,p,(2,-1))
            trial(0,1,-q,p,short=True)
            trial(0,1,-q,p,(F(3,2),))
    for w in [1,2,3]:
        for f in ['SIN','COS']:
            for q in [0,1,-1,2]:
                for factor in ['','X*','(X^2+1)*']:
                    p=f'{factor}EXP({q}X)*{f}({w}X)'
                    trial(1,-2*q,q*q+w*w,p)
                    trial(1,-2*q,q*q+w*w,p,(1,2))
    for p in ['SIN(X)^2','COS(X)^4','SIN(X)^2*COS(X)^2','SINH(X)','COSH(X)','EXP(X)*EXP(-X)','EXP(X)/EXP(2X)','(EXP(X)+EXP(-X))^3','SIN(X/2)*COS(X/3)','X^2*EXP(X/2)','SIN(2X)+3COS(X)','COS(X)-COS(X)','(X+1)^3*EXP(-X)','EXP(X)*SIN(X)+COS(X)','(X^2+2)*SIN(X)^2','SIN(X)*COS(X)+SIN(2X)','SIN(0)+EXP(X)','X^6*EXP(X)','2*COS(3X/2)','1/EXP(2X)','INV(EXP(X))','X*COSH(X)*SINH(X)']:
        trial(0,1,0,p,short=True)
        trial(1,0,0,p,(0,0))
    for power in (8,9,12,15,18,20,24):
        trial(1,-2,1,'X^'+str(power)+'*EXP(X)',(0,0))
    trial(1,0,0,'X^9*EXP(X)',(0,0))
    trial(1,2,1,'X^7')
    print('Directed resonance, repeated roots, products and hyperbolic checks',done,skipped,flush=True)
    for i in range(270):
        a,b,c=(F(rng.randrange(-3,4),rng.randint(1,3)) for _ in range(3))
        if not a and not b:b=F(1)
        p=rng.choice(['SIN(2X)','2COS(-X)','EXP(X)','(X+1)*EXP(X)','X*SIN(X)','SIN(X)*COS(X)','EXP(-X)*COS(X)','1/2+2EXP(X)','SINH(X)','X^2*COS(X)','EXP(-X/2)','SIN(X/2)'])
        iv=tuple(F(rng.randrange(-3,4),rng.randint(1,3)) for _ in range(2 if a else 1)) if i%2 else ()
        trial(a,b,c,p,iv,required=True)
    assert sum(done.values())==563 and not skipped,(done,skipped)
    print('All independently checked ODE solutions',done,'reported limits',skipped,flush=True)
    for bad in [':1:0:1:TAN(X)',':1:0:1:SIN(X^2)',':1:0:1:COS(X+1)',':1:0:1:1/X',':1:0:1:1/SIN(X)',':0:0:1:EXP(X)',':1:0:1:SIN(X):0',':0:1:1:SIN(X):0:0',':0:EXP(X)/0',':0:EXP(X)^99',':0:LN(X)',':0:EXP(X)*Y',':1:0:1:1/(EXP(X)-EXP(X))',':0:SIN(X)^(-2)',':X:1:1:EXP(X)',':1:0:1:EXP(1/X)',':0:1:1:EXP(X):A']:
        assert not values(run(bad)),(bad,run(bad))
    for bank in ('ODREAD','ODALGEBRA','ODSOLVE'):
        check_bank(bank,':1:0:1:SIN(X)')
    for p in ('sin','cos','exp'):
        c=Calc().type(':1:0:1:').press(p).type('X):1:0').press('enter')
        assert extract(c.m)==run(c.expr)
        assert c.press('mode').done
    for n,goal in [('1','-X*COS(X)/2'),('2','1/2*SIN(X)')]:
        c=Calc().type(':1:0:1:').press('sin').type('X):0:0').press('enter')
        c.press('ans').press(n)
        # Transfer only the printed term. Preserve exact coefficients.
        assert c.expr==goal,(n,c.expr)
    print('17 invalid inputs, 9 damaged modules, 3 complete keypad examples verified')
