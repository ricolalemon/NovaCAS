"""Generated inverse chains and substitution families, executed by the packaged Z80.
Check the printed expressions independently. No rules are imported from the solver.
"""
import itertools, math, re
from pathlib import Path
import sympy as sp
import machine
from machine import run,L
from ui import Calc

X,K,J,S,T=sp.symbols('X K J S T',real=True)
ENV=dict(X=X,K=K,J=J,S=S,T=T,PI=sp.pi,C=0,LN=sp.log,ABS=sp.Abs,EXP=sp.exp,
         SQRT=sp.sqrt,INV=lambda u:1/u,COS=sp.cos,SIN=sp.sin,TAN=sp.tan,
         ASIN=sp.asin,ACOS=sp.acos,ATAN=sp.atan,ROOT=lambda n,v:sp.real_root(v,n))
def parse(s):
    return sp.sympify(s.replace('^','**'),locals=ENV)

def cards(s):
    rows=run(s)
    answers=[]
    for line in rows:
        if len(answers)<4 and line.startswith('YXDI'[len(answers)]+'='):answers.append(line[2:])
        else:answers[-1]+=" "*((-(len(answers[-1])+2))%24)+line
    assert len(answers)==4,(s,rows)
    return answers

def fun(s):return sp.lambdify(X,parse(s),'math')
def close(a,b):
    return math.isfinite(a) and math.isfinite(b) and abs(a-b)<1.e-7*(1+abs(a))
def primitive(s):
    answer=cards(s)[3]
    assert answer.endswith('+C'),(s,answer)
    lhs=fun(s)
    rhs=sp.lambdify(X,sp.diff(parse(answer.replace('LN(ABS(', 'LN((')),X),'math')
    checked=0
    for x in [-1.31,-.61,-.21,.13,.31,.62,.83,1.21,1.58,2.11,2.57]:
        try:a,b=lhs(x),rhs(x)
        except (ZeroDivisionError,ValueError,OverflowError):continue
        if isinstance(a,complex) or isinstance(b,complex):continue
        assert close(a,b),(s,answer,x,a,b)
        checked+=1
    assert checked>=2,(s,answer,checked)

integrals=set()
for a,b in [(1,0),(2,1),(3,2),(4,3)]:
    inner=f'({a}*X+{b})'
    for f in ['SIN','COS']:
        for k in [1,2,3]:
            integrals.add(f'{f}({k}*LN({inner})+1)')
            integrals.add(f'{f}({k}*LN({inner})+1)/{inner}')
            integrals.add(f'{f}({k}*SQRT({inner})+1)')
    for n in range(2,6):
        for f in ['COS','SIN','EXP']:
            integrals.add(f'X^{n-1}*{f}({a}*X^{n}+{b})')
            integrals.add(f'{f}({a}*X^{n}+{b})*X^{n-1}')
    integrals.update([f'EXP({a}*LN(X)+{b})',f'LN({a}*X)/X',
                      f'COS({inner})/(1+SIN({inner})^2)',f'SIN({inner})*EXP(COS({inner}))'])
for u,du in [('SIN(X)','COS(X)'),('COS(X)','-SIN(X)'),('EXP(X)','EXP(X)'),
             ('LN(X)','1/X'),('X^2+X','2*X+1'),('SIN(LN(X))','COS(LN(X))/X')]:
    for f in ['SIN','COS','TAN','EXP','LN','SQRT']:
        for flip in [0,1]:
            parts=[f'{f}({u})','('+du+')']
            if flip:parts.reverse()
            integrals.add('*'.join(parts))
for n in range(1,7):
    integrals.update([f'SIN(X)^{n}*COS(X)^3',f'SIN(X)^3*COS(X)^{n}',
                      f'X^{n}*COS(LN(X))',f'X^{n}*SIN(LN(X))'])
integrals.update(['SIN(LN(X))','COS(LN(X))','SIN(LN(X))/X','SIN(LN(LN(X)))/X',
                  'EXP(SIN(LN(X)))*COS(LN(X))/X','X*COS(X^2+1)','LN(COS(X))*TAN(X)',
                  'EXP(X)/(1+EXP(2*X))','2*X/SQRT(1-X^4)','COS(X)/SQRT(1-SIN(X)^2)',
                  'EXP(LN(X)^2)*LN(X)/X','1/(X*SQRT(1-LN(X)^2))',
                  'SIN(LN(X))+X','SIN(LN(X))-COS(LN(X))','EXP(SIN(X))*COS(X)+COS(LN(X))',
                  'EXP(2*X)*EXP(-2*X)','EXP(X)*EXP(3*X+1)','SQRT(X)*EXP(SQRT(X))'])
for s in sorted(integrals):primitive(s)
print(len(integrals),'primitives differentiated and checked at independent real points')

def root_values(expr):
    formula=cards(expr)[1]
    assert 'UNSOLVED' not in formula and 'NONE' not in formula,(expr,formula)
    roots=[]
    for branch in formula.split(' OR '):
        body,*tests=branch.split(' IF ')
        body=re.sub(r' [ST]=±1','',body)
        rhs=parse(body)
        guard=[]
        for test in tests:
            m=re.fullmatch(r'(.+?)(>=|<=|!=|>)(0|1)',test)
            assert m,(formula,test)
            guard.append((parse(m[1]),m[2],int(m[3])))
        used=set(rhs.free_symbols).union(*(g[0].free_symbols for g in guard))
        assert used<={X,K,J,S,T},(expr,used)
        args=[v for v in (K,J,S,T) if v in used]
        seq=[[-1,1] if v in (S,T) else [-1,0,1] for v in args]
        vals=sp.lambdify(args,rhs,'math')
        original=fun(expr)
        start=len(roots)
        for tup in itertools.product(*seq):
            params=dict(zip(args,tup))
            def passed(check):
                f,op,v=check
                y=float(f.subs(params))
                return {'>':y>v,'>=':y>=v,'<=':y<=v,'!=':y!=v}[op]
            if not all(passed(g) for g in guard if X not in g[0].free_symbols):continue
            x=vals(*tup)
            params[X]=x
            if not all(passed(g) for g in guard if X in g[0].free_symbols):continue
            assert close(float(original(x)),0),(expr,formula,tup,x,original(x))
            roots.append(x)
        assert len(roots)>start,(expr,branch)
    return roots

equations=set()
for a,b in [(1,0),(2,1),(3,2),(5,-1)]:
    u=f'({a}*X{b:+})'
    for f in ['SIN','COS','TAN']:
        for target in ['','-1/2','+1/3']:
            for arg in [f'LN({u})',f'EXP({u})',f'SQRT({u})']:
                equations.add(f'{f}({arg}){target}')
        equations.add(f'{f}(({a}*X+1)/(X+4))')
    for n in [1,2,3]:
        equations.update([f'LN(LN({u}))-{n}',f'SQRT(EXP({u})-1)-{n}',
                          f'LN({u}^2)-{n}',f'EXP({u})-{n}/2'])
equations.update(['SIN(LN(X))','COS(LN(X))','SIN(SIN(X))','TAN(SIN(X))-1',
                  'SIN(COS(LN(X)))','LN((2*LN(X)+1)/(LN(X)+3))',
                  'SIN(X)*COS(X)','SIN(X)/X','X*COS(X^2+1)','SIN(X)*LN(X)',
                  'EXP(SIN(X))*COS(X)','LN(X)-LN(3)','EXP(3*X)-EXP(2)',
                  '2^SIN(X)-1','LN(X)/X','LN(X^3)+3','3-SQRT(X)'])
total=0
for s in sorted(equations):total+=len(root_values(s))
for s in ['SIN(X)-2','COS(LN(X))+2','2*EXP(X)+3','EXP(LN(X))+1','SQRT(X)+1',
          'LN((X+1)/(X-1))','X*EXP(LN(X))','LN(X-1)/(X-2)','(X-1)*INV(X-1)',
          'LN(SIN(X))-2','(EXP(X)+2)*(EXP(X)+1)']:
    assert cards(s)[1]=='NONE',(s,cards(s))
for s,expected in [('X*LN(X)','1'),('(X-1)*LN(X-1)','2'),('LN(X)*LN(X-1)','2'),
                   ('LN(LN(X))-2','EXP(EXP(2))'),('SQRT(EXP(2X)-1)-3','LN(10)/2'),
                   ('SIN(LN(X))','EXP(K*PI)'),('LN((X+1)/(X-1))-LN(2)','3')]:
    assert cards(s)[1]==expected,(s,cards(s))
print(len(equations),'inverse equations with',total,'root substitutions; range and pole exclusions passed')
for s in ['SIN(X^2)','COS(X^2+1)','EXP(X^2)','SIN(EXP(X))']:
    assert cards(s)[3].endswith('+C'), (s,cards(s))
for s in ['SIN(SIN(X))','TAN(EXP(X))','EXP(SIN(X))','EXP(SIN(X))*SIN(X)',
          'COS(X)*SIN(X^2)','X^2*COS(X^3+2*X)*3','COS(LN(X^2+1))','SIN(X^3+X)']:
    assert cards(s)[3].startswith('C+SUM(N=0..INF,'),(s,cards(s))
assert len(root_values('LN(X^2+X)-1'))==2
for s in ['SIN(X)+X','COS(X^2)-X','LN((X+1)/(X+1))']:
    assert cards(s)[1]=='UNSOLVED',(s,cards(s))
for bank,s in [('W','SIN(LN(X))'),('U','X*COS(X^2+1)'),('P','SIN(EXP(X))'),
               ('F','INV(SIN(X))'),('J','EXP(SIN(X))')]:
    machine.check_bank(bank,s)
print('Series fallback, incomplete factors and W, U, P, F, J archive checks passed')

# Compare the 482 entries published with the release to the actual cards.
cases=[{},{}]
section=0
for line in Path(__file__).with_name('substitution-5.md').read_text().splitlines():
    if line=='## Nested inverse functions':section=1
    if not line.startswith('| '+chr(96)):continue
    expr,prev,answer=line[2:-2].split(' | ')
    expr,answer=expr.strip(chr(96)),answer.strip(chr(96))
    assert expr not in cases[section]
    cases[section][expr]=prev
    actual=cards(expr)[1 if section else 3]
    assert answer==actual,(expr,answer,actual)
for group,items,count in zip(cases,[integrals,equations],[32,0]):
    assert group.keys()==items and sum(v!='unsolved' for v in group.values())==count

# The replacement N differs from M in four dots, with the spacer bit clear.
glyph=lambda ch: int.from_bytes(machine.CODE[L['FONT']-0x9d95+2*(ord(ch)-32):][:2],'little')
assert (glyph('N')^glyph('M')).bit_count()>=4 and not glyph('N')&1
assert all(glyph('N')!=glyph(chr(c)) for c in range(65,91) if c!=ord('N'))
print('All 482 published 5.0 answers and the N/M glyph distinction verified')
