"""Machine-level exact fractions against Python's arbitrary-precision arithmetic."""
from fractions import Fraction as F
from math import factorial
from random import Random
from machine import run,check_bank
r=Random(824600)
n=0

def check(expr,val):
    global n
    rows=run(expr)
    out=''.join(rows)
    assert out.split('X=')[0]=='Y='+str(val),(expr, str(val), rows[:8])
    assert ('X=NONE' if val else 'X=ALL X')+'D=0' in out, (expr,rows)
    n+=1

for op in '+-*/':
    for _ in range(95):
        a,c=(r.randint(-10**12,10**12) or 1 for _ in range(2))
        b,d=(r.randint(-99999,99999) or 1 for _ in range(2))
        s=f'({a}/{b}){op}({c}/{d})'
        t=eval(s.replace('(', 'F(').replace('/', ',') if op!='/' else f'F({a},{b})/F({c},{d})')
        check(s,t)
for _ in range(100):
    a,b,p=r.randrange(1,23),r.randrange(1,26),r.randrange(1,60)
    check(f'({a}/{b})^(-{p})',F(b,a)**p)
    check(f'-{a}.{b:03d}^{p}',-F(a*1000+b,1000)**p)
    check(f'.{a:02d}^(-{p})/{b}',F(100,a)**p/b)
    check(f'{a}^{p}/({b}^{p}+1)*{a}+{b}^-2',F(a**p,b**p+1)*a+F(1,b**2))
for _ in range(60):
    a,b,p=r.randint(2,10),r.randint(2,10),r.randint(12,70)
    check(f'{a}^{p}/{b}^{p}',F(a,b)**p)
    check(f'({a}^{p}/{b}^{p})*({b}^{p}/{a}^{p})',1)
for e,v in [
    ('3^100/2*2',3**100),('2^40/6^10',F(2**40,6**10)),
    ('10^999/6',F(10**999,6)),('2^400/6^90',F(2**400,6**90)),
    ('(10^60/3-10^61/7)/(3/5)',F(-115*10**60,63)),
    ('(2^90/11-2^90/11)/(3/7)',0),('3^100/2(5)',F(5*3**100,2)),
    ('(8!/7-6!)/5',F(factorial(8)//7-factorial(6),5)),
    ('10^200/7+10^200/7',F(2*10**200,7)),
    ('(9/6)^80/(-3/2)^80',1),('10^(-3)*-2^-4',F(-1,16000)),
    ('1.234567890123456789*10^18',1234567890123456789),
    ('((10^123-1)/(10^41-1))*9',9*(10**123-1)//(10**41-1)),
    ('-.5/-.5',1),('-(15/45)^-15',-3**15),('10^60/(-7/9)',F(-9*10**60,7)),
    ('0^999/12345',0),('1230000000^(+2)',1230000000**2)
]:check(e,v)
for e in ('0^-2','10^100/0','2^-100/0','(2^100/3)/(1/3-1/3)','1/(3^100/2-3^100/2)','(1/2)!'):
    assert run(e)==['!UNDEFINED'],(e,run(e))
assert run('10^2.33')[0]=='Y=10^(233/100)'
for e in ('10^2.3.3','12345.','2^(-)', '2^(-3','1.2.3','1234!2'):
    assert run(e)[0].startswith('!'),(e,run(e))
assert run('(2/3)^720')==['FRACTION >320 DIGITS']
check_bank('WIDEQ','3^100/2*2')
print(n,'signed rational expressions verified including repeated division, cancellation, decimal literals and negative powers')
