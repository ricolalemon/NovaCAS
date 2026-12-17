"""Entire integrals. Compare the actual Z80 results against independent
quadrature, derivatives of 1F1 and the 2F2 power series for Ein.
"""
from kummer93 import read, values, check
from nova9_math import mp, field, Counter, run
from nova9_ui import Calc, command, path, settext, extract, slots, ORIGINAL
from cancel import exercise
mp.mp.dps=55
count=Counter()
def primitives():
    for b in range(2,14):
        for g,r in [('X',''),('2*X+1',''),('X^2','2*X*')]:
            f=r+f'KUM(1:{b}:{g})'
            s='INT('+f+')'
            rows=run(s)
            assert 'EIN(' in ''.join(rows),(s,rows)
            prim=read(field(rows,'I'))
            fun=read(f)
            for a in ('-1.5','-0.15','0','0.25','1.2'):
                x=mp.mpf(a)
                check(mp.diff(lambda z:prim(dict(X=z)),x),fun(dict(X=x)),s,rows,a)
                count['Kummer primitive probes']+=1
        for a,h in (('1','2'),('0','A')):
            if b>=12 and a=='0':continue # rational offsets can exceed the signed integer range
            s=f'INT(KUM(1:{b}:X):{a}:{h})'
            rows=run(s)
            area=read(field(rows,'INT'))
            for z in (['-0.3','0','1.4'] if h=='A' else ['2']):
                y=mp.mpf(z)
                check(area(dict(A=y)),mp.quad(lambda t:mp.hyp1f1(1,b,t),[mp.mpf(a),y]),s,rows,y)
                count['Kummer quadrature']+=1
    for g,d in [('X',''),('3*X-1',''),('X^3','3*X^2*'),('A*X^2+B','X*')]:
        f=d+'EIN('+g+')'
        a=read(field(run('INT('+f+')'),'I'))
        b=read(field(run('DER(EIN('+g+'))'),'D'))
        fun=read(f)
        plain=read('EIN('+g+')')
        v=values(A='1.5',B='-0.2')
        for x in ('-1.1','0','0.5','1.25'):
            t=mp.mpf(x)
            check(mp.diff(lambda z:a(dict(v,X=z)),t),fun(dict(v,X=t)),g,x)
            check(mp.diff(lambda z:plain(dict(v,X=z)),t),b(dict(v,X=t)),g,x)
            count['Ein differentiation and substitution']+=2

def areas():
    for m in range(1,9):
        for reverse in (False,True):
            g='A*X'+(f'^{m}' if m>1 else '')
            f=('(1-EXP(-'+g+'))' if reverse else '(EXP('+g+')-1)')+'/X'
            s='INT('+f+':T:Y)'
            rows=run(s)
            assert not any('WHERE' in x for x in rows),(s,rows)
            area=read(field(rows,'INT'))
            for a,l,h in [('1.75','-1.1','0.375'),('-1.25','0','-1'),('0','-1','1')]:
                v=values(A=a,T=l,Y=h)
                k=v['A']*(-1 if reverse else 1)
                fn=lambda x:(mp.expm1(k*x**m)/x if x else (k if m==1 else 0))
                check(area(v),(-1 if reverse else 1)*mp.quad(fn,[v['T'],0,v['Y']]),s,rows,v)
                count['removable endpoint quadrature']+=1
    for s,w in {
        'INT((EXP(X)-1)/X)':'I=-EIN(-X)+CWHERE X<>0',
        'INT((EXP(X+1)-1)/(X+1):-2:1)':'INT=-EIN(-2)+EIN(1)F=-EIN(-X-1)',
        'INT((3*EXP(-2*X)-3)/X:0:1)':'INT=-3*EIN(2)F=-3*EIN(2*X)',
        'DER(INT(KUM(1:2:X)))':'D=KUM(1:2:X)',
        'DER(EIN(X):2)':'D=-KUM(2:3:-X)/2',
        'SOLVE(EIN(3*X+Y):0)':'X=-Y/3',
        'SIMP(EIN(0))':'Y=0','AT(EIN(X):X:0)':'Y=0',
        'SIMP(EIN(0:1))':'TOO MANY ARGUMENTS',
        'INT(KUM(1:A:X))':'NO ANTIDERIVATIVE',
        'INT(KUM(1:14:X))':'NO ANTIDERIVATIVE',
        'INT(KUM(1:12:X):0:A)':'RANGE >32767'}.items():
        v=''.join(run(s))
        assert v==w,(s,v,w)
        count['exact answers and bounds']+=1
    for f in ['(EXP(X)-1)/X^2:0:1','(EXP(X+1)-1)/(X-1):0:2',
              '(3*EXP(-2*X)-2)/X:0:1','(EXP(X^2+1)-1)/X:-1:1','(EXP(A*X+B)-1)/X:0:1']:
        v=run('INT('+f+')')
        assert v in (['INT=CHECK INTERVAL'],['NO ANTIDERIVATIVE'],['CHECK INTERVAL']),(f,v)
        count['guarded poles']+=1

def keys():
    c=Calc(apd=0)
    def press(x):path(c,*x.split())
    press('clear apps right right right window')
    assert c.expr=='EIN('
    press('demo enter')
    assert extract(c.m)==['Y=EIN(X)','X=0','D=KUM(1:2:-X)','I=X*EIN(X)-X-EXP(-X)+C']
    press('apps down down down 0 clear X + apps right right right window')
    assert c.expr=='X+EIN('
    press('entry')
    assert c.expr=='X+'
    press('clear')
    s='X+'*33+'X'
    settext(c,s)
    press('apps right right right window')
    assert c.expr==s and slots(c)==ORIGINAL
    assert command(c,'DEF(F:X:EIN(X))')=='F(X)=EIN(X)'
    assert command(c,'DER(F(X))')=='D=KUM(1:2:-X)'
    for f in ('INT(KUM(1:10:X))','INT((EXP(A*X^2)-1)/X:T:Y)'):
        for t in (0,1300000,3900000):
            assert exercise(f,'enter',t)[0]<3600000
            count['interrupt and rerun']+=1
if __name__=='__main__':
    keys()
    primitives()
    areas()
    print(dict(count))
