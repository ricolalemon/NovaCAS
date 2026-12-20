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
if __name__=='__main__':check()
