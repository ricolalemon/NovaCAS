"""Keyboard history and nesting, checked on the Z80 image and LCD bytes."""
from ui import Calc,COOKED
from machine import L,CODE,run,extract
from interaction import val,invariant,caption
import random
def expected(text,cursor):
    stack=[]
    pair=None
    for index,t in enumerate(text[:cursor]):
        pair=None
        if t=='(':stack.append(index)
        if t==')' and stack:pair=(stack.pop(),index)
    return pair or (() if not stack else (stack[-1],))
def marks(c):
    invariant(c)
    p=val(c,'cursor')
    cells=bytearray(36)
    for i in expected(c.expr,p):
        cells[i//2]|=14<<(4*(i%2==0))
    cells[p//2]|=15<<(4*(p%2==0))
    actual=b''.join(c.display[i:i+12] for i in (192,276,360))
    assert cells==actual,(c.expr,p,expected(c.expr,p),cells.hex(),actual.hex())
def idle(c):
    # The entire executing copy is canonical at GetKey. The second RAM
    # copy, which will be used for another launch, must stay intact too.
    invariant(c)
    assert bytes(c.m.memory[0xbe04:0xbe04+len(CODE)])==CODE
    return (c.expr,val(c,'cursor'))
def remember(c):
    here=idle(c)
    assert c.press('clear').expr==''
    caption(c,36,'2ND ENTER LAST <> MOVE')
    assert idle(c.press('entry'))==here
    assert not val(c,'editing')
    marks(c)
    return here
def previous(c,a,b):
    assert idle(c.press('entry'))==a
    marks(c)
    assert idle(c.press('entry'))==b
    marks(c)
def empty(c):
    p=L['ENTRYPARK']
    c.press('mode')
    assert c.done and not any(c.m.memory[p:p+72])
    assert bytes(c.m.memory[0x9d95:0x9d95+len(CODE)])==CODE
if __name__=='__main__':
    assert COOKED[57]==13
    rng=random.Random(94822)
    total=0
    for text in ['(X-1)(X+2)','(1+((X+3)-4)*8)','X'*22+'('+'1'*25+')','('*32+'X'+')'*32,')X)(X)+((']+[
        ''.join(rng.choice('X12()*(-+)') for _ in range(rng.randint(1,69))) for _ in range(72)]:
        c=Calc().press('clear').type(text)
        for k in range(len(text)+1):
            marks(c);total+=1
            if k<len(text):c.press('left',bool(k%2))
        c.press('down')
        for k in range(rng.randint(0,len(text))):c.press('left',raw=True)
        remember(c)
        empty(c)
    print(total,'cursor positions checked including crossed rows, unterminated groups and unmatched closing delimiters')
    for n in range(1,70):
        c=Calc().press('clear').type('X'*n)
        for j in range(n//2):c.press('left',raw=True)
        first=remember(c)
        c.press('clear').type('2^3')
        second=idle(c)
        c.press('enter')
        assert extract(c.m)==run('2^3')
        previous(c,first,second)
        empty(c)
    c=Calc().press('clear').type('449!')
    first=remember(c)
    c.press('enter')
    assert extract(c.m)==run('449!')
    c.type('X^2-3X+2').press('left').press('enter')
    previous(c,first,('X^2-3X+2',7))
    c.press('enter').press('ans').press('2')
    assert c.expr=='2X-3'
    previous(c,('X^2-3X+2',7),('2X-3',4))
    c.press('zoom').press('right').press('3')
    previous(c,('2X-3',4),('SIN(X)/X:0',10))
    c.press('stat')
    assert val(c,'editing')==4
    previous(c,('2X-3',4),('SIN(X)/X:0',10))
    empty(c)
    c=Calc().press('clear').type('3X-1').press('left')
    c.press('demo')
    assert idle(c.press('entry'))==('3X-1',3)
    print('69 entry lengths, 449!, Ans, examples, worksheets, cursor swaps and exit cleanup passed')
    for i,bad in [(0,7),(1,70),(1,255),(2,0),(3,0xEE),(5,ord('X'))]:
        c=Calc().press('clear').type('X+1').press('clear').type('2X')
        c.m.memory[L['ENTRYPARK']+i]=bad
        assert idle(c.press('entry'))==('2X',2)
        empty(c)
    print('Six rejected scratch-record faults. Both code copies unchanged at idle.')
