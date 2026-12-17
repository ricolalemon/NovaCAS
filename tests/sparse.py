"""Exact sparse algebra. SymPy is used only as an independent reference."""
import sys,re,random
from collections import Counter
import sympy as sy
from machine import run, extract, check_bank, L
from ui import Calc

X,Y,A=variables=sy.symbols('X Y A')
env={str(v):v for v in variables}
def poly(s):
    s=s.removesuffix('+C')
    s=re.sub(r'(?<=[\dXYA)])(?=[XYA(])','*',s)
    return sy.sympify(s.replace('^','**'),locals=env)
def fields(rows):
    d={}
    for line in rows:
        if line.startswith('IF '):
            key='IF'+str(len(d))
            d[key]=line[3:]
        elif '=' in line and re.match('^[A-Z]+=',line):
            key,v=line.split('=',1)
            d[key]=v
        elif not d:
            return dict(error=line)
        else:d[key]+=line
    return d
def page(s,k=0):return fields(run(s,'EXPAND',k))
def same(p,q,case):
    assert sy.expand(p-q)==0,(case,p,q)
rng=random.Random(841679)
tot=Counter()
def verify(s,derivatives=True):
    p=sy.cancel(poly(s))
    page0=page(s)
    assert 'F' in page0,(s,page0)
    same(poly(page0['F']),p,s)
    ref=sy.Poly(p,X,Y,A)
    assert page0['DEG']==f"{ref.total_degree() if p!=0 else '-'} TERMS={len(ref.terms()) if p!=0 else 0}",(s,page0,ref)
    tot['expanded']+=1
    if not derivatives:return
    active=[v for v in variables if v==X or str(v) in s]
    first=page(s,1);second=page(s,2);primitive=page(s,3)
    for i,u in enumerate(active):
        same(poly(first['D'+str(u)]),p.diff(u),s)
        tot['grad']+=1
        for v in active[i:]:
            key='D'+str(u)+str(v)
            same(poly(second[key]),p.diff(u,v),s)
            tot['hessian']+=1
        name='I'+str(u)
        assert primitive[name].endswith('+C')
        same(poly(primitive[name]).diff(u),p,s)
        tot['partial primitive']+=1
def div(f,d):
    s=f'({f})/({d})'
    view=page(s)
    [q],r=sy.reduced(poly(f),[poly(d)],X,Y,A,domain=sy.QQ,order='lex')
    if r==0:
        same(poly(view['F']),q,s)
        tot['exact division']+=1
    else:
        same(poly(view['Q']),q,s)
        same(poly(view['R']),r,s)
        same(poly(view['BY']),poly(d),s)
        same(poly(view['BY'])*poly(view['Q'])+poly(view['R']),poly(f),s)
        tot['division with remainder']+=1
    guards=[v for k,v in view.items() if k.startswith('IF')]
    assert len(guards)==1 and guards[0].endswith('!=0'),(s,view)
    same(poly(guards[0][:-3]),poly(d),s)
    tot['nonzero guard']+=1
if __name__=='__main__':
    for s in ['0','X-X','(X+Y+A)^3','X^2/2-Y^2/3','(X+Y)^3-(X-Y)^3','2X+Y+X+2Y',
              '(X+1)^10','(2X-Y)(X+Y)(X+2Y)','3X^35-A^41+Y^100','(X+Y+A)/6',
              '(X^2-Y^2)/(X-Y)','(X^3-Y^3)/(X-Y)','1/2*(X+A)*(Y-A)',
              'X^2Y+X*Y^2+X^3','2A*X^2+4A*X+2A','(X^2-X*Y)/X',
              'X^3Y^5A^2-X^2Y^3A^3+X^4Y^2','((X+1)^3*(Y-1)^2)/6','(X^2+Y^2+A^2)^2']:
        verify(s)
    for n in range(2,8):verify(f'(X+Y+A)^{n}',False)
    for _ in range(84):
        a,b,c,d,e,f=[rng.choice([-3,-2,-1,1,2,3]) for _ in range(6)]
        verify(f'({a}X{b:+}Y{c:+}A)*({d}X{e:+}Y{f:+})')
        verify(f'({a}X+Y)^{rng.choice([2,3])}{b:+}A*X{d:+}Y/3')
    for n in range(1,13):
        div(f'X^{n}-Y^{n}','X-Y')
        div(f'X^{n}+Y^{n}+1','X-Y')
    for _ in range(140):
        a,b,c,d,e,f=[rng.choice([-3,-2,-1,1,2,3]) for _ in range(6)]
        den=f'{a}X{b:+}Y{c:+}'
        div(f'({den})*({d}X{e:+}Y{f:+}A)',den)
        div(f'{d}X^2{e:+}XY{f:+}Y^2{a:+}A',den)
    div('X^2-Y^2','Y-X')
    div('X^2+XY+X+Y','Y+1')
    div('X^2+XY+X+Y','X+Y')
    div('Y^5-1','Y^2-1')
    div('X^3+2YA-3Y^2A','Y-A')
    verify('((X^2-Y^2)/(X-Y))^2+X')
    print(dict(tot))
    for s in ['A+','(X+Y)/0','(X+Y)/(X-X)','X:1','X^128','(X^63)^3','(X+Y+A)^20','((X+Y)^3)/(A-A)','(X+Y)^(1/2)']:
        r=run(s,'EXPAND')
        assert r[0].startswith('!'),(s,r)
    assert run('(X+Y+A+1)^5','EXPAND',1)[0]=='OUTPUT LIMIT'
    for bank in ['XPARSE','SPARSE','SPVIEW']:check_bank(bank,'(X^2-Y^2)/(X-Y)','EXPAND')
    for s in ['(X^2-Y^2)/(X-Y)','(X+Y+A)^3','(X+1)^10']:
        c=Calc().press('clear').type(s).press('window')
        for k in range(5):
            assert extract(c.m)==run(s,'EXPAND',k)
            assert c.expr==s and c.m.sp==0xfefc
            c.press('right')
        assert extract(c.m)==run(s,'EXPAND',0)
        c.press('left')
        assert extract(c.m)==run(s,'EXPAND',4)
        c.press('enter')
        assert c.expr==s and c.m.memory[L['EDITING']]==0
    c=Calc().press('clear').type('(X+Y)^3').press('window').press('ans').press('5')
    assert c.expr=='X^3+3X^2Y+3XY^2+Y^3',c.expr
    print('10 guards, 9 compressed-stream corruptions, 3 full keypad cycles and recall passed.')
