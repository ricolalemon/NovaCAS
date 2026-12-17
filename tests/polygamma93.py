"""Independent checks of the symbolic polygamma chain, order retention,
repeated Gamma differentiation, and the positive real input restriction."""
from nova9_math import *
from machine import check_bank
from cancel import exercise
funcs.update(PSI=sp.digamma,GAMMA=sp.gamma)
for n in range(33):
    funcs['PG'+str(n)]=lambda a,n=n:sp.polygamma(n,a)
count=Counter()
def expr(text):
    # Only the independent test parser sees this notation.
    text=re.sub(r'PSI\(([^():]+):(\d+)\)',r'PG\2(\1)',text)
    return parse(text)
def exact(s,v,key='D'):
    rows=run(s)
    got=expr(field(rows,key))
    assert sp.expand(got-v)==0 or sp.simplify(got-v)==0,(s,v,rows)
    return rows
def check():
    for order in range(33):
        name='PSI(X:'+str(order)+')'
        ref=sp.polygamma(order,X)
        rows=exact('SIMP('+name+')',ref,'Y')
        assert 'WHERE X>0' in rows
        count['orders']+=1
        if order<32:
            exact('DER('+name+')',sp.diff(ref,X))
            count['derivatives']+=1
        rows=run('INT('+name+')')
        assert sp.diff(expr(field(rows,'I')),X)==ref and 'WHERE X>0' in rows
        count['primitives']+=1
        if order:
            ref=sp.polygamma(order-1,B)-sp.polygamma(order-1,A)
            rows=exact('INT('+name+':A:B)',ref,'INT')
            assert rows[-2:]==['WHERE A>0','WHERE B>0']
            count['definite']+=1
        for x in ('2*X+1','X^2+1','A*X+B'):
            t=name.replace('X',x)
            if order<32 and order%4==0:
                exact('DER('+t+')',sp.diff(sp.polygamma(order,parse(x)),X))
                count['chain']+=1
            if order and order%4==0:
                u=sp.polygamma(order-1,parse(x))
                p={'2*X+1':'2','X^2+1':'2*X','A*X+B':'A'}[x]
                exact('INT('+p+'*'+t+')',u,'I')
                count['substitution']+=1
        exact('AT('+name+':X:Y+1)',sp.polygamma(order,Y+1),'Y')
        count['AT']+=1
    for d in range(1,6):
        exact('DER(GAMMA(X):'+str(d)+')',sp.diff(sp.gamma(X),X,d))
        count['gamma derivatives']+=1
    for d in range(1,5):
        exact('DER(INT(T^X*EXP(-T):T:0:INF):X:'+str(d)+')',sp.diff(sp.gamma(X+1),X,d))
        count['gamma moments']+=1
    for order in ['-1','1/2','T','A+1','0:1','33','256','32766','2.1','1+2']:
        s='SIMP(PSI(X:'+order+'))'
        assert run(s)==['ORDER 0 TO 32'],(s,run(s))
        count['order guards']+=1
    for s,want in [('DER(PSI(X:32))','ORDER 0 TO 32'),('INT(PSI(X:1):0:3)','CHECK INTERVAL'),
        ('SIMP(PSI(0:1))','UNDEFINED IN REALS'),('SIMP(PSI(-3:8))','UNDEFINED IN REALS'),
        ('AT(PSI(X:9):X:-5)','UNDEFINED IN REALS'),('LIM(PSI(X:11):1)','LIM=PSI(1:11)'),
        ('DER(PSI(Y:26):Y:3)','D=PSI(Y:29)'),('DER(LN(GAMMA(X)):3)','D=PSI(X:2)')]:
        assert run(s)[0]==want,(s,run(s))
        count['edge cases']+=1
    rows=exact('SIMP(PSI((X^2-1)/(X-1):5))',sp.polygamma(5,X+1),'Y')
    assert 'WHERE X-1<>0' in rows and 'WHERE X+1>0' in rows
    for s in ('DER(GAMMA(X):4)','INT(2*X*PSI(X^2+1:4))','DER(INT(T^X*EXP(-T):T:0:INF):X:2)'):
        for t in (0,3000000,9000000):
            assert exercise(s,'enter',t)[0]<3600000
            count['interrupts']+=1
    print(dict(count))
if __name__=='__main__':check()
