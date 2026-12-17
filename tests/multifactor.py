"""Multiply every proposed factorization back over the rationals."""
from sparse import *
from math import gcd
verified=complete=0
partial=[]
def fact(s,required=False):
    global verified,complete
    rows=run(s,'EXPAND',4)
    assert rows[0].startswith('FAC='),(s,rows)
    rest='REST MAY FACTOR' in rows
    body=''.join(rows).split('REST MAY FACTOR')[0].split('IF ')[0][4:]
    original=sy.cancel(poly(s))
    same(poly(body),original,(s,body))
    verified+=1
    if not rest:complete+=1
    else:partial.append((s,body))
    if required:
        assert not rest,(s,body)
    return body

assert fact('2A*X^2+4A*X+2A',True)=='2A*(X+1)^2'
assert fact('X^4+2X^2Y^2+Y^4',True)=='(X^2+Y^2)^2'
assert fact('X^2-5XY+6Y^2',True).count(')*(')==1
for n in range(1,6):
    f=fact(f'X^{2**n}-Y^{2**n}',True)
    assert f.count(')*(')==n,(n,f)
for n in range(2,9):
    for s in ('X+Y+A','X-Y','X+1','X^3+Y^4','Y-A'):
        assert fact(f'({s})^{n}',True).endswith(f')^{n}')
for s in ('0','1','-2','1/3','27X^4A^2','X^2-Y^2','X^2-X-6','X+Y+A','X^3+Y^2+A^5',
          '(X+Y+A)^3','(2Y+A-3)(A+4)','(X+Y)*(Y+A)*(A+X)','(X^2+1)^3','(X^2-Y^2)/(X-Y)',
          'X^2Y^3A^2','-X+Y','(2X+3Y-4A+1)^2','(X^5+Y^3)^4','3X^2/7-3Y^2/7'):
    fact(s,True)
for _ in range(180):
    a,b,c,d=[rng.randint(-8,8) or 1 for _ in range(4)]
    u,v,w=[rng.randint(1,6) for _ in range(3)]
    f=f'{a}X^{u}{b:+}Y^{v}{c:+}A^{w}{d:+}'
    fact(f'({f})^2',True)
    f=f'{a}X{b:+}Y{c:+}A{d:+}'
    g=f'{rng.randint(1,4)}X{rng.randint(-3,3):+}Y{rng.randint(-3,3):+}A{rng.randint(-3,3):+}'
    fact(f'({f})*({g})')
    fact(f'({f})^2/7',True)
for _ in range(110):
    coeff=[rng.randint(-15,15) for _ in range(5)]
    s=''.join(f'{c:+}{m}' for c,m in zip(coeff,('X^4','X^2Y','Y^3','AX','')))
    fact(s)
for s in ('X^3-1','X^7+1','X^2+Y^2+XY','13X^2+3X+8','X^4+X^2+1','X^8-X^3+Y^4','X^17+1',
          '(X-Y)^2*(X^4+Y^4)^3','X^3Y^2*(X^2+Y^2)^2','X^5-32Y^5','3X^2/14-4Y^2/5'):
    fact(s)
print(verified,'factor products verified over QQ,',complete,'no remaining polynomial,',len(partial),'with residual')
print('First residuals',partial[:3])
for bank in ('SPFACTOR','SPTRIAL'):
    check_bank(bank,'(X+Y+A)^2','EXPAND',4)
print('Six corruption rejections passed')
