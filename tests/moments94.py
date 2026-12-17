"""Differentiate the T.I. primitives at varying phases, compare finite
moments with independent quadrature, and exercise rejected intervals."""
from nova9_math import *
funcs.update(GAMMA=sp.gamma,FACT=sp.factorial)
count=Counter()
mp.mp.dps=60

def real(f,*args):
    return mp.mpf(f(*map(mp.mpf,args)))
def eq(x,y,*label):
    assert abs(x-y)<mp.mpf('1e-32')*(1+abs(y)),(x,y,label)
def expr(m,n,g):
    return '*'.join(name+'('+g+')'+(('^'+str(e)) if e!=1 else '')
                    for name,e in (('SIN',m),('COS',n)) if e)

def reduction():
    for m,n in itertools.product(range(12),repeat=2):
        if m+n<5 or max(m,n)>10 and n and m:continue
        g='X' if (m+n)%2 else '(A*X+B)'
        if n==0 and m&1:g='X^2'
        if m==0 and n&1:g='(2*X+1)^2'
        f={'X^2':'2*X*','(2*X+1)^2':'4*(2*X+1)*'}.get(g,'')+expr(m,n,g)
        s='INT('+f+')'
        rows=run(s)
        z=field(rows,'I')
        check_numeric(f,z)
        count['primitive families']+=1
        count['derivative probes']+=4
    for g,d in [('X^2','X'),('X^3','3*X^2'),('LN(X)','1/X'),('EXP(X)','EXP(X)'),('A*X^2+B','X')]:
        for m,n in [(3,4),(6,5),(4,6)]:
            f=d+'*'+expr(m,n,g)
            rows=run('INT('+f+')')
            check_numeric(f,field(rows,'I'))
            count['nonlinear inner functions']+=1
            count['derivative probes']+=4

def finite(s):
    r=run('INT('+s+')')
    v=parse(field(r,'INT'))
    assert X not in v.free_symbols,(s,r)
    return v,''.join(r)
def integerpairs():
    for m,n in itertools.product(range(9),repeat=2):
        if max(m,n)<5: continue
        s=expr(m,n,'X')+':0:PI/2'
        v,r=finite(s)
        a=mp.quad(lambda t:mp.sin(t)**m*mp.cos(t)**n,[0,mp.pi/2])
        eq(mp.mpf(str(v.evalf(55))),a,s,r)
        count['integer quadratures']+=1

def trigmoments():
    for a in (1,2,3,5):
        for m,n in [('A','B'),('A',0),(0,'B')]:
            f=expr(m,n,str(a)+'*X')
            order=1 if (a+bool(m))%2 else -1
            h='PI/'+str(2*a)
            s=f+(':0:'+h if order==1 else ':'+h+':0')
            v,out=finite(s)
            if m:assert 'WHERE A+1>0' in out
            if n:assert 'WHERE B+1>0' in out
            fun=sp.lambdify((A,B),v,'mpmath')
            for u,w in [('-0.25','0.125'),('1.25','2.75'),('5.625','-0.375')]:
                p=mp.mpf(u) if m else 0
                q=mp.mpf(w) if n else 0
                want=mp.quad(lambda t:mp.sin(t)**p*mp.cos(t)**q,[0,mp.pi/4,mp.pi/2])
                eq(order*want/a,real(fun,p,q),s,p,q)
                count['noninteger trigonometric quadratures']+=1
        val,out=finite('SIN('+str(a)+'*X)^A:0:PI/'+str(a))
        assert 'WHERE A+1>0' in out
        eq(mp.mpf(str(val.subs(A,sp.Rational(7,3)).evalf(55))),mp.quad(lambda x:mp.sin(x)**(mp.mpf(7)/3),[0,mp.pi])/a,out)
        count['full half waves']+=1

def affine():
    for n,m in [(1,1),(2,1),(2,3),(5,2)]:
        for reverse in (False,True):
            f='('+str(m)+'*(X-A))^Y*('+str(n)+'*(B-X))^Z'
            v,out=finite(f+(':B:A' if reverse else ':A:B'))
            assert 'Y+1>0' in out and 'Z+1>0' in out
            fun=sp.lambdify((A,B,Y,Z),v,'mpmath')
            for a,b,p,q in [(-2,3,'0.25','-0.25'),(0,2,'0.5','1.75'),(-3,-1,'2.5','1.125')]:
                p,q=mp.mpf(p),mp.mpf(q)
                x=real(fun,a,b,p,q)
                y=mp.quad(lambda t:(m*(t-a))**p*(n*(b-t))**q,[a,b])
                eq(x,-y if reverse else y,out)
                count['shifted and scaled Beta quadratures']+=1
    a,r=finite('1/SQRT(X-A)/SQRT(B-X):A:B')
    assert a==sp.pi and ('B-A>0' in r or '-A+B>0' in r)
    for s in ['SIN(X)^(-1):0:PI','SIN(X)^(-2)*COS(X)^3:0:PI/2',
              'SIN(X)^A*COS(X)^B:0:PI','SIN(X)^A*COS(2*X)^B:0:PI/2',
              'SIN(X)^A*COS(X)^B:0:2*PI','SIN(X^2)^A:0:SQRT(PI)',
              '1/((X-A)*(B-X)):A:B','(X-A)^Y*(B-X)^Z:A:Y',
              '((X-1)/(X-1))*(X+1)^A*(2-X)^B:-1:2',
              'SIN(X)^A*COS(X)^B*LN(X):0:PI/2']:
        r=run('INT('+s+')')
        assert not any('GAMMA' in t for t in r),(s,r)
        count['unsafe moment forms rejected']+=1
if __name__=='__main__':
    for routine in (reduction,integerpairs,trigmoments,affine):
        routine()
        print(routine.__name__,dict(count),flush=True)
