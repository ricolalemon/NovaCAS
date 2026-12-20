"""UI-level tests for the packaged programs, with the TI keyboard, LCD
and VAT modeled separately. No calculator, USB cable or ROM needed."""
from machine import L, ROOT, CODE, extract, pages, missing, word
from guides import line
from ui import Calc
import random

def val(c,k):
    return c.m.memory[L[k.upper()]]
def state(c):
    return (c.expr,c.display,val(c,'cursor'),val(c,'editing'),val(c,'scroll'),val(c,'fresh'))
def invariant(c):
    assert val(c,'length')==len(c.expr)<=69 and val(c,'cursor')<=len(c.expr)
    assert c.m.sp==0xfefc and c.m.iy==0x89f0
    assert bytes(c.m.memory[0x9d95:0x9d95+len(CODE)])==CODE
def same(c,k):
    before=state(c)
    for key in k:c.press(key)
    assert state(c)==before,(k,c.expr)
    invariant(c)
def caption(c,y,text,reverse=False):
    data=bytes(v^255 if reverse else v for v in c.display[y*12:(y+5)*12])
    assert data==line(text),(y,c.expr,text)
def card(c,idx):
    assert val(c,'helpopen')==idx,idx
    for text,y in zip(panels[idx],[1,9,15,21,27,33,39,45,51,58]):
        caption(c,y,text,y in (1,58))
def inject(c,rows,special):
    """Populate an otherwise real answer screen with known wrapped lines."""
    assert len(rows)<=25 and all(len(row)<=24 for row in rows)
    m=c.m.memory
    m[L['EDITING']]=1;m[L['SPECIAL']]=special;m[L['LINES']]=len(rows)
    m[L['SCROLL']]=0
    m[L['RESULT']:L['ENDOUT']]=''.join(row.ljust(24) for row in rows).ljust(600).encode('ascii')
    return c.press('zoom').press('enter')
def damage(c,page,part=0):
    p=L['PAGETABLE']+6*(page-1)
    b=c.m.memory
    size=word(b[p+2:p+4])
    at=0xde02+word(b[p:p+2])+(0,size//2,size-1)[part]
    b[at]^=1
def fixture(expr):
    return Calc().press('clear').type(expr)
def command(num,body):
    c=Calc().press('clear').press('catalog').press('left')
    if num>=9:c.press('left')
    return c.press(str(1+num%9)).type(body+')').press('enter')
panels={}
for section in (ROOT/'src/catalog.txt').read_text().split('#')[1:]:
    n,*rows=section.splitlines()
    panels[int(n)]=rows

def menu():
    # Neither flipping nor inserting a command should consult flash.
    missing.update(pages)
    try:
        c=fixture('X+1').press('left')
        initial=state(c)
        c.press('catalog')
        rng=random.Random(84021)
        order=[3,4,6,7,8]
        at=0
        for _ in range(100):
            card(c,order[at])
            key=rng.choice(('left','right','up','down'))
            c.press(key)
            at=(at+(1 if key in ('right','down') else -1))%5
            invariant(c)
        c.press('0')
        assert state(c)==initial
        same(c,['catalog','right','right','clear'])
        c.press('catalog').press('left').press('7')
        assert c.expr=='X+DIFF(1' and val(c,'cursor')==7
        assert not val(c,'editguide')
        c.press('del',True)
        assert c.expr=='X+DIFF1'
        for i in (6,):
            c.press('clear').type('X').press('catalog')
            for _ in range(order.index(i)):c.press('right')
            c.press('9')
            assert c.expr=='X' and not val(c,'helpopen')
        c.press('clear').type('1'*67).press('asin')
        card(c,5)
        c.press('0')
        assert c.expr=='1'*67
    finally:
        missing.difference_update(pages)
    c=fixture('X^2+1').press('enter')
    same(c,['catalog','down','up','left','0'])
    same(c,['ans','0'])
    same(c,['ans','clear'])
    same(c,['ans','right','left','enter'])
    print('100 menu transitions checked pixel-for-pixel without flash, including wraparound, cancel and inline insertion.')

def corruption():
    count=0
    order=[3,4,6,7,8]
    for idx in range(1,10):
        if idx==2: continue # transient answer picker
        for part in range(3):
            c=fixture('X+2')
            damage(c,idx,part)
            if idx==1:c.press('zoom')
            elif idx==5:c.type('1'*64).press('asin')
            elif idx==9:
                c.press('enter')
                assert extract(c.m)[0]=='Y=X+2'
                caption(c,58,'CHECK NV MODULES',True)
            else:
                c.press('catalog')
                for _ in range(order.index(idx)):c.press('right')
            if idx!=9:
                assert extract(c.m)==['!CHECK NV MODULES'] and not val(c,'helpopen')
            assert c.expr=='X+2'+('1'*64 if idx==5 else '')
            invariant(c)
            count+=1
            c.press('mode')
            assert c.done
    for idx in order:
        c=fixture('X+2').press('catalog')
        for _ in range(order.index(idx)):c.press('right')
        damage(c,idx,2)
        c.press('1')
        assert c.expr=='X+2' and extract(c.m)==['!CHECK NV MODULES']
        count+=1
    from machine import MOD
    missing.add(MOD[59:68])
    try:
        # Without the checked wait routine no blocking call is safe.
        c=Calc().press('catalog')
        assert c.done and not getattr(c.m,'asleep',False)
        assert c.m.memory[0x9d95:0x9d95+len(CODE)]==CODE
    finally:missing.remove(MOD[59:68])
    print(count,'corrupt menu, hint, help and caption reads, missing NVMATH and safe exit checked.')

def paging():
    for expr in ('2^2048','449!','(X+1)^7','(X+2)^7'):
        c=fixture(expr).press('enter')
        n=val(c,'lines')
        if n<=8:continue
        original=extract(c.m)
        def check(start):
            assert val(c,'scroll')==start and val(c,'editing')==1
            assert extract(c.m)==original and c.expr==expr
            caption(c,58,f' UP/DN  <> PAGE {start+1:02d}-{start+8:02d}/{n:02d}',True)
            invariant(c)
        i=0
        check(0)
        for k in ['right']*8+['left']*8+['down']*n+['up']*n+['right','up','left','down','right']:
            c.press(k)
            i=max(0,min(n-8,i+{'right':7,'left':-7,'up':-1,'down':1}[k]))
            check(i)
        same(c,['ans','0'])
        same(c,['catalog','right','clear'])
        c.press('del')
        assert c.expr==expr[:-1]
    c=fixture('X+1').press('enter').press('right')
    assert val(c,'editing')==2 and extract(c.m)[0]=='X=1'
    print('Long-result paging, row counters, boundary clamping, cancel and short-result probes passed.')

def pick(c,num,value,arrows=()):
    c.press('ans')
    for k in arrows:c.press(k)
    c.press(str(num))
    assert c.expr==value and not val(c,'helpopen') and not val(c,'editing'),(num,value,c.expr)
    assert val(c,'cursor')==len(value)
    invariant(c)
    return c
def reject(c,num):
    before=state(c),extract(c.m)
    c.press('ans').press(str(num))
    card(c,5)
    c.press('enter')
    assert before==(state(c),extract(c.m))
    invariant(c)
def picker():
    c=fixture('X^2+1').press('enter').press('ans')
    for y,s in [(13,'1 Y=X^2+1'),(25,'2 D=2X'),(37,'3 I=X^3/3+X+C')]:caption(c,y,s)
    c.press('0')
    reject(c,4)
    pick(c,3,'X^3/3+X')
    for n,w in [(1,'X-Y'),(2,'Y^2-1/2')]:
        pick(command(14,'X^2+Y^2-1:X-Y'),n,w).press('enter')
    pick(command(15,'X^3:Y-X^2:X+1'),2,'-1')
    for n,w in [(1,'X^2-2X+4'),(2,'-7')]:
        pick(command(5,'X^3+1:X+2'),n,w)
    for n,w in [(1,'2'),(4,'1'),(6,'-3')]:
        pick(fixture('X+Y-3:2X-Y').press('enter'),n,w)
    for n,w in [(2,'-2*X'),(3,'X^3/3+Y*X'),(5,'X^2+Y'),(7,'2*X'),(8,'1')]:
        pick(fixture('X^2+Y').press('enter'),n,w)
    pick(fixture('::X:1:5').press('enter'),5,'X^2/2')
    pick(fixture('X^2:2').press('stat'),1,'4')
    reject(fixture('X^2-1').press('enter'),4)
    reject(fixture('(X^2-1)/(X-1)').press('enter'),1)
    reject(fixture('X^X').press('enter'),3)
    reject(fixture('449!').press('enter'),1)
    # Machine-generated bases can have >8 polynomials. Check all 20
    # legal labels with synthetic long output, including a 3-line card.
    for n in range(1,21):
        c=fixture('X').press('enter')
        rows=[f'G{i}=X+{i}' for i in range(1,21)]
        inject(c,rows,104)
        pick(c,1+(n-1)%8,f'X+{n}',['left']+['right']*((n-1)//8))
    for length in (21,22,23,24,45,46,47,48,68,69,70):
        s='X'+'+1'*((length-1)//2)+('X' if length%2==0 else '')
        text='G1='+s
        rows=[text[i:i+24] for i in range(0,len(text),24)]+['G2=X']
        c=inject(fixture('X+1').press('enter'),rows,104)
        if length>69:reject(c,1)
        else:pick(c,1,s)
    print('Dynamic Ans previews, rejected recalls, continuation lines, 20 basis slots, normal forms, quotients and remainders passed.')

if __name__=='__main__':
    menu()
    corruption()
    paging()
    picker()
