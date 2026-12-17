"""Exercise all directory entries with the executable unpacker, before jumping."""
import binascii, random, sys
import machine as hw
from machine import CODE,L,ROOT,MOD,END,route,new,word,os_call,extract
sys.path.insert(0,str(ROOT/'tools'))
from pack import encode,decode,DICTIONARY_BASE,MAX_SEED

def load(number,expect=None,damage=None):
    m=new('RUNMATH')
    m.memory[L['OLDSP']:L['OLDSP']+2]=m.sp.to_bytes(2,'little')
    m.memory[L['SPECIAL']]=number
    m.set_breakpoint(L['INVOKEHL'])
    if damage is not None:m.memory[0xde02+damage]^=1
    seen=False
    for _ in range(100):
        m.run()
        if os_call(m):continue
        if m.pc==END:break
        if m.pc!=L['INVOKEHL']:continue
        assert expect is not None and not seen,number
        seen=True
        assert m.hl in (L['FULLSLOT'],L['MATHSLOT'])
        got=bytes(m.memory[m.hl:m.hl+len(expect)])
        assert got==expect,(number,len(expect),hex(m.hl))
        # Return directly from the verified entry without executing it.
        m.pc=word(m.memory[m.sp:m.sp+2])
        m.sp+=2
    assert m.pc==END and m.sp==0xff02 and seen==(expect is not None),(number,m.sp,m.pc)
    assert bytes(m.memory[0x9d95:0x9d95+len(CODE)])==CODE
    if expect is None:assert extract(m)==['!CHECK NV MODULES'],(number,extract(m))
    else:assert not word(m.memory[L['FIRSTERR']:L['FIRSTERR']+2])

directory=MOD[74:74+L['DIRBYTES']]
assert binascii.crc_hqx(directory,65535)==L['DIRCRC']
seed=directory[L['DICTSTART']:]
records={}
for entry in (ROOT/'build/module.inc').read_text().splitlines():
    key,_,n=entry.split()
    if key.endswith('Entry'):
        index=int(n)
        records[directory[route(index):route(index)+9]]=(ROOT/('build/'+key[:-5]+'.bin')).read_bytes()
assert len(records)==len(set(directory[route(i):route(i)+9] for i in range(L['NUMENTRIES'])))==(L['DICTSTART']-L['BANKSTART'])//9
old=hw.FLASH0
# Vary alignment, including a split archive header and a split payload.
for base in (0x4000,0x7e40,0x7ff7):
    hw.FLASH0=base
    for i in range(L['NUMENTRIES']):
        load(i,records[directory[route(i):route(i)+9]])
hw.FLASH0=old
for i in (0,1,11,L['ROUTESTART'],L['BANKSTART'],L['BANKSTART']+8,L['DICTSTART']-1,L['DICTSTART'],len(directory)-1,*range(L['DICTSTART'],len(directory),47)):
    load(0,damage=i)
load(L['NUMENTRIES'])
load(255)
for name in hw.flashNames:
    rec=hw.bank_attr[name]
    original=getattr(hw,rec)
    ptr=next(i for i in range(L['NUMENTRIES']) if directory[directory[route(i)+8]+1:directory[route(i)+8]+9].rstrip(b'\0').decode()==name)
    key=b'\x15'+name.encode().ljust(8,b'\0')
    hw.missing.add(key)
    try:load(ptr)
    finally:hw.missing.remove(key)
    j=10+len(name)+2
    try:
        setattr(hw,rec,original[:j]+bytes([1^original[j]])+original[j+1:])
        load(ptr)
    finally:setattr(hw,rec,original)

rng=random.Random(1234)
for size in (0,16,512,1293,MAX_SEED-1,MAX_SEED):
    common=rng.randbytes(size)
    for n in range(1,190,13):
        v=(common[-n:]+rng.randbytes(n)+common[:n])*3
        coded=encode(v,common)
        assert decode(coded,max(len(coded)+2,len(v)+18),common)==v
try:encode(b'a',bytes(MAX_SEED+1))
except AssertionError:pass
else:raise AssertionError('oversized dictionary')
for distance in (127,128,2046,2047,2048,2049,3967,3968):
    v=rng.randbytes(distance)
    v+=v[:127]+seed[-125:]+v[:123]
    coded=encode(v,seed)
    assert decode(coded,len(v)*2+128,seed)==v
# The alphabet selector and 7-bit distance split are covered by the
# preceding real Z80 runs. Also force all literal values, both paths,
# repeatedly overlapping runs, long offsets and the first stream bit.
cut=0x500-L['DICTSTART']
for vm in (False,True):
    raw=seed[32*vm:]
    alpha=raw[cut:cut+32]
    assert len(set(alpha))==len(alpha)==32
    for i in range(9):
        v=rng.randbytes(i)+alpha+alpha[::-1]+bytes(range(256))+raw[-250:]+b'ABA'*117
        p=encode(v,raw,alpha,vm)
        assert p[0]>>7==vm and decode(p,len(v)+len(p)+1,raw,alpha,vm)==v
        try:decode(bytes([128^p[0]])+p[1:],len(v)+len(p)+1,raw,alpha,vm)
        except AssertionError:pass
        else:raise AssertionError('wrong decoder namespace accepted')
for alphabet in (bytes(32),bytes(range(31)),bytes(range(33))):
    try:encode(b'test',seed,alphabet)
    except AssertionError:pass
    else:raise AssertionError('bad literal map accepted')
print(len(records),'payloads,',L['NUMENTRIES'],'routes, 3 flash alignments, dictionary damage, missing files and bitstream tests passed')
