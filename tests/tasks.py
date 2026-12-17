"""ZOOM worksheets. All interactions and display checks use program bytes."""
from machine import ROOT,L,MOD,CODE,word,extract,missing,pages
from interaction import invariant,fixture,same,caption,val,damage,state
from ui import Calc
import machine
worksheets=(ROOT/'src/tasks.txt').read_text().split('#')[1:]
names={1:'I=',2:'INT=',3:'LIM=1',4:'Y=12',5:'P=',6:'INT=~',7:'Y=H+P',8:'Y^(-1)',9:'U(1,INF)',10:'Z=~',11:'U(2,INF)',12:'X=1',13:'DET=1',14:'L1=~1,3',15:'Y=PI^2/6',16:'ROOT=~0.739085'}
names={**{i+(i>8):v for i,v in names.items()},9:'G(X)=',18:'G1='}
def go(c,n):
    if n in (1,7,8):
        if n!=1:c.press('catalog').press('left')
        if n==7:c.press('left')
    else:c.press('zoom').press('right' if n==10 else 'left')
    return c
def select(c,n):
    return c.press('demo' if n==1 else '1')
def check():
    c=fixture('X+1').press('left')
    for route in (['zoom','left','0'],['zoom','right','right','clear'],['zoom','up','down','enter']):
        same(c,route)
    c.press('enter')
    same(c,['zoom','left','0'])
    checked=0
    for arrow,section in zip(('right','left'),worksheets):
        header,*records=section.splitlines()
        page,title=header.split('|')
        c=Calc().press('zoom').press(arrow)
        assert val(c,'helpopen')==int(page)
        caption(c,1,title,True)
        for i,row in enumerate(records[:8],1):
            label,key,tip,s=row.split('|')
            caption(c,9+6*(i-1),f' {i} {label:<14} {key}')
        final=records[-1].split('|')[0]
        caption(c,58,f'9 {final:<8} ENTER 0 BACK',True)
        for i,row in enumerate(records,1):
            label,key,tip,s=row.split('|')
            c=fixture('X+3').press('zoom').press(arrow).press(str(i))
            assert val(c,'editguide')==255 and c.expr==s and val(c,'cursor')==len(s)
            caption(c,36,tip)
            caption(c,45,key+'  '+label)
            caption(c,58,' <> EDIT  Y= RELOAD',True)
            invariant(c)
            c.press('left',True).press('del',True)
            assert c.expr==s[:-2]+s[-1]
            caption(c,36,tip)
            c.press('demo')
            assert c.expr==s and val(c,'cursor')==len(s)
            c.press(key.lower())
            invariant(c)
            checked+=1
            assert names[checked] in ''.join(extract(c.m)),(s,extract(c.m))
            assert not val(c,'editguide')
            c.press('enter').press('clear')
            assert c.expr=='' and not val(c,'editguide')
            c.press('mode')
            assert c.done
    print(checked,'guided tasks verified, with key captions, cursor, backspace, reload, results and exits')
def corrupt():
    key=b'\x15NVTOOLS\0'
    record=machine.bank_attr['NVTOOLS']
    pkg=getattr(machine,record)
    original=machine.FLASH0
    pageset=[1,7,8,10,11]
    n=0
    for p in pageset:
        c=fixture('X^2+3')
        baseline=c.expr
        pg=L['PAGETABLE']+(p-1)*6
        start=word(c.m.memory[pg:pg+2])+0xde02
        m=c.m.memory
        desc=start+m[start]+1
        assert m[desc]==255
        off=word(m[desc+1:desc+3])+16+len('NVTOOLS')
        length=word(m[desc+3:desc+5])
        assert word(m[desc+7:desc+9])==L['STACKTOP']-length
        assert 1<=length<=768
        try:
            for location in [0x4000,0x7ff5,0x7fff-off-length//2]:
                machine.FLASH0=location
                c=go(fixture(baseline),p)
                if p in (7,8):c.press('0').press('up');go(c,p)
                select(c,p)
                assert extract(c.m)!=['!CHECK NV MODULES'] and c.expr!=baseline
                invariant(c)
            for k in (off,off+length//2,off+length-1,19,22):
                bad=pkg[:k]+bytes((pkg[k]^1,))+pkg[k+1:]
                setattr(machine,record,bad)
                c=go(fixture(baseline).press('up'),p)
                select(c,p)
                assert c.expr==baseline and extract(c.m)==['!CHECK NV MODULES'],(p,k,c.expr)
                invariant(c)
                n+=1
        finally:
            machine.FLASH0=original
            setattr(machine,record,pkg)
        try:
            missing.add(key)
            c=go(fixture(baseline).press('up'),p)
            select(c,p)
            assert c.expr==baseline and extract(c.m)==['!CHECK NV MODULES'],(p,c.expr)
            invariant(c)
            n+=1
        finally:missing.remove(key)
    for p in (10,11):
        for j in range(3):
            c=fixture('X+2')
            damage(c,p,j)
            go(c,p)
            assert c.expr=='X+2' and extract(c.m)==['!CHECK NV MODULES']
            invariant(c)
            n+=1
    print(n,'missing or damaged UI slices and three archive placements checked')
if __name__=='__main__':check();corrupt()
