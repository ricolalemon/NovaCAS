"""Validate the 9.2 payloads and the actual 96 by 64 USB frames.
Use only disk files. No USB or device controls are part of this test.
"""
from pathlib import Path
import json
from machine import ROOT,word
from liveplan92 import allruns,publicrow,digest,ORIGINAL
folder=ROOT/'hardware/v92'
def record(name):
    return json.loads((folder/(name+'.json')).read_bytes())
def checkpackage():
    m=record('verified')
    names=(ROOT/'build/archives.txt').read_text().split()
    assert len(names)==12
    assert set(m['sha256'])=={n+'.8xv' for n in names+['NVSLOTS','NVMATH']}|{'NOVACAS.8xp'}
    sizes=[0,0]
    for name,h in m['sha256'].items():
        p=ROOT/name
        b=p.read_bytes()
        assert digest(b)==h and b[:8]==b'**TI83F*',name
        assert word(b[53:55])==len(b)-57 and word(b[-2:])==sum(b[55:-2])&65535
        assert word(b[57:59])==word(b[70:72])==len(b)-74==word(b[72:74])+2
        assert b[60:68].rstrip(bytes(1)).decode()==p.stem
        assert b[59]==(6 if p.suffix=='.8xp' else 21)
        assert b[69]==128*(p.stem in names)
        sizes[p.stem in names]+=len(b)-74
    assert sizes==[13140,122244] and sum(sizes)==135384
    assert m['ram']>=8188+500 and m['flash']>=1024
    return m

def main():
    m=checkpackage()
    start=record('E-before')
    end=record('E-done')
    assert start['slot']==end['slot']==digest(ORIGINAL)
    assert start['ram']==end['ram']==m['ram']
    assert start['flash']==end['flash']==m['flash']
    assert (end['nova'],end['preserved'],end['apps'])==(15,15,10)
    for f,d in [('home',start),('post',end)]:
        b=(folder/'startup'/('E-'+f+'.bin')).read_bytes()
        assert len(b)==768 and digest(b)==d['home']
    idx=record('E-keys')
    group,rows,last=next(allruns())
    assert group=='E' and len(rows)==len(idx)==171
    files=set()
    for r,entry in zip(rows,idx,strict=True):
        assert entry==publicrow(r),(r['i'],r['label'])
        f=folder/('E%03d-%s.bin'%(r['i'],r['label']))
        b=f.read_bytes()
        assert len(b)==768 and digest(b)==entry['sha256'] and b==r['screen'],f
        if r['i']<8 or r['i']>=32:assert r['slots']==ORIGINAL
        files.add(f.name)
    assert files=={f.name for f in folder.glob('*.bin')}
    # MODE removes the editing cursor. TI-OS also clears the top-right indicator.
    no_cursor=bytearray(last)
    for i in range(11,96,12):no_cursor[i]&=254
    assert (folder/'startup/transition.bin').read_bytes()==no_cursor
    session=json.loads((ROOT/'preview/session92.json').read_text())
    for at,_,_,expr,i,prep in session['topics']:
        assert at<i and rows[i]['expr']==expr and rows[i]['key']=='enter' and rows[i]['result']
        if prep:assert prep=='DEF(H:X:Y:X*Y)' and i in (15,27,32)
    assert len(session['topics'])==13
    assert rows[8]['result']==['H(X:Y)=X*Y'] and rows[15]['result'][0]=='Y=6'
    assert rows[27]['result']==['D=Y'] and rows[32]['result']==['CLEARED H']
    assert rows[40]['result'][0]=='Y=SQRT(PI)'
    assert rows[59]['result']==['INT=GAMMA(A+1)','WHERE A+1>0']
    assert ''.join(rows[84]['result'])=='INT=GAMMA(B+1)*GAMMA(A+1)/GAMMA(A+B+2)WHERE A+1>0WHERE B+1>0'
    assert rows[105]['result'][0]=='INT=2/(A+1)^3'
    assert rows[119]['result']==['X=W(A)','WHERE A+EXP(-1)>=0','X=WM(A)','WHERE A<0','WHERE A+EXP(-1)>0']
    assert rows[133]['key']=='del' and rows[133]['expr']==rows[132]['expr'][:-1]
    assert rows[136]['result']==['X=W(-1/3),WM(-1/3)']
    assert rows[150]['result'][0]=='INT=2*(-COS(1)+SIN(1))'
    assert rows[167]['result'][-2:]==['WHERE A>=0','WHERE B>=0']
    print('9.2: 15 files and 135384 bytes, 171 frames,',len(rows)*768,'LCD bytes, 13 exercises,',start['ram'],'free RAM before and after MODE')
def archived():
    import shutil,subprocess,tempfile,sys
    with tempfile.TemporaryDirectory(prefix='nova92-') as name:
        base=Path(name)
        for p in ('tests','build','hardware'):(base/p).mkdir()
        (base/'hardware/v92').symlink_to(folder,target_is_directory=True)
        for k in ('src','preview'):
            (base/k).symlink_to(ROOT/k,target_is_directory=True)
        for f in (folder/'original').glob('*.raw'):
            which='build' if f.stem in ('NOVACAS.lab','archives.txt') else ''
            shutil.copyfile(f,base/which/f.stem)
        for name in ('readback92','machine','ui','interaction','guides','liveplan90','liveplan92','nova9_ui'):
            shutil.copyfile(ROOT/'tests'/(name+'.py'),base/'tests'/(name+'.py'))
        subprocess.run([sys.executable,'tests/readback92.py','--original'],cwd=base,check=True)
    _,rows,_=next(allruns())
    actual=record('E-keys')
    for r,b in zip(rows,actual,strict=True):
        if r['i']==37:
            assert r['label']=='special' and r['help']==2
            assert b['sha256']!=r['sha256']
            b=dict(b,sha256=r['sha256'])
        assert b==publicrow(r),r['i']
    print('171 frames replayed. The page 4 header now advertises the KUM shortcut.')
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--original']:main()
    else:archived()
