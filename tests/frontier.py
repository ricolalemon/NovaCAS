"""4.0. Check the actual packaged machine code independently of its UI."""
import math, random, re
from fractions import Fraction
import sympy as sp
from machine import run,extract,L
from ui import Calc
rng=random.Random(84004)
X,Y=sp.symbols('X Y',real=True)
def parse(s):
    s=re.sub(r'√(\d+)',r'SQRT(\1)',s)
    s=re.sub(r'(?<=\d)(?=X|Y|SQRT|LN)', '*', s)
    return sp.sympify(s.replace('^','**'),locals={'X':X,'Y':Y,'SIN':sp.sin,'COS':sp.cos,
                            'EXP':sp.exp,'LN':sp.log,'SQRT':sp.sqrt,'C':0})
def fields(s):
    r={}
    for line in run(s):
        m=re.match(r'^(DET|TR|RANK|R[1-4]|I[1-4]|L|V|F\(X\)|X|Y|H|P|B|A|INT|F|I|D)=(.*)',line)
        if m:
            k=m[1]
            r[k]=m[2]
        elif line.startswith(('NO ','SINGULAR','INFINITE ','FROM,TO','IF ')):continue
        elif r:r[k]+=line
    return r
# Long packed output, signs, division, and carry in both directions.
wide=[('2^2048',2**2048),('300!',math.factorial(300)),('449!',math.factorial(449)),('2^3321',2**3321),
      ('10^999+1',10**999+1),('10^999-1',10**999-1),('(-3)^1513',(-3)**1513),('300!/299!',300),
      ('10^999/10^500',10**499),('10^765/3',Fraction(10**765,3)),('10^400/(-3)',Fraction(-10**400,3))]
for _ in range(16):
    a,b=rng.randrange(256,885),rng.randrange(5,56)
    wide.append((f'10^{a}-10^{b}',10**a-10**b))
for s,n in wide:
    row=fields(s)
    assert row.get('Y')==str(n),(s,str(n)[:30],str(row)[:90])
    assert row['D']=='0' and row['X']=='NONE'
for s in ['2^3322','10^1000','450!','13^32767']:assert run(s)==['MAX 1000 DIGITS']
assert run('(-1)^32767')[0]=='Y=-1'
c=Calc()
for _ in range(9):c.press('demo')
c.press('enter')
assert c.expr=='2^2048'
head=c.display
for _ in range(60):c.press('down')
assert c.m.memory[L['SCROLL']]==c.m.memory[L['LINES']]-8 and c.display!=head
for _ in range(60):c.press('up')
assert c.display==head
c.press('del')
assert c.expr=='2^204'
print(len(wide),'wide results, boundaries, paging and backspace passed')
# Exact 4 by 4 determinants, inverses, singular ranks, augmented systems.
for test in range(50):
    m=sp.Matrix(4,4,[rng.randint(-2,2) for _ in range(16)])
    if test%7==0:m[0,:]=m[1,:]
    if test%9==0:m=m/2
    s=':'.join(map(str,m))
    r=fields(s)
    assert parse(r['RANK'])==m.rank() and parse(r['DET'])==m.det() and parse(r['TR'])==m.trace(),(s,r,m)
    if m.det():
        inv=sp.Matrix([[parse(v) for v in r['I'+str(i+1)].split(',')] for i in range(4)])
        assert m*inv==sp.eye(4),(s,inv,m)
    else:
        rr=sp.Matrix([[parse(v) for v in r['R'+str(i+1)].split(',')] for i in range(4)])
        assert rr==m.rref()[0],(s,r,rr)
for size in (2,3,4):
    for test in range(20):
        a=sp.Matrix(size,size+1,[rng.randint(-3,3) for _ in range(size*(size+1))])
        if test%4==0:a[0,:]=a[1,:]
        if test%8==0:a[0,size]+=1
        s=':'.join(map(str,a));r=fields(s)
        m=a[:,:size]
        assert int(r['RANK'])==m.rank(),(s,r)
        if m.det():
            v=sp.Matrix([parse(r[k]) for k in 'XYAB'[:size]])
            assert m*v==a[:,size],(s,r)
        else: assert ('NO SOLUTION' if a.rank()>m.rank() else 'INFINITE SOLUTIONS') in run(s),(s,r)
assert 'NO SOLUTION' in run('X+Y:2X+2Y-1')
assert 'INFINITE SOLUTIONS' in run('X+Y-1:2X+2Y-2')
assert fields('2:1:1:2')['V']=='(1,L-2)'
assert fields('1:0:0:0:2:0:0:0:3')['L']=='1,2,3'
print('50 fourth-order matrices and 60 augmented systems passed, including singular cases')
# Elimination: compare the polynomial with an independent resultant.
for i in range(50):
    n,k,p,q,t=[rng.randint(-3,3) for _ in range(5)]
    f=X**2+n*X*Y+Y**2+k*X+t
    g=Y+p*X+q
    if sp.expand(f.subs(Y,-p*X-q)).is_number:continue
    s=':'.join(str(w).replace(' ','').replace('**','^') for w in (f,g))
    r=fields(s)
    assert sp.expand(parse(r['F(X)'])-sp.resultant(f,g,Y))==0,(s,r)
    assert sp.expand(parse(r['Y'])+p*X+q)==0,(s,r)
assert fields('X^2+Y^2-5:X+Y-3')['X']=='1,2'
assert fields('XY-6:X+Y-5')['X']=='2,3'
assert 'ELSE' in run('Y^2+X-1:X*Y-X')
assert run('X^3+Y:X-1')==['USE TWO CONICS IN X,Y']
print('Quadratic elimination and exceptional branches passed')
# Initial conditions, including imaginary, irrational and repeated roots.
cases=[(1,0,0,'-9.8','0.29','3.8'),(1,2,1,'X^2','2','-1'),(1,0,-2,'X','3','2'),(1,1,1,'X^2','3','2')]
for i in range(24):
    cases.append((rng.choice([-2,-1,1,2]),rng.randint(-3,3),rng.randint(-3,3),'2*X+1',str(rng.randint(-3,3)),str(rng.randint(-3,3))))
for a,b,c,p,y0,v0 in cases:
    s=f':{a}:{b}:{c}:{p}:{y0}:{v0}';r=fields(s)
    y=parse(r['H'])+parse(r['P'])
    f=sp.Rational(p) if p=='-9.8' else parse(p)
    assert sp.simplify(a*y.diff(X,2)+b*y.diff(X)+c*y-f)==0,(s,r)
    assert sp.simplify(y.subs(X,0)-sp.Rational(y0))==0,(s,r)
    assert sp.simplify(y.diff(X).subs(X,0)-sp.Rational(v0))==0,(s,r)
    if r['Y']!='H+P':assert sp.expand(y-parse(r['Y']))==0
for rate in (-3,-1,0,1,2):
    s=f':0:1:{-rate}:2*X+1:1/2'
    r=fields(s);y=parse(r['H'])+parse(r['P'])
    assert sp.simplify(y.diff(X)-rate*y-2*X-1)==0 and y.subs(X,0)==sp.Rational(1,2)
for i in range(40):
    a,b,c,d,u,v=[rng.randint(-3,3) for _ in range(6)]
    p=f'{a}*X^3{b:+}*X^2{c:+}*X{d:+}'
    s=f'::{p}:{u}/2:{v}/2'
    r=fields(s)
    assert parse(r['INT'])==sp.integrate(parse(p),(X,sp.Rational(u,2),sp.Rational(v,2))),(s,r)
assert fields(':::2X:1:3')['Y']=='(3)*EXP(F)'
assert run(':::X:2:1')==['F=X^2/2','Y^(-1)=(1)^(-1)+(-1)*F']
assert run(':::X:2:0')[-1]=='Y=0'
assert run(':::X:-1:0')==['UNDEFINED']
print('33 linear IVPs, 40 exact definite integrals, and separable cases passed')
# Evaluate the coefficients actually printed by the machine. Include the
# non-real conjugate pair, not only the real root printed to two decimals.
def unpack(s,tag):
    pat=tag+r'=([^ ]+) V=([^ ]+) U=([-0-9/]+)'
    m=re.search(pat,s)
    assert m,s
    return [float(Fraction(v)) for v in m.groups()]
def cardano(s):
    assert 'T=CBRT(V+√J0) W=CBRT(V-√J0)' in s
    j,v,u=unpack(s,'J0')
    cbrt=lambda z:math.copysign(abs(z)**(1/3),z)
    t,w=cbrt(v+math.sqrt(j)),cbrt(v-math.sqrt(j))
    return [t+w-u]+[-(t+w)/2-u+sign*1j*math.sqrt(3)*(t-w)/2 for sign in (-1,1)]
cubics=[(0,a,b) for a in (-3,-2,-1,1,2,3) for b in range(1,6)
       if 4*a**3+27*b**2>0 and all(t**3+a*t+b for t in range(-5,6))]+[(1,1,2)]
for a,b,d in cubics:
    expr=f'X^3{a:+}X^2{b:+}X{d:+}'
    out=''.join(run(expr))
    assert 'X=T+W-U,(-T-W)/2-U±i√3*(T-W)/2' in out,out
    for r in cardano(out):assert abs(r**3+a*r**2+b*r+d)<1e-9,(expr,r,out)
out=''.join(run('X^3-3X+1'))
assert 'X=2*SQRT(-P)*COS((ACOS(V/SQRT((-P)^3))+2*K*PI)/3)-U' in out
p,v,u=unpack(out,'P')
for k in range(3):
    r=2*math.sqrt(-p)*math.cos((math.acos(v/(-p)**1.5)+2*k*math.pi)/3)-u
    assert abs(r**3-3*r+1)<1e-9
short=''.join(run('1/(X^3+X+1)'))
long=''.join(run('(X^2+2X+3)/(X^3+X^2+X+2)'))
res=''.join(run('1/(X^4+X+1)'))
assert 'I=Z*(LN(ABS(X-R))-LN(Q)/2-3R/S*ATAN((2X+R)/S))+C' in short
assert 'Q=X^2+R*X+R^2+F S=√(3R^2+4F)F=1Z=(1)/(3R^2+1)R=T+W-U' in short
assert 'I=Z*LN(ABS(X-R))+B/2*LN(Q)+(2J-M*B)/S*ATAN((2X+M)/S)+C' in long
assert 'Q=X^2+M*X+N N=R*M+F S=√(4N-M^2)B=1-Z J=2+R*B-M*ZM=R+1F=1Z=(R^2+2R+3)/(3R^2+2R+1)R=T+W-U' in long
assert 'I=RE(SUM((1)/(4R^3+1)*LN(X-R)))+CALL R: (R^4+R+1)=0' in res
rs=[complex(r) for r in sp.nroots(X**4+X+1)]
for x in [-3,-2,-1,0,0.25,1,3,10]:
    r=cardano(short)[0]
    z=1/(3*r**2+1)
    q=x**2+r*x+r**2+1
    der=z*(1/(x-r)-(2*x+r)/(2*q)-6*r/(3*r*r+4+(2*x+r)**2))
    assert abs(der-1/(x**3+x+1))<1e-9
    r=cardano(long)[0]
    m=r+1
    n=r*m+1
    q=x**2+m*x+n
    z=(r**2+2*r+3)/(3*r**2+2*r+1)
    b=1-z
    j=2+r*b-m*z
    der=z/(x-r)+b*(2*x+m)/(2*q)+2*(2*j-m*b)/(4*n-m*m+(2*x+m)**2)
    assert abs(der-(x**2+2*x+3)/(x**3+x**2+x+2))<1e-9
    der=sum(1/((4*r**3+1)*(x-r)) for r in rs)
    assert abs(der-1/(x**4+x+1))<1e-9
print(len(cubics)+1,'exact cubic formulas and three rational integral forms passed')
# TI-Nspire CAS support example, Solution 35032.
a=sp.Matrix([[4,5,7],[4,1,8],[1,6,5]])
r=fields('4:5:7:4:1:8:1:6:5')
assert parse(r['DET'])==a.det() and parse(r['TR'])==a.trace()
inv=sp.Matrix([[parse(v) for v in r['I'+str(i+1)].split(',')] for i in range(3)])
assert a*inv==sp.eye(3)
ev=sorted(float(v.removeprefix('~')) for v in r['L'].split(','))
assert len(ev)==3 and all(abs(x-y)<0.011 for x,y in zip(ev,sorted(map(float,sp.nroots(a.charpoly().as_expr())))))
# Faults in the new archived modules must be detected before execution.
import machine
for bank,s in [('N','X^2+Y:X-1'),('Z','1:1:3:2:-1:0'),('G','LN(X)/X'),('H','X^3+X+1')]:
    machine.check_bank(bank,s)
print('TI matrix example and 12 archived module integrity checks passed')
