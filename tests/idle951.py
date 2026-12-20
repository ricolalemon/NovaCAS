"""Cut execution inside TI GetKey. No calculator, ROM, or cable required."""
from machine import CODE, PKG, MOD, SLOT, SLOT_BASE, L, ALLOC, USER, word, missing
from ui import Calc
from liveplan95 import plan
from exit941 import bcall
from pathlib import Path

def variables(m):
    shift=ALLOC if getattr(m,'asleep',False) else 0
    return tuple(bytes(m.memory[p-shift:p-shift+len(f)-74])
                 for p,f in [(0xbe00,PKG),(0xde00,MOD),(SLOT_BASE,SLOT)])

class PutAway(Exception):
    """Simulate the OS returning to Home instead of coming back to the caller."""

def stop_at_wait(c):
    original=variables(c.m)
    events=[]
    def watch(m):
        op=bcall(m)
        if op is not None:events.append(op)
        if op==0x4972:
            assert m.asleep and events.count(0x4357)==1 and 0x42f7 not in events
            assert word(m.memory[0x89ec:0x89ee])==0
            assert variables(m)==original
            assert bytes(m.memory[USER:USER+len(CODE)])!=CODE
            assert L['WAITSCRATCH']<=word(m.memory[m.sp:m.sp+2])<L['WAITSCRATCH']+L['WAITBYTES']
            raise PutAway()
    c.watch=watch
    try:c.press('mode')
    except PutAway:return
    raise AssertionError('GetKey was not intercepted')

def cuts():
    count=0
    for apd in [0,4]:
        for keys in ['', 'enter','enter apps','clear X ^ 2 - 1','zoom','catalog right','apps right 2','clear 1 / 0 enter','enter window','enter trace']:
            c=Calc(apd=apd)
            for key in keys.split():c.press(key)
            stop_at_wait(c)
            count+=1
    return count

def failures():
    for case in ('size','foreign','crc','header','marker','oom','missing'):
        c=Calc(allocation=12 if case=='foreign' else ALLOC)
        m=c.m
        if case=='crc':m.memory[0xde02+L['WAITOFFSET']+32]^=1
        if case=='size':m.memory[0x89ec]^=2
        if case=='header':m.memory[0xbe00]^=1
        if case=='marker':m.memory[0xbe03]^=1
        if case=='oom':m.no_room=True
        if case=='missing':missing.add(PKG[59:68])
        original=variables(m);events=[]
        c.watch=lambda z:events.append(bcall(z))
        try:c.press('enter')
        finally:missing.discard(PKG[59:68])
        assert c.done and m.sp==0xff02 and m.iy==0x89f0
        assert original==variables(m) and 0x42f7 not in events
        assert events.count(0x4357)==int(case in ('header','marker','oom','missing'))
        if getattr(m,'asleep',False):assert word(m.memory[0x89ec:0x89ee])==0
    print('Bad allocation, CRC, size, marker, low RAM and missing source all exit without reloading.')

if __name__=='__main__':
    print('Forced TI-OS takeovers with zero execution bytes still attached:',cuts())
    failures()
    base=Path(__file__).resolve().parents[1]/'hardware/v95'
    rows=plan()
    assert len(rows)==89
    for r in rows:
        assert r['lcd']==(base/('J%03d.bin'%r['i'])).read_bytes(),r['i']
    print('All 89 input and math LCD frames match the old 9.5 hardware capture.')
