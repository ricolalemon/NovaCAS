"""Replay the two real 9.5.1 key sequences and validate the hardware receipt."""
from machine import ROOT,extract
from ui import Calc
from hashlib import sha256
import json
def check():
    folder=ROOT/'hardware/v951'
    receipt=json.loads((folder/'verified.json').read_text())
    assert (receipt['ram'],receipt['archive'],receipt['apps'])==(8335,1069,10)
    old=json.loads((ROOT/'hardware/v95/verified.json').read_text())['sha256']
    hashes=receipt['sha256']
    assert set(hashes)==set(old)|{'NVPOWER.8xp'}
    assert {f for f in old if old[f]!=hashes[f]}=={'NOVACAS.8xp','NVMATH.8xv'}
    for base,table in [(ROOT,hashes),(folder,json.loads((folder/'captures.json').read_text()))]:
        for f,h in table.items():assert sha256((base/f).read_bytes()).hexdigest()==h,f
    c=Calc(apd=4)
    for i,key in enumerate([None,'enter','clear','X','^','0','-','1','enter']):
        if key:c.press(key)
        for tag in ('H','afterCut'):
            assert c.display==(folder/f'{tag}-{i}.bin').read_bytes()
    assert 'WHERE X<>0' in extract(c.m)
    assert c.press('mode').done
    print('9.5.1 device receipt checked. Both 9-frame calculator runs matched.')

def archived():
    # The receipt records 9.5.1, not the current development binaries.
    # Reuse unchanged files from v95 and overlay only the 9.5.1 delta.
    import shutil, subprocess, tempfile, sys
    from pathlib import Path
    with tempfile.TemporaryDirectory(prefix='nova951-') as tmp:
        base=Path(tmp)
        (base/'build').mkdir()
        for d in ('hardware','src'):
            (base/d).symlink_to(ROOT/d,target_is_directory=True)
        shutil.copytree(ROOT/'tests',base/'tests',ignore=shutil.ignore_patterns('__pycache__'))
        for version in ('v95','v951'):
            for p in (ROOT/'hardware'/version/'original').glob('*.raw'):
                target=base/'build' if p.stem in ('archives.txt','NOVACAS.lab') else base
                shutil.copyfile(p,target/p.stem)
        subprocess.run([sys.executable,'tests/readback951.py','--original'],cwd=base,check=True)

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--original']:check()
    else:archived()
