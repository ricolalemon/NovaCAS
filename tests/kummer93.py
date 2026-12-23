"""Check real Kummer formulas from the assembled TI program.
The independent oracle evaluates M with mpmath and tests definite
integrals by quadrature, including changes of scale, shifts and signs.
No desktop code is linked into the handheld.
"""
from nova9_math import *
from nova9_ui import Calc,command,path,slotlist,slots,ORIGINAL,settext,extract,invariant
from machine import cas_bank,check_bank
from cancel import exercise
mp.mp.dps=54
count=Counter()
def read(text):
    # Only accept the arithmetic and special functions under test.
    calls={'KUM':mp.hyp1f1,'EIN':lambda z:z*mp.hyper([1,1],[2,2],-z),'EXP':mp.exp,'SQRT':mp.sqrt,'LN':mp.log,'ABS':abs}
    def decode(t):
        if isinstance(t,ast.Name):
            assert t.id in variables
            return lambda env:env[t.id]
        if isinstance(t,ast.Constant):
            v=mp.mpf(str(t.value))
            return lambda env:v
        if isinstance(t,ast.UnaryOp) and isinstance(t.op,ast.USub):
            a=decode(t.operand)
            return lambda env:-a(env)
        if isinstance(t,ast.BinOp):
            a,b,op=decode(t.left),decode(t.right),ops[type(t.op)]
            return lambda env:op(a(env),b(env))
        if isinstance(t,ast.Call) and not t.keywords:
            f=calls[t.func.id]
            args=[decode(z) for z in t.args]
            return lambda env:f(*(z(env) for z in args))
        raise AssertionError((text,t))
    return decode(ast.parse(text.replace('^','**').replace(':',','),mode='eval').body)
def check(u,v,*detail):
    assert abs(u-v)<mp.mpf('1e-33')*(1+abs(u)+abs(v)),(u,v,detail)
def values(**v):return {k:mp.mpf(w) for k,w in v.items()}
def shapes():
    for n,m,g in itertools.product([3,4,5,7,9],[0,1,2,3,5],['X','(2*X+1)','(1-3*X)']):
        if n==m+1:continue
        f=(g+'^'+str(m)+'*' if m else '')+'EXP(A*'+g+'^'+str(n)+'+B)'
        s='INT('+f+':T:Y)'
        rows=run(s)
        msg=''.join(rows)
        assert 'KUM(' in msg and 'F=' in msg and not 'WHERE' in msg,(s,msg)
        calc=read(field(rows,'INT'))
        prim=read(msg.split('F=')[1])
        origin=read(f)
        count['affine families']+=1
        for a,b,l,h in [('0.35','-1.1','0.015625','0.125'),('-0.7','0.25','0.25','0.0625')]:
            e=values(A=a,B=b,T=l,Y=h)
            fn=lambda x:origin(dict(e,X=x))
            z=(e['T']+e['Y'])/2
            check(mp.diff(lambda x:prim(dict(e,X=x)),z),fn(z),s,msg)
            check(calc(e),mp.quad(fn,[e['T'],e['Y']]),s,msg)
            count['derivative and area probes']+=1
    for n,m in itertools.product(range(3,10),range(6)):
        if n==m+1:continue
        f=('X^'+str(m)+'*' if m else '')+'EXP(-A*X^'+str(n)+')'
        rows=run('DER(INT('+f+'))')
        assert 'KUM(' not in ''.join(rows),(f,rows)
        assert sp.simplify(parse(field(rows,'D'))-parse(f))==0,(f,rows)
        count['contiguous reductions']+=1
    for u in ('X^A*EXP(B*X^N)','X^A*EXP(B*X^N+T)'):
        s='INT('+u+':0:Y)'
        rows=run(s)
        calc=read(field(rows,'INT'))
        text=''.join(rows)
        assert all('WHERE '+v in text for v in ('N>0','A+1>0','Y>0')),(s,text)
        for a,n,b,y in itertools.product(['-0.75','0.125','1','3.5'],['1.25','3','5.5'],['0.5','-2'],['0.5','1.125']):
            e=values(A=a,N=n,B=b,Y=y,T='0.25')
            # x=y*v^8 removes the integrable endpoint singularity.
            truth=mp.quad(lambda v:8*e['Y']**(1+e['A'])*v**(8*(1+e['A'])-1)*mp.exp(e['B']*(e['Y']*v**8)**e['N']+(e['T'] if '+T' in u else 0)),[0,1])
            check(calc(e),truth,s,e)
            count['parameter quadrature']+=1
def functions():
    for p,q in itertools.product([2,3,5,7],[2,4,6,8]):
        f='KUM(%d:%d:X^2+1)'%(p,q)
        for op,k,integrand in [('DER','D',f),('INT','I','2*X*'+f)]:
            s=op+'('+integrand+')'
            rows=run(s)
            answer=read(field(rows,k))
            for t in ['-1.125','0.375']:
                x=mp.mpf(t)
                g=lambda z:mp.hyp1f1(p,q,z*z+1)
                if k=='D':check(answer(dict(X=x)),mp.diff(g,x),s,rows)
                else:check(mp.diff(lambda v:answer(dict(X=v)),x),2*x*g(x),s,rows)
                count['chain and substitution']+=1
    for s,expected in {
      'DER(INT(EXP(X^3)))':'D=EXP(X^3)',
      'SIMP(KUM(1:2:X)+X/2*KUM(2:3:X))':'Y=EXP(X)',
      'SIMP(KUM(3:3:X))':'Y=EXP(X)',
      'SIMP(KUM(A:B:0))':'Y=1WHERE B>0',
      'AT(KUM(X:Y:T):X:1:Y:3:T:0)':'Y=1',
      'DER(KUM(1:2:X):4)':'D=KUM(5:6:X)/5',
      'INT(DER(KUM(1:2:X)))':'I=KUM(1:2:X)+C',
      'SIMP(KUM(A:B))':'KUM(A:B:Z)',
      'SIMP(KUM(A:B:X:Y))':'KUM(A:B:Z)',
      'SIMP(KUM(A:0:X))':'UNDEFINED IN REALS',
      'AT(KUM(2:X:3):X:0)':'UNDEFINED IN REALS',
      'DER(KUM(X:2:X))':'FIX KUM PARAMETERS',
      'DER(KUM(1:X:X))':'FIX KUM PARAMETERS',
      'INT(KUM(X:2:X))':'NO ANTIDERIVATIVE',
      'INT(KUM(1:2:X))':'I=-EIN(-X)+C',
      'INT(EXP(X^3+X):A:B)':'NO ANTIDERIVATIVE',
      'INT(EXP(-X^4)/SQRT(X):0:-2)':'CHECK INTERVAL'}.items():
        assert ''.join(run(s))==expected,(s,run(s))
        count['guards and reductions']+=1
    for s in ['INT(EXP(X^3)/X:0:1)','INT(EXP(X^3)/X^2:0:1)','INT(X^X*EXP(-X):0:INF)']:
        assert run(s) in (['NO ANTIDERIVATIVE'],['INT=CHECK INTERVAL'],['CHECK INTERVAL']),(s,run(s))
        count['unsafe endpoints']+=1
def keypad():
    c=Calc(apd=0)
    def press(line):return path(c,*line.split())
    press('clear apps right right right trace')
    assert c.expr=='KUM('
    press('demo enter')
    assert extract(c.m)==['Y=KUM(2:3:X)','X=NONE IN REALS','D=2*KUM(3:4:X)/3','I=2*KUM(1:2:X)+C']
    press('apps down down down 0 clear 1 apps right right right trace')
    assert c.expr=='KUM(1:'
    press('entry')
    assert c.expr=='1'
    press('clear X + apps right right right trace')
    assert c.expr=='X+KUM('
    s='X+'*33+'X'
    press('clear')
    settext(c,s)
    press('apps right right right trace')
    assert c.expr==s and slots(c)==ORIGINAL
    assert command(c,'DEF(H:A:B:X:KUM(A:B:X))')=='H(A:B:X)=KUM(A:B:X)'
    assert 'D=2*KUM(3:4:X)/3' in command(c,'DER(H(2:3:X))')
    assert command(c,'DEF(F:X:PSI(X:6))')=='F(X)=PSI(X:6)'
    assert command(c,'DER(F(X))')=='D=PSI(X:7)WHERE X>0'
    print('Verified TRACE on page 4, example, two insertions, undo, length and stored functions.')
    for key,s in [(cas_bank('monexp'),'INT(EXP(X^3):A:B)'),(cas_bank('present'),'DER(INT(EXP(X^3)))'),(cas_bank('diff'),'DER(KUM(A:B:X))')]:
        check_bank(key,s)
        count['damaged banks']+=3
        for t in [0,1500000,6500000]:
            assert exercise(s,'enter',t)[0]<3600000
            count['interrupts']+=1
if __name__=='__main__':
    keypad()
    functions()
    shapes()
    print(dict(count))
