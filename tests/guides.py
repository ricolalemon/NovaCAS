"""Inspect the actual calculator framebuffer, not a re-rendered UI."""
from pathlib import Path
from ui import Calc,KEYS
from machine import L,CODE,ROOT,extract,run
import re
rows=[l.split('|') for l in (ROOT/'src/guides.txt').read_text().splitlines()]
ops=re.findall(r'"([A-Z]+\()"',(ROOT/'src/opnames.inc').read_text())
def font(ch):
    i=L['FONT']-0x9d95+2*(ord(ch)-32)
    return int.from_bytes(CODE[i:i+2],'little')
def line(s):
    out=bytearray(5*12)
    for x,c in enumerate(s):
        glyph=font(c)
        for y in range(5):
            out[y*12+x//2]|=((glyph>>(12-3*y))&14)<<(4*(x%2==0))
    return out
def check(c,idx):
    for offset,reference in zip([432,540],rows[idx]):
        assert c.display[offset:offset+60]==line(reference),(c.expr,offset,reference)
    assert c.m.memory[L['EDITGUIDE']]==len(ops[idx]),c.expr
def cmd(idx):
    c=Calc().press('clear').press('catalog').press('left')
    if idx>=9:c.press('left')
    c.press(str(idx%9+1))
    assert c.expr==ops[idx]
    return c
def run_tests():
    ordinary=Calc().press('clear').type('X').display[432:600]
    for idx,op in enumerate(ops):
        sample=rows[idx][1][9:]
        c=cmd(idx).press('demo')
        assert c.expr==sample and not c.m.memory[L['EDITGUIDE']] and c.m.memory[L['CURSOR']]==len(sample)
        c.press('left').press('right').press('del',True)
        assert c.expr==sample[:-1]
        c.press(')').press('enter')
        assert c.expr==sample and not any(c.m.memory[L['FIRSTERR']:L['FIRSTERR']+2])
        assert extract(c.m)==run(sample) and extract(c.m) and all('SYNTAX' not in l for l in extract(c.m)),sample
        c=cmd(idx)
        check(c,idx)
        for ch in 'X+1':
            c.press(ch)
            check(c,idx)
        c.press('left').press('del')
        assert c.expr==op+'X1'
        check(c,idx)
        c.press('up').press('right').press('del')
        assert c.expr==op[1:]+'X1'
        assert not c.m.memory[L['EDITGUIDE']] and c.display[432:600]==ordinary
        c=cmd(idx).press('clear')
        assert c.expr=='' and not c.m.memory[L['EDITGUIDE']]
        assert c.display[432:600]==line('2ND ENTER LAST <> MOVE')+ordinary[60:]
        assert c.press('entry').expr==op
    c=cmd(6).type('X^3:2)').press('enter')
    assert c.expr=='DIFF(X^3:2)' and extract(c.m)==run(c.expr)
    c.press('del')
    assert c.expr=='DIFF(X^3:2' and not c.m.memory[L['EDITGUIDE']]
    c=cmd(1).type('X:1:3)')
    c.press('catalog').press('0')
    check(c,1)
    c.press('enter')
    assert c.expr=='PROD(X:1:3)' and extract(c.m)==['Y=6']
    print(len(ops),'command sample shortcuts evaluated and two-line guides checked pixel by pixel, including inline edits, single DEL, cancel, clear, return and calculation.')
if __name__=='__main__':run_tests()
