"""Characterize the entire eigenspace using exact polynomial identities."""
from machine import L,run,check_bank,extract
from ui import Calc
from collections import Counter
import random,re
import sympy as sp
Lmb=sp.Symbol('L')
rng=random.Random(78357)
def encode(m):return ':'.join(str(v) for v in m)
def poly(s):return sp.Poly(s.replace('^','**'),Lmb,domain=sp.QQ)
def parse(rows):
    result={}
    for row in rows:
        if re.match('^[PVL][1-4]=',row):
            key=row[:2]
            result[key]=row[3:]
        else:
            assert result,rows
            result[key]+=row
    return result
def roots(s):
    assert s.startswith('~')
    return [complex(v.replace('*i','j').replace('i','j')) for v in s[1:].split(',')]
def numerical(p,s):
    # Check all multiplicities, not only a small residual per displayed root.
    values=roots(s)
    assert len(values)==p.degree(),(p,s)
    f=[1]
    for v in values:
        f=[a-v*b for a,b in zip(f+[0],[0]+f)]
    coeffs=list(map(float,p.all_coeffs()))
    norm=sum(map(abs,coeffs))
    assert all(abs(a-b)<2e-8*norm for a,b in zip(coeffs,f)),(p,values,f)
def certify(m,rows):
    r=parse(rows)
    characteristic=sp.Poly(m.charpoly(Lmb).as_expr(),Lmb,domain=sp.QQ)
    full=sp.Poly(1,Lmb,domain=sp.QQ)
    evecs=[]
    k=1
    while 'P'+str(k) in r:
        p=poly(r['P'+str(k)])
        numerical(p,r['L'+str(k)])
        s=r['V'+str(k)]
        assert s.startswith('(') and s.endswith(')'),s
        v=list(map(poly,s[1:-1].split(',')))
        assert p.LC()==1 and len(v)==m.rows and all(x.degree()<p.degree() for x in v)
        # Each column must be a polynomial eigenvector at every root of p,
        # including complex and multiple roots. Check divisibility exactly.
        for i in range(m.rows):
            item=sum(m[i,j]*v[j].as_expr() for j in range(m.rows))-Lmb*v[i].as_expr()
            assert not sp.Poly(item,Lmb,domain=sp.QQ).rem(p), (m,item,p,r)
        full*=p
        for degree in range(p.degree()):evecs.append([x.nth(degree) for x in v])
        k+=1
    # The coefficient vectors of all components are a full basis. This also
    # rules out zero vectors, missing Jordan blocks and spurious repetitions.
    assert characteristic==full and sp.Matrix(evecs).det()!=0,(m,characteristic,full,r)
    return k-1

def matrices():
    yield sp.Matrix([[4,5,7],[4,1,8],[1,6,5]])
    for n in range(2,5):
        yield sp.zeros(n)
        yield sp.eye(n)
        yield sp.diag(*range(1,n+1))
        yield sp.ones(n)
        for d in (0,1,-2):
            yield sp.Matrix(n,n,lambda i,j:d if i==j else int(j==i+1))
        for _ in range(120):
            m=sp.Matrix(n,n,[rng.randint(-3,3) for k in range(n*n)])
            if _%5==0:m=m/2
            if _%9==0:m[0,:]=m[1,:]
            yield m
    rot=sp.Matrix([[0,-1],[1,0]])
    jordan=sp.Matrix([[2,1],[0,2]])
    for d in (sp.diag(rot,rot),sp.diag(jordan,jordan),sp.diag(jordan,1,2),sp.diag(1,jordan,1),sp.diag(1,1,-1,-1),sp.diag(2,3,4,2),sp.diag(jordan,-1),sp.diag(1,1,2)):
        n=d.rows
        for _ in range(24):
            u=sp.eye(n)
            for j in range(5):
                r,c=rng.sample(range(n),2)
                u[r,:]+=rng.choice((-1,1))*u[c,:]
            yield u*d*u.inv()
def check():
    counts=Counter()
    errors=[]
    unique=set()
    for m in matrices():
        s=encode(m)
        if s in unique or len(s)>69:continue
        unique.add(s)
        rows=run(s,'EXPAND')
        try:counts[certify(m,rows)]+=1
        except Exception as e:
            errors.append((s,rows))
            if len(errors)<14:print('FAIL',s,str(rows)[:90],str(e)[:90])
    print(len(unique),'matrices, cyclic component counts',dict(counts),'errors',len(errors))
    assert not errors,errors[:1]
    s='4:5:7:4:1:8:1:6:5'
    c=Calc().type(s).press('window')
    assert extract(c.m)==run(s,'EXPAND')
    c.press('graph')
    assert extract(c.m)==run(s)
    for module in ['XPARSE','M','SPECTRAL','LAGUERRE','EVVIEW']:check_bank(module,s,'EXPAND')
    print('Keypad and 15 damaged entry trials passed')
if __name__=='__main__':check()
