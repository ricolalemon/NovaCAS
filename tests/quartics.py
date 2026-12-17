"""Differentiation and quadrature of shifted even quartics over real radicals."""
from machine import run,check_bank
from kernelcheck import verify,formula
import re,random
import mpmath as mp
mp.mp.dps=60
r=random.Random(8161)
def expand(text):
    head,*lets=re.split(r'LET |,(?=[A-Z]=)',text)
    aliases={}
    def apply(s):return re.sub(r'[A-Z]+',lambda match:aliases.get(match[0],match[0]),s)
    for line in reversed(lets):
        key,value=line.split('=')
        assert len(key)==1 and key not in aliases,(text,line)
        aliases[key]='('+apply(value)+')'
    return apply(head)
def denominator(x,b,c):
    return f'({x}^4{b:+}*{x}^2{c:+})'
def cases():
    for b,c in [(0,1),(0,2),(0,3),(0,5),(1,1),(-1,1),(1,2),(2,3),(-2,3),(3,1),(4,1),(-3,1),(-5,2),(0,-2),(0,-3),(1,-1),(-1,-1),(2,-3)]:
        for h in (0,1,-1):
            x='X' if h==0 else f'(X{h:+})'
            for n in ('1','X','(X^2-1)','(X^3+2*X-1)'):
                yield n+'/'+denominator(x,b,c)
    for b,c in ((0,1),(0,2),(1,1),(-1,1),(0,-2),(3,1)):
        q=denominator('X',b,c)
        for a in (-1,1,2):
            yield f'1/((X{a:+})*{q})'
    for _ in range(65):
        h,b,c=[r.randint(-3,3) for _ in range(3)]
        if not c:c=2
        n=f'({r.randint(1,3)}*X^3{r.randint(-2,2):+}*X^2{r.randint(-4,4):+}*X{r.randint(-2,2):+})'
        yield n+'/'+denominator(f'(X{h:+})',b,c)
    yield '1/(X^4+4*X^3+6*X^2+4*X+2)'
def prim():
    failures=[]
    lets=0
    unique=set()
    for f in cases():
        if f in unique:continue
        unique.add(f)
        rows=run(f)
        primitive=''.join(rows).split('I=')[-1]
        lets+=int('LET ' in primitive)
        try:verify(f,expand(primitive),('-2.7227','-.3892','.318','1.4821','3.1002'))
        except Exception as err:
            failures.append((f,primitive))
            if len(failures)<=13: print('FAIL',f,primitive[:51],str(err)[-68:])
    print(len(unique),'quartics and combinations,',lets,'with common terms extracted,',len(failures),'failures')
    return failures
def bounds():
    issues=[]
    n=0
    for b,c in [(0,1),(0,2),(0,3),(0,5),(1,1),(-1,1),(1,2),(2,3),(-2,3),(3,1),(4,1)]:
        for p in ['1','X','X^2']:
            f=p+'/'+denominator('X',b,c)
            for l,h in ((0,mp.inf),(-mp.inf,mp.inf),(-1,2)):
                lo='-INF' if l==-mp.inf else str(l)
                hi='INF' if h==mp.inf else str(h)
                s='::'+f+':'+lo+':'+hi
                got=''.join(run(s)).split('INT=')[-1]
                n+=1
                try:
                    value=formula(expand(got))(mp.mpf(0))
                    want=mp.quad(formula(f),[l,0,h])
                    assert abs(value-want)<mp.mpf('1e-43')*(1+abs(want)),(s,value,want)
                except Exception as err:
                    issues.append((s,got))
                    if len(issues)<=15:print('INT',s,got[:54],str(err)[:92])
    print(n,'quartic integrals,',len(issues),'failures')
    return issues
if __name__=='__main__':
    issues=prim()+bounds()
    assert not issues,issues[:1]
