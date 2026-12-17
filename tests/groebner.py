"""Reduced lex bases and normal forms. SymPy's independent F5B
implementation computes the reference over the rationals."""
from sparse import poly,X,Y,A,same
from machine import run,check_bank,extract
from ui import Calc
import re,random,collections
import sympy as sp
rng=random.Random(841694)
tally=collections.Counter()
def bases():
    for s in ['0','0:0','1','X:0','X+Y/3','X/2+Y/3:X*Y-6','X+Y-1:X+Y-3','X-Y:X+Y:X^2+Y^2:0',
              'X^2-Y:X^3-A','X^2-Y:Y^2-A:A^2-1','X*Y-1:Y*A-1:X*A-1','X^2+Y^2-1:X*Y-1',
              'X+Y+A-6:XY+YA+AX-11:XYA-6','X+Y+A:XY+YA+AX:XYA-1',
              'X^2-1:Y^2-1:A^2-1:X+Y+A-1','Y^3-X:X^5-A','Y^2+A^2-1:X^2-A:X^2+Y-1',
              'X^8-Y^7:Y^4-A^3','A^7:XY:X^3Y^4:X^2','(X-Y)^2:(Y-A)^2:X-A',
              'X^3+Y^3-1:X+Y-1','X^2-2Y:Y^2-2A:XY-A','3X/4+2Y:X^2-Y',
              'X-Y:Y-A:A-X','2X+3Y+4A:5X-7Y+2A:3X+4Y-2A']:
        yield s,True
    for n in range(2,8):
        for m in range(2,6):
            yield f'X^{n}-Y:X^{m}-A',True
            yield f'X^{n}-1:X^{m}-1',True
            yield f'X^{n}-Y:Y^{m}-A:A^2-1',True
    for _ in range(72):
        i,j,k=[rng.randint(-3,3) for _ in range(3)]
        c,d,e=[rng.choice([-2,-1,1,2]) for _ in range(3)]
        yield f'{c}X+{d}Y+{i}:{e}Y+{c}A+{j}:{d}A+{k}'.replace('+-','-'),True
        yield f'X^2+{c}Y+{i}:Y^2+{e}A+{j}:A^2+{k}'.replace('+-','-'),True
        yield f'X^2+{c}Y+{i}:X+{d}Y+{j}'.replace('+-','-'),True
        yield f'X^2+{c}Y+{i}:X*Y+{j}'.replace('+-','-'),True
    for _ in range(130):
        terms=['X','Y','A','XY','XA','YA','X^2','Y^2','A^2','X^3','Y^3','A^3','1']
        def one():
            p,q,r=rng.sample(terms,3)
            return p+rng.choice('+-')+q+rng.choice('+-')+r
        yield ':'.join(one() for i in range(rng.choice([2,3]))),False

def verify(s,essential=True):
    args=s.split(':')
    polys=list(map(poly,args))
    basis=sp.groebner(polys,X,Y,A,order='lex',domain=sp.QQ,method='f5b')
    expr='GB('+s+')'
    groups=''.join(run(expr))
    if not groups.startswith('G1='):
        assert not essential and groups in ['RANGE >32767','BASIS LIMIT'],(expr,groups)
        tally[groups]+=1
        return
    results=re.split(r'G(\d+)=',groups)
    assert [int(i) for i in results[1::2]]==list(range(1,len(results[1::2])+1))
    answer=[poly(t) for t in results[2::2]]
    expected=list(basis) or [sp.S.Zero]
    assert len(answer)==len(expected),(expr,answer,expected)
    for g,f in zip(answer,expected):
        same(g,f,expr)
        tally['polynomials']+=1
    tally['bases']+=1
    if len(args)>3:return
    h=rng.choice(['X^3+Y^3+A^3','X*Y*A+2X-1','(X-Y)^3','(X+Y)*A-X','X^2+Y^2+A^2','3X/2+Y/3',args[-1]])
    expr=f'RED({h}:{s})'
    if len(expr)>69:return
    rem=''.join(run(expr))
    if not rem.startswith('R='):
        assert not essential and rem in ['RANGE >32767','BASIS LIMIT'],(expr,rem)
        tally[rem]+=1
        return
    expected=basis.reduce(poly(h))[1] if basis else poly(h)
    same(poly(rem[2:]),expected,expr)
    tally['normal forms']+=1
    if expected==0:tally['members']+=1

def check():
    for s,essential in bases():verify(s,essential)
    print(dict(tally))
    assert tally['bases']>=480 and tally['normal forms']>=450
    for expr in ['RED(X)','GB(X:Y:A:X:Y)','GB(1/X:X)','RED(1/X:X)','GB(1/0)','GB(SIN(X):X)','GB(X^128)','GB(1/(X-X))','GB(X-I:X+I)','RED(X:1/X)']:
        assert not re.match('^(G1|R)=',''.join(run(expr))),expr
    for i,command,body in [(6,'GB','X^2-Y:X^3-A'),(7,'RED','X^3+Y^3+A^3:X+Y+A-6:XY+YA+AX-11:XYA-6')]:
        c=Calc().press('clear').press('catalog').press('left').press('left').press(str(i)).type(body+')').press('enter')
        assert c.expr==command+'('+body+')' and extract(c.m)==run(c.expr)
        if i==7:assert extract(c.m)==['R=36']
    for bank in ('GROEBNER','OPERATORS'):check_bank(bank,c.expr)
    print('Arity, domains, six damaged payloads, keypad and symmetric reduction passed.')
if __name__=='__main__':check()
