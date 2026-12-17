"""Cross product of inner functions and rational outer functions."""
from quartics import expand
from kernelcheck import verify,formula
from machine import run,check_bank
import mpmath as mp
mp.mp.dps=60
inners=[('SIN(X)','COS(X)'),('COS(X)','-SIN(X)'),('EXP(X)','EXP(X)'),('LN(X)','1/X'),
        ('SIN(3*X-1)','3*COS(3*X-1)'),('EXP(2*X+1)','2*EXP(2*X+1)'),('LN(2*X+1)','2/(2*X+1)'),
        ('X^3+X','3*X^2+1'),('X^2+X','2*X+1'),('SIN(X^2)','2*X*COS(X^2)'),
        ('EXP(SIN(X))','COS(X)*EXP(SIN(X))'),('LN(1+X^2)','2*X/(1+X^2)')]
dens=['(t+1)^2*(t+2)','1+t^4','(t^2+1)*(t^2+4)','(t^2+t+1)^2','t^4+4','(t+1)^3*(t-2)^2','(t^2+1)^3']
def check():
    count=0
    bad=[]
    for t,dt in inners:
        for den in dens:
            s='('+dt+')/('+den.replace('t','('+t+')')+')'
            if len(s)>69:continue
            data=''.join(run(s))
            p=data.split('I=')[-1]
            try:
                pts=('.12491','.35631','.58113','1.19071')
                verify(s,expand(p),pts)
                if 'LET ' in data.split('I=')[0]:
                    der=formula(expand(data.split('D=')[-1].split('I=')[0]))
                    for x in map(mp.mpf,pts):
                        want=mp.diff(formula(s),x)
                        assert abs(der(x)-want)<mp.mpf('1e-46')*(1+abs(want)),(s,der(x),want)

            except Exception as er:
                bad.append(s)
                if len(bad)<=17:print('FAIL',s,p[:39],str(er)[:47])
            count+=1
    print(count,'composites,',len(bad),'misses')
    assert not bad,bad[:2]
    for bank in ('RATINT','RIASSEMBLE'):
        check_bank(bank,'COS(X)/(1+SIN(X)^4)')
if __name__=='__main__':
    check()
