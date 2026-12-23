"""Assemble the resident program, link overlay symbols, verify and pack."""
import binascii, os, re, struct, subprocess
from pathlib import Path
from pack import encode, decode
from discrete import asm as delta_asm
from realconst import asm as real_constants, kronrod_asm
B=Path('build')
B.mkdir(exist_ok=True)
(B/'realconst.inc').write_text(real_constants())
(B/'kronrod.inc').write_text(kronrod_asm())
(B/'delta.inc').write_text(delta_asm())
# An entry can alias another one (e.g. resumed integration).
dispatch=list('qqqqqqqqtqssqqbmdnzwhgugpfjciklov')+['trig','moments','moments','moments','lambert','branch','z','menu','xparse','xcalc','xparse','k','wideq','xparse','surd','xcalc','xlimit','quadratic','w','limparse','limjet','limparse','i','k','limparse','limprep','xparse','sparse','spview','spfactor','sptrial','spfactor','q','reals','numparse','xcalc','numview','operators','wideq','sparse','discrete','seriesum','wideq','geoview','telescope','wideq','rpfactor','rpview','rpseq','ratint','riassemble','ratint','q','xparse','t','ratint','ratint','ratint','t','g','hdcalc','hdview','formal','wideq','wideq','m','spectral','evview','laguerre','cxview','signchart','groebner','odread','odalgebra','odsolve','d','odalgebra','j','odsum','t','odpoint','operators']
# All overlays are in flash. NVMATH holds the directory, dictionary and examples.
groups=[('NVPLUS',b'NV80','tbmdnzws'),('NVPRO',b'NP80',list('hgupfj')+['odsum','odpoint']),
        ('NVINTS',b'NI80',list('ciklov')+['trig','moments']),
        ('NVROOTS',b'NR80',['lambert','branch','quadratic','limparse','limjet','limprep','groebner']),('NVTOOLS',b'NT80',['menu','xparse','xcalc','wideq','surd','xlimit']),
        ('NVPOLY',b'NS80',['q','sparse','spview','spfactor','sptrial','signchart']),
        ('NVREAL',b'NE80',['reals','numparse','numview','spectral','evview','laguerre','cxview']),('NVOPS',b'NO80',['operators','discrete','seriesum','geoview','telescope','rpfactor','rpview','rpseq','hdview']),('NVCALC',b'NC80',['ratint','riassemble','hdcalc','formal','odread','odalgebra','odsolve'])]
from casl import Compiler,END
compiler=Compiler()
vcode=compiler.generate(B)
assert len(dispatch)==115
core_index=sum(len(g) for _,_,g in groups)
dispatch+=['nvcore']+list(vcode)
groups.append(('NVCAS',b'CV90',['nvcore']+list(vcode)[:10]))
# Keep the VM descriptors consecutive while balancing archived file
# sizes. TI-OS first receives a whole variable into temporary RAM.
assert len(vcode)==34
groups.append(('NVEXT1',b'C190',list(vcode)[10:23]))
from palette import generate as palette
palette(B)
from mathfont import generate as mathfont
mathfont(B)
screens=['nvui','nvview']
dispatch+=screens
groups.append(('NVPANEL',b'PL90',list(vcode)[23:]+screens))
(B/'nvconst.inc').write_text(''.join(f'nvId{j} = {dispatch.index(k)}\n' for j,k in enumerate(screens)))
banks=[k for _,_,part in groups for k in part]
assert set(dispatch)==set(banks) and len(set(banks))==len(banks)
# Descriptor order is logical. Pack selected pages in less full archive
# variables without breaking the contiguous VM index or adding RAM files.
layout={name:list(part) for name,_,part in groups}
for start,target,pages in [('NVCAS','NVINTS',[9]),('NVEXT1','NVROOTS',[22,23]),
                           ('NVPANEL','NVPOLY',[32,33]),('NVPANEL','NVPRO',[34])]:
    for j in pages:
        key='cas'+str(j)
        layout[start].remove(key)
        layout[target].append(key)
assert sorted(sum(layout.values(),[]))==sorted(banks)
groups=[(name,magic,layout[name]) for name,magic,_ in groups]
# Aliases consume one byte per operation and share a single 9-byte
# descriptor. Name records go first so offsets need only one byte.
assert len(dispatch)<=255 and len(banks)<=255 and 15*(len(groups)-1)<=255
mapping=bytes(banks.index(k) for k in dispatch)
route_start=len(groups)*15
assert route_start<256
bank_start=route_start+len(dispatch)
dict_start=bank_start+9*len(banks)
with (B/'casdef.inc').open('a') as extra:
    print(f'vmDirOffset = {bank_start+9*core_index}',file=extra)
for k,b in vcode.items():(B/(k+'.bin')).write_bytes(b)
demos=Path('src/examples.txt').read_text().splitlines()
help_lines=Path('src/help.txt').read_text().splitlines()
assert all(0<len(e)<=69 for e in demos)
assert len(help_lines)==9 and all(0<len(e)<24 for e in help_lines)
strings=lambda aa:b''.join(e.encode('ascii')+bytes(1) for e in aa)
body=strings(demos)
def actions(text,contents):
    # Titles stay hot in RAM. Actions expand only on selection and
    # never refer to the persistent dictionary or any flash bank.
    assert 0<len(text)<256 and 0<len(contents)<=768
    compact=encode(contents)
    assert decode(compact,768)==contents
    return bytes([len(text)])+text+compact
# Both APD footers are part of the same checked card.
footers=['AWAKE ON    <> EXAMPLES','AWAKE OFF   <> EXAMPLES']
assert all(len(s)==23 for s in footers)
demo=actions(strings(help_lines+footers),body)
# A short per-page checksum makes a page change independent of all the
# mathematical overlays. The first record is also used for demos + help.
cards=[demo,b'\0']  # Page 2 uses the live answer and has no static text.
for block in Path('src/catalog.txt').read_text().split('#')[1:]:
    key,*lines=block.splitlines()
    assert int(key)==len(cards)+1 and len(lines)==10 and all(len(x)<24 for x in lines),(key,lines)
    cards.append(strings(lines))
assert len(cards)==8
guide_rows=[l.split('|') for l in Path('src/guides.txt').read_text().splitlines()]
cmd_names=re.findall(r'"([A-Z]+\()"',Path('src/opnames.inc').read_text())
assert len(guide_rows)==len(cmd_names)
for name,row in zip(cmd_names,guide_rows):
    assert row[1][:9] in ("PRGM: Y= ", "Y= TRY   ") and row[1][9:].startswith(name) and row[1].endswith(")"),row
    assert len(row)==2 and row[0].startswith(name) and all(1<=len(t)<24 for t in row),row
functions=re.findall(r'"([A-Z0-9]+\(?)"',Path('src/xnames.inc').read_text())
assert len(functions)==26
# A page starts with the distance to its actions, followed by ten lines.
# Each action is a length and a token. For commands an inline two-line
# example precedes the token. A zero length reserves an unused key.
for n in range(3,9):
    text=cards[n-1]
    buttons=b''
    ids={3:functions[:9],4:functions[9:18],6:functions[18:],7:cmd_names[9:],8:cmd_names[:9]}.get(n)
    if ids:
        assert len(ids)<=9
        for name in ids:
            act=strings([name])
            if n>=7:
                row=guide_rows[cmd_names.index(name)]
                act=b''.join(t.encode('ascii').ljust(24,b'\0') for t in row)+act
            assert 1<len(act)<62
            buttons+=bytes([len(act)])+act
        buttons+=bytes(9-len(ids))
    cards[n-1]=actions(text,buttons) if ids else bytes([len(text)])+text
captions=b''
declarations=''
for row in Path('src/captions.txt').read_text().splitlines():
    name,text=row.split('|')
    assert 0<len(text)<=(24-10 if name.startswith('title') else 24)
    declarations+=f'{name} = {len(captions)}\n'
    captions+=strings([text])
(B/'captions.inc').write_text(declarations)
cards.append(captions)
# ZOOM -> either direction. Formulas and hints stay together under the
# same page CRC. Commands never issue an automatic evaluation.
for block in Path('src/tasks.txt').read_text().split('#')[1:]:
    header,*items=block.splitlines()
    key,title=header.split('|')
    assert int(key)==len(cards)+1 and len(items)==9
    text=[title]
    buttons=b''
    for index,item in enumerate(items,1):
        name,how,syntax,expr=item.split('|')
        assert how in ('ENTER','TRACE','STAT','WINDOW') and 0<len(expr)<=69
        text.append(f' {index} {name:<14} {how}' if index<9 else f'9 {name:<8} ENTER 0 BACK')
        hints=(syntax,how+'  '+name)
        assert 0<len(name)<=14 and all(0<len(h)<=23 for h in hints)
        rec=b''.join(h.encode().ljust(24,b'\0') for h in hints) + b' <> EDIT  Y= RELOAD\0' + strings([expr])
        buttons+=bytes([len(rec)])+rec
    assert all(0<len(l)<=24 for l in text)
    # showPage walks past a terminator. A full 24-column string also
    # leaves HL on its trailing zero.
    cards.append(actions(strings(text),buttons))
assert len(cards)==11
crc=lambda a:binascii.crc_hqx(a,65535)
# Keep menu navigation in RAM. Only the larger selection records use
# flash. These are raw LZ bitstreams with no dictionary or executable body.
action_body=b''
for n in (1,7,8,10,11):
    page=cards[n-1]
    split=1+page[0]
    chunk=page[split:]
    assert chunk and chunk[0]<128 and len(chunk)<768
    ref=struct.pack('<4H',len(action_body),len(chunk),crc(chunk),0x9640-len(chunk))
    action_body+=chunk
    local=b''
    if n in (7,8):
        # Inline insertions do not need either the archive or the hints.
        plain=b''
        for cmd in (cmd_names[9:] if n==7 else cmd_names[:9]):
            token=strings([cmd])
            plain+=bytes([len(token)])+token
        local=encode(plain)
        assert decode(local,768)==plain
    cards[n-1]=page[:split]+bytes([255])+ref+local
for n in (3,4,6):
    assert cards[n-1][1+cards[n-1][0]]<128
text_data=b''.join(cards)
params=set()
idle=b'?'
idleOffset=0
def emit(directory=b'?',offset=0,ram=b'?',packed=None,auxBytes=0,actionBytes=0,grammarBytes=0):
    constants=dict(waitBytes=len(idle),waitCRC=crc(idle),waitOffset=idleOffset,grammarBytes=grammarBytes,actionBytes=actionBytes,auxBytes=auxBytes,demoBytes=len(body),demoBody=len(body),demoCRC=crc(demo),numExamples=len(demos),
                   numEntries=len(dispatch),routeStart=route_start,bankStart=bank_start,dictStart=dict_start,dirBytes=len(directory),dirCRC=crc(directory),demoOffset=offset,ramBytes=len(ram))
    at=offset
    pointers=[]
    for card in cards:
        pointers.append(f'    .dw {at},{len(card)},{crc(card)}\n')
        at+=len(card)
    (B/'cards.inc').write_text(''.join(pointers))
    for k in banks:
        constants[k+'Bytes']=len(packed[k]) if packed else 0
        constants[k+'Entry']=dispatch.index(k)
    params.update(k.upper() for k in constants)
    (B/'module.inc').write_text(''.join(f'{k} = {n}\n' for k,n in constants.items()))
def asm(src,dst):
    output=subprocess.run([os.environ.get('SPASM','spasm'),'-N','-L','-I','src','-I','build','src/'+src+'.asm',str(B/dst)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if output.returncode or re.search(r'(?i)\b(?:error|fatal|warning)\b',output.stdout):
        raise RuntimeError(f'{src}: {output.stdout[:1800]}')
    return (B/dst).read_bytes()
def syms():
    return {k:int(s,16) for k,s in re.findall(r'^(\w+) = \$([0-9A-F]+)',(B/'NOVACAS.lab').read_text(),re.M)
            if not k.startswith('__') and k not in params and k not in ('SPASM','SPASMVER','TRUE','FALSE')}
def usb_ok(n):
    r=(n+6)%250
    return r and (r+5)%64
def word(n):return struct.pack('<H',n)
def wrap(a,name,arch=0):
    data=word(len(a))+a
    header=word(13)+word(len(data))+b'\x15'+name.ljust(8,b'\0')+bytes((0,arch))+word(len(data))+data
    return b'**TI83F*\x1a\x0a\x00'+b'NovaCAS mathematics'.ljust(42,b'\0')+word(len(header))+header+word(sum(header)&65535)
def pad(a):
    while len(a)%2 or not usb_ok(len(a)+2):a+=b'\0'
    return a
switch=asm('power','NVPOWER.8xp')
assert switch[59:70]==bytes([6])+b'NVPOWER'+bytes(3) and switch[74:76]==bytes.fromhex('bb6d')
assert 0<len(switch)-74<100 and usb_ok(len(switch)-74)
emit()
asm('nova','NOVACAS.8xp')
lab=syms()
(B/'shared.inc').write_text(''.join(f'{k} = ${v:04X}\n' for k,v in lab.items() if not k.startswith('PRIVATE')))
# A shared tail is data at rest in NVMATH. Each loader pass copies
# it into the idle UI area only after validating the entire directory.
grammar=asm('grammar','grammar.bin')
assert 0<len(grammar)<=lab['SFENCE']-lab['PFENCE']
assert lab['CONTROLSEND']<=lab['SFENCE'] and lab['FULLSLOT']==lab['ENTRYCACHE']+72
aux=asm('expr','expr.bin')
assert len(aux)<=lab['QFENCE']-lab['AUXSLOT'] and lab['AUXEND']<=lab['QFENCE']
with (B/'shared.inc').open('a') as shared:
    symlines=(B/'grammar.lab').read_text().splitlines()+(B/'expr.lab').read_text().splitlines()
    for line in symlines:
        key=line.split()[0]
        if key in lab or key.startswith('__') or key in ('SPASM','SPASMVER','TRUE','FALSE'): continue
        shared.write(line+'\n')
print('Auxiliary:',len(grammar),'+',len(aux),'bytes;',lab['SFENCE']-lab['CONTROLSEND'],lab['QFENCE']-lab['AUXEND'],'bytes for controls')
# Generate a byte-for-byte equivalent text renderer for the answer
# picker. It finishes and exits the overlay before another GetKey.
draw=Path('src/lcd.inc').read_text().split('; Put a cursor')[0]+Path('src/font.inc').read_text()
for name in re.findall(r'^(\w+):',draw,re.M):
    draw=re.sub(r'\b'+name+r'\b','panel_'+name,draw)
(B/'panel.inc').write_text(draw)
data={k:(vcode[k] if k in vcode else asm(k,k+'.bin')) for k in banks}
assert len(data['nvcore'])+lab['FULLSLOT']==compiler.split
def address(bank,key):
    return int(re.search(r'^'+key+r' = \$([0-9A-F]+)',(B/(bank+'.lab')).read_text(), re.M)[1],16)
assert address('nvui','PALEND')<=lab['QFENCE']-384
assert address('nvview','VPFLOOR')<=lab['QFENCE']-1024
assert lab['QFENCE']-address('nvcore','VMG')>=116
assert address('nvcore','VMNATIVEEND')<=lab['MATHSLOT']
assert address('nvcore','VMPOOL')==lab['MATHSLOT']+32
assert address('nvcore','VMLIB')==address('nvcore','VMPOOL')+32
assert len({address('odpoint',key+'H')-address('odpoint',key) for key in ('OBGSHORT','OBCOSSHORT','OBSINSHORT')})==1
assert [address('p',key) for key in ('PDOWN','PORIG')]==[lab['LCD']+318,lab['LCD']+319]
# Three complete wide integers live after the executable portion of
# bank B. Do not confuse an earlier build's image size with this one.
assert address('b','BSCRATCH')+3*address('b','BSIZE')<=address('b','BTABLE')
assert address('b','BTABLE')%256==0 and address('b','BTABLE')+2*256+100<=lab['IMAGEEND']
assert address('wideq','BSCRATCH')+13*address('wideq','BSIZE')<=lab['IMAGEEND']
for name,first in [('u','UNORM'),('sparse','SPWORK'),('spview','SVFIRST'),('spfactor','SFFIRST'),('sptrial','SPWORK'),('discrete','SQWORK'),('rpview','RVSTORE')]:
    assert len(data[name])+lab['MATHSLOT']<=address(name,first),(name,len(data[name]),address(name,first)-lab['MATHSLOT'])
full_banks={'nvui','nvview','nvcore','b','reals','wideq','telescope','rpfactor','rpseq','ratint','riassemble','hdcalc','formal','spectral','laguerre','signchart','groebner','odalgebra','odsolve'}
assert len(data['odalgebra'])+lab['FULLSLOT']<=address('odalgebra','OEARENA')
assert len(data['odsolve'])+lab['FULLSLOT']<=address('odsolve','OWSOURCE')<lab['QFENCE']
assert address('odsolve','OWSOURCE')+6*16==address('odsolve','OWARRAY')
assert address('odsolve','OWARRAY')+27*2*16==address('odsolve','OWHEADS')
assert address('odsolve','OWHEADS')+34==address('odsolve','OSBACKUP')
assert address('odsolve','OSBACKUP')+288+34*17==lab['QFENCE']
assert len(data['laguerre'])+lab['FULLSLOT']<=address('laguerre','CXA') and address('laguerre','CAPOINTER')+2<=lab['QFENCE']
assert len(data['ratint'])+lab['FULLSLOT']<=address('ratint','RRWORK'),len(data['ratint'])
assert len(data['riassemble'])+lab['FULLSLOT']<=address('riassemble','RITAIL')
assert len(data['rpseq'])+lab['FULLSLOT']<=address('rpseq','RSGROUPS')
assert len(data['groebner'])+lab['FULLSLOT']<=address('groebner','GBSAVED')
assert len(data['signchart'])+lab['FULLSLOT']<=address('signchart','SGCACHED')
assert len(data['telescope'])+lab['FULLSLOT']<=address('telescope','RRWORK')
assert address('formal','HFFLOOR')+4*132<lab['SFENCE']
assert len(data['hdview'])+lab['MATHSLOT']<=address('hdview','HVSTORE')
# Place two 32-byte literal alphabets at aligned offsets IX+$500.
# CAS bytecode loads with IX rebased by 32 bytes. The remaining seed
# also includes both routines shared across the native overlays.
# Seven more VM banks need 7 * (1 route + 9 descriptor bytes).
# Trade the same number of dictionary bytes to keep NVMATH unchanged.
dictionary=bytes.fromhex(Path("src/dictionary.hex").read_text())[:-70]
native=bytes.fromhex("21cd3a202818c3c901fe00323e11942a98e104afca0206b73078f12322e519b1")
vm=bytes.fromhex("20212223012425006526636402270428662a6135a02934323305103679060941")
cut=0x500-dict_start
assert 0<=cut<=len(dictionary) and address("u","UCOEFF")+64==lab['SFENCE']
seed=dictionary[:cut]+native+vm+dictionary[cut:]+grammar+aux
def alphabet(k):
    shift=32 if k in vcode else 0
    return seed[shift:],seed[shift+cut:shift+cut+32],k in vcode
packed={k:bytes([int(k in full_banks)])+encode(a,*alphabet(k)) for k,a in data.items()}
fences={k:lab['PFENCE' if k in ('t','m','c','xparse','limparse','numparse','operators','odread') else 'QFENCE' if k in ('q','b','d','z','h','wideq','limjet','sparse','spfactor','sptrial','reals','numview','discrete','telescope','rpfactor','rpview','rpseq','ratint','spectral','evview','laguerre','cxview','signchart','groebner','menu','odsolve') else 'SFENCE'] for k in banks}
for k in ['nvcore',*screens]:fences[k]=lab['QFENCE']
for k in vcode:fences[k]=END
for k,a in packed.items():
    n=fences[k]-lab['FULLSLOT' if k in full_banks else 'MATHSLOT']
    if k in vcode:n=END-compiler.split
    print(f'{k}: {len(data[k]):4d}/{n} -> {len(a):4d} packed')
    assert 0xa000<=fences[k]-len(a)<0xc000, k
    assert len(data[k])<=n and len(a)<=n and decode(a[1:],n,*alphabet(k))==data[k],k
entries={}
records=bytearray()
archives={}
for name,magic,order in groups:
    blob=action_body if name=='NVTOOLS' else b''
    for k in order:
        pos=len(blob)
        entries[k]=struct.pack('<4HB',pos,len(packed[k]),crc(packed[k]),fences[k]-len(packed[k]),
                               len(records))
        blob+=packed[k]
    part=pad(magic+blob)
    records+=b'\x15'+name.encode().ljust(8,b'\0')+word(len(part))+magic
    archives[name]=wrap(part,name.encode(),128)
directory=bytes(records)+mapping+b''.join(entries[k] for k in banks)
assert len(directory)==dict_start
directory+=seed
idle=asm('idle','idle.bin')
idleOffset=len(directory)+len(text_data)
assert (lab['PAGETABLE']-6)>>8==(lab['PAGETABLE']+6*(len(cards)-1))>>8
assert lab['WAITSCRATCH']==lab['ENTRYPARK']+72
assert 0<len(idle)<=min(255,lab['LCD']+372-lab['WAITSCRATCH']),len(idle)
ram=pad(directory+text_data+idle)
emit(directory,len(directory),ram,packed,len(aux),len(archives['NVTOOLS'])-76,len(grammar))
main=asm('nova','NOVACAS.8xp')
# Three private, length and CRC delimited source records. Separating
# slots from the read-only catalogue allows updates to preserve them.
empty=bytes(70)
slots=wrap(b'NF90'+(empty+word(crc(empty)))*3,b'NVSLOTS')
assert usb_ok(len(slots)-74)
extra=wrap(ram,b'NVMATH')
sizes={name:len(a)-74 for name,a in archives.items()}
used=2*(len(main)-74)+len(extra)-74+len(slots)-74
print('RAM incl. launch:',used,'program',len(main)-74,'NVMATH',len(extra)-74,
      'overlays',sum(map(len,data.values())), 'packed',sum(map(len,packed.values())),
      'archives',sizes,'total',sum(sizes.values()))
assert lab==syms()
assert main[74:76]==b'\xbb\x6d' and len(main)-74<8192 and usb_ok(len(main)-74)
# Integration build budget (payload for 12 archived names). A device
# with only 123729 bytes available after replacement needs extra space.
# The first 9.5 build used 21,374 bytes. Only the wait routine
# (<=168 bytes) and alignment may extend the RAM budget.
assert sum(sizes.values())<=136000 and used<=21544 and max(sizes.values())<=12700
Path('NOVACAS.8xp').write_bytes(main)
Path('NVPOWER.8xp').write_bytes(switch)
Path('NVMATH.8xv').write_bytes(extra)
Path('NVSLOTS.8xv').write_bytes(slots)
for name,data in archives.items():Path(name+'.8xv').write_bytes(data)
(B/'archives.txt').write_text(''.join(name+'\n' for name in archives))
