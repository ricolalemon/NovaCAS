"""Check actual Z80 limits at finite points and both infinities."""
from nova9_math import *
count=Counter()
def expect(expr,at,answer,where=''):
    s=f'LIM({expr}:{at})'
    rows=run(s)
    assert ''.join(rows).partition('WHERE ')[2]==where,(s,rows)
    y=parse(field(rows,'LIM'))
    assert not y.has(X) and sp.simplify(y-answer)==0,(s,y,answer)
    count['exact limits']+=1
def powers():
    for n in range(1,7):
        p='X' if n==1 else 'X^'+str(n)
        for side in ('INF','-INF'):
            expect('(1+A/'+p+')^(B*'+p+'+Y)',side,sp.exp(A*B))
            if n>1:expect('(1-A/'+p+')^(B*X)',side,1)
        expect('(1+A*'+p+')^(B/'+p+')','0',sp.exp(A*B))
    expect('(1+A*(X-Y))^(B/(X-Y))','Y',sp.exp(A*B))
    expect('((1+A*X)/(1+B*X))^(T/X)','0',sp.exp((A-B)*T))
    expect('(1+(1-COS(A*X)))^(B/X^2)','0',sp.exp(A**2*B/2))
    for side in ('INF','-INF'):
        for f,r in [('COS(A/X)^(B*X^2)',sp.exp(-A**2*B/2)),('X*LN((X+A)/(X+B))',A-B),
                    ('X^2*(1-COS(A/X))',A**2/2),('X^2*(COS(A/X)-1)',-A**2/2),
                    ('X*(EXP(A/X)-1)',A),('SQRT(1+A/X)',1),('EXP(A/X)',1)]:expect(f,side,r)
        expect('((A*X+B)/(A*X+Y))^(T*X)',side,sp.exp((B-Y)*T/A),'A<>0')
        expect('(1+A/(B*X))^X',side,sp.exp(A/B),'B<>0')
        expect('LN(A+1/X)',side,sp.log(A),'A>0')
    for f in ('SIN','TAN','ASIN','ATAN','SINH','TANH','ASINH','ATANH','LN'):
        g=f+'('+('1+' if f=='LN' else '')+'A'
        expect('X*'+g+'/X)','INF',A)
        expect('(1+'+g+'/X))^(B*X)','-INF',sp.exp(A*B))
        expect('(1+'+g+'*X))^(B/X)','0',sp.exp(A*B))
def independent():
    # Substitute numeric parameters only after computing the symbolic result.
    mp.mp.dps=100
    for f in ('((X+A)/(X+B))^(T*X+Y)','(1+SIN(A/X))^(B*X)','(1+LN(1+A/X))^(B*X)',
              'X*LN((X+A)/(X+B))','COS(A/X)^(B*X^2)','X^2*(1-COS(A/X))'):
        g=numeric(parse(f))
        for side in ('INF','-INF'):
            v=numeric(parse(field(run('LIM('+f+':'+side+')'),'LIM')))
            for a,b,t,y in [(1,2,3,4),(-2,0,3,-1),(0,-1,2,0),(-3,-2,-1,5)]:
                x=mp.mpf('-1e27' if side=='-INF' else '1e27')
                params=[x,*map(mp.mpf,(y,a,b,t,0,0,0))]
                actual,want=g(*params),v(*params)
                assert abs(actual-want)<mp.mpf('1e-23')*(1+abs(want)),(f,params,actual,want)
                count['independent numerical limits']+=1
def guard():
    for f in ('(1+A/X)^(-X^2)','(1+SIN(A/X))^(B*X^2)','(COS(A/X)-1)*X^3',
              '(EXP(A/X)-1)*X^2','SIN(A*X)*X','(A/X)^(1/X)'):
        row=run('LIM('+f+':INF)')
        assert row in (['CHECK GROWTH'],['CHECK INTERVAL']),(f,row)
        count['guarded growth']+=1
    for s,w in [('LIM(X^X:0)','LIM=RIGHT ONLYLEFT=NO DOMAINRIGHT=1'),
                ('LIM((1+X)^(1/X^2):0)','LIM=DNELEFT=0RIGHT=+INF'),
                ('LIM(((-X+1)/X)^X:INF)','LIM=NO DOMAIN'),
                ('LIM(ASIN(1+1/X):INF)','LIM=NO DOMAIN')]:
        r=''.join(run(s))
        assert w in r,(s,r)
        count['one-sided and domain checks']+=1
if __name__=='__main__':
    powers()
    independent()
    guard()
    print(dict(count))
