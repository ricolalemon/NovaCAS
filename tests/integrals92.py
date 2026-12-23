"""The Z80 computes every formula. A separate high-precision evaluator
checks it against derivatives and definite integrals of the input.
"""
from nova9_math import *
funcs.update(GAMMA=sp.gamma,FACT=sp.factorial,PSI=sp.digamma)
def tryfamily():
    for n in range(2,8):
        for k in ('SIN','COS','EXP'):
            for g in ['X','2*X+3','A*X+B']:
                yield f'{k}(({g})^(1/{n}))'
    for n in range(1,9):
        for g in ('X','2*X+3','A*X+B'):
            for e in ('1/2','-1','Y'):
                yield f'({g})^({e})*LN({g})^{n}'
    for n in range(2,7):
        for k in ('SIN','COS','EXP'):
            yield f'X^(1/{n})*{k}(X^(1/{n}))'
    for n in range(2,7):
        yield f'1/(1+X^(1/{n}))'
count=Counter()
mp.mp.dps=58
def primitives():
    for f in tryfamily():
        req='INT('+f+')'
        out=''.join(run(req))
        prim=re.search(r'I=(.*?)\+C(?=IF |WHERE |$)',out)
        assert prim,(f,out)
        check_numeric(f,prim[1])
        count['primitives']+=1
        if f.startswith('(') and '^(Y)' in f:
            branches=re.findall(r'I=(.*?)\+C(?=IF |WHERE |$)',out)
            assert len(branches)==2 and 'IF Y+1=0' in out,(f,out)
            check_numeric(f.replace('^(Y)','^(-1)'),branches[1])
            count['resonant p=-1']+=1
    for k in ['GAMMA(X)','GAMMA(X^2+1)','LN(GAMMA(3*X+1))','GAMMA(2*X)/GAMMA(X)','GAMMA(1+X)*GAMMA(A+X)']:
        check_numeric(k,field(run('DER('+k+')'),'D'),'DER')
        count['Gamma derivatives']+=1
    for k in ['PSI(X)','2*X*PSI(X^2+1)','PSI(A*X+B)','X^2*PSI(1+3*X^3)']:
        check_numeric(k,field(run('INT('+k+')'),'I'))
        count['digamma integrals']+=1
    for i in range(-6,7):
        f='GAMMA(2*X+A+7%+d)/GAMMA(2*X+A+7)'%i
        v=field(run('SIMP('+f+')'))
        assert 'GAMMA' not in v,(f,v)
        check_numeric(f,v,'SIMP')
        count['integer Gamma shifts']+=1

def quadrature():
    def prove(f,endpoint,samples,both=True,need=()):
        seq=['0','INF'] if endpoint==2 else (['1','INF'] if endpoint==3 else ['0','1'])
        integrand=numeric(parse(f))
        answers=[]
        for order in [seq,seq[::-1]] if both else [seq]:
            cmd='INT('+f+':'+':'.join(order)+')'
            rows=run(cmd)
            text=''.join(rows)
            assert text.startswith('INT=') and all('WHERE '+s in text for s in need),(cmd,text)
            expr=field(rows,'INT')
            answers.append(numeric(parse(expr)))
            count['definite formulas']+=1
        for a,b,y in samples:
            args=[0,mp.mpf(y),mp.mpf(a),mp.mpf(b),0,0,0,0]
            def test(x):
                return integrand(x,*args[1:])
            edges={1:[0,mp.mpf('.5'),1],2:[0,1,3,mp.inf],3:[1,2,4,mp.inf]}[endpoint]
            ref=mp.quad(test,edges)
            for j,ans in enumerate(answers):
                value=ans(*args)
                assert mp.isfinite(ref) and abs(value-(-1)**j*ref)<mp.mpf('2e-25')*(1+abs(ref)),(f,expr,args,value,ref)
                count['quadratures compared']+=1
    contexts=[('0.375','0.5','1.5'),('2.25','1.125','2.25'),('1.5','2.25','0.875')]
    prove('X^A*EXP(-B*X^Y)',2,contexts,need=('A+1>0','B>0','Y>0'))
    prove('X^A*(1-X^Y)^B',1,contexts,need=('A+1>0','B+1>0','Y>0'))
    prove('X^A*(-LN(X))^B',1,contexts,need=('A+1>0','B+1>0'))
    prove('LN(X)^B/X^A',3,[('2.25','0.75',0),('3.125','1.5',0)],need=('A-1>0','B+1>0'))
    for d in range(1,6):
        prove(f'X^A*(1-X^{d})',1,contexts[:1],False)
        prove(f'3*X^A*EXP(-B*X^{d})',2,contexts[:1],False)
        prove(f'3*X^{d}*(1-X)^B',1,contexts[:1],False)
    for d in range(1,10):
        prove(f'X^A*LN(X)^{d}',1,contexts[:1],False)
        prove(f'LN(X)^{d}/X^A',3,[('2.125',0,0)],False)
    for f,end in [('1/SQRT(X*(1-X))',1),('1/SQRT(-LN(X))',1),('1/(X^2*SQRT(LN(X)))',3),
                  ('X^(-1/2)*EXP(-3*X)',2),('X^8*EXP(-A*X)',2),('EXP(-X^3)',2),('X^2*(1-X^3)^B',1)]:
        prove(f,end,contexts[1:2])
    for d in range(2,5):
        f='SIN((3*X+2)^(1/%d))'%d
        q=field(run('INT('+f+':A:B)'),'INT')
        fun=numeric(parse(f));g=numeric(parse(q))
        for a,b in [(1,2),(2,0),(1,1)]:
            ref=mp.quad(lambda z:fun(z,*([0]*7)),[a,b])
            got=g(0,0,a,b,0,0,0,0)
            assert abs(ref-got)<mp.mpf('1e-28'),(f,q,a,b,ref,got)
            count['symbolic endpoints']+=1

def guards():
    from machine import cas_bank,check_bank
    from cancel import exercise
    for s,v in {
        'INT(1/SQRT(X*(1-X)):0:1)':'INT=PI',
        'INT(1/SQRT(-LN(X)):0:1)':'INT=SQRT(PI)',
        'INT((1-X^3)^2:0:1)':'INT=9/14',
        'AT(INT(X^A*EXP(-X):0:INF):A:4)':'Y=24',
        'DER(INT(T^X*EXP(-T):T:0:INF))':'D=GAMMA(X+1)*PSI(X+1)WHERE X+1>0',
        'DER(INT(SIN(SQRT(T)):T:0:X):X)':'D=SIN(SQRT(X))WHERE X>0',
        'INT(GAMMA(X))':'NO ANTIDERIVATIVE',
        'SIMP(PSI(-1))':'UNDEFINED IN REALS',
        'SIMP(GAMMA(0))':'UNDEFINED IN REALS',
        'INT(SIN(X):0:INF)':'INT=DIVERGES',
        'INT(COS(3*X+2):INF:-INF)':'INT=DIVERGES',
        'WITH(INT(COS(A*X):0:INF):GT(A:0))':'INT=DIVERGESIF A>0',
        'INT(LN(X)^2/X:0:1)':'CHECK INTERVAL',
        'INT(X^A*(-LN(X))^(-2):0:1)':'CHECK INTERVAL',
        'WITH(INT(X^A*EXP(-B*X^Y):0:INF):LT(B:0))':'CHECK INTERVAL',
        'LIM(LN(X)^3/X^A:INF)':'LIM=0WHERE A>0'}.items():
        out=''.join(run(s))
        assert v==out,(s,out,v)
        count['boundary and composition']+=1
    for g in ['(X-1)/(X-1)*X^A*EXP(-X):0:INF','SQRT(1-X)^2/(1-X)*X^A*EXP(-X):0:INF',
              '(X-1/2)/(X-1/2)*X^A*(1-X)^B:0:1','X^A*(-LN(X))^B*(X-1/2)/(X-1/2):0:1',
              'X^A*(-LN(X))^B:1:INF','X^A*LN(X)^B:0:1','(1-X^Y)^X:0:1',
              'X^X*EXP(-X):0:INF','X^(-3/2)*EXP(-X):0:INF','LN(X)^(-1/2)/X:1:INF']:
        r=run('INT('+g+')')
        assert r in (['NO ANTIDERIVATIVE'],['INT=CHECK INTERVAL'],['CHECK INTERVAL']),(g,r)
        count['unsafe substitutions rejected']+=1
    for p,s in [('bridge','INT(X^A*(1-X)^B:0:1)'),('mellin','INT(X^A*(-LN(X))^B:0:1)'),
                ('radwrite','INT(SIN(SQRT(X)):A:B)'),('solveeq','SOLVE(T*EXP(T):-1/3:T)'),
                ('wlinear','SOLVE(X*EXP(X):A)')]:
        check_bank(cas_bank(p),s)
        count['corrupted banks']+=3
        for t in (0,1200000,3400000):
            assert exercise(s,'enter',t)[0]<3600000
            count['CLEAR and rerun']+=1
if __name__=='__main__':
    guards()
    primitives()
    quadrature()
    print(dict(count))
