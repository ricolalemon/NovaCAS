"""Check the two TI home-screen routes and measured memory deltas after A-C."""
import json
from pathlib import Path
from hashlib import sha256
from ui import Calc
p=Path(__file__).resolve().parents[1]/'hardware/v9'
q=p/'startup'
def obj(name):return json.loads((q/(name+'.json')).read_text())
def shot(name):
    b=(q/(name+'.bin')).read_bytes()
    assert len(b)==768
    return b
def h(b):return sha256(b).hexdigest()
def main():
    baseline=json.loads((p/'C-done.json').read_text())
    ctrl=obj('control-final')
    assert baseline['ram']==ctrl['before']==8894
    assert ctrl['before']-ctrl['added']==ctrl['removed']-ctrl['post']==19
    assert ctrl['added']-ctrl['post']==43
    delete=obj('return')
    assert delete['before']==delete['after']==ctrl['removed']
    assert h(shot('return2'))==delete['selection'] and h(shot('return3'))==delete['result']
    assert shot('ctrlResult2')[:108]!=shot('return4')[:108]
    assert shot('ctrlResult2')[108:216]==shot('return4')[108:216]
    pair=shot('return4')[:216]
    assert shot('uPost')==pair*2+bytes(336)
    assert shot('recalled')[:216]==pair
    assert shot('singlepost')==pair*3+bytes(120)
    assert shot('audited')==shot('singlepost')
    calc=Calc(apd=0)
    assert shot('manualStart')==shot('singlescreen0')==calc.display
    calc.press('zoom')
    assert calc.display==shot('before0')
    calc.press('0');calc.press('mode')
    assert calc.done
    calc=Calc(apd=0);calc.press('enter')
    assert calc.display==shot('singlescreen1')
    calc.press('mode');assert calc.done
    final=obj('audited');again=obj('single-result')
    assert not again['recall'] and again['keys']==['enter']
    assert ctrl['removed']==again['before']==again['after']==final['ram']==8851
    assert again['archive']==final['archive']==baseline['flash']==2477
    assert final['verified']==final['protected']==15 and final['apps']==10
    assert h(shot('audited'))==final['display']
    print('5 NOVA sessions, RET control, recall and direct ENTER startup, AWAKE ON and final 8851 bytes checked')
if __name__=='__main__':main()
