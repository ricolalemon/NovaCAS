"""Independent checks of parameter cases, real roots, bounds, sums and jets.
Only the packaged Z80 returns answers. A fresh machine is used for each case.
"""
import re,random,sys
import sympy as sp
import mpmath as mp
from collections import Counter
from machine import run
from nova9_math import parse, numeric, indices, X,Y,A,B,T,N, symbols
K=sp.Symbol('K',integer=True)
symbols['K']=K
counts=Counter()
def result(group,s):
    rows=run(s)
    counts[group]+=1
    return ''.join(rows)
def equals(a,b):
    return sp.cancel(sp.expand(a-b))==0 or sp.simplify(a-b)==0
def roots(s,expected,tag='finite roots'):
    text=result(tag,s)
    # K is the integer parameter and not an additional unknown.
    seq=re.split(r'WHERE |IF |K INTEGER',text)[0].split('X=')[1:]
    actual=[parse(r) for t in seq for r in t.split(',')]
    assert len(actual)==len(expected),(s,actual,expected)
    for e in expected:
        for j,r in enumerate(actual):
            if equals(r,e):
                actual.pop(j)
                break
        else:raise AssertionError((s,e,actual,expected))
def families():
    for m in [1,2,3,4,5]:
        a,b=m*m,(m+1)**2
        roots('SOLVE(X^4-%d*X^2+%d:0)'%(a+b,a*b),[m,-m,m+1,-m-1])
        roots('SOLVE(X^6-%d*X^3+%d:0)'%(m**3+1,m**3),[m,1] if m!=1 else [1])
        p,q=m,m+1
        for v,fn in [('EXP',sp.log),('LN',sp.exp)]:
            term='EXP(2*X)' if v=='EXP' else 'LN(X)^2'
            roots('SOLVE(%s-%d*%s(X)+%d:0)'%(term,p+q,v,p*q),[fn(p),fn(q)])
        roots('SOLVE((X+%d)^(2/3):%d)'%(m,m**2),[m**3-m,-m**3-m])
        roots('SOLVE((2*X-%d)^(-2):4)'%m,[sp.Rational(2*m+1,4),sp.Rational(2*m-1,4)])
        roots('SOLVE(SQRT(X):X-%d)'%m,[(2*m+1+sp.sqrt(4*m+1))/2])
        roots('SOLVE(SQRT(2*X+3)+X:%d)'%m,[m+1-sp.sqrt(2*m+4)])
        roots('SOLVE(SIN(%d*X)+COS(%d*X):1)'%(m,m),[2*sp.pi*K/m,(2*sp.pi*K+sp.pi/2)/m],'periodic')
        roots('SOLVE(COS(%d*X):0)'%m,[(sp.pi*K+sp.pi/2)/m],'periodic')
    roots('SOLVE(ABS(X^2-3):1)',[2,-2,sp.sqrt(2),-sp.sqrt(2)])
    roots('SOLVE((X^2-5)^2:16)',[3,-3,1,-1])
    roots('SOLVE((X-1)*(X+2)*(X-3):0)',[1,-2,3])
    roots('SOLVE((X^2-1)*(X^2-4)*(X^2-9):0)',[1,-1,2,-2,3,-3])
    roots('SOLVE((EXP(X)-1)^2:4)',[sp.log(3)])
    roots('WITH(SOLVE((X^2-5)^2:16):X)',[1,3])
    for a in ['EXP','LN']:
        for b in ['SIN','COS','TAN']:
            v={'SIN':'PI/6','COS':'PI/3','TAN':'PI/4'}[b]
            expected=1 if b=='TAN' else sp.Rational(1,2)
            roots('SOLVE(A%s(%s(X)):%s)'%(b,a,v),[(sp.log if a=='EXP' else sp.exp)(expected)])
    text=result('periodic','SOLVE(SIN(EXP(X)):1/2)')
    assert text.count('X=LN(')==2 and text.count('>0')==2 and text.endswith('K INTEGER'),text
    text=result('guarded roots','SOLVE((X^2-A)^2:1)')
    assert text.count('WHERE A+1>=0')==2 and text.count('WHERE A-1>=0')==2,text
def cases():
    # Compare every branch of families with independent arbitrary precision
    # differentiation and quadrature, including parameter values on the cuts.
    def verify(f,expected,vals,bounds):
        s='INT('+f+(':0:1' if bounds else '')+')'
        text=result('conditional definite' if bounds else 'conditional indefinite',s)
        field='INT=' if bounds else 'I='
        sections=re.split(r'IF ',text)[1:]
        assert len(sections)==len(expected),(s,text)
        fn=numeric(parse(f))
        for msg,guard,points in zip(sections,expected,vals):
            label,interp=msg.split(field,1)
            assert guard==label,(s,label,guard)
            v=numeric(parse(interp.split('WHERE ')[0].removesuffix('+C')))
            for p,q in points:
                axis=[mp.mpf(i) for i in (2,p,q,3,5,7,1)]
                if bounds:
                    ref=mp.quad(lambda x:fn(x,*axis),[0,1])
                    calc=v(0,*axis)
                    assert abs(calc-ref)<mp.mpf('1e-32')*(1+abs(ref)),(s,label,axis,calc,ref)
                    counts['quadrature points']+=1
                else:
                    for x in [mp.mpf(2)/7,mp.mpf(7)/6]:
                        ref=fn(x,*axis)
                        calc=mp.diff(lambda t:v(t,*axis),x)
                        assert abs(calc-ref)<mp.mpf('1e-32')*(1+abs(ref)),(s,label,axis,calc,ref)
                        counts['derivative points']+=1
    gt,lt,eq=[(1,3),(4,-2)],[(-2,1),(-3,-2)],[(0,2),(0,-1)]
    for definite in (False,True):
        for k in ['SIN','COS','SINH','COSH','EXP']:
            for p in ['','X^2*']:
                verify(p+k+'(A*X+B)',['A<>0','A=0'],[gt+lt,eq],definite)
        verify('EXP(-A*X^2)',['A>0','A<0','A=0'],[gt,lt,eq],definite)
        verify('Y*EXP(A*X^2+B*X)',['A>0','A<0','A=0 AND B<>0','A=0 AND B=0'],[gt,lt,eq,[(0,0)]],definite)
        verify('A^(2*X+1)',['A-1<>0','A-1=0'],[[(2,1),(3,0)],[(1,0)]],definite)
    verify('EXP(A*X^2+1/A)',['A>0','A<0'],[gt,lt],False)
    verify('EXP(-A*(X-B)^2)',['A>0','A<0','A=0'],[gt,lt,eq],False)
    text=result('symbolic bounds','INT(X^A:1:Y)')
    assert 'IF A+1=0INT=LN(ABS(Y))' in text and text.endswith('WHERE Y>0'),text
    verify('1/(X^2+A)',['A>0','A<0','A=0'],[gt,lt,eq],False)
    verify('X^A',['A+1<>0','A+1=0'],[gt+lt,[(-1,1)]],False)
def interval():
    fixed=[
      ('DOM(X/X)','REAL DOMAINWHERE X<>0'),
      ('DOM(LN(SQRT(X)))','REAL DOMAINWHERE X>0'),
      ('DOM(SQRT(X^2-1)/(X-2))','REAL DOMAINWHERE X^2-1>=0WHERE X-2<>0'),
      ('DOM(LN(X^2))','REAL DOMAINWHERE X<>0'),
      ('WITH(SIMP(SQRT(X^2)):LT(X:0))','Y=-XIF X<0'),
      ('WITH(SIMP(SQRT(X^2)):GE(X:0))','Y=XIF X>=0'),
      ('WITH(SIMP(X/X):X)','Y=1IF X>0'),
      ('WITH(SOLVE(X^2:4):GT(X:3))','X=NONE IN REALSIF X-3>0'),
      ('SIMP((1-COS(X)^2)/SIN(X))','Y=SIN(X)WHERE SIN(X)<>0'),
      ('SIMP(SQRT(X)*SQRT(Y))','Y=SQRT(X*Y)WHERE X>=0WHERE Y>=0'),
      ('SIMP(EXP(X)*EXP(Y)/EXP(X+Y))','Y=1'),
      ('SIMP(1/(SQRT(2)+1))','Y=SQRT(2)-1'),
      ('AT(X/X:0)','UNDEFINED IN REALS'),
      ('DER(AT(X^2:X:Y):Y)','D=2*Y'),
      ('LIM(ABS(X)/X:0)','AT=0LIM=DNELEFT=-1RIGHT=1'),
      ('LIM(1/X:0)','AT=0LIM=DNELEFT=-INFRIGHT=+INF'),
      ('LIM(SIGN(X):0)','AT=0LIM=DNELEFT=-1RIGHT=1'),
      ('LIM((1-COS(X))/X^2:0)','LIM=1/2'),
      ('LIM(1/COS(X):PI/4)','LIM=SQRT(2)'),
      ('INT(X^A:0:1)','INT=1/(A+1)F=X^(A+1)/(A+1)WHERE A+1>0'),
      ('INT(1/SQRT(X):0:4)','INT=4F=2*SQRT(X)'),
      ('INT(1/SQRT(1-X^2):-1:1)','INT=PIF=ASIN(X)'),
      ('INT(LN(1+X)/X:0:1)','INT=PI^2/12F=-LI2(-X)'),
      ('INT(LN(1-X)/X:0:1)','INT=-PI^2/6F=-LI2(X)'),
      ('INT(LN(1-X^2)/X:0:1)','INT=-PI^2/12F=-LI2(X^2)/2'),
      ('INT(LN(X):0:1)','INT=-1F=X*LN(X)-X'),
      ('INT(1/(X^(2/3)):-1:1)','INT=6F=3*X^(1/3)'),
      ('::SIN(X)/X:0:X','INT=SI(X)F=SI(X)')]
    for s,exp in fixed:
        actual=result('domain and limits',s)
        assert actual==exp,(s,exp,actual)
    for s in ['1/X:-1:1','1/X:0:1','1/(X-2)^2:3:1','1/SQRT(X):-1:1','X^(-3/2):0:1','1/(X^2-1):-2:2','LN(X):-1:1']:
        assert result('rejected path','INT('+s+')')=='CHECK INTERVAL',s
    for n in range(1,8):
        power='X^'+str(n)
        actual=result('variable bounds','::'+power+':A:Y')
        assert actual.startswith('INT=') and 'F=' in actual,actual
        assert equals(parse(actual.split('F=')[0][4:]),(Y**(n+1)-A**(n+1))/(n+1)),actual
def algebra():
    rng=random.Random(92463)
    for m in range(2,5):
        for j in range(12):
            values=[rng.choice('0123') for _ in range(m*m)]
            for p,s in zip(rng.sample(range(m*m),m),['X','Y','B','A']):values[p]=s
            mat=sp.Matrix(m,m,list(map(parse,values)))
            actual=result('symbolic determinants','DET('+':'.join(values)+')')
            assert actual.startswith('DET=') and equals(parse(actual[4:]),mat.det()),(values,actual)
    for n in range(11):
        v='X^%d'%n if n else '1'
        for start in (1,2):
            actual=result('symbolic sums','SUM(%s:%d:N)'%(v,start))
            assert 'INTEGER BOUNDS' in actual,actual
            expression=parse(actual.split('INTEGER BOUNDS')[0][2:])
            assert equals(expression,sp.summation(X**n,(X,start,N))),(n,actual)
    for n in range(1,6):
        actual=result('symbolic products','PROD(X^%d:1:N)'%n)
        assert actual=='Y=FACT(N)'+('^%d'%n if n>1 else '')+'INTEGER BOUNDS 1<=N',actual
    for f in ['SIN(X)/X','SIN(X)','EXP(X)','LN(1+X)','COS(X)','1/(1-X)','SIN(A*X)']:
        for n in [2,4,6]:
            actual=result('series','SER('+f+':'+str(n)+')')
            assert actual.endswith('THROUGH ORDER '+str(n)),(f,n,actual)
            poly=parse(actual.split('THROUGH')[0][2:])
            assert equals(poly,sp.series(parse(f),X,0,n+1).removeO()),(f,n,poly)
if __name__=='__main__':
    for task in [families,cases,interval,algebra]:
        if len(sys.argv)==1 or task.__name__ in sys.argv:
            task()
            print(task.__name__,'passed',flush=True)
    print(dict(counts))
