"""Recover each displayed real branch, check the original residual, and
independently enumerate the expected roots for generated inverse problems."""
from machine import run,check_bank
from itertools import product
import mpmath as mp,re
mp.mp.dps=56
ctx={'SIN':mp.sin,'COS':mp.cos,'TAN':mp.tan,'EXP':mp.exp,'LN':mp.log,'PI':mp.pi,
     'ASIN':mp.asin,'ACOS':mp.acos,'ATAN':mp.atan,'ABS':abs,'SQRT':mp.sqrt,'N':mp.mpf,
     'ROOT':lambda n,x:mp.sign(x)*mp.root(abs(x),int(n))}
def value(s,**params):
    assert re.fullmatch(r'[A-Z0-9()+*/^.,-]+',s),s
    s=re.sub(r'(?<![A-Z])([0-9]+(?:\.\d+)?)',r'N("\1")',s.replace('^','**'))
    return eval(s,{'__builtins__':{}},dict(ctx,**params))
def roots(s):
    out=run(s)
    p=next(i for i,r in enumerate(out) if r.startswith('X='))
    q=next(i for i,r in enumerate(out) if r.startswith('D='))
    return ''.join(r.ljust(24) for r in out[p:q])[2:].strip()
def close(x,y=0):
    return abs(x-y)<mp.mpf('1e-32')*(1+abs(y))
def dedup(vals):
    unique=[]
    for x in vals:
        if not any(close(x,v) for v in unique):unique.append(x)
    return unique
bad=[]
n=subs=empty=0
def check(s,want=None):
    global n,subs,empty
    try:
        text=roots(s)
        assert text and 'SOLVED' not in text and 'LIMIT' not in text and 'RANGE' not in text
        ans=[]
        for branch in ([] if text=='NONE' else text.split(' OR ')):
            term,*conditions=branch.split(' IF ')
            signs=re.findall(r' ([STUV])=±1',term)
            term=re.sub(r' [STUV]=±1','',term)
            for k in range(-2,3) if 'K' in branch else [0]:
                for t in product([-1,1],repeat=len(signs)):
                    args=dict(zip(signs,t),K=k)
                    def ok(test):
                        e,op,v=re.split('(<=|>=|!=|>)',test)
                        a=value(e,**args)
                        return {'<=':a<=int(v),'>=':a>=int(v),'!=':a!=int(v),'>':a>int(v)}[op]
                    if not all(ok(c) for c in conditions):continue
                    x=value(term,**args)
                    assert mp.isfinite(x) and close(mp.im(x)),x
                    x=mp.re(x)
                    residual=value(s,X=x)
                    assert close(residual),(residual,x)
                    ans.append(x)
        if want is not None:
            got=dedup(ans)
            ref=dedup(want)
            assert len(got)==len(ref) and all(any(close(x,y) for x in got) for y in ref),(got,ref)
        else:assert ans
        n+=1
        subs+=len(ans)
        empty+=not ans
    except Exception as e:
        bad.append((s,locals().get('text'),str(e)[:86]))
        if len(bad)<=10:print('FAIL',bad[-1])
for a,b in [(1,0),(2,1),(-1,3),(-3,-1),(4,-2)]:
    for r1,r2 in product(range(-3,4),repeat=2):
        if r1+r2==0 or r1>r2:continue
        u=f'({a}*X{b:+})'
        p,q=-(r1+r2),r1*r2
        for fname,inv,admit in [('EXP',mp.log,lambda y:y>0),('LN',mp.exp,lambda y:True),
                                ('SQRT',lambda y:mp.mpf(y)**2,lambda y:y>=0)]:
            f=fname+u
            expected=[(inv(t)-b)/a for t in (r1,r2) if admit(t)]
            check(f'{f}^2{p:+}*{f}{q:+}',expected)
            if fname=='EXP':
                check(f'EXP({2*a}*X{2*b:+}){p:+}*{f}{q:+}',expected)
        check(f'LN(X^2{p:+}*X{q+1:+})',[r1,r2])
        check(f'EXP(X^2{p:+}*X{q:+})-1',[r1,r2])
for a,b,c in product([1,2,-1,-2],[1,-2,3,-4],[1,-2,3,4]):
    for v,fn in [(mp.e,'LN({})-1'),(mp.log(3),'EXP({})-3'),(mp.mpf(4),'SQRT({})-2')]:
        s=fn.format(f'{a}*X^2{b:+}*X{c:+}')
        d=b*b-4*a*(c-v)
        expected=[] if d<0 else [(-b+j*mp.sqrt(d))/(2*a) for j in (-1,1)]
        check(s,expected)
for s in ['SIN(X^2+X)','SIN(X)^2-SIN(X)-1','COS(X)^2+COS(X)-1','SIN(X)^2-3*SIN(X)+2',
          'SIN(X)^2-SIN(X)','LN(X^4-3*X^2+3)','LN(X^6-3*X^3+3)','SIN(2*X^2+X)-1/2',
          'EXP(X)^2+2*EXP(X)-1','EXP(2*(2*X+1))-5*EXP(2*X+1)+6','LN((X+1)*(X+2))-2']:
    check(s)
for s in ['SIN(X)+X','COS(X^2)-X','EXP(4*X+3)-5*EXP(2*X+1)+6','LN((X+1)/(X+1))','EXP(X)+LN(X)-1']:
    assert roots(s)=='UNSOLVED',(s,roots(s))
print(n,'structural reductions,',subs,'original equation checks,',empty,'empty real sets,',len(bad),'failures')
assert not bad,bad[:3]
check_bank('QUADRATIC','LN(X^2+X)-1')
