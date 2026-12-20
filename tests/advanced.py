"""Independent symbolic, exact rational and input tests for the two overlays."""
import math, random, re
from fractions import Fraction as F
import sympy as sp
from machine import run, L, MOD, PKG, new, os_call, extract, END, CODE
from ui import Calc
rng=random.Random(825)
X,Y,A,T=sp.symbols('X Y A T',real=True)
env=dict(X=X,Y=Y,A=A,T=T,ATAN=sp.atan,EXP=sp.exp,SIN=sp.sin,COS=sp.cos,TAN=sp.tan,LN=sp.log,ABS=sp.Abs,SQRT=sp.sqrt,INV=lambda a:1/a,C=sp.Integer(0))
env.update(PI=sp.pi,K=sp.Symbol("K",integer=True),ACOS=sp.acos,ASIN=sp.asin)
def parse(s):
    s=re.sub(r"(?<=[AXY])(?=[AXY])", "*", s)
    s=re.sub(r'(?<=[0-9)])(?=X|T|A|Y|LN|SQRT|ATAN|\()', '*', s)
    return sp.sympify(s.replace('^','**'),locals=env)
def read(rows,tags):
    out=[]
    for line in rows:
        if len(out)<len(tags) and line.startswith(tags[len(out)]+'='):
            out.append(line[len(tags[len(out)])+1:])
        else:out[-1]+=line
    assert len(out)==len(tags),(rows,tags)
    return out
def equal(a,b,case):
    dif=sp.cancel(a-b)
    if dif!=0:
        assert sp.simplify(dif)==0,(case,a,b,dif)
def diff_primitive(value):
    # log|u| has derivative u'/u away from poles and holes.
    return sp.diff(value.replace(sp.Abs,lambda x:x),X)
count=0
def rat(s):
    global count
    y,_,d,i=read(run(s),'YXDI')
    orig=parse(s)
    equal(orig,parse(y.split('  ')[0]),(s,y))
    equal(sp.diff(orig,X),parse(d),(s,d))
    equal(orig,diff_primitive(parse(i)),(s,i))
    count+=1
for s in ['1/X^3','1/(X+1)^4','1/(X^2+1)^2','X/(X^2+1)^3','(2X+3)/(X^2+X+1)^3','(2X+3)/(X^2-1)^2','1/(2X+1)^3','(X^2-2)/(X^2+1)^3','(X^4-1)/(X^2-1)','(X-1)^2/(X-1)','(X^2-1)/(2-2X)','(X+1)/(X^3-X)','(X^2+2X+1)/(2X+2)','0/(X+1)','1/(X^3+1)','1/(X^3-X)','3X^2/(X^3+1)','(X^3+1)/(X^2+1)','1/(X^2+2)','X/(X+1)','(X+2)/(X+1)^2','1/(X^2-2)','1/(X^2+X+1)','(X^2/2+X/3)/(X/2+1/3)','1/(2X^2+4X+2)']:
    rat(s)
for _ in range(135):
    a,b,c,d,e,f=[rng.randint(-3,3) for i in range(6)]
    rat(f'({d}X^2{e:+}X{f:+})/({a or 1}X^2{b:+}X{c:+})')
for _ in range(42):
    a,b,c,d=[rng.randint(-3,3) for i in range(4)]
    rat(f'((X{a:+})(X^2{b:+}X{c:+}))/((X{a:+})(X{d:+}))')
assert run('(X-1)^2/(X-1)')[1]=='X=NONE'
assert 'J0=31/108 V=-1/2 U=0' in run('1/(X^3+X+1)')
assert run('1/(X^2+1)')[-1]=='I=ATAN(X)+C'
print(count,'rational functions, derivatives and primitives verified')
for n in range(100):
    a,b,c,d=[rng.randint(-5,5) or 1 for i in range(4)]
    s=f'(X^2{a:+}X{b:+})(X^2{c:+}X{d:+})'
    factor=read(run(s,'DETAILS'),['F','Y(0)','D2','D=0: X'])[0]
    equal(parse(factor),parse(s),(s,factor))
    assert factor.count('(')>=2,(s,factor)
for a,b in [(72,25),(2,3),(50,8),(0,1),(-9,4),(-8,3)]+[(rng.randint(-200,200),rng.randint(1,99)) for _ in range(50)]:
    val=run(f'SQRT({a}/{b})')[0][2:]
    expr=re.sub('√([0-9]+)',r'SQRT(\1)',val.replace('i','*I'))
    if expr.startswith('*'):expr=expr[1:]
    equal(parse(expr),sp.sqrt(sp.Rational(a,b)),val)
assert run('X^4-5X^2+6')[1]=='X=±√2,±√3'
print('100 monic quartics and 56 exact radicals verified')
multi=['AX+Y','X*Y+SIN(XY)','SIN(XY)+AX','Y*EXP(A*X)','X^2+AX+Y','X^2-A','AX^2+Y*X+1','(X+A)(X+Y)','A/(X+Y)','X*Y^2+A*Y','X^Y','Y^X','X^A','X^2*Y+LN(A*Y)','COS(XY)+A^2','X+Y','Y^2*A','X+2Y-A','AX/(Y+1)+2','(X+Y)^2-A','X^2+Y^2-1']
for s in multi:
    rows=run(s)
    names=[v[1:] for v in rows if re.match(r'^D[XYA]=',v)]
    variables=[v[0] for v in names]
    names=['F','X']+['D'+v for v in variables]+(['DY/DX'] if 'Y' in variables else [])+['I']
    if any(x.startswith('WHERE ') for x in rows):
        # Symbolic scan places each domain under its corresponding
        # field. Check every field and keep the implicit-slope check.
        fields={}
        for line in rows:
            if line.startswith(('WHERE ','IF ','K INTEGER')):
                last=None
                continue
            tag,sep,value=line.partition('=')
            if sep and tag in names:
                fields[tag]=value
                last=tag
            elif last:fields[last]+=line
        assert set(fields)==set(names),(s,fields,names)
        f,sol,*derivs=[fields[k] for k in names]
        assert fields['I']!='UNSOLVED',(s,rows)
    else:
        f,sol,*derivs=read(rows,names)
    integral=derivs.pop()
    if integral!='UNSOLVED':equal(diff_primitive(parse(integral)),parse(s),(s,integral))
    if 'Y' in variables:
        implicit=derivs.pop()
        if implicit!='UNSOLVED':equal(parse(implicit.split(' ')[0])*sp.diff(parse(s),Y),-sp.diff(parse(s),X),(s,implicit))
    equal(parse(f),parse(s),(s,f))
    for v,d in zip(variables,derivs):
        equal(sp.diff(parse(s),env[v]),parse(d),(s,v,d))
    if sol=='NONE IN REALS':
        assert ((s=='A/(X+Y)' and 'WHERE A<>0' in rows and 'WHERE X+Y<>0' in rows)
             or (s=='Y*EXP(A*X)' and 'WHERE Y<>0' in rows)),(s,rows)
    elif sol!='UNSOLVED':
        for val in sol.split(' ')[0].split(','):
            for op in ['+','-']:
                root=parse(val.replace('±',op))
                equal(parse(s).subs(X,root),0,(s,sol))
assert 'A!=0' in run('AX+Y')[1]
assert run('SIN(XY)')[1:4]==['X=PI*K/Y','K INTEGER','WHERE Y<>0']
assert 'I=-COS(X*Y)/Y+C' in run('SIN(XY)')
print('partial derivatives and parameter solutions checked for',len(multi),'expressions')
test=[('SIN(X)/X',0),('(1-COS(X))/X^2',0),('(EXP(X)-1)/X',0),('(TAN(X)-X)/X^3',0),('LN(1+X)/X',0),('SQRT(1+X)',0),('SIN(X^2)',0),('EXP(SIN(X))',0),('COS(X)*EXP(X)',0),('1/(X^2+1)',0),('1/(1-X)',0),('X^2/X',0),('X/(X^2)',1),('INV(1+X)',0),('TAN(X)',0),('SIN(X-3)',3),('(SIN(X)-X)/X^3',0),('EXP(2X)',0),('SIN(2X)/X',0),('LN(X)',1),('SQRT(X)',1),('SIN(X)/TAN(X)',0),('SIN(X)^2/X^2',0)]
for i in range(-5,6):
    test += [(f'(X^2-{i*i})/(X{-i:+})',i),('X^3-3X+1',i),('1/(X+6)',i)]
for s,point in test:
    rows=run(s,'SERIES',point)
    at,lim,t,f=read(rows,['AT','LIM','T','F'])
    poly,o=f.rsplit('+O(T^',1)
    order=int(o[:-1])
    expected=sp.series(parse(s).subs(X,point+T),T,0,order).removeO()
    equal(parse(poly),expected,(s,point,rows))
    equal(parse(lim),expected.subs(T,0),(s,point,rows))
    equal(parse(t),X-point,(s,t))
for s,ans in [('1/X','DNE (+/-INF)'),('1/X^2','+INF'),('-2/X^2','-INF'),('X^2/X^3','DNE (+/-INF)')]:
    assert run(s,'SERIES')[1]=='LIM='+ans
print(len(test),'exact Taylor series and limits verified, plus four poles')
ui=Calc().type('AX+Y').press('enter')
assert extract(ui.m)==run('AX+Y')
ui.press('clear').type('(X^2-1)/(X-1)').press('stat').press('right')
assert extract(ui.m)==run(ui.expr,'SERIES',1)
ui.press('graph').press('stat').press('del')
assert ui.expr=='(X^2-1)/(X-1'
# A corrupt directory still reaches the math loader. A corrupt size
# also makes the keyboard routine inaccessible, so an idle key must
# return directly to TI-OS. Check both paths with the same bad length.
for addr,expr,fast in [(0xde03,'1/(X+1)',False),(0xde00,'SIN(X)',False),
                       (0xde00,'SIN(X)',True)]:
    ui=Calc()
    if expr=='SIN(X)':ui.press('sin').type('X)')
    else:ui.type(expr)
    assert ui.expr==expr
    ui.m.memory[addr]^=1
    ui.press('enter',raw=fast)
    if addr==0xde00 and not fast:
        assert ui.done and ui.display==bytes(768) and ui.m.sp==0xff02
        assert not getattr(ui.m,'asleep',False)
    else:
        assert extract(ui.m)==['!CHECK NV MODULES'],(expr,extract(ui.m))
        ui.press('mode')
        assert ui.done
    assert bytes(ui.m.memory[0x9d95:0x9d95+len(CODE)])==CODE
from machine import check_bank
check_bank('S','AX+Y')
print('raw module checks, UI and recovery verified')
