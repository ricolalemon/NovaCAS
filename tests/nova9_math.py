"""End-to-end checks against independent algebra and numerical derivatives.

Run after make. Only the Z80 package produces the test answers. Expression
parsing below is for mathematical checks on this test suite's output.
"""
from machine import run
import ast, re, random, sys, itertools, operator, math
from collections import Counter
import sympy as sp
import mpmath as mp
mp.mp.dps=48
X,Y,A,B,T,Z,U,N=sp.symbols('X Y A B T Z U N',real=True)
variables={s.name:s for s in (X,Y,A,B,T,Z,U,N)}
symbols=dict(variables,PI=sp.pi)
funcs={k.upper():getattr(sp,k) for k in ('sin','cos','tan','asin','acos','atan','exp','sinh','cosh','tanh','asinh','acosh','atanh','erf','erfi','Ei','Si','Ci','fresnels','fresnelc','sign')}
funcs.update(LN=sp.log,ABS=sp.Abs,SQRT=sp.sqrt,W=sp.LambertW,LI2=lambda u:sp.polylog(2,u))
ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}
def parse(s):
    def visit(t):
        if isinstance(t,ast.Constant):return sp.Rational(str(t.value))
        if isinstance(t,ast.Name):return symbols[t.id]
        if isinstance(t,ast.BinOp):return ops[type(t.op)](visit(t.left),visit(t.right))
        if isinstance(t,ast.UnaryOp):return (-1 if isinstance(t.op,ast.USub) else 1)*visit(t.operand)
        if isinstance(t,ast.Call) and len(t.args)==1 and not t.keywords:return funcs[t.func.id](visit(t.args[0]))
        raise ValueError(ast.dump(t))
    return visit(ast.parse(s.replace('^','**'),mode='eval').body)
def field(rows,kind='Y'):
    t=''.join(rows)
    if kind=='I':
        m=re.search(r'I=(.*?)\+C(?=IF |WHERE |$)',t)
    else:
        m=re.search(r'(?:^|IF [^=]+0)'+kind+r'=(.*?)(?:WHERE |IF |F=|$)',t)
    if not m:raise AssertionError(t)
    return m.group(1)
indices=(X,Y,A,B,T,Z,U,N)
def numeric(expr):
    return sp.lambdify(indices,expr,modules='mpmath',cse=True)
def samples():
    # Rational sample sequences are independent of the coefficients in
    # the expressions. Stay away from zero, logarithm cuts and poles.
    for i in range(1,11):
        yield tuple(mp.mpf((31+23*j+17*i)%113+20)/(113 if j==0 else 57) for j in range(8))
    # An independent translated sequence also covers x>y for real log
    # and radical families. Every case still needs four distinct points.
    for i in range(1,12):
        yield (mp.mpf(123+11*i)/58,)+tuple(mp.mpf((43+13*j+15*i)%107+17)/57 for j in range(1,8))
def check_numeric(f,answer,mode='INT',exact=False):
    a=parse(f)
    b=parse(answer)
    if exact:
        if mode=='INT': b=sp.diff(b,X)
        if mode=='DER': a=sp.diff(a,X)
        if sp.cancel(sp.together(a-b))==0:return 'exact'
        raise AssertionError(str(a-b)[:220])
    lhs=numeric(a);rhs=numeric(b)
    good=0
    for ctx in samples():
        x,*rest=ctx
        try:
            if mode=='INT':
                expected=lhs(*ctx)
                got=mp.diff(lambda y:rhs(y,*rest),x)
            elif mode=='DER':
                expected=mp.diff(lambda y:lhs(y,*rest),x)
                got=rhs(*ctx)
            else:
                expected=lhs(*ctx);got=rhs(*ctx)
        except (ZeroDivisionError,ValueError):continue
        if any(abs(mp.im(t))>mp.mpf('1e-32') or not mp.isfinite(t) for t in (got,expected)):continue
        if abs(got-expected)>mp.mpf('1e-30')*(1+abs(expected)):
            raise AssertionError((mp.nstr(x,6),mp.nstr(got,11),mp.nstr(expected,11)))
        good+=1
        if good>=4:return 'probes'
    raise AssertionError(('only',good,'real samples'))
def families():
    for d in range(1,7):
        for e in (f'A*X^{d}', f'X^{d}*Y+X*A+B',f'X^{d}/(Y+A)'):
            yield ('INT',e,True)
    for k in 'SIN COS EXP SINH COSH ATAN ASINH ABS'.split():
        for g,d in [('A*X+B','1'),('X^3+A*X^2','3*X^2+2*A*X'),('X^2+B','2*X')]:
            yield 'INT',f'({d})*{k}({g})',False
    for d in range(1,5):
        for k in ['SIN','COS','EXP','SINH','COSH']:
            yield 'INT',f'X^{d}*{k}(A*X+B)',False
    for k in ['SIN','COS','SINH','COSH']:
        yield 'INT',f'EXP(B*X)*{k}(A*X)',False
    for b,c in [(0,1),(1,1),(-1,2),(3,1),(2,1),(-2,1)]:
        for p in (1,2,3):
            yield 'INT',f'(2*X+3)/(X^2{b:+}*X+{c})^{p}',False
    for k in ['A^2+Y^2*X^2','(A*X+B)^2+Y^2','X^2+A','B*X^2+A*X+Y^2+1','(A*X+B)^2']:
        yield 'INT',f'1/({k})',False
    for k in ['EXP(-A*X^2)','EXP(A*X^2+B*X+Y)','EXP(-X^2+2*X+3)','Y*EXP(-X^2)+A/(X^2+A^2)',
              'SIN(X)/X','COS(A*X)/X','SIN(A*X+B)/X','EXP(A*X+B)/X','1/(2-COS(X))','1/(3+2*SIN(X))',
              '1/SQRT(1-X^2)','SQRT(1-X^2)','SQRT(X^2+4)','1/SQRT(X^2+1)','1/SQRT(X^2+X+1)',
              'SIN(X)^2','COS(X)^3','SIN(A*X)*COS(B*X)','X^2*LN(X)','TAN(A*X+B)','A^X','X^A']:
        yield 'INT',k, False
    for k in ['SIN','COS','TAN','LN','EXP','ABS','ATAN','ASINH','ACOSH','ATANH','SINH','COSH','TANH','ERF','ERFI','EI','SI','CI','W','FRESNELS','FRESNELC']:
        a='X+A' if k=='ACOSH' else 'X/3' if k=='ATANH' else 'A*X+B'
        yield 'DER',f'{k}({a})',False
    for k in ['X^A','X^X','X^2*A+Y','A*X/(B+X^2)','Y*SIN(X^2)+B*EXP(A*X)','SQRT(X^2+B)']:
        yield 'DER',k,False
    for i in range(2,7):
        yield 'SIMP',f'(X^{i}-Y^{i})/(X-Y)',True
        yield 'EXPAND',f'(X-Y)^{i}',True
        yield 'TCOL',f'SIN(X)^{i}',False
        yield 'TCOL',f'COS(A*X)^{i}',False
        yield 'TEXP',f'SIN({i}*X)',False
    for k in ['SIN(X+Y)','COS(A*X+B)','SIN(X-Y)','TAN(X+Y)']:
        yield 'TEXP',k,False
    for t in ['A*X','A+B','X^2+Y','X','X*Y+A']:
        yield 'SIMP',f'SIN({t})^2+COS({t})^2',False
        yield 'TCOL',f'2*COS({t})^2-1',False

    for t in ['X','A*X+B','X^2+Y','2*X','X*Y+T']:
        for expression in [
                '(1-COS(@)^2)/SIN(@)','(1-SIN(@)^2)/COS(@)','1+TAN(@)^2','SIN(@)^3/COS(@)^3',
                'COSH(@)^2-SINH(@)^2','1-TANH(@)^2','1+SINH(@)^2','1-COSH(@)^2',
                'EXP(@)*EXP(Y)/EXP(@+Y)','EXP(@)^3/EXP(@)','SQRT(@)*SQRT(@+Y)']:
            yield 'SIMP',expression.replace('@','('+t+')'),False
    for a in [2,3,5,6,7]:
        for b in [1,2,3,5,7]:
            e='1/(SQRT(%d)+SQRT(%d))'%(a,b)
            yield 'SIMP',e,True

    for f in ['SIN','COS','EXP']:
        for d in range(6):
            for p in ['A*X^2','-X^2','X^2+B']:
                yield 'INT',f'X^{d}*{f}({p})',False
        for i in range(3):
            yield 'INT',f'X^{i}*{f}(A*X^2+B*X)',False
    for g in ['X','A*X+B','X^2+1']:
        h='2*X' if g=='X^2+1' else '1'
        for n in range(2,7):
            yield 'INT',f'{h}*TAN({g})^{n}',False
            yield 'INT',f'{h}/SIN({g})^{n}',False
            yield 'INT',f'{h}/COS({g})^{n}',False
            yield 'INT',f'{h}*LN({g})^{n}',False
        yield 'INT',f'{h}/LN({g})',False
    for g in ['X','1+X','A*X+B']:
        for n in range(1,4):
            for m in range(2,4):
                yield 'INT',f'X^{n}*LN({g})^{m}',False
    for n in range(1,6):
        yield 'INT',f'LN(1+X^{n})/X',False
        yield 'INT',f'LN(1-X^{n})/X',False

    for g in ['X','2*X','A*X','X+B']:
        for r in ['1/(1+EXP(@))','EXP(2*(@))/(1+EXP(@))','EXP(@)/(1+EXP(2*(@)))',
                  '1/(EXP(@)+EXP(-(@)))','1/(EXP(@)+1)^2','EXP(3*(@))/(1+EXP(2*(@)))']:
            yield 'INT',r.replace('@',g),False
    for f in ['X^3+A^3','X^3-Y^3','X^3-8','X^3+27']:
        for s in ['1','X']:
            yield 'INT',s+'/('+f+')',False
    for n in [3,5,7]:
        yield 'FACTOR',f'X^{n}+Y^{n}',True
        yield 'FACTOR',f'X^{n}-A^{n}',True

    # Accommodate signs and repeated factors in the denominator. The
    # family is generated independently from the on-device algorithms.
    for z in ['X+A','A*X+B','2*X-A','3-X','X-Y']:
        for degree in [1,2,3]:
            yield 'INT',f'(X^{degree}+2*X+B)/({z})',False
        for degree in [1,2]:
            yield 'INT',f'X^{degree}*LN({z})',False
    for g in ['X-A','X+B','X-1']:
        for h in ['X+2','X+Y','X*2+B']:
            for e in [1,2]:
                yield 'INT',f'1/(({g})^{e}*({h}))',False
    for g in ['X^2+1','X^2+X+2','X^2-4','X^2-A^2']:
        for f in ['X^3+2','X^2+3*X+Y','X+1']:
            yield 'INT',f'({f})/({g})',False
        yield 'INT',f'1/(({g})*(X-3))',False
    for g in ['X^4+1','X^4-1','X^4+4','X^4+3*X^2+2','X^4+X^2+1','X^4+2*X^2+1','(X^2+1)*(X^2+2)','(X^2+1)^2*(X^2+4)']:
        for f in ['1','X^2']:
            yield 'INT',f'{f}/({g})',False
    for g in ['X^3-X','(X-A)^2*(2*X-2*A)','X^2-A^2','(X^2+1)*(X+1)','X^3-1']:
        yield 'INT',f'1/({g})',False
    rng=random.Random(9418)
    for i in range(25):
        a,b,c=rng.sample(range(-6,7),3)
        yield 'SIMP',f'(X^2{a+b:+}*X{a*b:+})/(X^2{a+c:+}*X{a*c:+})',True
    for p in ['X^6-1','X^5-1','2*X^2-6*X+4','X^8-1','X^2-Y^2','X^3-3*X^2-10*X+24','1729','-120','49/20']:
        yield 'FACTOR',p,True

def main():
    results=Counter()
    failed=[]
    for mode,expr,exact in families():
        s=mode+'('+expr+')'
        if len(sys.argv)>1 and not any(p in s for p in sys.argv[1:]):continue
        card=[]
        try:
            card=run(s)
            ans=field(card,{'INT':'I','DER':'D'}.get(mode,'Y'))
            key=check_numeric(expr,ans,mode,exact)
            results[mode,key]+=1
        except Exception as exc:
            failed.append((s,card,str(exc)[:180]))
            print('FAIL',*failed[-1],flush=True)
    print('CAS9',sum(results.values()),'checked',results,'fail',len(failed),flush=True)
    assert not failed,failed[:3]
if __name__=='__main__':main()
