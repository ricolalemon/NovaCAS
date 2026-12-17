"""Read the actual LCD rows, reconstruct each finite solution, and
differentiate it in exact arithmetic using an independent CAS."""
from forced import (F,s,x,run,trial,parse,zero,homogeneous,random,Counter,re,Calc,
                    extract,check_bank)
from machine import L
from math import factorial
def exact(v,**names):
    return s.expand(s.sympify(v,locals={'I':s.I,**names}))

def compact(a,b,c,p,iv,rows,point=False):
    text=''.join(rows).replace(' ','')
    prefix='P=RE(EXP(L*X)*SUM(K=R..N+R,C(K)*X^K))'
    assert text.startswith(prefix) and text.endswith('Y=H+P'),rows
    table,rest=text[len(prefix):].split('ALLOTHERZ(D)=0')
    info,terms=table.split('SUM(D=K-R..N,Z(D)*D!*W(D+R-K))/(K!*T)')
    match=re.fullmatch(r'L=(.+)R=([012])N=(\d+)C\(K\)=(2\*)?',info)
    assert match,rows
    root=exact(match[1]);r=int(match[2]);n=int(match[3])
    z={}
    while terms:
        found=re.match(r'Z\((\d+)\)=([^Z]+)',terms)
        assert found,rows
        d=int(found[1])
        assert 0<=d<=n and d not in z,rows
        z[d]=exact(found[2])*(2 if match[4] else 1)
        terms=terms[found.end():]
    assert max(z)==n
    constants,rest=rest.split('W(0)=1W(1)=UW(J)=U*W(J-1)+V*W(J-2)')
    data=re.fullmatch('T=(.*)U=(.*)V=(.*)',constants)
    assert data,rows
    t=exact(data[1])
    assert t!=0
    u,v=(exact(data[i],T=t) for i in [2,3])
    # Reproduce the printed summation with the displayed bounds and
    # weights. This is the solution under test, not the oracle.
    weights=[s.S.One,u]
    for h in range(2,n+1):
        weights.append(s.expand(u*weights[-1]+v*weights[-2]))
    coef={}
    for k in range(r,n+r+1):
        coef[k]=s.expand(sum(z.get(d,0)*factorial(d)*weights[d+r-k]
                             for d in range(k-r,n+1))/(factorial(k)*t))
    poly=sum(v*x**k for k,v in coef.items())
    real,imag=poly.as_real_imag()
    e,w=root.as_real_imag()
    y=s.exp(e*x)*(s.cos(w*x)*real-s.sin(w*x)*imag)
    a,b,c=map(s.Rational,(a,b,c))
    assert zero(a*y.diff(x,2)+b*y.diff(x)+c*y-parse(p)),(p,rows)
    if point:return y,r
    # Rebuild the homogeneous part, including displayed symbolic A/B.
    offsets,other=rest[:-5].split('H=')
    assert bool(offsets)==bool(iv),rows
    if iv:
        initial=coef.get(0,0)
        rate=coef.get(1,0)
        offset=re.fullmatch('A=(.*?)(?:B=(.*))?',offsets)
        assert offset is not None and bool(offset[2])==bool(a),rows
        for name,value in zip('AB',offset.groups()):
            if value is None:continue
            val=exact(value.replace('C(0)','C0').replace('C(1)','C1'),L=root,C0=initial,C1=rate,RE=s.re)
            assert val.is_Rational
            other=re.sub(r'\b'+name+r'\b','('+str(val)+')',other)
    h=homogeneous(other,a,b,c,bool(iv))
    if iv:
        total=y+h
        assert zero(total.subs(x,0)-s.Rational(iv[0])),rows
        if a:assert zero(total.diff(x).subs(x,0)-s.Rational(iv[1])),rows
    return r

def verify(a,b,c,p,iv,counts):
    expr=f':{a}:{b}:{c}:{p}'+''.join(':'+str(v) for v in iv)
    rows=run(expr)
    if rows[0].startswith('P=RE('):
        result=compact(a,b,c,p,iv,rows)
        counts['finite r='+str(result)]+=1
        return
    trial(a,b,c,p,iv)
    counts['expanded']+=1
def large_cases():
    rng=random.Random(489312)
    for i in range(530):
        a,b,c=(F(rng.randrange(-4,5),rng.randint(1,4)) for _ in range(3))
        if not a and not b:b=F(1)
        v=rng.randrange(-3,4)
        w=rng.choice([0,1,2,3,4])
        n=rng.randint(1,12)
        p=rng.choice([f'X^{n}',f'(X^{n}+1)',f'(X^{n}-2X+1)'])
        if v:p+=f'*EXP({v}X)'
        if w:p+='*'+rng.choice(['SIN','COS'])+f'({w}X)'
        if i%6==0:
            a,b,c=1,-2*v,v*v+w*w
        if i%11==0:
            a,b,c=0,1,-v
        iv=tuple(F(rng.randrange(-5,6),rng.randint(1,4)) for _ in range(2 if a else 1)) if i%3 else ()
        yield a,b,c,p,iv
if __name__=='__main__':
    counts=Counter()
    for num,case in enumerate(large_cases()):
        verify(*case,counts)
        if num%100==99:print(num+1,counts,flush=True)
    print('530 higher-degree driven equations and initial values:',counts,flush=True)
    assert sum(counts.values())==530 and counts['expanded']>=368
    counts.clear()
    for v,w in [(1,3),(-1,4),(2,1),(-3,5)]:
        for p in ('COS','SIN'):
            for iv in [(),(0,1)]:
                verify(1,-2*v,v*v+w*w,f'X^24*EXP({v}X)*{p}({w}X)',iv,counts)
    for p in ['X^24*EXP(X)','X^17*EXP(-X/3)*SIN(7X/5)','X^20*EXP(X/25)*COS(X/3)',
              'X^21*EXP(X)*(COS(X)+SIN(X))','X^23*(1/2*COS(X)-SIN(X)/3)']:
        for iv in [(),(0,0)]:
            verify(1,1,1,p,iv,counts)
    assert counts['finite r=1']>0
    print('High-order shifts, fractional frequencies and resonance:',counts,flush=True)
    expr=':1:1:1:X^24*EXP(X):0:0'
    check_bank('ODSUM',expr)
    dev=Calc().type(':1:1:1:X^24*').press('exp').type('X):0:0').press('enter')
    assert dev.expr==expr and extract(dev.m)==run(expr)
    dev.press('ans')
    assert dev.m.memory[L['HELPOPEN']]==2 and not dev.m.memory[L['BASE']+67]
    dev.press('0')
    assert dev.expr==expr and extract(dev.m)==run(expr)
    print('Finite solution cannot be copied with unresolved local variables, 3 damaged modules rejected.')
