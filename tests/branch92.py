"""Check the two real Lambert branches, without assuming approximate
floating point solves can distinguish the closest rational arguments.
"""
from machine import run
from nova9_math import numeric,parse,sp,mp,funcs,indices
from collections import Counter
import random, itertools, math
from fractions import Fraction
import re
mp.mp.dps=62
count=Counter()
funcs['WM']=lambda z:sp.LambertW(z,-1)
def out(s):
    return ''.join(run(s))

def close(a,b):
    return abs(a-b)<mp.mpf('1e-44')*(1+abs(a)+abs(b))

def branchpoints():
    # Adjacent rationals from the Farey sequence of order 32767.
    lo,hi=Fraction(8544,23225),Fraction(9545,25946)
    assert hi.numerator*lo.denominator-lo.numerator*hi.denominator==1
    assert lo.denominator+hi.denominator>32767
    a=mp.exp(-1)
    assert mp.mpf(lo.numerator)/lo.denominator<a<mp.mpf(hi.numerator)/hi.denominator
    randomizer=random.Random(9241)
    tests={lo,hi,Fraction(1),Fraction(1,32767),Fraction(32767,1)}
    for k in list(range(2,15))+[10000,32767]+[randomizer.randrange(50,32768) for _ in range(42)]:
        tests.update(Fraction(i,k) for i in (int(a*k),int(a*k)+1,randomizer.randint(1,32767)) if i>0)
    for r in sorted(tests):
        req='SOLVE(T*EXP(T):-'+str(r)+':T)'
        v=out(req)
        if r>=hi:
            assert v=='T=NONE IN REALS',(req,v)
            count['no real root']+=1
            continue
        assert r<=lo and v=='T=W(-'+str(r)+'),WM(-'+str(r)+')',(req,v)
        z=-mp.mpf(r.numerator)/r.denominator
        ans=[numeric(parse(t))(*([0]*8)) for t in v[2:].split(',')]
        assert ans[1]<-1<ans[0]<0
        assert all(close(u*mp.exp(u),z) for u in ans),(req,v)
        count['two real roots']+=1
    assert out('SOLVE(T*EXP(T):-EXP(-1):T)')=='T=-1'
    assert out('SOLVE(T*EXP(T):0:T)')=='T=0'
    assert out('SOLVE(T*EXP(T):A:T)')=='T=W(A)WHERE A+EXP(-1)>=0T=WM(A)WHERE A<0WHERE A+EXP(-1)>0'
    assert out('WITH(SOLVE(X*EXP(X):-1/5):GT(X:-1))')=='X=W(-1/5)IF X+1>0'
    assert out('WITH(SOLVE(X*EXP(X):-1/5):LT(X:-1))')=='X=WM(-1/5)IF X+1<0'
    assert out('WITH(SOLVE(EXP(X):X):X)')=='X=NONE IN REALSIF X>0'
    assert out('SIMP(WM(0))')=='UNDEFINED IN REALS'
    assert out('SIMP(W(-1))')=='UNDEFINED IN REALS'
    assert out('SIMP(WM(-EXP(-1)))')=='Y=-1'
    assert out('WITH(SOLVE(X*EXP(X):A):LE(A:-EXP(-1)))')=='X=-1IF A+EXP(-1)<=0WHERE A+EXP(-1)=0'
    assert out('WITH(SOLVE(X*EXP(X):A):LT(A:-EXP(-1)))')=='X=NONE IN REALSIF A+EXP(-1)<0'
    assert out('SOLVE(X*EXP(X):-EXP(-1))')=='X=-1'
    assert out('SOLVE(X*EXP(X)+EXP(-1):0)')=='X=-1'
    assert out('SOLVE(X*EXP(X):-1/3)')=='X=W(-1/3),WM(-1/3)'
    count['endpoint and restriction tests']+=14

def equations():
    # Check both printed roots by back-substitution into the unsolved
    # input, including affine shifts, negative slopes and scale factors.
    for a,m,b,d in itertools.product([-2,-1,1,3],[-3,2],[-2,1],[0,2]):
        l='('+str(m)+'*T%+d)'%d
        p='('+str(a)+'*T%+d)'%b
        f=l+'*EXP('+p+')'
        req='SOLVE('+f+':A:T)'
        v=out(req)
        roots=re.findall('T=([^=]*?)(?:WHERE |$)',v)
        assert len(roots)==2 and 'WM(' in roots[1],(req,v)
        for xarg,number in [(mp.mpf('-0.25'),2),(mp.mpf('0.125'),1)]:
            rhs=xarg*m/a*mp.exp(b-mp.mpf(a)*d/m)
            for j in range(number):
                expr=parse(roots[j])
                r=numeric(expr)(0,0,rhs,0,0,0,0,0)
                assert close((m*r+d)*mp.exp(a*r+b),rhs),(req,v,r,rhs)
                count['affine root substitutions']+=1
        count['shifted parameter equations']+=1
    for f,g in [('EXP(-A*X)','X'),('2^(-A*X)','X'),('EXP(-A*X+1)','X+2'),('LN(X)','-A*X')]:
        req='WITH(SOLVE('+f+':'+g+'):GT(A:0))'
        v=out(req)
        first=re.match('X=(.*?)(?:WHERE |IF |$)',v)
        assert first and 'W(' in first[1] and 'WM(' not in v,(req,v)
        for a in (mp.mpf(1)/3,mp.mpf(7)/4):
            rt=numeric(parse(first[1]))(0,0,a,0,0,0,0,0)
            assert close(numeric(parse(f))(rt,0,a,0,0,0,0,0),numeric(parse(g))(rt,0,a,0,0,0,0,0)),(req,v)
            count['positive parameter checks']+=1
if __name__=='__main__':
    branchpoints()
    print(dict(count),flush=True)
    equations()
    print(dict(count))
