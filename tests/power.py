"""Run the independent on/off helper. Simulate only the seven documented OS calls."""
from pathlib import Path
import z80
path=Path(__file__).resolve().parents[1]/'NVPOWER.8xp'
b=path.read_bytes()
word=lambda x:int.from_bytes(x,'little')
assert b[59:70]==bytes([6])+b'NVPOWER'+bytes(3) and b[74:76]==bytes.fromhex('bb6d')
assert sum(b[55:-2])%65536==word(b[-2:]) and word(b[72:74])==len(b)-76
for enabled in (False,True):
    m=z80.Z80Machine()
    m.memory[0x9d95:0x9d95+len(b)-78]=b[76:-2]
    m.pc,m.ix,m.iy,m.sp=0x9d95,0x2468,0x89f0,0xff00
    m.memory[m.sp:m.sp+2]=b'BB'
    m.memory[m.iy+8]=int(enabled)*4
    m.set_breakpoint(0x28)
    m.set_breakpoint(0x4242)
    calls=[]
    for _ in range(12):
        m.run()
        if m.pc==0x4242:break
        assert m.pc==0x28
        a=word(m.memory[m.sp:m.sp+2])
        k=word(m.memory[a:a+2])
        calls.append(k)
        if k==0x4c84:m.memory[m.iy+8]&=251
        if k==0x4c87:m.memory[m.iy+8]|=4
        if k==0x450a:
            label=bytes(m.memory[m.hl:m.hl+17]).split(bytes(1))[0]
            assert label==(b'AWAKE ON' if enabled else b'AWAKE OFF')
        m.sp+=2
        m.pc=a+2
    assert calls==([0x4c84] if enabled else [0x4c87,0x4c93])+[0x4546,0x4558,0x450a,0x452e]
    assert (m.sp,m.ix,m.iy,m.pc)==(0xff02,0x2468,0x89f0,0x4242)
print('NVPOWER simulated both power transitions and restored stack and index registers')

# Treat apdAble and apdRunning separately. GetKey can restart the timer
# between events. Simulate that as well as a re-enabled APD flag.
from ui import Calc, L
from machine import run, extract
assert L['INPUT']+L['MAXLEN']+1<=L['SAVEDAPD']<L['RESULT']
for initial in (0x08,0x04,0x0c,0x00,0xf3,0xff):
    c=Calc(apd=initial)
    keep_awake=not initial&4
    def check():
        assert c.m.memory[L['SAVEDAPD']]==initial&4
        assert c.m.memory[0x89f8]==(initial&0xf3 if keep_awake else initial)
        assert bool(c.power_calls)==keep_awake
    check()
    for key in ('clear','tan','X','sq',')','enter','down','zoom','enter'):
        if keep_awake:c.m.memory[0x89f8]|=12
        c.press(key)
        check()
    assert extract(c.m)==run('TAN(X^2)')
    c.press('clear').type('1'*69)
    check()
    c.press('mode')
    assert c.done
    check()
print('Both APD bits, timer restarts, edits, math, scroll, help, maximum input and exit verified')

# Keep this frame separate from the power-saving browser default.
help_frame=(path.parent/'hardware/guard71help.bin').read_bytes()
# Preserve the physical 7.0 capture. Compare the old and new bottom
# bars byte-for-byte except the new right-aligned example shortcut.
# Check all five rows of both complete labels from the source glyphs.
assert len(help_frame)==768
active=Calc(apd=0).press('zoom').display
saving=Calc(apd=4).press('zoom').display
for i in range(672,768):
    if 696<=i<756 and i%12>=6:continue
    assert active[i]==help_frame[i]
assert active[672:]!=saving[672:]
assert active[:672]==saving[:672]
from machine import CODE,L,word
def lcdLine(text):
    row=bytearray(60)
    for x,ch in enumerate(text):
        start=L['FONT']-0x9d95+2*(ord(ch)-32)
        glyph=word(CODE[start:start+2])
        for y in range(5):
            row[12*y+x//2]|=((glyph>>(13-3*y))&7)<<(5-4*(x%2))
    return bytes(row)
for text,frame in [('AWAKE ON    <> EXAMPLES',active),('AWAKE OFF   <> EXAMPLES',saving)]:
    assert frame[696:756]==bytes(v^255 for v in lcdLine(text))
for i,line in enumerate((path.parent/'src/help.txt').read_text().splitlines()):
    start=12 if i==0 else 108+(i-1)*72
    expected=lcdLine(line)
    if not i:expected=bytes(b^255 for b in expected)
    assert active[start:start+60]==expected,line
print("8.0 help labels verified and real TI-84 Plus AWAKE ON footer retained")
