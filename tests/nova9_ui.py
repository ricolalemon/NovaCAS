"""Run APPS, natural display, Ans and persistent function storage on Z80."""
import binascii,random,sys
from pathlib import Path
import machine
from machine import L,SLOT,SLOT_BASE,extract,word,ROOT,missing
from ui import Calc,KEYS
from interaction import invariant,val
ST=L['BASE']+76
ORIGINAL=SLOT[72:-2]
def slots(c):
    return bytes(c.m.memory[SLOT_BASE:SLOT_BASE+len(ORIGINAL)])
def slotlist(c):
    data=slots(c)
    assert len(data)==222 and data[:6]==ORIGINAL[:6]
    values=[]
    for off in range(6,222,72):
        chunk=data[off:off+72]
        n=chunk[0]
        assert n<=69 and not any(chunk[1+n:70])
        assert binascii.crc_hqx(chunk[:70],65535)==word(chunk[70:])
        values.append(chunk[1:n+1].decode())
    return values
def path(c,*steps):
    for k in steps:
        c.press(k)
        invariant(c)
    return c
def settext(c,s):
    assert len(s)<=69
    path(c,'clear')
    p=L['INPUT']
    m=c.m.memory
    m[p:p+len(s)+1]=s.encode()+b'\0'
    m[L['CURSOR']]=m[L['LENGTH']]=len(s)
    m[L['FRESH']]=m[L['EDITCACHE']]=0
    return c
def command(c,s):
    path(settext(c,s),'enter')
    return ''.join(extract(c.m))
def palette():
    count=demos=wraps=0
    c=Calc(apd=0)
    path(c,'clear','apps')
    first=c.display
    seen=set()
    for j in range(6):
        assert c.m.memory[ST]==0x81+j
        seen.add(c.display)
        path(c,'apps')
    assert len(seen)==6 and first==c.display
    path(c,'left','right','up','down')
    assert first==c.display
    path(c,'0')
    pages=(ROOT/'src'/'commands9.txt').read_text().split('#')[1:]
    for j,page in enumerate(pages):
        for i,l in enumerate(page.splitlines()[1:],1):
            label,token,mode,helptext,demo=l.split('|')
            pick=['apps']+['right']*j+[str(i)]
            path(c,'clear',*pick)
            assert c.expr==token,(j,i,c.expr,token)
            count+=1
            if demo:
                path(c,'demo')
                assert c.expr==demo,(label,c.expr,demo)
                demos+=1
            path(c,'clear','X','+','1',*pick)
            expect={'!':token,'.':'X+1'+token,'+':token+'X+1)',':':token+'X+1:'}[mode]
            assert c.expr==expect,(label,c.expr,expect)
            if mode in '+:':
                path(c,'entry')
                assert c.expr=='X+1',(label,c.expr)
                wraps+=1
                path(c,'clear','X','+',*pick)
                assert c.expr=='X+'+token,(label,c.expr)
                path(c,'clear','X','+','1','left',*pick)
                assert c.expr=='X+'+token+'1'
    assert count==54
    path(c,'clear','X','+','1','left','del')
    assert c.expr=='X1' and val(c,'cursor')==1
    path(c,'del','del')
    assert c.expr=='1' and not val(c,'cursor')
    long='X+'*34+'X'
    path(settext(c,long),'apps','1')
    assert c.expr==long and val(c,'cursor')==69
    assert slots(c)==ORIGINAL
    print(count,'palette selections,',demos,'examples,',wraps,'wrappers; exact insertion, recall, backspace and length limit')
def persistence():
    c=Calc(apd=0)
    path(c,'clear','apps','right','right','4','demo','enter')
    assert slotlist(c)==['X^2+1','','']
    path(c,'clear','apps','right','right','1','3',')','enter')
    assert extract(c.m)[0]=='Y=10'
    path(c,'clear','apps','right','right','5','demo','enter')
    assert slotlist(c)==['X^2+1','F(X)+A','']
    assert command(c,'AT(G(X):2)')=='Y=A+5'
    assert command(c,'DEF(H:INT(SIN(T)/T:T:0:X))')=='H(X)=INT(SIN(T)/T:T:0:X)'
    assert command(c,'TAY(H(X):5)')=='P=X^5/600-X^3/18+XTHROUGH ORDER 5'
    before=slots(c)
    for source in ['DEF(F:F(X))','DEF(F:G(X))','DEF(F:INT(G(X)))','DEF(G:DEF(F:X))','AT(DEL(F):1)','SIMP(DEF(H:3))','DEF(F:X+)','DEF(X:0)']:
        msg=command(c,source)
        assert slots(c)==before and not msg.startswith(('F(X)=','G(X)=','H(X)=','CLEARED')),(source,msg)
    c.press('mode')
    assert c.done and slots(c)==before
    c=Calc(apd=0)
    c.m.memory[SLOT_BASE:SLOT_BASE+222]=before
    assert command(c,'SHOW(F)')=='F(X)=X^2+1'
    assert command(c,'SHOW(G)')=='G(X)=F(X)+A'
    assert command(c,'AT(G(X):4)')=='Y=A+17'
    assert command(c,'DEF(F:1/COS(X))')=='F(X)=1/COS(X)'
    assert command(c,'LIM(F(X):PI/4)')=='LIM=SQRT(2)'
    assert command(c,'AT(G(X):PI/4)')=='Y=SQRT(2)+A'
    assert command(c,'DEF(F:LN(X))')=='F(X)=LN(X)'
    assert command(c,'F(-1)')=='UNDEFINED IN REALS'
    for key in '789':
        path(c,'clear','apps','left',key,'enter')
        assert extract(c.m)[0].startswith('CLEARED')
    assert slots(c)==ORIGINAL
    assert command(c,'SHOW(F)')=='NO DEFINITION'
    for i in [0,1,2,4,6,7,9,75,76,77,78,143,149,150,151,220,221]:
        c=Calc()
        j=max(0,(i-6)//72)
        c.m.memory[SLOT_BASE+i]^=1
        before=slots(c)
        for mode in ['DEF(%s:1)','DEL(%s)','SHOW(%s)']:
            z=command(c,mode%'FGH'[j])
            assert z=='CHECK NVSLOTS' and slots(c)==before,(i,j,z)
    try:
        missing.add(SLOT[59:68])
        for source in ['F(1)','DEF(F:1)','DEL(F)']:
            c=Calc()
            assert command(c,source)=='CHECK NVSLOTS' and slots(c)==ORIGINAL
        assert command(c,'SIMP(X+X)')=='Y=2*X'
    finally:missing.clear()
    print('F/G/H persist across fresh launches; rejected invalid saves and 54 missing/damaged-record operations')
def ans():
    c=Calc()
    tests=[
        ('INT(X^A)',{'3':'X^(A+1)/(A+1)','6':'LN(ABS(X))'}),
        ('INT(1/(X^2+A))',{'3':'ATAN(X/SQRT(A))/SQRT(A)','6':'LN(ABS((X-SQRT(-A))/(X+SQRT(-A))))/(2*SQRT(-A))','9':'-1/X'}),
        ('INT(EXP(A*X^2+B*X))',{'9':'EXP(X*B)/B','2':'X'}),
        ('SOLVE((X^2-5)^2:16)',dict(zip('4567',['3','-3','1','-1']))),
        ('INT(X^2:A:Y)',{'6':'Y^3/3-A^3/3','5':'X^3/3'}),
        ('SIMP((1-COS(X)^2)/SIN(X))',{'1':'SIN(X)'}),
        ('DER(X^2+A)',{'2':'2*X'}),
        ('LIM(SIN(X)/X:0)',{'1':'1'}),
        ('DET(X:1:1:X)',{'6':'X^2-1'})]
    total=0
    for s,fields in tests:
        for key,x in fields.items():
            answer=command(c,s)
            path(c,'ans',key)
            assert not val(c,'editing') and c.expr==x,(s,key,x,c.expr,answer)
            path(c,'apps','1','enter')
            assert extract(c.m)[0].startswith('Y='),(s,x,extract(c.m))
            total+=1
    for s in ['SOLVE(SIN(X):1)','SOLVE(X^2:1)','DER(F(X))','SOLVE(EXP(X):-1)']:
        answer=command(c,s)
        path(c,'ans','4')
        assert c.expr==s,(s,answer)
        path(c,'clear')
    print(total,'copied expressions computed again; formal derivatives and ambiguous fields protected')
def displays():
    c=Calc()
    samples=ROOT/'build'/'screen9'
    samples.mkdir(exist_ok=True)
    path(c,'clear','apps')
    c.show(samples/'apps.png')
    path(c,'0')
    c.type('(X^2+1)/(X+1)')
    orig=c.display
    path(c,'apps','enter')
    assert c.m.memory[ST]==0x90 and orig!=c.display
    c.show(samples/'preview.png')
    path(c,'0')
    assert c.display==orig
    for tag,s in [('bounds','INT(X^2:A:Y)'),('parameter','INT(1/(X^2+A))'),('radical','SIMP(SQRT(X+1)/(X^2+1))'),('roots','SOLVE((X^2-A)^2:1)'),('surd','SIMP((1+SQRT(3))^(-1))')]:
        command(c,s)
        orig=c.display
        before=bytes(c.m.memory[L['RESULT']:L['ENDOUT']])
        path(c,'apps')
        assert c.m.memory[ST]==0x91
        c.show(samples/(tag+'.png'))
        for k in 'right down down up left + - up'.split():path(c,k)
        path(c,'0')
        assert c.display==orig and c.expr==s
        assert c.m.memory[L['RESULT']:L['ENDOUT']]==before
    command(c,'INT(X^2:A:Y)')
    path(c,'apps')
    a=c.display
    path(c,'down')
    assert a!=c.display and c.m.memory[ST+1]==1
    path(c,'up')
    assert a==c.display
    path(c,'0','ans','6')
    assert c.expr=='Y^3/3-A^3/3'
    c.press('mode')
    assert c.done and slots(c)==ORIGINAL
    print('Natural display input, results, scrolling, return, Ans, exit and six LCD snapshots passed')
if __name__=='__main__':
    for t in (palette,persistence,ans,displays):
        if len(sys.argv)<2 or t.__name__ in sys.argv:t()
