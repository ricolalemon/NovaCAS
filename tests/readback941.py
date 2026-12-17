"""Offline validation of the one-file update and actual TI LCDs for MODE."""
from hashlib import sha256
import json
from machine import ROOT,PKG,word
from nova9_ui import Calc, ORIGINAL, slots

folder=ROOT/'hardware/v941'
def digest(b):return sha256(b).hexdigest()
def load(name):return json.loads((folder/(name+'.json')).read_text())
def screen(name,checksum):
    data=(folder/name).read_bytes()
    assert len(data)==768 and digest(data)==checksum,name
    return data
def check():
    previous=json.loads((ROOT/'hardware/v94/verified.json').read_bytes())
    release=load('verified')
    receipt=load('received')
    assert (release['nova'],release['preserved'],release['apps'])==(15,15,10)
    assert release['slot']==digest(ORIGINAL)
    assert all((m['ram'],m['flash'])==(8705,1309) for m in [previous,release,receipt])
    hashes=release['sha256']
    assert hashes.keys()==previous['sha256'].keys() and len(hashes)==15
    assert [n for n,d in hashes.items() if d!=previous['sha256'][n]]==['NOVACAS.8xp']
    assert len(PKG[72:-2])==8188 and digest(PKG[72:-2])==receipt['payload']
    assert receipt['build']==digest(PKG)==hashes['NOVACAS.8xp']
    total=0
    for n,d in hashes.items():
        b=(ROOT/n).read_bytes()
        assert b[:8]==b'**TI83F*' and digest(b)==d
        assert word(b[53:55])==len(b)-57 and word(b[-2:])==sum(b[55:-2])%65536
        assert word(b[57:59])==word(b[70:72])==len(b)-74==word(b[72:74])+2
        assert b[60:68].rstrip(b'\0').decode()==(ROOT/n).stem
        assert b[69]==128*(n not in ('NOVACAS.8xp','NVSLOTS.8xv','NVMATH.8xv'))
        total+=len(b)-74
    assert total==135610
    # Build expected TI system pixels from an independent, prior capture.
    history=(ROOT/'hardware/v94/startup/G-home.bin').read_bytes()
    pair=history[:216]
    assert history[:648]==pair*3
    def cursor(b,row):return b.ljust(108*row,b'\0')+(bytes([248])+bytes(11))*7+bytes(768-108*row-84)
    done=cursor(pair[108:],1)
    control=load('baseline')
    assert len(control['samples'])==2
    old=screen('base-before.bin',control['before'])
    old0,old1=[screen(f'base-after{i}.bin',sample['sha256']) for i,sample in enumerate(control['samples'])]
    assert old1==cursor(pair,2)
    assert {i:(a,b) for i,(a,b) in enumerate(zip(old,old0)) if a!=b}==(
        {i:(255,254) for i in range(11,96,12)}|{i:(240,0) for i in range(132,193,12)})
    assert control['samples'][0]['status']==[8705,1309,1,0]
    assert control['samples'][1]['status']==[8705,1309,1,1]
    runs=load('trials')
    assert len(runs)==12 and len({r['page'] for r in runs})==10
    assert len({r['keys'][-1]['sha256'] for r in runs})==10
    assert old==(folder/'H01-1.bin').read_bytes()
    verified=set()
    for j,r in enumerate(runs,1):
        c=Calc(apd=0)
        assert r['id']==f'H{j:02d}'
        keys=[step['key'] for step in r['keys']]
        assert keys[-1]=='mode' and keys.count('mode')==1
        for i,row in enumerate(r['keys']):
            fn=r['id']+'-'+str(i)+'.bin'
            assert fn==row['file'] and fn not in verified
            assert c.display==screen(fn,row['sha256']),fn
            verified.add(fn)
            c.press(row['key'])
        assert c.done and c.display==bytes(768) and slots(c)==ORIGINAL
        assert r['after']==r['id']+'-done.bin' and screen(r['after'],r['sha256'])==done
        verified.add(r['after'])
        assert r['status']==[8705,1309,1,1]
        # H01 matched the bare Done before it was a known return screen.
        # Its status was read separately, without a sub-second timestamp.
        if j==1:assert r['status_ms'] is None
        else:assert r['status_ms']>r['first_lcd_ms']
        assert r['host_pause_ms']==(400 if j<=6 else 0)
        assert 0<r['ack_ms']<r['first_lcd_ms']<1000
    assert len(verified)==45 and verified=={p.name for p in folder.glob('H*.bin')}
    for rows in (runs[:6],runs[6:]):
        times=[r['first_lcd_ms'] for r in rows]
        print('Host pause',rows[0]['host_pause_ms'],'ms. First complete Done frame',min(times),'to',max(times),'ms from sending MODE.')
    print('9.4.1: 1 updated file, 15 validated files, 33 NOVA frames, 12 TI home frames, all single MODE, 8705 free.')
def archived():
    # Do not compare the new variable set to the 9.4.1 hardware receipt.
    import shutil,subprocess,tempfile,sys
    from pathlib import Path
    with tempfile.TemporaryDirectory(prefix='nova941-') as tmp:
        base=Path(tmp)
        for d in ('tests','build'):(base/d).mkdir()
        for d in ('hardware','src'):(base/d).symlink_to(ROOT/d,target_is_directory=True)
        for p in (folder/'original').glob('*.raw'):
            target=base if p.stem in load('verified')['sha256'] else base/'build'
            shutil.copyfile(p,target/p.stem)
        for name in ('readback941','machine','ui','interaction','guides','nova9_ui'):
            shutil.copyfile(ROOT/'tests'/(name+'.py'),base/'tests'/(name+'.py'))
        subprocess.run([sys.executable,'tests/readback941.py','--original'],cwd=base,check=True)
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--original']:check()
    else:archived()
