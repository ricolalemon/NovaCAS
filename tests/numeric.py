"""Execute TRACE through the serialized banks and physical keyboard model."""
from machine import run,check_bank
from ui import Calc,L,extract
import mpmath as mp, random

mp.mp.dps=50
rng=random.Random(1584927)
def trace(s,offset=0):
    return run(s,'PROBE',offset)
def read(row,tag):
    head=tag+'=~'
    assert row.startswith(head),(row,head)
    return mp.mpf(row[len(head):])
def close(s,got,want,tol=mp.mpf('5.3e-10')):
    assert abs(got-want)<=tol*max(1,abs(want)),(s,got,want,abs(got-want))
def point(s,x,f,df=None,offset=0):
    rows=trace(s,offset)
    assert rows[0].startswith('X='),(s,rows)
    close(s,mp.mpf(rows[0][2:]),x)
    y=f(x)
    slope=mp.diff(f,x) if df is None else df(x)
    close(s,read(rows[1],'Y'),y)
    d=read(rows[2],'D')
    close(s,d,slope)
    t=''.join(rows[3:])
    assert t.startswith('T=~'),(s,t)
    m,k,c=t[3:].partition('*X')
    if k:
        assert mp.mpf(m)==d,(s,t,d)
        close(s,mp.mpf(c or '0'),y-x*slope,mp.mpf('5.6e-10'))
    else:
        assert not d,(s,t,d)
        close(s,mp.mpf(m),y)
def root(s,w):
    rows=trace(s)
    x=read(rows[0],'ROOT')
    close(s,x,w)
    r=read(rows[1],'RESID')
    assert abs(r)<mp.mpf('1e-8') and rows[2].startswith('STEPS='),(s,rows)
    return int(rows[2][6:])
def quad(s,w,tol=mp.mpf('1.2e-9')):
    rows=trace('::'+s)
    v=read(rows[0],'INT')
    close(s,v,w,tol)
    est=read(rows[1],'EST')
    assert 0<=est<mp.mpf('1e-8')*max(1,abs(w)),(s,rows)
    assert rows[2].startswith('SAMPLES=') and 0<=int(rows[2][8:])<=720,(s,rows)
def keyboard():
    for key,s,d,w in [('cos','X)-X:0:1','4','0.7390851332'),('ln','X):2','1','0.6931471806'),
                    ('sin','X):0.1','2','0.9950041653'),('','1/32767:0','1','3.051850948*10^-5'),
                    ('','::X^X:0:1','6','0.7834305107'),('','X^2:1.25','9','2.5*X-1.5625')]:
        c=Calc().press('clear')
        if key:c.press(key)
        c.type(s).press('trace')
        c.press('ans').press(d)
        assert c.expr==w and c.m.memory[L['HELPOPEN']]==0,(s,c.expr,w)
        c.press('trace')
        assert c.m.memory[L['EDITING']]==2
        c.press('mode')
        assert c.done
    c=Calc().press('clear').press('sin').type('X):').press('pi').type('/6').press('trace')
    for key,i in [('trace',0),('left',-1),('right',0),('right',1),('trace',0)]:
        rows=extract(c.press(key).m)
        close(key,read(rows[1],'Y'),mp.sin(mp.pi/6+i))
    c.press('del')
    assert c.expr=='SIN(X):PI/'
    c.type('2').press('trace')
    assert extract(c.m)[1]=='Y=~1'
    c.press('enter')
    assert c.expr=='SIN(X):PI/2' and not c.m.memory[L['EDITING']]
    c.press('clear').type('::X:1:4').press('trace')
    for key,w in [('right','10.5'),('left','7.5'),('left','4.5'),('trace','7.5')]:
        assert extract(c.press(key).m)[0]=='INT=~'+w,key
    c.press('graph')
    assert any('INT=15/2' in r for r in extract(c.m)),extract(c.m)
    c.press('mode')
    assert c.done
if __name__=='__main__':
    n=0
    for exp,f,a,b in [
        ('SIN(X)',mp.sin,-30000,30000),('COS(X)',mp.cos,-30000,30000),('TAN(X)',mp.tan,-1200,1200),
        ('LN(X)',mp.log,1,7000),('EXP(X)',mp.exp,-50,42),('SQRT(X)',mp.sqrt,1,14000),
        ('W(X)',mp.lambertw,-350,30000),('ASIN(X)',mp.asin,-998,998),('ACOS(X)',mp.acos,-998,998),
        ('ATAN(X)',mp.atan,-1400,3600),('ABS(X)',abs,1,25000),
        ('SINH(X)',mp.sinh,-5000,5000),('COSH(X)',mp.cosh,-5000,5000),('TANH(X)',mp.tanh,-5000,5000),
        ('ASINH(X)',mp.asinh,-3000,3000),('ACOSH(X)',mp.acosh,1001,5000),('ATANH(X)',mp.atanh,-998,998),
        ('X^X',lambda t:t**t,100,3500),('SQRT(1+SIN(X)^2)',lambda t:mp.sqrt(1+mp.sin(t)**2),-2000,2000),
        ('(X^3+2X)/(X^2+1)',lambda t:(t**3+2*t)/(t**2+1),-5000,5000),
        ('2^(-X)+COS(3X)',lambda t:2**(-t)+mp.cos(3*t),-8000,8000),
        ('LN(ABS(X))*X',lambda t:mp.log(abs(t))*t,-9000,-12)]:
        for i in range(17):
            x=mp.mpf(rng.randint(a,b))/1000
            if exp=='EXP(X)':x*=1000
            point(exp+':'+str(x),x,f)
            n+=1
    for s,x,f,d in [('SIN(X):PI/6',mp.pi/6,mp.sin,None),('W(X):0',0,mp.lambertw,lambda t:1),
            ('LN(X):EXP(1)',mp.e,mp.log,None),('X:0.1234567890123',mp.mpf('.1234567890123'),lambda x:x,None),
            ('X^(1/3):-8',-8,lambda t:-mp.root(-t,3),None),('X^(-2/6):-8',-8,lambda t:-1/mp.root(-t,3),None),
            ('(-X)^(2/3):8',8,lambda t:mp.root(t,3)**2,None)]:
        point(s,x,f,d)
        n+=1
    for i in range(-24,25):
        point('ATAN(X)',mp.mpf(i),mp.atan,offset=i)
        n+=1
    print(n,'TRACE values, symbolic slopes and tangent lines checked')
    cases=[('COS(X)-X:0:1',mp.findroot(lambda t:mp.cos(t)-t,.73)),('COS(X):2:0',mp.pi/2),
           ('2^-X-X:0:1',mp.lambertw(mp.log(2))/mp.log(2)),('EXP(X)-5:-3:3',mp.log(5)),
           ('X^2:0:3',0),('X-5:1:5',5),('X^3+1:-2:0',-1),('SIN(X):3:4',mp.pi),
           ('W(X)-0.2:0:1',mp.mpf('.2')*mp.exp('.2'))]
    for i in range(2,51):
        cases.append((f'X^2-{i}:0:8',mp.sqrt(i)))
        cases.append((f'LN(X)-{i}/32:0.01:6',mp.exp(mp.mpf(i)/32)))
    counts=[root(s,w) for s,w in cases]
    print(len(cases),'numerical roots checked, median steps',sorted(counts)[len(counts)//2])
    assert sorted(counts)[len(counts)//2]<16
    assert len(trace("SIGN(X-1/3)+1/2:0:1"))==1
    quads=[('1:3:-2',-5),('X^2:-1:2',3),('X^3:-1:1',0),('COS(X):0:PI',0),('SIN(X):0:PI',2),
       ('EXP(-X^2):0:1',mp.erf(1)*mp.sqrt(mp.pi)/2),('SIN(X^2):0:1',mp.quad(lambda t:mp.sin(t*t),[0,1])),
       ('X^X:0:1',mp.quad(lambda t:t**t,[0,1])),('LN(X):0:1',-1),('1/SQRT(X):0:1',2),
       ('SQRT(1-X^2):-1:1',mp.pi/2),('1/(1+X^4):0:1',mp.quad(lambda t:1/(1+t**4),[0,1])),
       ('SIN(X):0:0',0),('X^2:PI:0',-mp.pi**3/3)]
    for i in range(1,15):
        quads.append((f'1/(1+{i}X^2):0:1',mp.atan(mp.sqrt(i))/mp.sqrt(i)))
        quads.append((f'EXP(-{i}X^2):1:0',-mp.sqrt(mp.pi)*mp.erf(mp.sqrt(i))/(2*mp.sqrt(i))))
    for s,w in quads:quad(s,w)
    print(len(quads),'finite adaptive quadratures checked against high-precision values')
    rejects=['1/(X-1/3):0:1','TAN(X):1:2','1/X:-1:1','X^2+1:-1:1','X^2-4:-3:3',
           'LN(X):-1:2','SIGN(X-1/3)+1/2:0:1','::1/X:-1:1','::1/(X-1/3):0:1',
           '::1/(1-X):0:1','::SQRT(-X):0:1','SQRT(X):-1','W(X):-1','LN(X):0','X^X:0','0^0:0',
           'TAN(X):PI/2','X/X:0','0*(1/X):0','(1/X)^0:0','X:X','X:Y','Y:0','::X:0',
           'X:1:2:3','::X:0:INF','::X::1','X:0.1.2','X:1/0','X:','::','X:EXP(100)','X:10^50']
    for s in rejects:
        rows=trace(s)
        assert not any('=~' in r for r in rows),(s,rows)
    for s in ['SIGN(X):0','ABS(X):0','SQRT(X):0','ACOS(X):1','W(X):-1/EXP(1)']:
        assert trace(s)[2]=='D=NO SLOPE',s
    for bank in ('NUMPARSE','XCALC','REALS','NUMVIEW'):
        check_bank(bank,'SIN(X):1','PROBE')
    print(len(rejects),'diagnostics, 5 nonfinite or ambiguous slopes and 12 damaged-bank checks')
    keyboard()
    print('6 numeric answer recalls, point and interval navigation, edits and symbolic return passed')
