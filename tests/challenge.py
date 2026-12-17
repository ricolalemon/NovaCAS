"""Independent arithmetic, algebra, ODE and archive checks on the shipped Z80 bytes."""
import math, random, re
import sympy as sp
import machine
from machine import run,extract
from ui import Calc
rng=random.Random(30084)
X,A,C1,C2=sp.symbols('X A C1 C2', real=True)
env=dict(X=X,A=A,C1=C1,C2=C2,C=0,EXP=sp.exp,SIN=sp.sin,COS=sp.cos,LN=sp.log,SQRT=sp.sqrt)
def parse(s):
    s=re.sub(r'√(\d+)',r'SQRT(\1)',s)
    s=re.sub(r'(?<=\d)(?=X|SQRT|LN)', '*', s)
    return sp.sympify(s.replace('^','**'),locals=env)
def results(expr):
    rows=run(expr)
    cards={}
    for row in rows:
        m=re.match(r'^(DET|TR|I[1234]|L|V|RANK|R[1-4]|X|Y|A|D|I|H|P)=(.*)$',row)
        if m:
            key=m[1]
            cards[key]=m[2]
        elif row.startswith(('IF DET','NO UNIQUE','SINGULAR','INFINITE SOLUTIONS','NO SOLUTION')):continue
        elif cards:cards[key]+=row
    return cards
big=[('200*200',40000),('2^660',2**660),('2^100/2^33',2**67),('(-5)^11',(-5)**11),('(-4)^50',4**50),('10^199',10**199)]
big.extend((str(n)+'!',math.factorial(n)) for n in [0,1,5,19,48,100,120])
for _ in range(36):
    x,y=(rng.randint(-10**25,10**25) for _ in range(2))
    for op,value in [('+',x+y),('-',x-y),('*',x*y)]:
        big.append((f'({x}){op}({y})',value))
    big.append((f'({x}*{y%8191+1})/{y%8191+1}',x))
for s,n in big:
    r=results(s)
    assert r.get('Y')==str(n),(s,n,r,run(s))
for s in ['2^3322','450!','999!','10^1000']:
    assert run(s)==['MAX 1000 DIGITS'],s
assert results('3^100/2*2')['Y']==str(3**100)
assert run('10^100/0')==['!UNDEFINED']
assert results('10^40/3')['Y']==str(10**40)+'/3'
print(len(big),'exact integers verified against Python, plus limit and division cases')
for expr in ['SIN(X)^2+COS(X)^2','COS(X^2+2)^2+SIN(X^2+2)^2','SIN(X)^2+COS(X)^2+LN(EXP(X))-X']:
    assert results(expr)['Y'] in ('1','1+X-X'),(expr,run(expr))
assert results('SIN(X)^2+COS(2X)^2')['Y']!='1'
assert results('SIN(X)/SIN(X)')['Y']=='SIN(X)/SIN(X)'
assert '!=0' in results('1/(X-1)-1/(X-1)')['X']
assert results('1/(X-1)+1/(X+1)')['X']=='0'
assert results('-32767X^7')['D']=='-229369X^6'
assert results('X^7/32767')['I']=='X^8/262136+C'
count=0
for n in (2,3,4):
    for f in ['SIN','COS','EXP']:
        for u in ['X','2*X+1']:
            s=f'X^{n}*{f}({u})'
            i=results(s)['I']
            assert i!='UNSOLVED' and sp.expand(sp.diff(parse(i),X)-parse(s))==0,(s,i)
            count+=1
print(count,'recursive integration-by-parts results verified by differentiation')
for d in (2,3):
    for it in range(30):
        mat=sp.Matrix(d,d,[rng.randint(-4,4) for _ in range(d*d)])
        s=':'.join(map(str,mat))
        r=results(s)
        assert parse(r['DET'])==mat.det() and parse(r['TR'])==mat.trace(),(s,r,mat)
        if mat.det():
            inv=sp.Matrix([list(map(parse,r['I'+str(i+1)].split(','))) for i in range(d)])
            assert mat*inv==sp.eye(d),(s,r,mat)
        else:assert 'SINGULAR' in run(s)
        rhs=sp.Matrix([rng.randint(-8,8) for _ in range(d)])
        s=':'.join(''.join('%+d%s'%(mat[i,j],'XYA'[j]) for j in range(d))+'%+d'%(-rhs[i]) for i in range(d))
        r=results(s)
        assert parse(r['DET'])==mat.det(),(s,r)
        if mat.det():
            v=sp.Matrix([parse(r[k]) for k in 'XYA'[:d]])
            assert mat*v==rhs,(s,r,mat,rhs)
        else:assert 'NO UNIQUE SOLUTION' in run(s)
for s in ('AX+Y-1:X+AY-2','A:1:1:A'):
    r=results(s)
    assert 'IF DET!=0' in run(s) and parse(r['DET'])==A**2-1
    mat=sp.Matrix([[A,1],[1,A]])
    if 'X' in r:
        assert (mat*sp.Matrix([parse(r[k]) for k in 'XY'])-sp.Matrix([1,2])).applyfunc(sp.cancel)==sp.zeros(2,1)
    else:
        inv=sp.Matrix([list(map(parse,r[k].split(','))) for k in ('I1','I2')])
        assert (mat*inv).applyfunc(sp.cancel)==sp.eye(2)
assert run('X^2+Y:X-1')==['F(X)=X-1','X=1','Y=-X^2']
print('60 matrices, 60 linear systems and both symbolic examples verified')
odes=[(1,2,1,'X^2'),(1,0,0,'X+1'),(1,-3,2,'0'),(1,0,-2,'X^2'),(1,1,1,'X-1'),(1,1,0,'3*X+1')]
odes.extend([(0,1,i,'X^2+3*X+1') for i in range(-3,4)])
for _ in range(22):
    odes.append((rng.choice([-2,-1,1,2]),rng.randint(-4,4),rng.randint(-3,3),rng.choice(['X','0','3*X^2-1'])))
for a,b,c,p in odes:
    s=f':{a}:{b}:{c}:{p}' if a else f':{-c}:{p}'
    r=results(s)
    assert r.get('Y')=='H+P',(s,run(s))
    h,w=parse(r['H']),parse(r['P'])
    def operator(y):return sp.expand(a*sp.diff(y,X,2)+b*sp.diff(y,X)+c*y)
    assert sp.simplify(operator(h))==0 and operator(w)==parse(p),(s,r)
    assert h.has(C1) and h.has(C2)==bool(a)
    if a:
        v,z=h.diff(C1),h.diff(C2)
        assert sp.simplify((v*z.diff(X)-z*v.diff(X)).subs(X,0))!=0,(s,r)
assert run(':1:1:1:1/(X+1)')==['CHECK SYNTAX']
print(len(odes),'ODE solutions satisfy the original equations with independent constants')
for s in ['120!','X+Y-3:2X-Y','A:1:1:A',':1:2:1:X^2']:
    cart=Calc().type(s).press('enter')
    assert cart.expr==s and extract(cart.m)==run(s)
    assert cart.press('mode').done
palette=Calc().press('apps')
assert palette.expr=='(X-1)(X+2)' and palette.m.memory[machine.L['HELPOPEN']]==2
assert palette.m.memory[machine.L['BASE']+76]==0x81
assert palette.press('0').press('demo').expr=='2^100'
saved=machine.RECORD
try:
    for i,s in [(19,'2^100'),(32,'SIN(X)^2+COS(X)^2'),(22+sum(machine.L[k+'BYTES'] for k in 'TBM')+7,':2:3')]:
        machine.RECORD=saved[:i]+bytes([saved[i]^1])+saved[i+1:]
        assert run(s)==['!CHECK NV MODULES'],(s,run(s))
finally:machine.RECORD=saved
print('Keypad, archive header, code checksum and recovery checks passed')
