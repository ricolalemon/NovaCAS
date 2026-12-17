"""Full-stack polynomial and rational commands checked over Q[X]."""
from sequences import *
from sparse import fields
def checked(expr,w):
    v=answer(expr)
    assert sy.cancel(poly(v)-w)==0,(expr,v,w)
def pairs():
    n=0
    for i in range(135):
        a,b=rng.randrange(-300,301),rng.randrange(-100,101)
        exact(f'GCD({a}:{b})',math.gcd(a,b))
        exact(f'LCM({a}:{b})',math.lcm(a,b))
        n+=2
    for i in range(100):
        a,b,c=rng.sample(range(-4,5),3)
        d,e,f=(rng.randrange(1,4) for _ in range(3))
        p=f'{d}*(X+{a})*(X+{b})^2/{e}'
        q=f'{e}*(X+{a})*(X+{c})/{f}'
        checked(f'GCD({p}:{q})',X+a)
        checked(f'LCM({p}:{q})',(X+a)*(X+b)**2*(X+c))
        r=fields(run(f'DIV({p}:{q})'))
        assert set(r)=={'Q','R'},(p,q,r)
        dq,dr=sy.div(poly(p),poly(q),X,domain=sy.QQ)
        assert sy.expand(poly(r['Q'])-dq)==0 and sy.expand(poly(r['R'])-dr)==0,(p,q,r,dq,dr)
        n+=3
    for s,w in [('GCD(X^15-1:X^12-1)',X**3-1),('LCM(X^6-1:X^4-1)',(X**6-1)*(X**2+1)),
                ('GCD(0:X^3/2-1)',X**3-2),('LCM(0:X^3)',0),('GCD(0:0)',0),
                ('GCD(-4/3:2/9)',Q(2,9)),('LCM(2/3:5/12)',Q(10,3))]:
        checked(s,w)
        n+=1
    print(n,'integer and polynomial gcd, lcm and exact division checks')
def apart():
    n=0
    cases=['1/(X*(X+1))','1/(X^2-1)','(X^3+X^2-X)/(X^2-1)','(X^2+1)/(X*(X-1)^2)',
           '(X^2-1)/(X-1)','(X^3+1)/((2X+1)^2*(3X-2))','X^2-1','1/(X^2+1)',
           '1/(X^4-1)','(3X^2+1)/(X^3+X)','1/X-1/(X+1)','1/((2X-1)*(2X+1))',
           '2/(X+1)^2-3/(X-1)^2','1/(X^3-X)^2','(X^2+2X+1)/(X+1)^2','X^-3+3/X',
           '(X/3+1)/((X-2/3)*(X+1))','(X^8-1)/(X^4-1)','(X^15-1)/(X-1)','0/X']
    for i in range(160):
        a,b,c=rng.sample(range(-3,4),3)
        m=rng.randint(1,3)
        p,q=rng.randint(-3,3),rng.randint(-3,3)
        cases.append(f'({p}X^3+{q}X+1)/((X+{a})^{m}*(X+{b}))')
    for q in ('X^2+1','X^2+X+1','X^2-2','2*X^2-X+1'):
        for r in ('X^2+4','X^2-X+1','X^2+2*X+3','X+1'):
            for m in (1,2):
                for num in ('1','(X+2)','(X^3-2*X+1)'):
                    cases.append(f'{num}/(({q})^{m}*({r}))')
    for s in cases:
        rows=run('APART('+s+')')
        assert rows[0].startswith('Y='),(s,rows)
        v=''.join(rows).split('IF ')[0].removesuffix('REST MAY FACTOR')[2:]
        assert sy.cancel(poly(v)-poly(s))==0,(s,rows)
        if '/' in s or '^-' in s:assert 'IF ' in ''.join(rows),(s,rows)
        n+=1
    print(n,'partial fractions recombined exactly, including removed poles')
def guard():
    for e in ['DIV(X:0)','GCD(1/X:X)','APART(1/(X-X))','APART(0^0)','GCD(X:X:X)','APART(SIN(X))','APART(1/(1/X))']:
        assert not run(e)[0].startswith(('Q=','Y=')),(e,run(e))
    for bank in ['OPERATORS','TELESCOPE','RPFACTOR','RPVIEW']:
        check_bank(bank,'APART((X^2+1)/(X*(X-1)^2))')
    check_bank('RATINT','APART(1/((X^2+1)*(X^2+4)))')
    assert 'REST MAY FACTOR' not in run('APART(1/(X^4+4))')
    assert 'REST MAY FACTOR' in run('APART(1/(X^4+1))')
    print('7 domain checks, two residual diagnostics and 15 corrupted-bank trials passed')
if __name__=='__main__':
    pairs()
    apart()
    guard()
