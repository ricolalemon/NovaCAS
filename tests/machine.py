"""Run the actual packaged Z80 bytes. Hooks cover the display/keyboard OS calls only."""
from pathlib import Path
import re
import z80
ROOT=Path(__file__).resolve().parents[1]
PKG=(ROOT/'NOVACAS.8xp').read_bytes()
def word(b):
    return int.from_bytes(b,'little')
assert PKG[:8]==b'**TI83F*' and PKG[74:76]==b'\xbb\x6d'
assert word(PKG[-2:])==sum(PKG[55:-2])&0xffff
assert word(PKG[53:55])==len(PKG)-57
assert PKG[59:68]==b'\x06NOVACAS\0'
CODE=PKG[76:-2]
L={k:int(s,16) for k,s in re.findall(r'^(\w+) = \$([0-9A-F]+)', (ROOT/'build/NOVACAS.lab').read_text(),re.M)}
END=0x4242
SLOT=(ROOT/'NVSLOTS.8xv').read_bytes()
SLOT_BASE=0xf500
MOD=(ROOT/'NVMATH.8xv').read_bytes()
assert MOD[59:68]==b'\x15NVMATH\0\0'
assert word(MOD[-2:])==sum(MOD[55:-2])&65535
assert word(MOD[53:55])==len(MOD)-57
ARCH=(ROOT/'NVPLUS.8xv').read_bytes()
assert ARCH[59:70]==b'\x15NVPLUS\0\0\0\x80'
assert word(ARCH[-2:])==sum(ARCH[55:-2])&65535 and word(ARCH[53:55])==len(ARCH)-57
# Simulate the crossing from one archive page to the next.
FLASH0=0x7e40
RECORD=b'\0'*16+ARCH[72:-2]
PRO=(ROOT/'NVPRO.8xv').read_bytes()
assert PRO[59:70]==b'\x15NVPRO\0\0\0\0\x80' and word(PRO[-2:])==sum(PRO[55:-2])&65535
PROREC=b'\0'*15+PRO[72:-2]
flashNames=(ROOT/'build/archives.txt').read_text().split()
assert flashNames[:2]==['NVPLUS','NVPRO']
bank_attr={'NVPLUS':'RECORD','NVPRO':'PROREC'}
pages={}
missing=set()
for i,name in enumerate(flashNames):
    file=(ROOT/(name+'.8xv')).read_bytes()
    assert file[59:70]==b'\x15'+name.encode().ljust(8,b'\0')+b'\0\x80'
    assert word(file[-2:])==sum(file[55:-2])&65535 and word(file[53:55])==len(file)-57
    pages[file[59:68]]=7+4*i
    attr=bank_attr.setdefault(name,'REC_'+name)
    globals()[attr]=bytes(10+len(name))+file[72:-2]
def route(index):
    assert 0<=index<L['NUMENTRIES']
    p=L['BANKSTART']+9*MOD[74+L['ROUTESTART']+index]
    assert p+9<=L['DICTSTART']
    return p
def cas_bank(routine):
    """Resolve the current bytecode bank for a targeted corruption test."""
    for line in (ROOT/'src/banks.txt').read_text().splitlines():
        fields=line.partition('#')[0].split()
        if routine in fields[1:]:
            return 'NVCORE' if fields[0]=='0' else 'CAS'+fields[0]
    raise AssertionError('Unmapped CAS routine '+routine)

def check_bank(bank,expr,entry='ANALYZE',x=0):
    import sys
    mod=sys.modules[__name__]
    p=74+route(L[bank+'ENTRY'])
    offset=word(MOD[p:p+2])
    length=word(MOD[p+2:p+4])
    nameptr=MOD[p+8]
    assert nameptr%15==0 and nameptr<L['ROUTESTART']
    name=MOD[75+nameptr:83+nameptr].rstrip(b'\0').decode()
    attr=bank_attr[name]
    offset+=16+len(name)
    base=getattr(mod,attr)
    assert length==L[bank+'BYTES'] and 0<length<=len(base)-offset
    try:
        for i in (offset,offset+length//2,offset+length-1):
            setattr(mod,attr,base[:i]+bytes([base[i]^1])+base[i+1:])
            assert run(expr,entry,x)==['!CHECK NV MODULES'],(bank,expr,i)
    finally:
        setattr(mod,attr,base)
# Move all three RAM variables, including the source. Reusing a saved
# address across the wait would read the wrong bytes in this model.
USER=0x9d95
HEAP_TOP=SLOT_BASE+len(SLOT)-74
ALLOC=len(CODE)+2
def os_call(m):
    if m.pc!=0x28:return False
    ret=word(m.memory[m.sp:m.sp+2])
    call=word(m.memory[ret:ret+2])
    if call==0x4357:
        assert m.hl==USER and m.de==ALLOC and not getattr(m,'asleep',False)
        assert word(m.memory[0x89ec:0x89ee])==ALLOC
        assert L['WAITSCRATCH']<=ret<L['WAITSCRATCH']+L['WAITBYTES']
        m.memory[USER:HEAP_TOP-ALLOC]=bytes(m.memory[USER+ALLOC:HEAP_TOP])
        m.memory[HEAP_TOP-ALLOC:HEAP_TOP]=bytes([0xdb])*ALLOC
        m.asleep=True
        m.af=m.de=m.hl=m.bc=m.ix=0xbadc
    elif call==0x42fd:
        assert m.asleep and m.hl==ALLOC
        m.f=int(getattr(m,'no_room',False))
        m.de=ALLOC
    elif call==0x42f7:
        assert m.asleep and not getattr(m,'no_room',False) and (m.hl,m.de)==(ALLOC,USER)
        m.memory[USER+ALLOC:HEAP_TOP]=bytes(m.memory[USER:HEAP_TOP-ALLOC])
        m.memory[USER:USER+ALLOC]=bytes([0xdd])*ALLOC
        m.asleep=False
        m.af=m.de=m.hl=m.bc=m.ix=0xbadc
    elif call==0x417a:
        m.ix=m.hl
    elif call==0x42f1:
        k=bytes(m.memory[m.ix:m.ix+9])
        if k in missing:
            m.f=1
        else:
            m.de=FLASH0 if k in pages else {PKG[59:68]:0xbe00,MOD[59:68]:0xde00,SLOT[59:68]:SLOT_BASE}[k]
            m.b=pages.get(k,0)
            if not m.b and getattr(m,"asleep",False):m.de-=ALLOC
            m.f=0
    elif call==0x5017:
        part,page=divmod(m.a-7,4)
        record=globals()[bank_attr[flashNames[part]]]
        i=page*0x4000+m.hl-FLASH0
        assert 0x4000<=m.hl<0x8000 and i>=0 and i+m.bc<=len(record), (i,m.bc,len(record))
        assert ((L['FULLSLOT']<=m.de and m.bc<=L['QFENCE']-m.de) or
                (flashNames[part]=='NVTOOLS' and L['LCD']<=m.de and m.de+m.bc<=L['STACKTOP']
                 and ((m.de==L['LCD'] and m.bc==32) or m.de+m.bc==L['STACKTOP'])))
        m.memory[m.de:m.de+m.bc]=record[i:i+m.bc]
        m.ix=m.af=m.bc=m.de=m.hl=0xaaaa
    else:return False
    m.pc=ret+2
    m.sp+=2
    return True
def new(entry='ANALYZE'):
    m=z80.Z80Machine()
    m.memory[0x9d95:0x9d95+len(CODE)]=CODE
    for at,data in [(0xbe00,PKG),(0xde00,MOD),(SLOT_BASE,SLOT)]:
        m.memory[at:at+len(data)-74]=data[72:-2]
    m.set_breakpoint(0x28)
    m.pc=L[entry] if entry else 0x9d95
    m.iy=0x89f0
    m.sp=0xff00
    m.memory[m.sp:m.sp+2]=bytes([0x42,0x42])
    m.set_breakpoint(END)
    return m
def extract(m):
    if word(m.memory[L['FIRSTERR']:L['FIRSTERR']+2]):
        p=word(m.memory[L['FIRSTERR']:L['FIRSTERR']+2])
        return ['!'+bytes(m.memory[p:p+32]).split(b'\0')[0].decode()]
    p=L['RESULT']
    if m.memory[L['SPECIAL']]==21:
        assert m.memory[p+12*(m.memory[L['LINES']]-1)]==255
        pairs=m.memory[p:p+12*(m.memory[L['LINES']]-1)]
        digits='0123456789 Y=-/ '
        y=''.join(digits[b>>4]+digits[b&15] for b in pairs).rstrip()
        return [y[i:i+24] for i in range(0,len(y),24)]+['X=NONE','D=0','I=Y*X+C']
    return [bytes(m.memory[p+24*i:p+24*i+24]).decode().rstrip().translate(str.maketrans('#$&%','±√i~')) for i in range(m.memory[L['LINES']])]
def run(s, entry='ANALYZE',x=0):
    assert len(s)<=L['MAXLEN']
    m=new(entry)
    p=L['INPUT']
    m.memory[p:p+len(s)+1]=s.encode()+b'\0'
    m.memory[L['LENGTH']]=len(s)
    m.memory[L['POINT']:L['POINT']+2]=int(x).to_bytes(2,'little',signed=True)
    # Also check writes when the answer itself happens to be correct.
    # The first area includes ROM on a physical calculator. Never make a
    # successful quotient depend on a write into that address range.
    guard=[(a,b,bytes(m.memory[a:b])) for a,b in
           ((0,L['LCD']), (L['STACKTOP'],L['BASE']), (p,p+70), (L['ENDOUT'],0xfef0))]
    for _ in range(10000):
        m.run()
        if os_call(m):continue
        if m.pc==END: break
    else: raise RuntimeError(f'{s} timeout pc={hex(m.pc)}, sp={hex(m.sp)}')
    assert m.sp==0xff02 and m.iy==0x89f0,(s,m.sp,m.iy,m.pc,extract(m))
    assert bytes(m.memory[0x9d95:0x9d95+len(CODE)])==CODE
    for a,b,before in guard:
        assert before==m.memory[a:b],(s,hex(a),hex(b))
    return extract(m)
if __name__=='__main__':
    import sys
    for arg in sys.argv[1:]:
        print(arg,run(arg))
