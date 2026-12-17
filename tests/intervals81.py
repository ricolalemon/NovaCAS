"""Independent Jacobian stress with nonintegral and negative ratios.
Test reachable real intervals both sides of poles and coefficient edges."""
import random,collections
from normalized import prove,polynomial
from machine import run
from kernelcheck import mp,verify
from seriescheck import series
def pool():
    rng=random.Random(128384)
    for _ in range(102):
        while True:
            a,b,c,d=rng.sample([-7,-5,-3,-2,-1,1,2,3,4,5,7],4)
            if a*d-b*c:break
        u=f'({polynomial([b,a])})/({polynomial([d,c])})'
        k=rng.choice([-9,-7,-5,-2,-1,1,3,5,8])
        r=f'{k}/({polynomial([d,c])})^2'
        x0=-mp.mpf(d)/c
        fn=rng.choice(['SIN','COS','EXP'])
        s=f'({r})*{fn}({u})'
        yield 'poles',s,[x0+mp.mpf(shift) for shift in ('-.91','-.21','.21','.87')]
    for i in range(175):
        n,m=sorted(rng.sample([2,3,4,6,7,8,9,12,15,23,27,30],2))
        a,b=rng.sample([-11,-7,-2,1,3,5,9],2)
        g=rng.choice([-9,-5,-4,-2,-1,1,2,4,5,6,7])
        v=[0]*(m+1);v[n]=a;v[m]=b;v[0]=rng.randint(-8,8)
        w=[k*c*g for k,c in enumerate(v) if k]
        s=f'({polynomial(w)})*{rng.choice(["SIN","COS","EXP"])}({polynomial(v)})'
        yield 'high',s,('-1.02','-.62','-.12','.37','.86','1.04')
    for i in range(110):
        a,b,c,d=rng.sample([-5,-4,-3,-2,-1,1,2,3,4,5],4)
        v=[b*d,a*d+b*c,a*c]
        m=polynomial([d,c]);n=polynomial([b,a])
        w=polynomial([v[1],2*v[2]])
        for f in ('SIN','COS'):
            yield 'products',f'({w})*{f}(({n})*({m}))',('-1.2','-.3','.4','.8')
    for i in [1023,1024,16383,16384,32767]:
        for n in [1,2,3,8,15,23,31,32,33,255,256]:
            s=f'(X+1)*SIN({i}X^{n}+X)'
            yield 'limits',s,('-.94','-.38','.81','.98')
def stress():
    count=collections.Counter()
    mp.mp.dps=95
    for k,s,points in pool():
        assert len(s)<=69
        out=''.join(run(s))
        res=out.split('I=')[-1]
        assert 'I=' in out,(s,out)
        if 'LOCAL' in res:
            assert k=='limits'
            assert series(s,res,centres=('-.91','.93'),order=6)==14
            kind='series'
        else:
            verify(s,res,points)
            assert prove(s,res),(s,res)
            kind='finite'
        count[k,kind]+=1
    assert sum(count.values())==552 and count['limits','series']==55
    print(sum(count.values()),count)
if __name__=='__main__':stress()
