"""9.4 ordinary-key demo plan for the monochrome TI-84 Plus."""
from liveplan90 import plan,ORIGINAL,publicrow,COOKED,KEYS,digest
def demonstrations(step):
    step('clear apps 2 2 * X * sin X sq ) ^ 7 )','wavein',expr='INT(2*X*SIN(X^2)^7)')
    step('enter','wave','-SIN(X^2)^6*COS(X^2)')
    step('clear apps 2 sin X ) ^ 6 * cos X ) ^ 4 : 0 : pi / 2 )','momentin',expr='INT(SIN(X)^6*COS(X)^4:0:PI/2)')
    step('enter','moment','INT=3*PI/512')
    step('apps','momentview')
    step('0 clear apps 2 sin X ) ^ A * cos X ) ^ apps left left 1 : 0 : pi / 2 )','betain',expr='INT(SIN(X)^A*COS(X)^B:0:PI/2)')
    step('enter','beta','WHERE A+1>0WHERE B+1>0')
    step('apps down','condition')
    step('0 clear apps 2 1 / sqrt X - A ) / sqrt apps left left 1 - X ) : A : apps left left 1 )','intervalin',expr='INT(1/SQRT(X-A)/SQRT(B-X):A:B)')
    step('enter','interval','INT=PIWHERE -A+B>0')
    step('clear apps 8 ( 1 + sin A * X ) ) ^ ( apps left left 1 / X ) : 0 )','zeroin',expr='LIM((1+SIN(A*X))^(B/X):0)')
    step('enter','zero','LIM=EXP(A*B)')
    step('clear apps 8 cos A / X ) ^ ( apps left left 1 * X sq ) : inf )','farin',expr='LIM(COS(A/X)^(B*X^2):INF)')
    step('enter','far','LIM=EXP(-A^2*B/2)')
    step('clear apps right right right','special')
    step('window','einhelp',expr='EIN(')
    step('demo','einin',expr='EIN(X)')
    step('enter','ein','I=X*EIN(X)-X-EXP(-X)+C')
    step('apps down down','eindiff')
    step('down','einprim')
    step('0 clear apps 2 apps right right right trace 1 : 2 : X ) )','kumin',expr='INT(KUM(1:2:X))')
    step('enter','kum','I=-EIN(-X)+C')
    step('clear apps 2 ( 1 - exp - X sq ) ) / X : 0 : A )','removablein',expr='INT((1-EXP(-X^2))/X:0:A)')
    step('enter','removable','INT=EIN(A^2)/2')
    step('apps','removableview')
    step('0 clear','end',expr='')
def allruns():
    rows,last=plan('G',ORIGINAL)
    assert all(r['slots']==ORIGINAL for r in rows)
    yield 'G',rows,last
if __name__=='__main__':
    for k,rows,last in allruns():
        print(k,len(rows),'screens',sum(t['ticks'] for t in rows),'ticks')
        for t in rows:
            if t['label'][-1].isdigit():continue
            print(t['i'],t['label'],t['expr'],t['result'][:1],t['ticks'])
