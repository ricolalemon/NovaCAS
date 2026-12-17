"""Verify the device's complete expression and both scalar constraints.
Build the solution from printed rows only; no access to internal ODE state."""
from forced import F, s, x, k, run, re, parse, zero, Counter, Calc, extract, check_bank, random, env
from machine import L
from functools import lru_cache
from odesum import compact
def read(rows):
    out={}
    for line in rows:
        if line[:2] in ('P=','A=','B=','M=','Q=','S=','H=','Y=') or line.startswith('G(X)='):
            tag,last=line.split('=',1)
            assert tag not in out,(rows,tag)
            out[tag]=last
        else:out[tag]+=line
    assert out.pop('Y')=='H+P'
    return out
def value(v,p):
    v=v.replace("P'(","PD(")
    return s.sympify(v,locals=dict(P=lambda q:p.subs(x,q),PD=lambda q:p.diff(x).subs(x,q),C1=k))

def compiled(src,**extra):
    return s.sympify(src.replace('^','**'),locals={**env,**extra})
def verify(a,b,c,f,points,counts):
    text=f':{a}:{b}:{c}:{f}::'+':'.join(str(v) for v in points)
    rows=run(text)
    assert len(rows)>1,(text,rows)
    z=read(rows)
    if rows[0].startswith('P=RE('):
        p,r=compact(a,b,c,f,(),rows,point=True)
        counts['also finite']+=1
    else:
        p=parse(z['P'])
    a,b,c=map(s.Rational,(a,b,c))
    assert zero(a*p.diff(x,2)+b*p.diff(x)+c*p-parse(f)),(text,rows)
    v=list(map(s.Rational,points))
    q,d=(z['Q'].split(' D=')+[None])[:2]
    q=compiled(q)
    assert zero(q-x+v[0]),rows
    if d is not None:d=compiled(d)
    assert bool(d)==(len(v)==4 and v[2]!=v[0]),rows
    if d:assert d==v[2]-v[0],(d,v)
    speed=compiled(z.get('M','0'))
    freq=compiled(z.get('S','0'))
    assert speed.is_Rational and s.expand(freq**2).is_Rational
    a0=value(z['A'],p)
    a1=value(z.get('B','0'),p)
    args={}
    if 'G(X)' in z:
        assert d
        g=compiled(z['G(X)'],S=freq)
        args['G']=lambda q:g.subs(x,q)
        assert g.subs(x,d)!=0,(text,rows)
    symA,symB=s.symbols('aa bb',real=True)
    h=compiled(z['H'],Q=q,A=symA,B=symB,M=speed,S=freq,D=d,**args)
    assert zero(a*h.diff(x,2)+b*h.diff(x)+c*h),(text,rows,h)
    # Test both independent constants before inserting any solution.
    def at(t,order=0):return h.diff(x,order).subs(x,t)
    assert zero(at(v[0])-symA)
    assert zero(a0+p.subs(x,v[0])-v[1]),(text,rows)
    if d:
        assert zero(at(v[2])-symB),(text,rows)
        assert zero(a1+p.subs(x,v[2])-v[3]),(text,rows)
        counts['two points']+=1
    elif len(v)==4:
        assert v[0]==v[2] and v[1]==v[3] and a1==k and zero(at(v[0],1)-symB)
        counts['free']+=1
    elif a:
        assert zero(at(v[0],1)-symB),(text,rows)
        assert zero(a1+p.diff(x).subs(x,v[0])-v[2]),(text,rows)
        counts['second order']+=1
    else:
        assert not h.has(symB) and len(v)==2
        counts['first order']+=1
    assert bool(k in a0.free_symbols or k in a1.free_symbols)==(len(v)==4 and v[0]==v[2])
    if any("P(" in t or "P'(" in t for t in (z['A'],z.get('B',''))):counts['symbolic data']+=1
    else:counts['evaluated data']+=1

if __name__=='__main__':
    counts=Counter()
    for a,b,c in [(0,-2,0),(0,1,3),(0,F(3,2),-1),(1,0,1),(-2,3,1),(1,-2,1),(1,0,0),(1,3,0),(F(3,2),0,F(1,3)),(1,1,-1)]:
        for f in ['0','X^2-3X+1','2*X^4','X/2-1/3','EXP(X)','COS(X)','X*SIN(2X)','X*EXP(-X)','SINH(X)']:
            verify(a,b,c,f,(-1,F(-1,2),2) if a else (1,0),counts)
            if a:verify(a,b,c,f,(F(1,2),3,F(-1,3),-2),counts)
    print('Directed equations',counts,flush=True)
    rng=random.Random(634022)
    def r():return F(rng.randint(-4,4),rng.choice([1,1,1,2]))
    for i in range(180):
        a,b,c=r(),r(),r()
        if not (a or b):b=F(1)
        start,y=r(),r()
        p=(start,y)
        if a:p+=((start+F(rng.choice([-4,-1,1,2]),3),r()) if i%2 else (r(),))
        f=rng.choice(['0','X','1','X^3-X+1','X^2+1','SIN(X)','EXP(2X)','COS(2X)','X*EXP(-X)'])
        verify(a,b,c,f,p,counts)
    for f in ('0','X^2','SIN(X)'):
        verify(1,2,1,f,(F(1,3),2,F(1,3),2),counts)
    for f in ('X^24*EXP(X)*COS(3X)','X^23*EXP(-X)*SIN(3X)'):
        verify(1,-2,10,f,(1,2,3,4),counts)
    verify(1,2,1,'X^3',(3000,1,2),counts)
    print('Rational interface verification:',counts,flush=True)
    assert sum(counts[x] for x in ('first order','second order','two points','free'))==339
    for tail in ['1:2:1:3','1/2:3:2/4:0','-3:-1:-3:0']:
        assert run(':1:0:1:X::'+tail)==['SAME POINT: NO SOLUTION']
    for bad in [':1:2:1:F::1:2:3',':1:0:1:0::1:2',':0:1:1:X::1:2:3',':1:2:1:0::1:2:3:4:5',':1:0:1:0::X:0:0',':1:0:0:0::1:2:X:3',':1:0:0:0::1:2:1:1/0',':1:0:1:SIN(X)::2:A:0']:
        assert not any(t.startswith('Y=') for t in run(bad)),(bad,run(bad))
    v=':1:0:1:0::1:2:3:4'
    check_bank('ODPOINT',v)
    c=Calc().type(v).press('enter')
    assert extract(c.m)==run(v)
    c.press('ans')
    assert not c.m.memory[L['BASE']+67]
    assert c.press('0').expr==v and c.press('mode').done
    print('Three inconsistent conditions, eight invalid equations, three corrupted-bank tests and keypad verified.')
