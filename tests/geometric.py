"""Independent tail moments, finite parameter identities, convergence guards."""
from sequences import *
from math import comb

def tail(p,r,n):
    t=[]
    for i in range(len(p)):
        t.append((r**n*n**i+r*sum(comb(i,j)*t[j] for j in range(i)))/(1-r))
    return sum(a*b for a,b in zip(p,t))
def reference(s,p,r,n):
    exact(s,tail(p,r,n))
def infinite():
    n=0
    for k in range(8):
        for a,b in [(1,2),(-1,2),(3,4),(2,3),(-3,5),(1,9),(-5,7)]:
            for l in (0,-2,1,12):
                expr=f'SUM(X^{k}*({a}/{b})^X:{l}:INF)'
                reference(expr,[0]*k+[1],Q(a,b),l)
                n+=1
    for i in range(80):
        a,b,c=rng.randrange(1,9),rng.randrange(1,8),rng.randrange(1,6)
        d,e=rng.randrange(2,7),rng.randrange(-9,10)
        u=rng.randrange(1,4)
        l=rng.randrange(-9,25)
        p=f'({a}X^3-X/{b}+{c})/({d}^({u}X+{e}))'
        base=[c,Q(-1,b),0,a]
        reference('SUM('+p+':'+str(l)+':INF)',[v*Q(1,d)**e for v in base],Q(1,d**u),l)
        n+=1
    for r,k,l in [(Q(1,2),7,100),(Q(1,7),3,21),(Q(1,3),5,250),(Q(17,18),5,-3)]:
        reference(f'SUM(X^{k}*({r})^X:{l}:INF)',[0]*k+[1],r,l)
        n+=1
    print(n,'exact infinite tails checked with a direct moment recurrence')
def parameter():
    n=0
    for k in range(4):
        for r in [Q(2),Q(-1),Q(1,2),Q(-1,2),Q(2,3),Q(3,2),Q(3),Q(-2)]:
            for p in [f'X^{k}',f'({k+1}X+1)^{min(k,2)}' if k else '5']:
                f=poly(f'{p}*({r})^X')
                s=f'SUM({p}*({r})^X:Y:A)'
                v=poly(answer(s))
                for a,y in [(0,0),(8,1),(-3,-1),(6,7),(-3,-5),(10,-3)]:
                    want=sy.summation(f,(X,y,a))
                    assert sy.simplify(v.subs({A:a,Y:y})-want)==0,(s,v,a,y,want)
                    n+=1
    print(n,'parameter-dependent geometric sums checked, including reverse and empty spans')
def guards_geo():
    for p in ['X^2','1','X^3/3-3X','X^2*2^X','1.2^X','(-1)^X','X^2*(-2)^X','X*3^(X-2)','1/(0.5)^X']:
        s=f'SUM({p}:1:INF)'
        assert run(s)==['Y=DIVERGES'],(s,run(s))
    assert run('SUM((X+1)^0*2^X:Y:A)')==['UNSOLVED']
    assert run('SUM(A^X:1:INF)')==['Y=A/(1-A)','IF ABS(A)<1']
    assert run('SUM(Y^X:1:A)')[-1]=='IF Y=1 Y=A'
    assert run('SUM(X-X:1:INF)')==['Y=0']
    for bank,s in [('SERIESUM','SUM(X/2^X:1:INF)'),('WIDEQ','SUM(X^7/2^X:0:INF)'),('GEOVIEW','SUM(Y^X:1:A)')]:
        check_bank(bank,s)
    print('Convergence, divergent terms, zero polynomial, conditions and damaged modules checked')
if __name__=='__main__':
    infinite()
    parameter()
    guards_geo()
