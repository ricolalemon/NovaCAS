"""Prove every boundary and compare membership with direct evaluation.
The reference keeps N and D separate, including every cancelled pole.
"""
import random,re
import sympy as sp
from machine import run,check_bank,extract
from ui import Calc

X=sp.Symbol("X")
rng=random.Random(4491)
ops=["GT","GE","LT","LE","EQ","NE"]
def poly(s):
    return sp.Poly(s.replace('^','**'),X,domain=sp.QQ)
def rational(s):
    if s in ('-INF','INF'):return -sp.oo if s[0]=='-' else sp.oo
    return sp.Rational(s)

def pairs():
    yield from [('0','1'),('1','1'),('0','X^2-1'),('-1','X^2-2'),
        ('X^2-1','X-1'),('X^2-1','1-X'),('(X-1)^2','(X-1)^2'),
        ('X^2-2','X^2-2'),('(X^2-2)^3','X^2-2'),
        ('(X-1)^4','(X+1)^4'),('(X-1)^3','(X-1)^2'),
        ('3*X-5','1'),('X/2+1/3','X/5-1/7'),('X-32767','1'),
        ('(13*X-1)*(29*X+1)','1'),('X^2-32761','1'),
        ('(X+2)^2*(X-3)^3','X^2+2'),('X^5-X-1','X^2-2'),
        ('(X^2-X-1)^2','(X^2+X-1)^2'),
        ('(X^2-2*X-7)^2','(X+1)^3'),
        ('X^4-7*X^2+12','X^2-3'),('X^14','X^2+1'),('X^15+1','X^15-1'),('X^2-2','X^2-3'),('X^2-2','(X^2-2)*(X^2-3)'),('X^6-9*X^4+11*X^2-1','1')]
    for n in range(2,16):
        for f in (f'X^{n}-1',f'X^{n}+1',f'X^{n}-8',f'X^{n}-X-1',f'X^{n}+X+1'):
            yield f,'1'
        for _ in range(4):
            def choose(n):
                poly='+'.join(f'{rng.choice([-3,-2,-1,1,2,3])}*X^{k}' for k in sorted(set([n]+[rng.randint(1,n) for i in range(2)]),reverse=True))
                return (poly+'+'+str(rng.randint(-3,3))).replace('+-','-')
            yield choose(n),choose(rng.randint(1,15-n)) if n<15 else '1'
    for _ in range(85):
        a,b,c,d=[rng.randint(-4,4) for i in range(4)]
        p,q,r=[rng.randint(1,3) for i in range(3)]
        N=f'(X+{a})^{p}*(X+{b})^{q}'.replace('+-','-')
        D=f'(X+{c})^{r}*(X+{d})'.replace('+-','-')
        yield N,D

def verify(n,d):
    N,D=map(poly,(n,d))
    f=f'({n})/({d})' if d!='1' else n
    ref=sp.intervals([N,D],eps=sp.Rational(1,100000))
    roots=[row[0] for row in ref]
    prod=(N*D if not N.is_zero else D).sqf_part()
    exact={-sp.oo:0,sp.oo:len(ref)+1}
    def locate(q):
        if q not in exact:
            assert prod.eval(q)==0,(q,f)
            i,=[i for i,(lo,hi) in enumerate(roots,1) if lo<=q<=hi]
            exact[q]=i
        return exact[q]
    def value(q):
        y=N.eval(q)/D.eval(q)
        return int(sp.sign(y))
    signs=[value((u+v)/2) for u,v in zip([roots[0][0]-2]+[r for l,r in roots],[l for l,r in roots]+[roots[-1][1]+2])] if roots else [value(0)]
    for op in ops:
        expr=op+'('+f+')'
        z=''.join(run(expr))
        assert z.startswith('X='),(expr,z)
        parts=re.split('(?=R[0-9]+=)',z[2:])
        labels={}
        for part in parts[1:]:
            k,definition=part.split('=')
            idx=int(k[1:])
            assert 1<=idx<=len(ref)
            if definition.startswith(('N(','D(')):
                lo,hi=map(rational,definition[2:-1].split(','))
                assert lo<hi
                count=prod.count_roots(lo,hi)
                if lo.is_finite and prod.eval(lo)==0:count-=1
                if hi.is_finite and prod.eval(hi)==0:count-=1
                assert count==1,(z,f,count)
                assert idx==(1 if lo==-sp.oo else prod.count_roots(-sp.oo,lo)+1),(z,f,idx)
                assert (definition[0]=='D')==(1 in ref[idx-1][1]),(z,f)
            else:
                m=re.fullmatch(r'(-?\d+(?:/\d+)?)?([+-]?)SQRT\((\d+(?:/\d+)?)\)',definition)
                assert m,(definition,z)
                c=sp.Rational(m[1] or '0')
                r=sp.Rational(m[3])
                assert r>0 and (prod % sp.Poly((X-c)**2-r,X,domain=sp.QQ)).is_zero
                root=c+(-1 if m[2]=='-' else 1)*sp.sqrt(r)
                lo,hi=roots[idx-1]
                assert lo<=root<=hi,(root,lo,hi,z)
            labels[k]=idx
        def pos(s):return labels[s] if s in labels else locate(rational(s))
        wanted=[]
        alt=-1 if op[0]=='L' else 1
        for i,sign in enumerate(signs):
            if op in ('EQ','NE'):
                wanted.append((sign==0)==(op=='EQ'))
                if i<len(ref):want=(op=='EQ')
            else:
                wanted.append(alt*sign>0 or sign==0 and op[1]=='E')
                if i<len(ref):want=op[1]=='E'
            if i<len(ref):wanted.append(want and 1 not in ref[i][1])
        actual=[parts[0]=='ALL']*len(wanted)
        if parts[0] not in ('ALL','NONE'):
            end=-2
            for span in parts[0].split('U'):
                assert span[0] in '[(' and span[-1] in '])',(expr,z)
                i,j=map(pos,span[1:-1].split(','))
                u=2*i-1+int(span[0]=='(')
                v=2*j-1-int(span[-1]==')')
                assert 0<=u<=v<len(actual) and u>end+1,(expr,z,u,v,end)
                actual[u:v+1]=[True]*(v-u+1)
                end=v
        assert wanted==actual,(expr,z,ref,wanted,actual)
        yield len(signs),len(roots),len(labels)
def check():
    failed=[]
    count=points=bounds=labels=0
    for n,d in pairs():
        try:
            for p,b,l in verify(n,d):
                count+=1
                points+=p
                bounds+=b
                labels+=l
        except Exception as e:
            failed.append((n,d,e))
            print('failure',n,d,type(e).__name__,str(e)[:130])
            if len(failed)>=15:break
    print(count,'real comparisons',points,'open cells',bounds,'critical points',labels,'root certificates',len(failed),'failed')
    if failed:raise failed[0][2]
    for op in ops:
        c=Calc().press('clear').press('catalog').press('left').press('left').press(str([2,3,4,5,8,9][ops.index(op)])).type('(X^2-1)/(X-1))').press('enter')
        assert c.expr==op+'((X^2-1)/(X-1))' and extract(c.m)==run(c.expr)
    for s in ['0^0','1/0','(X-X)^0','1/(X-X)','SIN(X)','Y','X-I','X^16','X^16/(X^2+1)','X:Y','X:1:2','X:1/0','X:SQRT(2)']:
        assert not ''.join(run('GE('+s+')')).startswith('X='),s
    for key,want in [('EQ((X^2-1)/(X-1):2)','NONE'),('NE((X^2-1)/(X-1):2)','(-INF,1)U(1,INF)'),
                     ('EQ((X^2-1)/(X-1):X+1)','(-INF,1)U(1,INF)'),('NE(1/X:1/X)','NONE'),
                     ('EQ(1/X:1/X)','(-INF,0)U(0,INF)'),('EQ(1/(1/X))','NONE'),
                     ('NE(1/(1/X))','(-INF,0)U(0,INF)'),('EQ((X-1)^4)','[1,1]'),
                     ('NE(X^2:4)','(-INF,-2)U(-2,2)U(2,INF)'),('EQ(X^2:4)','[-2,-2]U[2,2]'),
                     ('GT(1/(1/X))','(0,INF)'), ('GE((1/X)^0)','(-INF,0)U(0,INF)'),
                     ('GE((X-1)^0)','(-INF,1)U(1,INF)'),('GE(X^0)','(-INF,0)U(0,INF)'),('LE(1/X:1/X)','(-INF,0)U(0,INF)'),
                     ('GE(X^2:9)','(-INF,-3]U[3,INF)'),('LT(1/(X/(X-1)))','(0,1)'),
                     ('GE(1/(X-2)-1/(X-2))','(-INF,2)U(2,INF)'),('GE(0*(1/X))','(-INF,0)U(0,INF)'),('LT(1/X+2/(X-1))','(-INF,0)U(1/3,1)'),('LE((X-1)^2)','[1,1]')]:
        text='X='+want
        assert run(key)==[text[i:i+24] for i in range(0,len(text),24)],key
    for bank in ['OPERATORS','TELESCOPE','SIGNCHART']:check_bank(bank,c.expr)
    print('Invalid domains, cancellation, keypad and 9 damaged payload tests passed.')
if __name__=='__main__':check()
