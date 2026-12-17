"""Exercise repeated real and quadratic poles, including expanded inputs."""
import itertools, random
import mpmath as mp
from machine import run,check_bank
from kernelcheck import verify,formula
mp.mp.dps=58
rng=random.Random(80313)
points=('-3.0127','-0.6319','0.13097','1.209','2.7631')
fail=[]
seen=set()
def check(s):
    if s in seen:return
    seen.add(s)
    try:
        rows=run(s)
        card=''.join(rows).split('I=')[-1]
        assert 'SUM(' not in card and 'UNSOLVED' not in card,(s,card)
        verify(s,card,points)
    except Exception as e:
        if len(fail)<24: print('FAIL',s,repr(e)[:160])
        fail.append(s)
def prim():
    for a,b in itertools.combinations(range(-2,3),2):
        for j,k in ((2,2),(3,1),(2,3),(3,3),(1,4)):
            for n in ('1','(2*X-1)','(X^3+3*X^2-X+2)'):
                check(f'{n}/((X{a:+})^{j}*(X{b:+})^{k})')
    for a in (-2,-1,0,1,2):
        for b in (-3,-1,1,2,3):
            for k in (2,3):
                for p in ('1','(X+3)','(2*X^2-3*X-1)'):
                    check(f'{p}/(X^2{a:+}*X{b:+})^{k}')
    for a,b in itertools.combinations(('X^2+1','X^2+2','X^2-2','X^2+X+1','X^2-X+1','X^2+2*X+2','X^2-2*X+3'),2):
        for j,k in ((1,1),(2,1),(1,2)):
            for n in ('1','(2*X-3)'):
                check(f'{n}/(({a})^{j}*({b})^{k})')
    for j in range(70):
        a,b,c,d,e=(rng.randint(-2,2) for _ in range(5))
        check(f'({a}*X^2{b:+}*X{c:+})/((X{d:+})^2*(X^2{e:+}*X+2))')
    for s in ['(X^5-8*X^2+2)/(X-1)^3','(X^7-3)/((X^2+1)^2*(X+1))','1/(X^4+4)',
              '1/(X^4+5*X^2+4)','1/(X^4+2*X^2+1)','1/((2*X^2-2*X+1)*(3*X^2+X+2))',
              'SIN(X)+1/((X-1)^3*(X+1))','EXP(X)-1/((X+1)^2*(X-2)^3)',
              '1/((X^2+X+1)*(X^2-2*X+3)^2*(X+1))','1/(X^2+1)^5','1/(X^2+1)^7',
              '1/(X^2-2)^3','1/(X^2+1)^2+X*COS(X)','1/((2*X-1)^2*(3*X+2)^2)']:
        check(s)
    print(len(seen),'generated rational primitives x',len(points),'derivative probes;',len(fail),'failures')
    assert not fail,fail[:2]
if __name__=='__main__':
    prim()

def bounds():
    samples=0
    def expect(s,result):
        nonlocal samples
        text=''.join(run('::'+s)).split('INT=')[-1]
        if isinstance(result,str):
            assert result==text,(s,text,result)
        else:
            try: got=formula(text)(0)
            except Exception:raise AssertionError((s,text)) from None
            assert abs(got-result)<mp.mpf('1e-41')*(1+abs(result)),(s,text,got,result)
        samples+=1
    for n in range(2,8):
        for k in range(0,2*n-1):
            f=f'X^{k}/(X^2+1)^{n}' if k else f'1/(X^2+1)^{n}'
            # Integral on the positive half-axis via t=x^2.
            a=mp.mpf(k+1)/2
            w=mp.beta(a,n-a)/2
            for lim,ans in [('0:INF',w),('INF:0',-w),('-INF:INF',w*(1+(-1)**k))]:
                expect(f+':'+lim,ans)
    for a in (1,2,3):
        for b in (1,2,3,4):
            if a==b:continue
            q=f'1/((X^2+{a})*(X^2+{b}))'
            w=mp.pi*(1/mp.sqrt(a)-1/mp.sqrt(b))/(b-a)
            expect(q+':-INF:INF',w)
            expect(q+':INF:-INF',-w)
            expect(q+':0:1',mp.quad(formula(q),[0,1]))
    for p in ('X^2+X+1','X^2-2*X+3','X^2-X+1','X^2+2*X+2','X^2+3*X+3'):
        for order in (1,2,3):
            f=f'1/({p})^{order}'
            expect(f+':-INF:INF',mp.quad(formula(f),[-mp.inf,0,mp.inf]))
            expect(f+':-2:2',mp.quad(formula(f),[-2,0,2]))
    for c in range(1,6):
        for f in (f'1/(X^2-{c})',f'1/((X^2-{c})*(X^2+1))',f'1/((X-{c})^2*(X+1)^3)'):
            expect(f+':-3:6','DIVERGES')
            expect(f+':6:-3','DIVERGES')
            expect(f+':-INF:INF','DIVERGES')
        for n in range(1,4):
            f=f'1/((X-{c})^{n}*(X+1))'
            expect(f+':-2:2','DIVERGES')
            expect(f+':6:INF',mp.quad(formula(f),[6,mp.inf]))
    for f in ('X/(X^2+1)','(X^3-1)/(X^4+4)','1/(X-3)^3','1/(X^2-2)'):
        expect(f+':0:INF','DIVERGES')
    for s in ('X/X:-1:1','(X-1)^2/(X-1):0:2','(X^2-1)/(X^2-1):0:2'):
        expect(s,'CHECK INTERVAL')
    for name in ('RATINT','RIASSEMBLE'):
        for s in ('1/((X-1)^3*(X+2)^2)','SIN(X)+1/((X-1)^3*(X+1))','::1/(X^2+1)^2:0:INF'):
            check_bank(name,s)
    print(samples,'proper and improper integrals and interval guards, 18 damaged compressed modules passed')
if __name__=='__main__':
    bounds()
