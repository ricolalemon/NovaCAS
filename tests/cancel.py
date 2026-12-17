"""Inject physical scan codes at different phases of real assembled commands.
Z80 times here exclude TI-OS service, USB traffic and the physical display.
"""
from ui import Calc,KEYS
from machine import L,word,CODE,extract
from interaction import invariant,caption,val
from statistics import median
from pathlib import Path
import random
def exercise(s,command,at,code=15,show=None):
    c=Calc(apd=0 if at%3 else 4).press('clear')
    m=c.m
    k=L['INPUT']
    m.memory[k:k+len(s)+1]=s.encode()+b'\0'
    m.memory[L['CURSOR']]=m.memory[L['LENGTH']]=len(s)
    c.press('left')
    ix=val(c,'cursor')
    assert ix==len(s)-1
    times=[]
    frames=[]
    consumed=[]
    start=500000000
    m.ticks_to_stop=start
    def watch(h):
        t=start-h.ticks_to_stop
        if h.pc==0x28:
            ret=word(h.memory[h.sp:h.sp+2])
            bcall=word(h.memory[ret:ret+2])
            if bcall==0x486a:frames.append((t,bytes(h.memory[0x9340:0x9640])))
            elif bcall==0x4018:
                consumed.append(t)
                assert h.sp>=0xfe00 and h.iy==0x89f0
                assert bytes(h.memory[0x9d95:0x9d95+len(CODE)])==CODE
        if frames and not times and t-frames[0][0]>=at and len(frames)==1:
            h.memory[0x843f]=code
            times.append((t,h.memory[L['SPECIAL']]))
    c.watch=watch
    c.press(command)
    c.watch=None
    invariant(c)
    assert c.expr==s and len(frames)>=2,(s,command,frames[:1])
    final=c.display
    c.display=frames[0][1]
    caption(c,1," @ NOVA 9   WORKING...",True)
    caption(c,58,"CLEAR STOP   MODE EXIT",True)
    if show:c.show(str(show)+'busy.png')
    c.display=final
    if code!=15:
        assert not consumed and m.memory[0x843f]==code and val(c,'editing'),(s,command,times,extract(m))
        return
    assert times and len(consumed)==1,(s,command,at,times,consumed,extract(m)[:1])
    assert m.memory[0x843f]==0 and ix==val(c,'cursor')
    assert not any(val(c,x) for x in ('editing','editcache','editguide','lines','scroll','special','helpopen'))
    caption(c,36,'STOPPED    INPUT KEPT')
    if show:c.show(str(show)+'stop.png')
    c.press('del')
    assert c.expr==s[:ix-1]+s[ix:]
    c.press('clear').type('X^2-1').press('enter')
    assert extract(m)[:3]==['Y=X^2-1','X=1,-1','D=2X'] or extract(m)[:3]==['Y=X^2-1','X=-1,1','D=2X'],extract(m)
    invariant(c)
    c.press('mode')
    assert c.done and m.sp==0xff02
    return consumed[0]-times[0][0],times[0][1]

def arithmetic():
    # All quotient and remainder registers, with both shift paths.
    rng=random.Random(97126)
    from machine import new,END
    m=new()
    n=0
    for x in [0,1,2,3,255,256,257,999,10000,32767,32768,65534,65535]+[rng.randrange(65536) for _ in range(1000)]:
        for y in [1,2,3,5,7,9,10,99,100,127,128,255,256,257,32767,32768,65535,rng.randint(1,65535)]:
            m.pc=L['DIVIDE'];m.sp=0xff00
            m.hl=x;m.de=y;m.bc=0xbeef
            m.memory[m.sp:m.sp+2]=END.to_bytes(2,'little')
            while m.pc!=END:m.run()
            assert (m.hl,m.bc)==divmod(x,y) and m.de==y and m.a==0 and m.sp==0xff02,(x,y,m.hl,m.bc)
            n+=1
    print(n,'unsigned quotient/remainder pairs passed')

if __name__=='__main__':
    arithmetic()
    values=[]
    for s,cmd,stamps in [
        ('X^2-1','enter',[0]),('X^7-2X+1','enter',[0,.4,1,2]),
        ('449!','enter',[0,1.5,3,5,10,15]),('2^3321','graph',[1.2,3,8,15]),
        ('X^2*EXP(X)*COS(X)','enter',[0,1.5,4,6,9]),
        ('ROOTS(X^5-X-1)','enter',[1,4,7,11,14]),
        ('GB(X^2-Y:X^3-A)','enter',[0,1,2.2]),
        (':1:2:1:X^7','enter',[0,2,4,6,8]),
        ('X^2-1','trace',[0,.6]),('X^2-1','window',[0,.8]),
        ('SIN(X)','stat',[0,1])]:
        for stamp in stamps:
            values.append(exercise(s,cmd,round(stamp*1e6)))
    for k in (1,2,3,4,9,10,56):exercise('SIN(X)','enter',0,code=k)
    elapsed=[n for n,bank in values]
    print(len(elapsed),'cancellations, median/max T-states until consumption',median(elapsed),max(elapsed),'plus 7 other keys')
    assert max(elapsed)<3_600_000
