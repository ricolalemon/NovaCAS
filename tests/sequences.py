"""Numeric folds against Fraction. Symbolic results against a discrete derivative."""
import re,random,math
import sympy as sy
from fractions import Fraction as Q
from machine import run,check_bank,extract,L
from ui import Calc
rng=random.Random(903582)
X,Y,A=sy.symbols('X Y A')
def poly(s):
    s=re.sub(r'(?<=[\dXYA)])(?=[XYA(])','*',s)
    return sy.sympify(s.replace('^','**'),locals={'X':X,'Y':Y,'A':A})
def answer(s):
    r=run(s)
    assert r[0].startswith('Y='),(s,r)
    return ''.join(r).split('X=NONE')[0][2:]
def exact(s,f):
    t=answer(s)
    assert t==str(f),(s,str(f),t)
def folded(fn,l,h,product):
    if h<l-1:
        v=folded(fn,h+1,l-1,product)
        return Q(1,v) if product else -v
    return (math.prod if product else sum)(fn(Q(i)) for i in range(l,h+1))
def numeric():
    n=0
    for i in range(80):
        l,h=rng.randrange(-16,17),rng.randrange(-16,17)
        a=rng.randrange(1,17)
        b=rng.randrange(1,13)
        c=rng.randrange(1,5)
        p=f'({a}X^{c}+1)/({b}+X^2)'
        q=f'(X^2+{a})/({b}+X^2)'
        exact(f'SUM({p}:{l}:{h})',folded(lambda x:(a*x**c+1)/(b+x*x),l,h,False))
        exact(f'PROD({q}:{l}:{h})',folded(lambda x:(x*x+a)/(b+x*x),l,h,True))
        exact(f'SUM(({a}/{b})^X:{l}:{h})',folded(lambda x:Q(a,b)**int(x),l,h,False))
        n+=3
    for i in range(18):
        for l,h in [(1,32767),(-32767,32767),(-211,1700),(500,-335),(127,7),(-33,-211)]:
            # Independent exact finite summation, including Karr's convention.
            want=sy.summation(X**i,(X,l,h))
            exact(f'SUM(X^{i}:{l}:{h})',want)
            n+=1
    for i in range(28):
        a,b=rng.randrange(2,15),rng.randrange(2,18)
        l,h=rng.randint(-700,0),rng.randint(100,700)
        p=f'X^5/{a}-X^4/{b}+{b}X-2'
        exact(f'SUM({p}:{l}:{h})',sy.summation(poly(p),(X,l,h)))
        n+=1
    for s,v in [('SUM(X:7:3)',-15),('PROD(X:7:3)',Q(1,120)),('PROD(X:1:100)',math.factorial(100)),
                ('SUM(2^X:0:200)',2**201-1),('SUM(1/X:1:10)',Q(7381,2520)),
                ('SUM(1/(X*(X+1)):1:100)',Q(100,101)),('PROD(1+1/X:1:50)',51),
                ('SUM(0:1:32767)',0),('SUM(1/X:2:1)',0),('PROD(1/X:2:1)',1),
                ('SUM(X^-1:-2:-1)',Q(-3,2)),('PROD((-1)^X:-3:2)',-1),
                ('SUM(X^X:1:12)',sum(j**j for j in range(1,13))),
                ('SUM(X^2:2+1:2^2)',25)]:
        exact(s,v)
        n+=1
    print(n,'integer and rational sum/product comparisons passed')
def symbolic():
    n=0
    for i in range(18):
        for x in (X,Y,A):
            expr=f'SUM(X^{i}:1:{x})'
            p=poly(answer(expr))
            assert sy.expand(p-p.subs(x,x-1)-x**i)==0 and p.subs(x,0)==0,(expr,p)
            n+=1
    for i in range(42):
        a,b,c=rng.randint(1,4),rng.randint(1,4),rng.randint(1,3)
        power=rng.randint(1,4)
        f=f'({a}X+{b}Y-{c}A)^{power}'
        g=poly(f)
        for l,h in [(1,X),(X,X),(X,2),(Y,A),(-1,Y),(0,3)]:
            s=f'SUM({f}:{l}:{h})'
            p=poly(answer(s))
            t=sy.Dummy('t')
            want=sy.summation(g.subs(X,t),(t,l,h))
            assert sy.expand(p-want)==0,(s,p,want)
            n+=1
    print(n,'polynomial antidifferences and parameter-dependent limits checked')
def guards():
    for s in ['SUM(1/X:-4:3)','SUM(1/(X-1):1:100)','PROD(X:2:-1)','SUM(X:1:0.5)','PROD(X:1:)',
              'SUM(X:1:)','SUM(X:1:2:3)','SUM(X:1:1)+5','SUM(X:X:2','SUM(X:1:2))','SUM(:1:2)']:
        assert not run(s)[0].startswith('Y='),(s,run(s))
    for bank,s in [('OPERATORS','SUM(X:1:Y)'),('SPARSE','SUM(X:1:Y)'),('DISCRETE','SUM(X^3:1:A)'),
                   ('WIDEQ','SUM(X^2:1:10000)'),('WIDEQ','PROD(X:1:50)'),('SERIESUM','SUM(1/X:1:40)')]:
        check_bank(bank,s)
    print('11 malformed and singular inputs, 18 damaged payloads rejected')
if __name__=='__main__':
    numeric()
    symbolic()
    guards()
    c=Calc().press('clear').press('catalog').press('left').press('1').type('X^2:1:A)').press('enter')
    assert c.expr=='SUM(X^2:1:A)' and extract(c.m)==['Y=A^3/3+A^2/2+A/6']
    c.press('ans').press('1')
    assert c.expr=='A^3/3+A^2/2+A/6'
    c.press('clear').press('catalog').press('left').press('2').type('1+1/X:1:50)').press('enter')
    assert extract(c.m)==['Y=51']
    c.press('mode')
    assert c.done
