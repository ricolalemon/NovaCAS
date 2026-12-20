"""Deterministic CPU tests, including an independent rational polynomial oracle."""
import random
from fractions import Fraction as F
from math import prod
from machine import L,run,extract
from ui import Calc
random.seed(8417)
count=0
def check(got,expected):
    global count
    assert got==expected,(got,expected)
    count+=1

def poly(a):
    s=''
    for i in reversed(range(len(a))):
        v=a[i]
        if v==0:continue
        s+=('-' if v<0 else ('+' if s else ''))
        if not (i and abs(v.numerator)==1):s+=str(abs(v.numerator))
        if i:s+=('X' if i==1 else 'X^'+str(i))
        if v.denominator!=1:s+='/'+str(v.denominator)
    return s or '0'

def merge(rows):
    out=[]
    for r in rows:
        if (len(r)>1 and r[:2] in ['Y=','X=','D=','I=','T=','F=']) or r.startswith(('Y(0)=','D2=','D=0: X=')):out.append(r)
        else:out[-1]+=r
    return out

def oracle(s,a,roots=None):
    y,x,*extra,d,i=merge(run(s))
    if extra:assert extra[0].startswith("X=") and len(a)>=4,(s,extra)
    check(y,'Y='+poly(a))
    check(d,'D='+poly([n*c for n,c in enumerate(a) if n]))
    check(i,'I='+(poly([0]+[c/(n+1) for n,c in enumerate(a)])+'+' if any(a) else '')+'C')
    if roots is not None:check(sorted(map(F,x[2:].split(','))),sorted(roots))

for _ in range(125):
    rs=[random.randint(-4,4) for r in range(random.randint(1,5))]
    a=[F(random.choice([-2,-1,1,2]),random.randint(1,5))]
    s=str(a[0])+''.join('(X%+d)'%(-r) for r in rs)
    for r in rs:a=[v-r*w for v,w in zip([0]+a,a+[0])]
    oracle(s,a,rs)
    p=random.randint(-1,1)
    x,y,d,t=merge(run(s,'PROBE',p))
    v=sum(c*p**k for k,c in enumerate(a))
    z=sum(k*c*p**(k-1) for k,c in enumerate(a) if k)
    check([x,y,d,t],['X='+str(p),'Y='+str(v),'D='+str(z),'T='+poly([v-p*z,z])])
for _ in range(120):
    den=random.randint(1,7)
    a=[F(random.randint(-6,6),den) for n in range(random.randint(1,8))]
    oracle(poly(a),a)

for s,roots in [('X^2-2','±√2'),('X^2+1','±i'),('X^2-X-1','(1±√5)/2'),('X^2+X+1','(-1±i√3)/2'),('X^3-8','2,-1±i√3'),('4X^2+4X-2','(-1±√3)/2'),('0','ALL X'),('1/3','NONE'),('X^3-2','(2)^(1/3)*EXP(2K*PI*i/3)'),('X^4+1','EXP((2K+1)*PI*i/4)'),('X^3-3X+1','~-1.88,~0.34,~1.53')]:
    check(merge(run(s))[1],'X='+roots)
check(run('-X^2+2X'),['Y=-X^2+2X','X=0,2','D=-2X+2','I=-X^3/3+X^2+C'])
check(run('SIN(2X+1)'),['Y=SIN(2X+1)','X=(K*PI-1)/2','D=2COS(2X+1)','I=-COS(2X+1)/2+C'])
check(run('1/X'),['Y=INV(X)','X=NONE','D=-INV(X)^2','I=LN(ABS(X))+C'])
check(run('SQRT(2X)')[-2:],['D=INV(SQRT(2X))','I=(2X)^(3/2)/3+C'])
check(run('COS(X)')[-2:],['D=-SIN(X)','I=SIN(X)+C'])
check(run('EXP(-3X/2)')[-2:],['D=-3EXP(-3X/2)/2','I=-2EXP(-3X/2)/3+C'])
check(run('LN(X)')[1],'X=1')
check(run('TAN(X)')[-1],'I=-LN(ABS(COS(X)))+C')
check(run('0.25X^2+1.5X+2')[0],'Y=X^2/4+3X/2+2')
check(run('X^4-1','DETAILS'),['F=(X^2+1)(X-1)(X+1)','Y(0)=-1','D2=12X^2','D=0: X=0,0,0'])
check(merge(run('-2(X-1)(2X^2+1)/3','DETAILS'))[0],'F=-4/3*(X-1)(X^2+1/2)')
for s in ['X/0','0^0','(X+1','X^^3','X/(X-X)','X^^','1/','3.1.2','(((((((((1)))))))))','X+','SIN(X)+)','']:
    assert run(s)[0].startswith('!'),s
    count+=1
for big in ('(-32767-1)','256*128','-32768'):
    check(run(big)[0],'Y='+str(eval(big)))
check(run('30000X^2')[2],'D=60000X')
check(run('30000X^2')[3],'I=10000X^3+C')
check(run('((((((((X))))))))')[0],'Y=X')
for _ in range(300):
    s=''.join(random.choices('X()+-0123^*/.',k=random.randint(1,69)))
    assert run(s)
    count+=1

c=Calc()
check(c.expr,'(X-1)(X+2)')
c.press('enter')
check(extract(c.m),run(c.expr))
c.press('right')
check(extract(c.m),run(c.expr,'PROBE',1))
c.press('graph').press('window')
check(extract(c.m),run(c.expr,'DETAILS'))
c.press('enter').press('clear').type('X+12').press('left').press('del').press('4')
check(c.expr,'X+42')
c.press('clear').press('sin').type('2X+1)').press('enter')
check(extract(c.m),run('SIN(2X+1)'))
c.press('clear').type('X'*69).press('sin')
check(len(c.expr),69)
c.press('clear').type('(X+1)^7').press('enter')
check(extract(c.m),run(c.expr))
c.press('zoom').press('enter').press('mode')
check(c.done,True)
check(merge(run('X^8')),['Y=X^8','X=0','D=8*X^7','I=X^9/9+C'])
check(merge(run('X*EXP(X)')),['Y=X*EXP(X)','X=0','D=EXP(X)+X*EXP(X)','I=(X-1)*EXP(X)+C'])
check(merge(run('SIN(X^2)')),['Y=SIN(X^2)','X=±√(K*PI)  K>=0','D=2*X*COS(X^2)','I=SQRT(PI/2)*FRESNELS(X/SQRT(PI/2))+C'])
check(merge(run('X^X'))[2],'D=X^X*(LN(X)+1)')
check(merge(run('X/(X+1)'))[2],'D=1/(X+1)^2')
check(merge(run('COS(SIN(X^2))'))[2],'D=-2*X*COS(X^2)*SIN(SIN(X^2))')
check(merge(run('2X*COS(X^2)'))[3],'I=SIN(X^2)+C')
check(merge(run('COS(X)/SIN(X)'))[3],'I=LN(ABS(SIN(X)))+C')
check(merge(run('SIN(X)+1'))[3],'I=-COS(X)+X+C')
check(merge(run('(X+5)^7')),['Y=(X+5)^7','X=-5','D=7*(X+5)^6','I=(X+5)^8/8+C'])
check(merge(run('X^26+3')),['Y=X^26+3','X=(3)^(1/26)*EXP((2K+1)*PI*i/26)','D=26*X^25','I=X^27/27+3*X+C'])
check(run('(X^2-1)/(X-1)'),['Y=X+1  X!=1','X=-1','D=1','I=X^2/2+X+C'])
check(run('(X^2-1)/(X-1)+1')[0],'Y=X+2  X!=1')
for k in range(1,16):
    check(run('(X^2-%d)/(X-%d)'%(k*k,k))[:2],['Y=X+%d  X!=%d'%(k,k),'X=-%d'%k])
    check(run('(X^2-%d)/(X+%d)'%(k*k,k))[:2],['Y=X-%d  X!=-%d'%(k,k),'X=%d'%k])
# Exercise the raw, interrupt-driven path and compare the LCD after
# every edit with a second instance using GetKey and a full redraw.
fast,full=Calc(),Calc()
for k in ['clear','sin','X','sq',')','enter','del','del','del','clear','del','X','+','1','2','left','del','3','right','enter','del','zoom','enter']+list('X'*69)+['left','del','right','down','up','del','down','del','clear']+random.choices(list('1X+-)^')+['left','right','del','up','down','sin','sq','clear'],k=500):
    fast.press(k,raw=True)
    full.m.memory[L['EDITCACHE']]=0
    full.press(k)
    check(fast.expr,full.expr)
    check(fast.display,full.display)
    check(fast.m.memory[L['CURSOR']],full.m.memory[L['CURSOR']])
for page in ('enter','window','trace'):
    c=Calc().type('X+12').press('enter')
    if page!='enter': c.press(page)
    c.press('del')
    check(c.expr,'X+1')
    check(c.m.memory[L['EDITING']],0)
    check(c.press('del',raw=True).expr,'X+')
check(Calc().press('del').expr,'(X-1)(X+2')
check(Calc().press('sin').press('del',raw=True).expr,'SIN')
check(Calc().type('X').press('up').press('del').expr,'X')
for supplied in [L['IMAGEEND']-0x9d93,0,35]:
    ui=Calc(supplied)
    if supplied==L['IMAGEEND']-0x9d93:
        ui.type('X').press('enter')
        ui.m.memory[0x89ec:0x89ee]=bytes(2)
    ui.press('mode')
    check(ui.done,True)
    check(getattr(ui.m,'asleep',False),False)
    check(int.from_bytes(ui.m.memory[0x89ec:0x89ee],'little'),supplied)
print(count,'checks passed on the packaged Z80 program')
