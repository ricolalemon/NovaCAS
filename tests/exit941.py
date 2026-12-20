"""Exit from actual assembled UI states. All hardware service timings are excluded."""
from ui import Calc, COOKED, KEYS
from machine import ROOT, L, CODE, END, PKG, word, missing, extract
from nova9_ui import path, settext, command, slots, slotlist, ST, ORIGINAL
from interaction import val, invariant, caption
from statistics import median
import json,sys

MODE=0x37
LIMIT=600_000_000
assert KEYS['mode']==MODE and COOKED[MODE]==0x45
def bcall(m):
    if m.pc==0x28:
        pc=word(m.memory[m.sp:m.sp+2])
        return word(m.memory[pc:pc+2])
def finished(c,initial,apd):
    m=c.m
    assert c.done and (m.pc,m.sp,m.ix,m.iy)==(END,0xff02,0,0x89f0)
    assert m.iff1 and not m.int_disabled
    assert not m.memory[0x843f] and not any(m.memory[0x9340:0x9640])
    assert c.display==bytes(768)
    assert m.memory[0x89f8]&4==apd&4
    assert m.memory[0x89f3]&1 and not m.memory[0x89f2]&4
    assert m.memory[0x9d95:0x9d95+len(CODE)]==CODE
    assert m.memory[0xbe00:0xbe00+len(PKG)-74]==PKG[72:-2]
    assert slots(c)==initial

def one(c,route='os',allocation=True):
    invariant(c)
    m=c.m
    assert not c.done
    ram=slots(c)
    apd=m.memory[0x89f8]
    # A repurposed display must return to text and force a graph redraw.
    m.memory[0x89f2]=0xad
    m.memory[0x89f3]=0x12
    if route!='os' or not allocation:m.memory[0x89ec:0x89ee]=b'\xaa\x55'
    trace=[]
    def watch(z):
        k=bcall(z)
        if k is not None:trace.append(k)
    c.watch=watch
    m.ticks_to_stop=LIMIT
    if route=='queued':
        # A scan published during repaint, before the next GetKey.
        m.memory[0x843f]=MODE
        m.pc=L['WAITKEY']+1
        c.resume()
    elif route=='burst':
        assert val(c,'editcache')
        c.press('mode',raw=True)
    else:c.press('mode')
    routine=[0x417a,0x42f1] if route=='os' else [0x4018]
    if route=='os' and allocation:
        routine+=[0x4357,0x4972,0x417a,0x42f1,0x42fd,0x42f7]
    assert [k for k in trace if k!=0x4c84]==routine+[0x486a,0x4558,0x456d],trace
    assert word(m.memory[0x89ec:0x89ee])==(len(CODE)+2 if allocation else 0x55aa)
    assert m.memory[0x89f2]==0xa9 and m.memory[0x89f3]==0x13
    finished(c,ram,apd)
    return LIMIT-m.ticks_to_stop

def paths():
    examples=['','clear','clear 1 + 2','enter','enter ans','enter apps','enter apps down right',
              'apps enter','apps enter right','apps 2','zoom','zoom right','zoom left','zoom right 1',
              'trace','window','stat','clear 1 + enter','clear 1 / 0 enter','clear 1 clear entry',
              'clear 1 clear 2','clear 1 clear enter','enter enter','enter graph','clear 1 apps 1',
              'clear X apps right right right window','clear X apps right right right trace']
    examples+=['apps'+' right'*i for i in range(6)]
    examples+=['catalog'+' right'*i for i in range(5)]
    visits=[]
    layers=set()
    panels=set()
    for apd in (0,4):
        for steps in examples:
            c=path(Calc(apd=apd),*steps.split())
            layer=val(c,'helpopen')
            layers.add(layer)
            if layer==2:panels.add(c.m.memory[ST])
            for route in ('os','queued')+(('burst',) if val(c,'editcache') else ()):
                saved=bytes(c.m.get_state_view())
                display=c.display
                visits.append(one(c,route))
                c.m.get_state_view()[:]=saved
                c.display,c.done,c.watch=display,False,None
        c=Calc(apd=apd)
        for item in ('F:X+1','G:Y:Y^2','H:X:Y:X+Y'):
            assert not command(c,'DEF('+item+')').startswith('!')
        assert slots(c)!=ORIGINAL and all(slotlist(c))
        visits.append(one(c.press('apps')))
        visits.append(one(Calc(apd=apd,allocation=8123),allocation=False))
        c=Calc(apd=apd)
        settext(c,'1'*69)
        path(c,'catalog','1')
        assert val(c,'helpopen')==5
        layers.add(5)
        visits.append(one(c))
        c=Calc(apd=apd)
        p=(ROOT/'NVPANEL.8xv').read_bytes()[59:68]
        try:
            missing.add(p)
            path(c,'apps')
            assert extract(c.m)==['!CHECK NV MODULES']
            visits.append(one(c))
        finally:missing.clear()
    assert set(range(9))|{10,11}<=layers,layers
    assert set(range(129,135))|{0,144,145}<=panels,panels
    print('One-press exit:',len(visits),'paths; layers',sorted(layers),'panels',sorted(panels),
          'max',max(visits),'T-states excluding OS services')

def replay():
    # Clone the CPU after each key, then quit the clone. Continue on
    # the original state so every single prefix remains independently tested.
    from liveplan90 import plan
    import liveplan90
    steps=[]
    original=liveplan90.invariant
    def check(c):
        original(c)
        saved=bytes(c.m.get_state_view())
        display=c.display
        old=(c.key,c.watch)
        steps.append(one(c))
        c.m.get_state_view()[:]=saved
        c.key,c.watch=old
        c.display,c.done=display,False
        original(c)
    liveplan90.invariant=check
    try:
        initial=ORIGINAL
        for name in 'ABCDEFG':
            rows,final=plan(name,initial)
            assert final==bytes(768)
            initial=rows[-1]['slots']
    finally:liveplan90.invariant=original
    assert initial==ORIGINAL and len(steps)==798,len(steps)
    print(len(steps),'recorded key sequence prefixes independently exited. Max',max(steps),'T-states')

def work(s,k,offset,apd=0,late=False):
    c=settext(Calc(apd=apd),s)
    c.press('left')
    m=c.m
    start=slots(c)
    frames=[]
    raw=[]
    injected=[]
    events=[]
    # The CPU itself runs until the requested instruction boundary. No
    # source or service code is changed by the injection.
    def inject(z):
        assert not injected
        z.memory[0x843f]=MODE
        injected.append((z.pc,z.sp))
        z.ticks_to_stop=LIMIT
    def observe(z):
        op=bcall(z)
        if op==0x486a:
            frames.append(bytes(z.memory[0x9340:0x9640]))
            if len(frames)==1:
                if not late:
                    if offset==0:inject(z)
                    else:z.ticks_to_stop=offset
            elif late and len(frames)==2:inject(z)
        if frames and not late and not injected and z.ticks_to_stop==0:inject(z)
        if injected and op in (0x4018,0x4972):
            assert op==0x4018 and z.sp>=0xfe00 and z.iy==0x89f0
            assert z.memory[L['FULLSLOT']:L['IMAGEEND']]==CODE[L['FULLSLOT']-0x9d95:]
            raw.append(LIMIT-z.ticks_to_stop)
        if op is not None:events.append(op)
    c.watch=observe
    m.ticks_to_stop=LIMIT
    c.press(k)
    # The harness stops at WAITKEY, before the real pending-key test.
    # Resume the CPU once without issuing a key or invoking GetKey.
    if not c.done and injected:
        assert m.pc==L['WAITKEY'] and m.memory[0x843f]==MODE
        m.pc+=1
        c.resume()
    assert injected and len(raw)==1 and frames[-1]==bytes(768),(s,k,offset,injected,raw,events[-5:])
    assert events.count(0x4972)==1
    finished(c,start,apd)
    c.display=frames[0]
    caption(c,1,' @ NOVA 9   WORKING...',True)
    caption(c,58,'CLEAR STOP   MODE EXIT',True)
    return LIMIT-m.ticks_to_stop
def busy():
    tasks=[('449!','enter'),('2^3321','graph'),('ROOTS(X^5-X-1)','enter'),
           ('GB(X^2-Y:X^3-A)','enter'),('X^2-1','trace'),('X^2-1','window'),('SIN(X)','stat'),
           ('INT(X^2:A:Y)','enter'),('INT(1/(X^4+1))','enter'),('SIMP((1-COS(X)^2)/SIN(X))','enter'),
           ('SCAN(Y*EXP(-X^2)+A/(X^2+A^2))','enter'),('SOLVE((X^2-1)^2:16)','enter'),
           ('DET(1:X:1:0:Y:2:X:0:3:0:1:0:1:2:0:X)','enter'),
           ('SER(EXP(SIN(X)):7)','enter'),('INT(EXP(A*X^2+B*X))','enter'),
           ('INT(1/((X-A)^2*(X-B)))','enter'),('FACTOR(X^6-1)','enter'),
           ('INT(KUM(1:2:X))','enter'),('INT((1-EXP(-X^2))/X:0:A)','enter')]
    times=[]
    for s,k in tasks:
        f=[]
        c=settext(Calc(),s).press('left')
        c.m.ticks_to_stop=LIMIT
        def frame(m):
            if bcall(m)==0x486a:f.append(LIMIT-m.ticks_to_stop)
        c.watch=frame
        c.press(k)
        assert len(f)==2
        span=f[1]-f[0]
        for j,part in enumerate((0,.03,.17,.38,.59,.72,.88,.98)):
            tm=work(s,k,int(span*part),4*(j%2))
            times.append((tm,s,k,part))
        times.append((work(s,k,0,4,True),s,k,'last LCD'))
    assert len(times)==171
    print('Working exit',len(times),'during',len(tasks),'commands; median',int(median(t[0] for t in times)),
          'max',max(times,key=lambda r:r[0]),'T-states excluding TI-OS')
    assert max(t[0] for t in times)<3600000
if __name__=='__main__':
    for fn in (paths,replay,busy):
        if len(sys.argv)==1 or fn.__name__ in sys.argv:fn()
