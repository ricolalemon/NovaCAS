"""Family checks for logarithmic endpoints and zero products, using the
assembled Z80 for all symbolic computations. No TI-89 machine is involved.
"""
from nova9_math import *
from machine import cas_bank,check_bank
from cancel import exercise
mp.mp.dps=50
count=Counter()
def close(v,w):
    return abs(v-w)<mp.mpf('1e-29')*(1+abs(v)+abs(w))
def out(s):return ''.join(run(s))
def endpoint(f,lo,hi):
    s='INT('+f+':'+lo+':'+hi+')'
    rows=run(s)
    r=''.join(rows)
    assert r.startswith('INT=') and 'F=' in r,(s,rows)
    val=field(rows,'INT')
    return numeric(parse(val)),r
def nested():
    # For y=x*t the integral over the moving triangle has integrand
    # x*(ln x + ln(m+n*t)). Integrate these two terms separately by
    # quadrature, without differentiating the program's expression.
    for m,n,l,h in itertools.product((1,2,5),(1,3),(0,1),(2,4)):
        f='INT(LN(%d*X+%d*Y):Y:%d*X:%d*X)'%(m,n,l,h)
        reverse=(m+n+l+h)%2
        calc,r=endpoint(f,*(['A','0'] if reverse else ['0','A']))
        assert 'WHERE A>0' in r,(f,r)
        k=mp.quad(lambda t:mp.log(m+n*t),[l,h])
        for a in [mp.mpf('0.125'),mp.mpf('1.1875'),mp.mpf('2.75')]:
            answer=calc(0,0,a,0,0,0,0,0)
            ref=mp.quad(lambda x:x*((h-l)*mp.log(x)+k),[0,a])
            assert close(answer,-ref if reverse else ref),(f,r,answer,ref)
            count['moving domain probes']+=1
        count['nested integrals']+=1
    for m in range(1,7):
        for n in range(1,6):
            f=f'LN(X)^{m}+LN(1-X)^{n}'
            ans,r=endpoint(f,'0','1')
            ref=(-1)**m*math.factorial(m)+(-1)**n*math.factorial(n)
            assert ans(*([0]*8))==ref,(f,r)
            count['two endpoint exact values']+=1
    for p in range(1,5):
        for d in range(1,5):
            f=f'X^{d}*LN(X)^{p}+COS(X)+EXP(X)'
            ans,r=endpoint(f,'0','A')
            for a in [mp.mpf('0.375'),mp.mpf('1.5')]:
                ref=mp.quad(lambda x:x**d*mp.log(x)**p+mp.cos(x)+mp.exp(x),[0,a])
                assert close(ans(0,0,a,0,0,0,0,0),ref),(f,r,ref)
                count['finite summands retained']+=1
    for f in ['LN(X)+1/X:0:1','X^2*LN(X)+X^(-2):0:1','LN(X)/X+1:0:1',
              'LN(X)+1/(1-X):0:1','LN(X)+1/(X^2):1:0','LN(X)+LN(1-X):0:2',
              'LN(X)+1/(X-1/2):0:1','LN(X)^2+LN(1-X)^2:-1:1',
              'INT(LN(X+Y):Y:0:X):X:-1:1','INT(LN(X+Y):Y:0:X):X:0:-1']:
        r=out('INT('+f+')')
        assert r in ('CHECK INTERVAL','UNDEFINED IN REALS','INT=DIVERGES','NO ANTIDERIVATIVE'),(f,r)
        count['poles and invalid intervals']+=1

def products():
    for m,s,a,b in itertools.product([1,2],[-3,-1,1,3],[1,2,4],[1,3,5]):
        g='(%d*X%+d)'%(m,s)
        # The second factor has a unique positive root W(a/b)/a.
        f='SOLVE('+g+'*EXP(-%d*X):%d*X*'%(a,b)+g+')'
        v=out(f)
        assert v.startswith('X=') and ',' in v and 'WHERE' not in v,(f,v)
        values=sorted(numeric(parse(z))(*([0]*8)) for z in v[2:].split(','))
        ref=sorted([-mp.mpf(s)/m,mp.lambertw(mp.mpf(a)/b)/a])
        assert len(values)==2 and all(close(z,w) for z,w in zip(values,ref)),(f,v,values,ref)
        for z in values:
            assert close((m*z+s)*mp.exp(-a*z),b*z*(m*z+s))
            count['roots substituted']+=1
        count['factored products']+=1
    for s,w in {
        'SOLVE((X-A)*(X-B):0)':'X=A,B',
        'SOLVE((X-A)*(X-A):0)':'X=A',
        'SOLVE((X-A)*(2*X+B):0)':'X=-B/2,A',
        'SOLVE((X-A)*EXP(X):-X*(X-A))':'X=A,-W(1)',
        'SOLVE((X-A)*(EXP(X)+X):0)':'X=A,-W(1)',
        'SOLVE(X^2*EXP(X):X)':'X=0,W(1)',
        'SOLVE(X*LN(X):X*2)':'X=EXP(2)WHERE X>0',
        'SOLVE((X+1)*LN(X):-(X+1)*X)':'X=W(1)WHERE X>0',
        'SOLVE((X-2)*X^2:4*(X-2))':'X=2,-2',
        'SOLVE((X-A)*X^2:(X-A)*B)':'X=AX=SQRT(B)WHERE B>=0X=-SQRT(B)WHERE B>=0',
        'SOLVE((X-A)*EXP(X):X-A)':'X=A,0',
        'SOLVE(X-A:(X-A)*EXP(X))':'X=A,0',
        'SOLVE((2*X+1)*EXP(X):3*X*(2*X+1))':'X=-1/2X=-W(-1/3)X=-WM(-1/3)',
        'SOLVE((X+1)*SIN(X):X+1)':'X=-1,2*PI*K+PI/2K INTEGER'}.items():
        actual=out(s)
        assert actual==w,(s,actual,w)
        count['guards and duplicate roots']+=1
def stability():
    for p,s in [('logpolynomial','INT(INT(LN(X+Y):Y:0:X):X:0:A)'),('replace','SOLVE((X-A)*EXP(X):-X*(X-A))')]:
        check_bank(cas_bank(p),s)
        count['corrupted payloads']+=3
        for t in (0,1200000,3400000,8100000):
            assert exercise(s,'enter',t)[0]<3600000
            count['break and rerun']+=1
if __name__=='__main__':
    products()
    print(dict(count),flush=True)
    nested()
    stability()
    print(dict(count))
