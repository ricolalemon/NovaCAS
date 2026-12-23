"""Exercise the command transfers and compare mathematical values.
A matched command must preserve its input buffer, including optional X,
and must not discard the endpoints, skip the OS restore, or run twice.
"""
from machine import cas_bank,run,check_bank,L,extract
from nova9_math import numeric,parse,check_numeric,mp,field
from cancel import exercise
from collections import Counter
import re,itertools,random
count=Counter()
def math_check():
    for k in ('SIN','COS','EXP'):
        for m in range(1,6):
            g='X' if m==1 else str(m)+'*X+'+str(m-1)
            f=k+'(SQRT('+g+'))'
            base=run(f)
            assert 'I=' in ''.join(base)
            prim=''.join(base).split('I=')[-1].rsplit('+C',1)[0]
            check_numeric(f,prim)
            count['independent primitives']+=1
            for var in ('',':X'):
                req='INT('+f+var+')'
                rows=run(req)
                check_numeric(f,field(rows,'I'))
                assert 'WHERE ' in ''.join(rows),(req,rows)
                count['explicit primitives']+=1
            for lo,hi in [(0,1),(2,0)]:
                arg=':'+str(lo)+':'+str(hi)
                std=run('::'+f+arg)
                val=''.join(std)
                assert 'INT=' in val and 'FROM,TO=' in val,(f,val)
                a=numeric(parse(f))
                got=numeric(parse(val.split('INT=')[-1]))(*([0]*8))
                ref=mp.quad(lambda t:a(t,*([0]*7)),[lo,hi])
                assert abs(got-ref)<mp.mpf('1e-28')*(1+abs(ref)),(f,got,ref)
                count['finite quadrature']+=1
                for var in ('',':X'):
                    req='INT('+f+var+arg+')'
                    rows=run(req)
                    # The new affine-root path can return a symbolic
                    # primitive even when an old explicit route used
                    # the finite-interval engine. Check both independently.
                    v=field(rows,'INT')
                    assert abs(numeric(parse(v))(*([0]*8))-ref)<mp.mpf('1e-28')*(1+abs(ref)),(req,rows,std)
                    check_numeric(f,''.join(rows).split('F=')[1].split('WHERE')[0])
                    count['explicit bounds']+=1

def transfers():
    for f in ['1/(X^3+X+1)','X^X','LN(1+X^2)','SIN(X^3)','COS(X^3)','1/(X^3+X+3)','1/(X^3+2*X+2)']:
        expect=run(f)
        assert 'I=' in ''.join(expect),f
        for var in ('',':X'):
            req='INT('+f+var+')'
            assert run(req)==expect,(req,expect,run(req))
            count['other primitives']+=1
    for f in ['2^(-X):X','EXP(-X):X','EXP(-2*X):X','3^(-X):X','X*EXP(X):2','LN(X):3*X','X^5-X-1:0','X^3-X:0','(X^3-X)/(X-1):0','2^X:X']:
        expected=run('EQ('+f+')')
        assert 'X=UNSOLVED' not in expected and any(r.startswith('X=') for r in expected),f
        for x in ('',':X'):
            req='SOLVE('+f+x+')'
            got=run(req)
            if f.startswith(('EXP(','X*EXP(')):
                # The parameter solver returns a reusable root directly.
                assert len(got)==1 and got[0] in expected,(req,expected,got)
                a=numeric(parse(got[0][2:]))(*([0]*8))
                u,v=f.split(':')
                assert abs(numeric(parse(u)-parse(v))(a,*([0]*7)))<mp.mpf('1e-32')
            elif f in ('X^3-X:0','(X^3-X)/(X-1):0'):
                # A factored equation can produce exact expressions instead
                # of the legacy isolating intervals. Compare sets of roots
                # and check that the cancelled pole stays excluded.
                roots=[int(n) for line in got if line.startswith('X=') for n in line[2:].split(',')]
                assert sorted(roots)==([-1,0,1] if f[0]=='X' else [-1,0]),(f,got)
                if '/' in f:assert 'WHERE X-1<>0' in got
            elif f=='LN(X):3*X':
                assert got==['X=NONE IN REALS','WHERE X>0'] and 'X=NONE' in expected
            else:
                assert got==expected,(req,expected,got)
            count['equations']+=1
    for f in ['1/X:0','ABS(X)/X:0','TAN(X):PI/2','SIGN(X):0','SIN(1/X):0','X*COS(1/X):0','LN(X):0','SQRT(X):0','SQRT(1-X^2):1','ACOS(X):1','ATANH(X):1','EXP(1/X):0','ATAN(1/X):0','1/X^10:0','X^X:0','1/(X-X):1','ASIN(X):2','SIN(X):INF','EXP(X):INF','(1+1/X)^X:INF','(1+2/X)^(3X):INF','X^X:INF','ATANH(X):-1']:
        req='LIM('+f+')'
        actual,legacy=run(req),run(f,'SERIES')
        if f in ('(1+1/X)^X:INF','(1+2/X)^(3X):INF'):
            assert legacy==['AT=INF']+actual and actual==['LIM=EXP('+('1' if f.startswith('(1+1') else '6')+')']
        else:assert actual==legacy,(req,actual,legacy)
        count['one-sided and infinite limits']+=1
    for f,out in [('WITH(SOLVE(2^(-X):X):GT(X:0))','X=W(LN(2))/LN(2)IF X>0'),
        ('WITH(LIM(1/X:0):X)','POLE AT POINT'),('SOLVE(2^(-X):X:Y)','Y=UNSOLVED'),
        ('SOLVE(2^(-X):X:1)','EXPECTED A VARIABLE'),('INT(SIN(SQRT(X)):A:B)','INT=2*(-SQRT(B)*COS(SQRT(B))+SIN(SQRT(B)))-2*(-SQRT(A)*COS(SQRT(A))+SIN(SQRT(A)))F=2*(-SQRT(X)*COS(SQRT(X))+SIN(SQRT(X)))WHERE A>=0WHERE B>=0'),
        ('INT(SIN(SQRT(T)):T)','I=2*(-SQRT(T)*COS(SQRT(T))+SIN(SQRT(T)))+CWHERE T>=0'),
        ('SIMP(INT(SIN(SQRT(X))))','Y=2*(-SQRT(X)*COS(SQRT(X))+SIN(SQRT(X)))WHERE X>=0'),
        ('WITH(INT(SIN(SQRT(X))):X)','I=2*(-SQRT(X)*COS(SQRT(X))+SIN(SQRT(X)))+CIF X>0'),('INT(X^X:A:Y)','NO ANTIDERIVATIVE')]:
        assert ''.join(run(f))==out,(f,run(f))
        count['preserved context']+=1

def stress():
    for k,s in [('OPERATORS','SOLVE(2^(-X):X)'),('LIMPARSE','LIM(1/X:0)'),('C','INT(LN(1+X^2):X:0:1)'),(cas_bank('anti'),'INT(X^X)'),(cas_bank('tail'),'INT(EXP(-A*X^2):-INF:INF)'),(cas_bank('gaussian'),'INT(EXP(-A*X^2):-INF:INF)')]:
        check_bank(k,s)
        count['corrupted payloads']+=3
    for s in ['INT(1/(X^3+X+1))','INT(SIN(SQRT(X)):X:0:1)','SOLVE(2^(-X):X)','LIM(1/X:0)','INT(X^4*EXP(A*X^2+B*X))','INT(EXP(-A*X^2):-INF:INF)','INT(SIN(A*X^2)/X:0:INF)']:
        for t in (0,1200000,4400000,8900000):
            assert exercise(s,'enter',t)[0]<3600000
            count['interrupt and restart']+=1
    randomizer=random.Random(92123)
    for _ in range(180):
        k=randomizer.choice(['INT','LIM','SOLVE'])
        v=randomizer.choice(['X','-X','X^2','1/X','A*X','SQRT(X)','T','F(X)','(X+1)^3'])
        g=randomizer.choice(['SIN','EXP','COS','LN','SQRT','SIGN','ATAN','ABS','TAN','ERF','EI'])+'('+v+')'
        p=randomizer.choice(['-INF','INF','1','-1','X','0','PI/2','A','INF+1','--INF',''])
        q=randomizer.choice(['INF','-INF','0','X','1','A','F(X)','INF*0',''])
        suffix=randomizer.choice([':'+p,':'+p+':'+q,':X:'+p+':'+q,':T:'+p+':'+q])
        s=k+'('+g+suffix+')'
        r=run(s)
        assert 1<=len(r)<=25 and r[0]!='!CHECK NV MODULES',(s,r)
        count['extra inputs']+=1

if __name__=='__main__':
    math_check()
    transfers()
    stress()
    print(dict(count))
