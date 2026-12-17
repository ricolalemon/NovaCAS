"""Offline A/B bench. Measure the same Z80 code paths in each release.
Use the old packaged files independently, never load a precomputed result.
"""
from pathlib import Path
import json,statistics,subprocess,sys,tempfile,shutil
import machine as z

def measure(s):
    m=z.new('ANALYZE')
    assert len(s)<=z.L['MAXLEN']
    p=z.L['INPUT']
    m.memory[p:p+len(s)+1]=s.encode()+bytes(1)
    m.memory[z.L['LENGTH']]=len(s)
    m.ticks_to_stop=2_000_000_000
    for i in range(400000):
        m.run()
        if z.os_call(m):continue
        if m.pc==z.END:break
    else:raise RuntimeError(s)
    assert m.sp==0xff02 and m.iy==0x89f0
    assert m.memory[0x9d95:0x9d95+len(z.CODE)]==z.CODE
    return 2_000_000_000-m.ticks_to_stop,z.extract(m)

def suite():
    qs=(z.ROOT/'tests/bench94.txt').read_text().splitlines()
    assert len(qs)==len(set(qs))==457
    return {s:measure(s) for s in qs}

def main(baseline='v93'):
    with tempfile.TemporaryDirectory(prefix='nova-ab-') as tmp:
        path=Path(tmp)
        for k in ('build','tests'):(path/k).mkdir()
        for f in (z.ROOT/'hardware'/baseline/'original').glob('*.raw'):
            which='build' if f.stem in ('NOVACAS.lab','archives.txt') else ''
            shutil.copyfile(f,path/which/f.stem)
        for f in ('speed94.py','machine.py','bench94.txt'):
            shutil.copyfile(z.ROOT/'tests'/f,path/'tests'/f)
        proc=subprocess.Popen([sys.executable,'tests/speed94.py','--base'],cwd=tmp,stdout=subprocess.PIPE)
        try:
            b=suite()
            raw,_=proc.communicate(timeout=180)
            assert proc.returncode==0
            a=json.loads(raw)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    assert list(a)==list(b)
    changed={s:(a[s][1],b[s][1]) for s in a if a[s][1]!=b[s][1]}
    if baseline=='v941':
        assert not changed,changed
    else:
        assert changed=={'INT(KUM(1:2:X))':(['NO ANTIDERIVATIVE'],['I=-EIN(-X)+C'])},changed
    def report(label,keys):
        old=sum(a[s][0] for s in keys)
        new=sum(b[s][0] for s in keys)
        ratios=[b[s][0]/a[s][0] for s in keys]
        print(label,len(keys),'before',old,'after',new,'total ratio',round(new/old,5),
              'median ratio',round(statistics.median(ratios),5),'over 10% faster',sum(r<.9 for r in ratios),
              'over 10% slower',sum(r>1.1 for r in ratios))
    print('Changed rows',changed)
    keys=[s for s in a if s not in changed]
    report('unchanged',keys)
    report('holdout',[s for i,s in enumerate(a) if i%4==0 and s not in changed])
    report('INT',[s for s in keys if s.startswith('INT(')])
    for s in sorted(keys,key=lambda s:b[s][0]-a[s][0])[-6:]:
        print('regression by total T-states',s,a[s][0],b[s][0])
if __name__=='__main__':
    if sys.argv[1:]==['--base']:print(json.dumps(suite()))
    elif sys.argv[1:]==['--941']:main('v941')
    else:main()
