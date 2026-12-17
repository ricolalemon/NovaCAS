"""Validate the 9.1 payloads and the actual 96 by 64 USB frames.
Use only disk files. No USB or device controls are part of this test.
"""
from pathlib import Path
import json
from machine import ROOT,word
from liveplan91 import allruns,publicrow,digest,ORIGINAL
folder=ROOT/'hardware/v91'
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
    assert sizes==[13140,122472] and sum(sizes)==135612
    assert m['ram']>=8188+500 and m['flash']>=1024
    return m

def main():
    m=checkpackage()
    start=record('D-before')
    end=record('D-done')
    assert start['slot']==end['slot']==digest(ORIGINAL)
    assert start['ram']==end['ram']==m['ram']
    assert start['flash']==end['flash']==m['flash']
    assert (end['nova'],end['preserved'],end['apps'])==(15,15,10)
    for f,d in [('home',start),('post',end)]:
        b=(folder/'startup'/('D-'+f+'.bin')).read_bytes()
        assert len(b)==768 and digest(b)==d['home']
    idx=record('D-keys')
    group,rows,_=next(allruns())
    assert group=='D' and len(rows)==len(idx)==111
    files=set()
    for r,entry in zip(rows,idx,strict=True):
        assert entry==publicrow(r),(r['i'],r['label'])
        f=folder/('D%03d-%s.bin'%(r['i'],r['label']))
        b=f.read_bytes()
        assert len(b)==768 and digest(b)==entry['sha256'] and b==r['screen'],f
        assert r['slots']==ORIGINAL
        files.add(f.name)
    assert files=={f.name for f in folder.glob('*.bin')}
    session=json.loads((ROOT/'preview/session91.json').read_text())
    for at,_,_,expr,i in session['topics']:
        assert at<i and rows[i]['expr']==expr and rows[i]['key']=='enter' and rows[i]['result']
    assert len(session['topics'])==7
    assert 'INT=SQRT(PI)/SQRT(A)' in rows[21]['result'] and 'WHERE A>0' in rows[21]['result']
    assert 'INT=PI/6' in rows[44]['result']
    assert rows[69]['result']==['AT=0','LIM=DNE','LEFT=-INF','RIGHT=+INF']
    assert rows[83]['result'][-1]=='INT=2*(SIN(1)-COS(1))'
    print('9.1: 15 packaged files, 135612 bytes of calculator data, 111 screens,',len(rows)*768,'LCD bytes, 7 exercises,',start['ram'],'free RAM before and after MODE')
def archived():
    import shutil,subprocess,tempfile,sys
    with tempfile.TemporaryDirectory(prefix='nova91-') as name:
        base=Path(name)
        for p in ('tests','build','hardware'):(base/p).mkdir()
        (base/'hardware/v91').symlink_to(folder,target_is_directory=True)
        for k in ('src','preview'):
            (base/k).symlink_to(ROOT/k,target_is_directory=True)
        for f in (folder/'original').glob('*.raw'):
            which='build' if f.stem in ('NOVACAS.lab','archives.txt') else ''
            shutil.copyfile(f,base/which/f.stem)
        for name in ('readback91','machine','ui','interaction','guides','liveplan90','liveplan91','nova9_ui'):
            shutil.copyfile(ROOT/'tests'/(name+'.py'),base/'tests'/(name+'.py'))
        subprocess.run([sys.executable,'tests/readback91.py','--original'],cwd=base,check=True)
    _,rows,_=next(allruns())
    actual=record('D-keys')
    changed=set()
    for r,b in zip(rows,actual,strict=True):
        if b==publicrow(r):continue
        changed.add(r['i'])
        assert r['sha256']!=b['sha256']
        if r['i']==83:
            assert ''.join(r['result'])=='INT=2*(-COS(1)+SIN(1))F=2*(-SQRT(X)*COS(SQRT(X))+SIN(SQRT(X)))'
            b=dict(b,result=r['result'])
        else:assert r['help']==2
        assert publicrow(r)==dict(b,sha256=r['sha256'])
    assert changed=={3,18,27,41,48,61,71,83,85,97,98,99,105}
    print('Replayed 111 inputs. 12 APPS menus and 1 root-substitution answer use new notation.')
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--original']:main()
    else:archived()
