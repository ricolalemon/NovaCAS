"""Holdout suite chosen after the v8 TI program SHA256 values were frozen."""
import ast,collections,itertools,random,re
import sympy as sp
from machine import run
from kernelcheck import mp,formula,verify
from seriescheck import series
composites=[
 ('3*X^2+5*X+2','6*X+5'),
 ('2*X^3+3*X^2+1','6*X^2+6*X'),
 ('X^5+3*X^2+7','5*X^4+6*X'),
 ('(2*X+1)^3+2','6*(2*X+1)^2'),
 ('(3*X+2)/(X+4)','10/(X+4)^2'),
 ('X/(2*X+3)+2','3/(2*X+3)^2'),
 ('1/(X^2+2)','-2*X/(X^2+2)^2'),
 ('SQRT(2*X+5)','1/SQRT(2*X+5)'),
 ('SQRT(X^2+3)','X/SQRT(X^2+3)'),
 ('LN(3*X+4)','3/(3*X+4)'),
 ('LN(X^2+5)','2*X/(X^2+5)'),
 ('LN(LN(2*X+6))','2/((2*X+6)*LN(2*X+6))'),
 ('1+EXP(3*X-1)','3*EXP(3*X-1)'),
 ('EXP(X^2-X)','(2*X-1)*EXP(X^2-X)'),
 ('EXP(COS(2*X))','-2*SIN(2*X)*EXP(COS(2*X))'),
 ('2+SIN(3*X+1)','3*COS(3*X+1)'),
 ('3-COS(X^2)','2*X*SIN(X^2)'),
 ('COS(X)^2+2','-2*SIN(X)*COS(X)'),
 ('SIN(LN(X+3))+2','COS(LN(X+3))/(X+3)'),
 ('LN(3+SIN(X))','COS(X)/(3+SIN(X))')
]
outer=['SIN(@)','COS(@)','EXP(@)','LN(@)','SQRT(@)','(@)^4','1/(1+(@)^2)','SIN(@)^2']
points=('.1377','.3259','.6183','.8167')
def tests():
    for i,((u,du),op) in enumerate(itertools.product(composites,outer)):
        for x in points:
            a=mp.mpf(x)
            assert formula(u)(a)>0
            assert abs(mp.diff(formula(u),a)-formula(du)(a))<mp.mpf('1e-48')
        for rev in range(2):
            terms=['('+du+')','('+op.replace('@',u)+')']
            s='*'.join(terms[::-1] if rev else terms)
            assert len(s)<=69
            yield i,rev,s
def trial(s):
    rows=run(s)
    text=''.join(rows)
    if 'I=' not in text:return 'no_card',text
    a=text.split('I=',1)[1]
    if 'UNSOLVED' in a:return 'unsolved',a
    if a.startswith('RE(SUM('):
        residue(s,a)
        return 'residue',a
    if 'SUM(' in a:
        assert 'LOCAL' in a
        series(s,a,centres=(points[0],points[-1]),order=6)
        return 'local',a
    assert prove(s,a),(s,a)
    verify(s,a,points)
    return 'finite',a
# Independent symbolic verification on real, regular intervals.
# Do not force logarithm, power or inverse-trigonometric branch rules.
from functools import lru_cache
X=sp.Symbol('X',real=True)
@lru_cache(maxsize=None)
def algebra(s):
    functions={'SQRT':sp.sqrt,'ATAN':sp.atan,'LN':sp.log,'SIN':sp.sin,'COS':sp.cos,'EXP':sp.exp,'ERF':sp.erf,'ERFI':sp.erfi}
    def read(t):
        if isinstance(t,ast.Name):return {'R':X,'X':X,'PI':sp.pi,'C':sp.S.Zero}[t.id]
        if isinstance(t,ast.Call):
            assert len(t.args)==1 and not t.keywords
            return functions[t.func.id](read(t.args[0]))
        if isinstance(t,ast.Constant) and type(t.value)==int:return sp.Integer(t.value)
        if isinstance(t,ast.UnaryOp) and isinstance(t.op,ast.USub):return -read(t.operand)
        assert isinstance(t,ast.BinOp)
        return {ast.Add:sp.Add,ast.Mult:sp.Mul,ast.Sub:lambda a,b:a-b,ast.Div:lambda a,b:a/b,ast.Pow:sp.Pow}[type(t.op)](read(t.left),read(t.right))
    return read(ast.parse(re.sub(r'(?<=\d)(?=[RX(])','*',s.replace('^','**')),mode='eval').body)
@lru_cache(maxsize=None)
def prove(s,a):
    check=sp.diff(algebra(a),X)-algebra(s)
    if check==0 or sp.cancel(check)==0: return True
    check=sp.factor_terms(check)
    if sp.simplify(check)==0:return True
    return sp.simplify(sp.expand_trig(check))==0

def residue(s,a):
    m=re.fullmatch(r'RE\(SUM\(\(([^()]+)\)/\(([^()]+)\)\*LN\(X-R\)\)\)\+CALL R: \(([^()]+)\)=0',a)
    assert m,(s,a)
    x=X
    p,d,q=map(algebra,m.groups())
    assert sp.diff(q,x)==d and sp.gcd(q,d)==1 and sp.degree(p,x)<sp.degree(q,x)
    assert sp.cancel(algebra(s)-p/q)==0
def cases():
    rnd=random.Random(590503)
    for i in range(60):
        n,m=rnd.sample(range(1,9),2)
        if m>n:n,m=m,n
        f=lambda: rnd.choice([-2,-1,1,2,3])
        c,d=f(),f()
        def p(k):return '' if k==0 else 'X' if k==1 else f'X^{k}'
        def j(a,k,rev=False):
            if k==0:return str(a)
            if rev:return f'{p(k)}*({a})' if a<0 else f'{p(k)}*{a}'
            return f'{a}*{p(k)}'
        def show(a,b):
            return (a+'+'+b).replace('+-','-')
        u=show(j(c,n), j(d,m))+'+9'
        u2=show(j(c,n-1), j(d,m-1))+''
        coeffs=c*n,d*m
        import math
        cd=math.gcd(*coeffs)
        a,b=coeffs
        F=('SIN','COS','EXP','SQRT','LN')[i%5]
        t=rnd.choice([2,3,5,-2,-1,-3])
        for kind,inner,grad,scale in [
            ('exact',u, show(j(a,n-1),j(b,m-1)),1),
            ('swap',u, show(j(b,m-1,True),j(a,n-1,True)),1),
            ('mult',u,show(j(t*a,n-1),j(t*b,m-1)),t),
            ('prim',u,show(j(a//cd,n-1),j(b//cd,m-1)),1/cd),
            ('split',u,show(j(a+1,n-1),j(b,m-1))+'-'+p(n-1),1),
            ('factored',u,'X*('+show(j(a,n-2),j(b,m-2))+')' if m>1 else '('+str(a)+')*'+p(n-1)+f'+({b})',1),
            ('prod','X*('+u2+')+9',show(j(a,n-1),j(b,m-1)),1),
            ('miss',u,show(j(a,n-1),j(b+1,m-1)),None)
        ]:
            s=f'({grad})*{F}({inner})'
            assert len(s)<=69
            for x in (mp.mpf('.17'),mp.mpf('.89')):
                du=mp.diff(formula(inner),x)
                err=formula(grad)(x)-du*(mp.mpf(1)/cd if kind=='prim' else scale or 1)
                assert (abs(err)<mp.mpf('1e-45'))==(scale is not None),(s,inner,grad,du,err)
            yield i,kind,s

def polynomial(v):
    terms=[]
    for k,a in reversed(list(enumerate(v))):
        if a:
            term=(str(abs(a)) if not k or abs(a)!=1 else '')+('' if not k else 'X' if k==1 else f'X^{k}')
            terms.append(('-' if a<0 else '+' if terms else '')+term)
    return ''.join(terms) or '0'
def product(a,b):
    v=[0]*(len(a)+len(b)-1)
    for i,t in enumerate(a):
        for j,c in enumerate(b):v[i+j]+=c*t
    return v
def derivative(p):
    return [k*t for k,t in enumerate(p) if k]
def quotient_cases():
    rng=random.Random(28110522)
    for n,m in [(1,1),(2,1),(1,2),(2,2),(3,1),(3,2),(4,1)]:
        tested=set()
        for i in range(3000):
            a=[rng.randint(5,9)]+[rng.randint(-2,3) for _ in range(n-1)]+[rng.randint(1,3)]
            b=[rng.randint(4,9)]+[rng.randint(-1,2) for _ in range(m-1)]+[rng.randint(1,2)]
            d=[p-q for p,q in zip(product(derivative(a),b),product(a,derivative(b)))]
            if not any(d) or sum(a)<1:continue
            A,B,D=map(polynomial,(a,b,d))
            u=f'({A})/({B})'
            v=f'({D})/({B})^2'
            func=['SIN','COS','EXP','SQRT','LN'][len(tested)%5]
            s=f'({v})*{func}({u})'
            if len(s)>69 or u in tested: continue
            tested.add(u)
            for point in ('.172','.513','.792'):
                x=mp.mpf(point)
                assert formula(u)(x)>0 and abs(mp.diff(formula(u),x)-formula(v)(x))<mp.mpf('1e-46')
            yield str(n)+'/'+str(m),s
            if len(tested)==50:break
        assert len(tested)==50

def run_checks():
    primary=collections.Counter()
    expanded=collections.Counter()
    negative=collections.Counter()
    for i,rev,s in tests():
        k,a=trial(s)
        assert k in ('finite','residue'),(s,a)
        primary[k]+=1
    assert sum(primary.values())==320
    print('20 inner functions, 8 outer functions, 2 orders:',dict(primary))
    for i,cat,s in cases():
        rows=run(s)
        result=''.join(rows)
        assert 'I=' in result,(s,rows)
        a=result.split('I=',1)[1]
        if cat=='miss':
            # One coefficient is off by one. An alternative solution is
            # admissible only if it differentiates to the changed input.
            if 'UNSOLVED' in a:negative['unsolved']+=1
            elif 'LOCAL' in a:
                series(s,a,centres=('.137','.813'),order=6)
                negative['local']+=1
            else:
                assert prove(s,a),(s,a)
                verify(s,a,('.057','.328','.585','.784','.913'))
                negative['finite']+=1
        else:
            assert prove(s,a),(s,a)
            verify(s,a,('.057','.328','.585','.784','.913'))
            expanded[cat]+=1
    assert list(expanded.values())==[60]*7 and sum(negative.values())==60
    print('60 polynomial families in 7 forms:',dict(expanded),'perturbations:',dict(negative))
    quotients=collections.Counter()
    for degrees,expr in quotient_cases():
        answer=''.join(run(expr)).split('I=')[-1]
        assert prove(expr,answer),(expr,answer)
        verify(expr,answer,('.172','.319','.513','.792'))
        quotients[degrees]+=1
    assert list(quotients.values())==[50]*7
    print('Quotient rule cases by degree pair',dict(quotients))
    print('Real derivative identities checked independently in addition to point samples.')
if __name__=='__main__':run_checks()
