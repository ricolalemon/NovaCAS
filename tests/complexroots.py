from spectral import roots,numerical,Lmb
from machine import run,check_bank,extract
from ui import Calc
import sympy as sp,random
r=random.Random(98224)
def gen():
    for n in range(2,16):
        for t in (f'X^{n}-1',f'X^{n}+1',f'X^{n}-17',f'X^{n}-1/31',f'X^{n}+X-8',f'X^{n}-2*X+2',f'X^{n}+(X-1)^2',f'(X+1)^{n}'):
            yield t
        for _ in range(20):
            deg=sorted(set([n]+[r.randint(1,n-1) for j in range(4)]),reverse=True)
            f='+'.join(str(r.choice((-3,-2,-1,1,2,3)))+'*X^'+str(d) for d in deg)
            yield (f+'+'+str(r.randint(-8,8))).replace('+-','-')
    for n in range(1,7):
        for m in range(1,7):
            yield f'(X-1)^{m}*(X+2)^{n}'
            if (n+m)*2<=15:yield f'(X^2+1)^{m}*(X^2-X+1)^{n}'
def check():
    successes=0
    errors=[]
    for s in gen():
        try:
            z=''.join(run('ROOTS('+s+')'))
            if not z.startswith('Z=~'):raise ValueError(z)
            p=sp.Poly(s.replace('X','L').replace('^','**'),Lmb,domain=sp.QQ).monic()
            numerical(p,z[2:])
            values=roots(z[2:])
            for v in values:
                a=[float(u) for u in p.all_coeffs()]
                scale=sum(abs(c)*abs(v)**i for i,c in enumerate(reversed(a)))
                val=0
                for c in a:val=c+val*v
                assert abs(val)<2e-8*max(1,scale),(s,v,val,scale)
            # For repeated factors prove that each root has its own
            # cluster of the expected size and a small simple-root residual.
            for f,mult in p.sqf_list()[1]:
                if mult<=1: continue
                near=[v for v in values if abs(complex(f.eval(v)))<1e-7]
                assert len(near)==f.degree()*mult,(s,f,mult,near)
                assert all(sum(abs(w-v)<1e-7 for w in near)==mult for v in near),(s,f,mult,near)
            successes+=1
        except Exception as e:
            errors.append((s,str(e)))
            print('fail',s,str(e)[:99])
    print('totals',successes,len(errors))
    assert not errors
    assert run('ROOTS(X-X)')==['Z=ALL COMPLEX']
    assert run('ROOTS(7)')==['Z=NONE']
    assert run('ROOTS(X^0)')==['Z=NONE']
    for s in ['1/(1/X)','SIN(X)','X^17','1/0','X:Y','0^0','Y+X','X-I','X^2/(X-1)']:
        assert not ''.join(run('ROOTS('+s+')')).startswith('Z='),s
    c=Calc().press('clear').press('catalog').press('left').press('left').press('1').type('X^5-X-1)').press('enter')
    assert c.expr=='ROOTS(X^5-X-1)' and extract(c.m)==run(c.expr)
    for bank in ['TELESCOPE','LAGUERRE','CXVIEW']:check_bank(bank,c.expr)
    print("Polynomial degree, invalid domains, complex roots, keypad and 9 damaged entries verified.")
if __name__=='__main__':check()
