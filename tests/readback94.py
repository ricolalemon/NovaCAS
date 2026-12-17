"""Validate the 9.4 payloads and the actual 96 by 64 USB frames.
Use only disk files. No USB or device controls are part of this test.
"""
from pathlib import Path
import json
from machine import ROOT,word
from liveplan94 import allruns,publicrow,digest,ORIGINAL
folder=ROOT/'hardware/v94'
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
    assert sizes==[13190,122420] and sum(sizes)==135610
    assert m['ram']>=8188+500 and m['flash']>=1024
    return m

def main():
    m=checkpackage()
    start=record('G-before')
    end=record('G-done')
    assert start['slot']==end['slot']==digest(ORIGINAL)
    assert start['ram']==end['ram']==m['ram']
    assert start['flash']==end['flash']==m['flash']
    assert (end['nova'],end['preserved'],end['apps'])==(15,15,10)
    for f,d in [('home',start),('post',end)]:
        b=(folder/'startup'/('G-'+f+'.bin')).read_bytes()
        assert len(b)==768 and digest(b)==d['home']
    idx=record('G-keys')
    group,rows,last=next(allruns())
    assert group=='G' and len(rows)==len(idx)==195
    files=set()
    for r,entry in zip(rows,idx,strict=True):
        assert entry==publicrow(r),(r['i'],r['label'])
        f=folder/('G%03d-%s.bin'%(r['i'],r['label']))
        b=f.read_bytes()
        assert len(b)==768 and digest(b)==entry['sha256'] and b==r['screen'],f
        assert r['slots']==ORIGINAL
        files.add(f.name)
    assert files=={f.name for f in folder.glob('*.bin')}
    durations=record('LCD-timing')['first_success_per_frame']
    assert list(durations)==[f"G{r['i']:03d}-{r['label']}" for r in rows]
    assert all(0<ms<10000 for tm,ms in durations.values())
    times=[tm for tm,ms in durations.values()]
    assert times==sorted(times)
    allowed={last,rows[-1]['screen']}
    for lcd in tuple(allowed):
        no_indicator=bytearray(lcd)
        for i in range(11,96,12):no_indicator[i]&=254
        allowed.add(bytes(no_indicator))
    home=bytearray((folder/'startup/G-home.bin').read_bytes())
    other=bytearray(home)
    for i in range(648,732,12):other[i]^=248
    homes={bytes(home),bytes(other)}
    waits=[p.read_bytes() for p in sorted((folder/'startup').glob('G-wait*.bin'))]

    assert waits and waits[-1] in homes and all(x in allowed for x in waits[:-1])
    assert (folder/'startup/G-post.bin').read_bytes() in homes
    timing=record('startup/G-return')
    assert 0<timing['ack_ms']<2000
    times=timing['samples']
    assert len(times)==len(waits)
    for i,(event,screen) in enumerate(zip(times,waits,strict=True)):
        assert event['sha256']==digest(screen) and event['name']=='G-wait%d.bin'%i
        assert event['ms_after_ack']>(times[i-1]['ms_after_ack'] if i else 0)
    assert timing['after_sample'+str(len(times)-1)]=={'14':end['ram'],'17':end['flash'],'45':1,'55':1}
    session=json.loads((ROOT/'preview/session94.json').read_text())
    for at,_,_,expr,i in session['topics']:
        assert at<i and rows[i]['expr']==expr and rows[i]['key']=='enter' and rows[i]['result']
    assert len(session['topics'])==9
    assert ''.join(rows[15]['result']).startswith('I=(-SIN(X^2)^6*COS(X^2)')
    assert rows[37]['result']==['INT=3*PI/512']
    assert ''.join(rows[64]['result'])=='INT=GAMMA((B+1)/2)*GAMMA((A+1)/2)/(2*GAMMA((A+1)/2+(B+1)/2))WHERE A+1>0WHERE B+1>0'
    assert rows[95]['result']==['INT=PI','WHERE -A+B>0']
    assert rows[120]['result']==['LIM=EXP(A*B)'] and rows[142]['result']==['LIM=EXP(-A^2*B/2)']
    assert rows[148]['key']=='window' and rows[148]['expr']=='EIN('
    assert rows[150]['result']==['Y=EIN(X)','X=0','D=KUM(1:2:-X)','I=X*EIN(X)-X-EXP(-X)+C']
    assert rows[171]['result']==['I=-EIN(-X)+C']
    assert rows[191]['result']==['INT=EIN(A^2)/2','F=EIN(X^2)/2']
    print('9.4: 15 files and 135610 bytes,',len(rows),'screens,',len(rows)*768,'LCD bytes, 9 exercises,',start['ram'],'free RAM before and after MODE,',end['flash'],'archive')
def archived():
    # Between 9.4 and 9.4.1 only NOVACAS changed. Original files
    # must run the historical exit check. Re-run all pre-exit steps on
    # the new code as well, comparing the same images without masking.
    import shutil,subprocess,tempfile,sys
    with tempfile.TemporaryDirectory(prefix='nova94-') as tmp:
        base=Path(tmp)
        for p in ('tests','build','hardware'):(base/p).mkdir()
        (base/'hardware/v94').symlink_to(folder,target_is_directory=True)
        for k in ('src','preview'):(base/k).symlink_to(ROOT/k,target_is_directory=True)
        for name in record('verified')['sha256']:
            src=(folder/'original'/(name+'.raw')) if name=='NOVACAS.8xp' else folder.parent/'v941/original'/(name+'.raw')
            shutil.copyfile(src,base/name)
        shutil.copyfile(folder/'original/NOVACAS.lab.raw',base/'build/NOVACAS.lab')
        shutil.copyfile(folder.parent/'v941/original/archives.txt.raw',base/'build/archives.txt')
        for name in ('readback94','machine','ui','interaction','guides','liveplan90','liveplan94','nova9_ui'):
            shutil.copyfile(ROOT/'tests'/(name+'.py'),base/'tests'/(name+'.py'))
        subprocess.run([sys.executable,'tests/readback94.py','--original'],cwd=base,check=True)
    _,rows,last=next(allruns())
    assert last==bytes(768)
    for r,b in zip(rows,record('G-keys'),strict=True):
        assert b==publicrow(r),r['i']
        assert r['screen']==(folder/('G%03d-%s.bin'%(r['i'],r['label']))).read_bytes()
    print('9.5 Beta reproduces all 195 pre-exit frames. Plot buffer is blank on return.')
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--original']:main()
    else:archived()
