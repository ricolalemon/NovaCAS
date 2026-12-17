"""Validate the 9.3 payloads and the actual 96 by 64 USB frames.
Use only disk files. No USB or device controls are part of this test.
"""
from pathlib import Path
import json
from machine import ROOT,word
from liveplan93 import allruns,publicrow,digest,ORIGINAL
folder=ROOT/'hardware/v93'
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
    assert sizes==[13140,122574] and sum(sizes)==135714
    assert m['ram']>=8188+500 and m['flash']>=1024
    return m

def main():
    m=checkpackage()
    start=record('F-before')
    end=record('F-done')
    assert start['slot']==end['slot']==digest(ORIGINAL)
    assert start['ram']==end['ram']==m['ram']
    assert start['flash']==end['flash']==m['flash']
    assert (end['nova'],end['preserved'],end['apps'])==(15,15,10)
    for f,d in [('home',start),('post',end)]:
        b=(folder/'startup'/('F-'+f+'.bin')).read_bytes()
        assert len(b)==768 and digest(b)==d['home']
    idx=record('F-keys')
    group,rows,last=next(allruns())
    assert group=='F' and len(rows)==len(idx)==169
    files=set()
    for r,entry in zip(rows,idx,strict=True):
        assert entry==publicrow(r),(r['i'],r['label'])
        f=folder/('F%03d-%s.bin'%(r['i'],r['label']))
        b=f.read_bytes()
        assert len(b)==768 and digest(b)==entry['sha256'] and b==r['screen'],f
        assert r['slots']==ORIGINAL
        files.add(f.name)
    assert files=={f.name for f in folder.glob('*.bin')}
    allowed={last,rows[-1]['screen']}
    for lcd in tuple(allowed):
        no_indicator=bytearray(lcd)
        for i in range(11,96,12):no_indicator[i]&=254
        allowed.add(bytes(no_indicator))
    home=bytearray((folder/'startup/F-home.bin').read_bytes())
    other=bytearray(home)
    for i in range(648,732,12):other[i]^=248
    homes={bytes(home),bytes(other)}
    waits=[p.read_bytes() for p in sorted((folder/'startup').glob('F-wait*.bin'))]
    assert len(waits)==7 and waits[-1] in homes and all(x in allowed for x in waits[:-1])
    assert len(set(waits[:-1]))==1
    # Compared with the final editor LCD, MODE erases the cursor. Compared
    # with the simulated return, only the top-right eight pixels differ.
    delta={i:(a,b) for i,(a,b) in enumerate(zip(rows[-1]['screen'],waits[0],strict=True)) if a!=b}
    corner={i:(255,254) for i in range(11,96,12)}
    assert delta==corner|{i:(240,0) for i in range(132,193,12)}
    assert {i:(a,b) for i,(a,b) in enumerate(zip(last,waits[0],strict=True)) if a!=b}==corner
    timing=record('startup/F-return')
    assert 0<timing['ack_ms']<1000
    times=timing['samples']
    assert len(times)==len(waits)
    for i,(event,screen) in enumerate(zip(times,waits,strict=True)):
        assert event['sha256']==digest(screen) and event['name']=='F-wait%d.bin'%i
        assert event['ms_after_ack']>(times[i-1]['ms_after_ack'] if i else 0)
    assert times[-2]['ms_after_ack']>80000
    assert timing['after_sample5']=={'14':8755,'17':1155,'45':1,'55':0}
    assert timing['after_sample6']=={'14':8755,'17':1155,'45':1,'55':1}
    assert (folder/'startup/F-post.bin').read_bytes() in homes
    session=json.loads((ROOT/'preview/session93.json').read_text())
    for at,_,_,expr,i in session['topics']:
        assert at<i and rows[i]['expr']==expr and rows[i]['key']=='enter' and rows[i]['result']
    assert len(session['topics'])==9
    assert rows[23]['result']==['X=A,-W(1)'] and rows[44]['result']==['X=A,B']
    assert rows[72]['result'][-1]=='WHERE A>0' and rows[94]['result'][0]=='INT=-2'
    assert ''.join(rows[108]['result'])=='D=GAMMA(X)*(PSI(X)^2+PSI(X:1))WHERE X>0'
    assert rows[124]['result']==['I=PSI(X:2)+C','WHERE X>0']
    assert rows[130]['expr']=='KUM(' and rows[130]['key']=='trace'
    assert rows[132]['result']==['Y=KUM(2:3:X)','X=NONE IN REALS','D=2*KUM(3:4:X)/3','I=2*KUM(1:2:X)+C']
    assert ''.join(rows[151]['result']).endswith('F=X*KUM(1/3:4/3:X^3)')
    assert rows[167]['result']==['D=EXP(X^3)']
    print('9.3: 15 files and 135714 bytes, 169 frames,',len(rows)*768,'LCD bytes, 9 exercises,',start['ram'],'free RAM before and after MODE,',end['flash'],'archive')
def archived():
    import shutil,subprocess,tempfile,sys
    with tempfile.TemporaryDirectory(prefix='nova93-') as name:
        base=Path(name)
        for p in ('tests','build','hardware'):(base/p).mkdir()
        (base/'hardware/v93').symlink_to(folder,target_is_directory=True)
        for k in ('src','preview'):
            (base/k).symlink_to(ROOT/k,target_is_directory=True)
        for f in (folder/'original').glob('*.raw'):
            which='build' if f.stem in ('NOVACAS.lab','archives.txt') else ''
            shutil.copyfile(f,base/which/f.stem)
        for name in ('readback93','machine','ui','interaction','guides','liveplan90','liveplan93','nova9_ui'):
            shutil.copyfile(ROOT/'tests'/(name+'.py'),base/'tests'/(name+'.py'))
        subprocess.run([sys.executable,'tests/readback93.py','--original'],cwd=base,check=True)
    _,rows,_=next(allruns())
    actual=record('F-keys')

    for r,b in zip(rows,actual,strict=True):
        if r['i'] in (101,117,129):
            assert r['label'] in ('gamin7','psiin8','special') and r['help']==2
            prior=(folder/('F%03d-%s.bin'%(r['i'],r['label']))).read_bytes()
            assert b['sha256']!=r['sha256'] and prior[96:]==r['screen'][96:]
            b=dict(b,sha256=r['sha256'])
        assert b==publicrow(r),r['i']
    print('169 original frames verified. New EIN shortcut changes only three top bars.')
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--original']:main()
    else:archived()
