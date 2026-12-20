"""Z80 emulation timing for editor code. TI system calls, LCD hardware,
physical debounce, USB latency and ROM waiting are intentionally absent.
"""
from ui import Calc
from machine import L
from statistics import median
def tick(c,key,raw=False):
    c.m.ticks_to_stop=6000000
    # Isolate the cost of releasing, waiting and reloading the image.
    # The existing render budget still applies, including the fast path.
    checkpoint=[]
    def hit(m):
        if m.pc==L['DISPATCH']:
            checkpoint.append(6000000-m.ticks_to_stop)
            m.clear_breakpoint(L['DISPATCH'])
    c.m.set_breakpoint(L['DISPATCH'])
    c.watch=hit
    c.press(key,raw)
    c.watch=None
    elapsed=6000000-c.m.ticks_to_stop
    assert 0<elapsed<6000000,(elapsed,key)
    assert len(checkpoint)==1,(key,checkpoint)
    if not raw:
        assert 0<checkpoint[0]<212000,(key,checkpoint)
        wake.append(checkpoint[0])
        return elapsed-checkpoint[0]
    return elapsed
wake=[]
def profile():
    result={}
    c=Calc().press('clear')
    for n in (0,8,24,40,56,68):
        c.press('clear').type('X'*n)
        for raw in (False,True):
            path='fast' if raw else 'idle'
            baseline=c.expr
            ins=tick(c,'X',raw)
            assert c.expr==baseline+'X'
            erase=tick(c,'del',raw)
            assert c.expr==baseline
            for k,v in [('insert',ins),('delete',erase)]:
                result.setdefault(path+' '+k,[]).append(v)
    c.press('clear').type('X^2+1')
    result['menu open']=[tick(c,'catalog')]
    result['menu page']=[tick(c,k) for k in ('left','left','right','right','right','right','left','left')]
    result['menu return']=[tick(c,'0')]
    assert c.expr=='X^2+1'
    c.press('clear').press('catalog').press('left')
    result['menu select']=[tick(c,'7')]
    assert c.expr=='DIFF('
    result['guide entry']=[tick(c,k,True) for k in 'X^2:2)']
    assert c.expr=='DIFF(X^2:2)'
    print('Idle wake including copy, excluding TI-OS calls, median/max:', median(wake),max(wake))
    print('Editor timings below include full fast-key processing and post-wake dispatch.')
    for k,v in result.items():print(f'{k:14} median={median(v):8.0f} max={max(v):8d} T-states')
    # Bound the maximum of each path independently. Numbers
    # refer to the Z80 program, excluding modeled TI system calls.
    for k,v in result.items():
        budget=(370000 if k.startswith('menu') else 80000)
        assert max(v)<budget,(k,max(v),budget)
    return result
if __name__=='__main__':profile()
