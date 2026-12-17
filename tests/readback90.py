"""Check the original 9.0 package files and replay all 3 real TI-84 Plus sessions offline.
Only the USB LCD data were measured. Labels, input text and output lines
are the associated simulator annotation, never a substitute for LCD data.
"""
from pathlib import Path
import json
from liveplan90 import allruns,digest,publicrow,ORIGINAL
from machine import ROOT,word
folder=ROOT/'hardware'/'v9'
def load(file):return json.loads((folder/file).read_text())
def bundle():
    install=load('verified.json')
    assert len(install['sha256'])==15
    sizes=[0,0]
    for name,h in install['sha256'].items():
        data=(folder/'original'/(name+'.raw')).read_bytes()
        assert digest(data)==h,name
        assert data[:8]==b'**TI83F*' and word(data[-2:])==sum(data[55:-2])&65535
        assert data[60:68].rstrip(b'\0').decode()==Path(name).stem
        assert word(data[70:72])==len(data)-74
        archive=0 if name.split('.')[0] in ('NVSLOTS','NVMATH','NOVACAS') else 1
        assert data[69]==128*archive
        sizes[archive]+=len(data)-74
    assert sizes==[13044,121252] and sum(sizes)==134296
    return install
def main():
    start=bundle()
    verified=set()
    prev=digest(ORIGINAL)
    for name,rows,_ in allruns():
        before=load(name+'-before.json')
        after=load(name+'-done.json')
        assert prev==before['slot']==digest(rows[0]['slots'])
        prev=digest(rows[-1]['slots'])
        assert after['slot']==prev
        assert before['flash']==after['flash']==start['flash']
        assert before['ram']==start['ram']
        assert abs(before['ram']-after['ram'])<=50 and after['ram']>=8188+500
        start=after
        assert len(rows)=={'A':39,'B':54,'C':59}[name]
        records=load(name+'-keys.json')
        assert len(rows)==len(records)
        for r,a in zip(rows,records):
            filename='%s%02d-%s.bin'%(name,r['i'],r['label'])
            lcd=(folder/filename).read_bytes()
            assert a==publicrow(r),filename
            assert len(lcd)==768 and lcd==r['screen'] and digest(lcd)==a['sha256'],filename
            verified.add(filename)
        print(name,len(rows),'measured screens matched. RAM',before['ram'],'->',after['ram'],'archive',after['flash'])
    assert prev==digest(ORIGINAL)
    assert len(verified)==152 and verified=={f.name for f in folder.glob('*.bin')}
    print('15 package hashes and',768*len(verified),'measured display bytes checked')
def archived():
    """Use a separate process for the old executable, labels and directory."""
    import subprocess,sys,tempfile,shutil
    with tempfile.TemporaryDirectory(prefix='nova90-') as name:
        dest=Path(name)
        (dest/'build').mkdir()
        (dest/'tests').mkdir()
        (dest/'hardware').mkdir()
        (dest/'hardware/v9').symlink_to(folder,target_is_directory=True)
        (dest/'src').symlink_to(ROOT/'src',target_is_directory=True)
        for f in (folder/'original').glob('*.raw'):
            out=dest/('build' if f.stem in ('NOVACAS.lab','archives.txt') else '')/f.stem
            shutil.copyfile(f,out)
        for file in ('readback90','machine','ui','interaction','guides','liveplan90','nova9_ui'):
            shutil.copyfile(ROOT/'tests'/(file+'.py'),dest/'tests'/(file+'.py'))
        subprocess.run([sys.executable,'tests/readback90.py','--original'],cwd=dest,check=True)
    changed=set()
    for n,rows,_ in allruns():
        old=load(n+'-keys.json')
        assert len(rows)==len(old)
        for r,s in zip(rows,old):
            now=publicrow(r)
            if now!=s:
                tag=n+str(r['i']).zfill(2)
                assert now==dict(s,sha256=now['sha256']),tag
                changed.add(tag)
    menus={'A03','A06','A15','A19','A20','A21','A26','A27','A28','B02','B03','B04','B08',
           'B09','B10','B14','B18','B19','B23','B36','C02','C23','C41'}
    assert changed==menus|{'A07','C37','C38'},changed
    print('Replayed 152 inputs and results. Only 23 menus and 3 notation views changed from 9.0.')
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--original']:main()
    else:archived()
