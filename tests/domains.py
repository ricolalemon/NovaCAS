"""Zero sets of real powers. Only the packaged Z80 computes the answers."""
from fractions import Fraction
from itertools import product
from math import sin,cos,exp,log
from machine import run
def roots(s):
    rows=run(s)
    for i,v in enumerate(rows):
        if v.startswith('X='):break
    assert v.startswith('X='),(s,rows)
    j=next(k for k in range(i+1,len(rows)) if rows[k].startswith('D='))
    return ''.join(x.ljust(24) for x in rows[i:j]).rstrip()[2:]
def check(s,r):
    got=roots(s)
    if isinstance(r,str):assert got==r,(s,r,got)
    else:
        actual=set() if got=='NONE' else {Fraction(s.replace('(','').replace(')','')) for s in got.split(' OR ')}
        assert actual==r,(s,r,actual)
for s,want in {
    '(X-1)*(X+2)^SIN(X)':{1},'(X-1)/(X+2)^SIN(X)':{1},'(X+2)/(X+2)^SIN(X)':set(),
    'X^X':set(),'X^SIN(X)':set(),'X^COS(X)':{0},'X^LN(X)':set(),'X^(1/X)':set(),
    'X^(-X)':set(),'0^X':'ALL IF X>0','SIN(X)^X':'K*PI IF X>0','X*X^X':set(),
    'X^EXP(X)':{0},'2^SIN(X)':set(),'(X^X)^X':set(),'X^(-2)':set(),
    '(X-1)*X^SIN(X)/(X-1)':set(),'(X-1)*X^SIN(X)/X':{1},
    '((X-1)*(X+2))^SIN(X)':{1},'(X-1)*(X+2)^SIN(X)*(X-2)':{1,2},
    'X*INV(X)':set(),'X*EXP(1/X)':set(),'X*LN(X)':{1},
    'X*X^COS(X)':'0','0*LN(X)':'ALL IF X>0',
    'X^(X^2+1)':{0},'X^(X-1)':set(),'X^(-X-1)':set(),
    '(X-1)^SIN(X)*(X-2)^SIN(X)':{2},
}.items():check(s,want)
tested=set()
for k,d,n,fn in product((1,2,3),range(-3,4),(-1,0,1,2,3),('SIN','COS','EXP')):
    b=Fraction(d,k)
    if fn=='COS' and 1<abs(b)<2:continue
    # Force a strictly positive base at the independent zero and compare
    # against a separate enumeration of the possible boundary point.
    if n<=b:continue
    p=f'({k}X{-d:+})^{fn}(X)'
    q=f'(X{-n:+})'
    for sign in ('*','/'):
        s=q+sign+p
        expected={n}
        if sign=='*' and {'SIN':sin,'COS':cos,'EXP':exp}[fn](b)>0:expected.add(b)
        check(s,expected)
        tested.add(s)
for k,d,n in product((1,2,3), range(-3,4),range(-2,3)):
    p=f'({k}X{-d:+})^(X{-n:+})'
    check(p,{Fraction(d,k)} if d>n*k else set())
    tested.add(p)
print(len(tested),'generated power/domain cases, pole, zero-base and nested-product regressions passed')
