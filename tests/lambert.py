"""Verify real branch counts and substitute the *printed* W roots
into the original, unsimplified expression at high precision."""
from itertools import product
from collections import Counter
from machine import run,check_bank
from kernelcheck import formula,verify,functions,symbols
import mpmath as mp
mp.mp.dps=78
functions['W']=lambda *a:mp.lambertw(a[-1],int(a[0]) if len(a)==2 else 0)
def root(s):
    rows=run(s)
    text=''.join(rows)
    assert 'X=' in text and 'D=' in text,(s,rows)
    return text.split('X=',1)[1].split('D=',1)[0].replace(' ','')
failures=[]
tally=Counter()
done=set()
def check(s,z,exact=None):
    if s in done:return
    done.add(s)
    ans=root(s)
    try:
        if exact is not None:assert ans==exact
        count=1 if z>=0 or abs(z+1/mp.e)<mp.mpf('1e-68') else 2 if z>-1/mp.e else 0
        if 'IF' in ans:
            assert 'K=0,-1IFZ>=-1/EXP(1)Z=' in ans
            prefix,guard=ans.split('IFZ>=-1/EXP(1)Z=')
            arg=formula(guard)(0)
            assert abs(z-arg)<mp.mpf('1e-57')*(1+abs(z)),(arg,z)
            ans=prefix.replace('Z','('+guard+')') if count else 'NONE'
            tally['guard']+=1
        if not count:
            assert ans=='NONE'
            tally['no']+=1
            return
        both='K=0,-1' in ans
        assert both==(count==2),(count,both,z)
        roots=[]
        for k in ([0,-1] if both else [0]):
            env=ans.split('K=0,-1')[0].replace('K',str(k))
            x=formula(env)(0)
            assert abs(mp.im(x))<mp.mpf('1e-28')
            value=formula(s)(mp.re(x))
            assert abs(value)<mp.mpf('1e-43')*(1+abs(x)),(x,value)
            roots.append(x)
            tally['substitutions']+=1
        if both:assert abs(roots[1]-roots[0])>mp.mpf('1e-38')
        tally['two' if both else 'one']+=1
    except Exception as e:
        failures.append((s,ans,str(e)))
        print('BAD',s,ans[:110],str(e)[:70])
check('2^(-X)-X',mp.log(2),'W(LN(2))/LN(2)')
check('X*EXP(X)-1',1,'W(1)')
check('LN(X)+X',1,'W(1)')
check('X^X-2',mp.log(2),'EXP(W(LN(2)))')
check('EXP(X)-X',-1,'NONE')
check('2^X-X',-mp.log(2),'NONE')
check('X^X-1/2',-mp.log(2),'NONE')
check('EXP(X-1)-X',-1/mp.e,'1')
for n in range(3674,3685):check(f'X*EXP(X)+{n}/10000',-mp.mpf(n)/10000)
for m,c in product((-3,-1,1,2),(-2,-1,1,3)):
    for b,d in ((-1,2),(0,0),(2,-1)):
        v=f'({m}*X{b:+})'
        u=f'({c}*X{d:+})'
        for base,fun in [(mp.e,'EXP('+v+')'),(mp.mpf(2),'2^'+v),(mp.mpf('0.5'),'(1/2)^'+v)]:
            t=mp.mpf(m)/c*mp.log(base)
            z=-t*mp.exp(b*mp.log(base)-t*d)
            check(f'{fun}-{u}',z)
            check(f'{u}-{fun}',z)
            for r in (-2,1):
                check(f'{u}*{fun}{-r:+}',r*t*mp.exp(t*d-b*mp.log(base)))
            if base==mp.e:
                check(f'LN({u})-{v}',z)
                check(f'{v}-LN({u})',z)
                check(f'{m}*X*EXP({v})-2',2*mp.exp(-b))
for c,d in [(-2,1),(1,0),(3,-2)]:
    for k in (-2,1,3):
        for r in ('2','1/2','4/5','3/4','7/6'):
            u=f'({c}*X{d:+})'
            v=f'({k*c}*X{k*d:+})'
            value=formula(r)(0)
            check(f'{u}^{v}-{r}',mp.log(value)/k)
            check(f'{v}*LN({u})-{r}',value/k)
            check(f'LN({u})*{v}+{r}',-value/k)
for s in ['X^2+EXP(X)','X*EXP(X)+X+1','(X+1)*LN(X)-1','X^X-X',
          'SIN(X)+X','2^X-X^2','LN(X)*LN(X)-X','EXP(X)-SIN(X)','EXP(X)-1/X^2+1']:
    assert root(s)=='UNSOLVED',(s,root(s))
for a,m,b in product((2,3,5),(-2,-1,1,3),(-2,0,1)):
    s=f'{a}^({m}*X{b:+})-X'
    verify(s,''.join(run(s)).split('I=')[-1],('-.7','.13','1.3'))
print(len(done),'Lambert equations',dict(tally),len(failures),'failed')
assert not failures,failures[:3]
assert tally['two']>50 and tally['no']>50 and tally['guard']<50
for b in ['LAMBERT','BRANCH']:check_bank(b,'2^(-X)-X')
