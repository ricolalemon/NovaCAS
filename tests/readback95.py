"""Recreate NovaCAS 9.5 Beta variable and physical display checks offline."""
import json
from liveplan95 import ROOT,plan,public,digest,ORIGINAL
from machine import word
folder=ROOT/'hardware/v95'

def png(name,raw):
    # The reader saves every captured bit as a 5 by 5 block.
    from PIL import Image
    with Image.open(folder/(name+'.png')) as view:
        assert view.mode=='RGB' and view.size==(480,320)
        pixels=view.load()
        palette=((197,215,176),(21,47,54))
        for y in range(320):
            for x in range(480):
                bit=raw[12*(y//5)+x//40]>>(7-x//5%8)&1
                assert pixels[x,y]==palette[bit],(name,x,y)

def check():
    files=json.loads((folder/'verified.json').read_text())
    session=json.loads((folder/'frames.json').read_text())
    previous=json.loads((ROOT/'hardware/v941/verified.json').read_text())
    assert (files['ram'],files['flash'],files['apps'],files['preserved'])==(8709,1069,10,15)
    assert files['version']=='9.5 Beta' and files['slot']==digest(ORIGINAL)
    assert files['model']=='TI-84 Plus' and files['os']=='2.53'
    hashes=files['sha256']
    assert len(hashes)==15 and hashes.keys()==previous['sha256'].keys()
    assert [k for k,v in hashes.items() if v==previous['sha256'][k]]==['NVSLOTS.8xv']
    amounts=[0,0]
    for name,sha in hashes.items():
        b=(ROOT/name).read_bytes()
        assert b[:8]==b'**TI83F*' and digest(b)==sha,name
        assert word(b[53:55])==len(b)-57 and word(b[-2:])==sum(b[55:-2])%65536
        assert word(b[57:59])==word(b[70:72])==len(b)-74==word(b[72:74])+2
        assert b[60:68].rstrip(bytes(1)).decode()==(ROOT/name).stem
        arc=name not in ('NVSLOTS.8xv','NVMATH.8xv','NOVACAS.8xp')
        assert b[69]==128*arc
        amounts[arc]+=len(b)-74
    assert amounts==[13186,122660] and sum(amounts)==files['total']==135846
    assert previous['ram']+4==files['ram'] and previous['flash']-240==files['flash']
    transfer=json.loads((folder/'transfers.json').read_text())['rows']
    assert len(transfer)==14 and {q[1] for q in transfer}==set(hashes)-{'NVSLOTS.8xv'}
    assert transfer==sorted(transfer) and transfer[-1][-2:]==[files['ram'],files['flash']]
    for at,name,n,prefix,ram,flash in transfer:
        data=(ROOT/name).read_bytes()[72:-2]
        assert len(data)==n and digest(data)[:12]==prefix
    rows=plan()
    assert public(rows)==session['rows'] and len(rows)==89
    assert len(list(folder.glob('J*.bin')))==len(rows)+1
    for r in rows:
        b=(folder/('J%03d.bin'%r['i'])).read_bytes()
        assert len(b)==768 and b==r['lcd'] and digest(b)==r['sha256'],r['i']
        if r['answer'] or r['i']==0:png('J%03d'%r['i'],b)
    # Construct the old TI Done row with and without the blinking cursor.
    d=(ROOT/'hardware/v94/startup/G-home.bin').read_bytes()[108:216].ljust(768,bytes(1))
    c=bytearray(d)
    c[108:192:12]=bytes([248])*7
    home=(folder/'J-home.bin').read_bytes()
    assert home in (d,bytes(c)) and digest(home)==session['home']
    png('J-home',home)
    assert session['after_mode_ms']>0
    print('9.5 Beta:',len(hashes),'TI variables,',sum(amounts),'bytes,',len(rows),'matching LCDs, 6 answers and a single MODE to Done.')
def archived():
    # Validate the original 9.5 hardware evidence with its own payloads.
    import shutil, subprocess, tempfile, sys
    from pathlib import Path
    with tempfile.TemporaryDirectory(prefix='nova95-') as tmp:
        base=Path(tmp)
        (base/'build').mkdir()
        for d in ('hardware','src'):(base/d).symlink_to(ROOT/d,target_is_directory=True)
        shutil.copytree(ROOT/'tests',base/'tests',ignore=shutil.ignore_patterns('__pycache__'))
        for p in (folder/'original').glob('*.raw'):
            target=base/'build' if p.stem in ('archives.txt','NOVACAS.lab') else base
            shutil.copyfile(p,target/p.stem)
        subprocess.run([sys.executable,'tests/readback95.py','--original'],cwd=base,check=True)
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--original']:check()
    else:archived()
