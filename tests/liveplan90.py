"""Offline TI-84 Plus key and display reference for the live 9.0 runs.
Every input in this file is a physical key. Functions are carried across
launches by exactly the NVSLOTS bytes from the end of the preceding run.
"""
from ui import Calc,KEYS,COOKED
import ui,machine
from machine import L,SLOT_BASE,extract,word
from nova9_ui import invariant,slots,ORIGINAL,slotlist
from hashlib import sha256
def digest(b):return sha256(b).hexdigest()
def plan(which,initial=ORIGINAL):
    rows=[]
    activity=[]
    service=ui.os_call
    def observe(m):
        if m.pc==0x28:
            ret=word(m.memory[m.sp:m.sp+2])
            if word(m.memory[ret:ret+2])==0x5017:
                bank=machine.flashNames[(m.a-7)//4]
                if bank not in activity:activity.append(bank)
        return service(m)
    ui.os_call=observe
    c=Calc(apd=0)
    c.m.memory[SLOT_BASE:SLOT_BASE+222]=initial
    def add(key,label):
        ticks=0
        if key:
            activity.clear()
            c.m.ticks_to_stop=1800000000
            c.press(key)
            ticks=1800000000-c.m.ticks_to_stop
            assert 0<ticks<1800000000,(label,ticks)
        invariant(c)
        state=c.m.memory[L['EDITING']]
        mode=c.m.memory[L['HELPOPEN']]
        result=extract(c.m) if state and not mode else []
        assert result[:1]!=['!CHECK NV MODULES']
        code=COOKED[KEYS[key]] if key else 0
        assert code not in (0x3f,0x40,0x45)
        assert not rows or c.display!=rows[-1]['screen'],(key,label,c.expr)
        assert len(c.display)==768
        rows.append(dict(i=len(rows),run=which,label=label,key=key,code=code,expr=c.expr,mode=state,help=mode,
             screen=c.display,result=result,ticks=ticks,banks=activity.copy(),slots=slots(c),sha256=digest(c.display)))
    def step(keys,label,want=None,expr=None):
        keys=keys.split()
        for i,k in enumerate(keys):
            add(k,label if i==len(keys)-1 else label+str(i+1))
        if want is not None:assert want in ''.join(rows[-1]['result']),(label,c.expr,rows[-1]['result'])
        if expr is not None:assert c.expr==expr,(label,c.expr)
    add(None,'start')
    if which=='G':
        from liveplan94 import demonstrations
        demonstrations(step)
    elif which=='F':
        from liveplan93 import demonstrations
        demonstrations(step)
    elif which=='E':
        from liveplan92 import demonstrations
        demonstrations(step)
    elif which=='D':
        from liveplan91 import demonstrations
        demonstrations(step)
    elif which=='A':
        step('enter','onekey','D=2X+1')
        step('clear apps','palette')
        step('2 demo','boundsInput',expr='INT(X^2:A:Y)')
        step('apps enter','preview')
        step('0 enter','bounds','INT=Y^3/3-A^3/3')
        step('apps','definite')
        step('down','primitive')
        step('0 ans','pick')
        step('5','copy',expr='X^3/3')
        step('apps 3','deriveInput',expr='DER(X^3/3)')
        step('enter','derive','D=X^2')
        step('clear apps right right','functions')
        step('4 demo','defInput',expr='DEF(F:X^2+1)')
        step('enter','defined','F(X)=X^2+1')
        step('clear apps right right 1 3 )','callInput',expr='F(3)')
        step('enter','called','Y=10')
        assert slotlist(c)==['X^2+1','','']
        step('clear X + 3 del','backspace',expr='X+')
        step('2','end',expr='X+2')
    elif which=='B':
        step('clear apps right right 7','showInput',expr='SHOW(F)')
        step('enter','remembered','F(X)=X^2+1')
        step('clear apps right right 1 X ) apps 3','chainInput',expr='DER(F(X))')
        step('enter','chain','D=2*X')
        step('clear apps left 7','forgetInput',expr='DEL(F)')
        step('enter','forgot','CLEARED F')
        assert slots(c)==ORIGINAL
        step('clear apps 2 X ^ A )','branchInput',expr='INT(X^A)')
        step('enter','branches','IF A+1=0I=LN(ABS(X))+C')
        step('apps down','branch2d')
        step('0 ans','branchPick')
        step('6','branchCopy',expr='LN(ABS(X))')
        step('clear apps 4 ( X ^ 2 - 5 ) ^ 2 : 1 6 )','solveInput',expr='SOLVE((X^2-5)^2:16)')
        step('enter','solved','X=3X=-3X=1X=-1')
        step('ans','rootPick')
        step('5','end',expr='-3')
    elif which=='C':
        step('clear apps 2 1 / ( X ^ 2 + A ) )','quadInput',expr='INT(1/(X^2+A))')
        step('enter','quad','IF A<0')
        step('apps down','quad2d')
        step('down down','quadLog')
        step('0 ans','quadPick')
        step('3','quadCopy',expr='ATAN(X/SQRT(A))/SQRT(A)')
        step('clear apps 2 X ^ 2 * exp - X ^ 2 ) )','gaussInput',expr='INT(X^2*EXP(-X^2))')
        step('enter','gauss','ERF(')
        step('apps','gauss2d')
        step('right','gaussRight')
        step('0 clear apps 1 ( 1 - cos X ) ^ 2 ) / sin X ) )','trigInput',expr='SIMP((1-COS(X)^2)/SIN(X))')
        step('enter','trig','Y=SIN(X)WHERE SIN(X)<>0')
        step('clear','end',expr='')
    else:raise ValueError(which)
    assert len({q['label'] for q in rows})==len(rows)
    c.press('mode')
    assert c.done and c.m.sp==0xff02 and slots(c)==rows[-1]['slots']
    last=bytes(c.m.memory[0x9340:0x9640])
    ui.os_call=service
    return rows,last
def allruns():
    initial=ORIGINAL
    for name in 'ABC':
        rows,last=plan(name,initial)
        initial=rows[-1]['slots']
        yield name,rows,last
    assert initial==ORIGINAL
def publicrow(r):
    return {k:v for k,v in r.items() if k not in ('screen','slots','banks','ticks','code','mode','help')}
if __name__=='__main__':
    for name,rows,last in allruns():
        print(name,len(rows),'steps',round(sum(t['ticks'] for t in rows)/1e6,2),'M T-states plus OS time')
        for t in rows:
            if t['result'] or t['ticks']>3000000:
                print(t['i'],t['label'],t['expr'],t['result'][:2],round(t['ticks']/1e6,2))
