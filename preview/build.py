from pathlib import Path
import html,json,base64,re,sys,subprocess,os
folder=Path(__file__).resolve().parent
root=folder.parent
modules=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else folder/'node_modules'
symbols={k:int(v,16) for k,v in re.findall(r'^(\w+) = \$([0-9A-F]+)',(root/'build/NOVACAS.lab').read_text(),re.M)}
keep='BASE ENTRYPARK WAITKEY OSWAIT MSGSTOPPED INPUT FIRSTERR EDITING HELPOPEN LINES SCROLL CURSOR EDITGUIDE RESULT SPECIAL MATHSLOT FULLSLOT QFENCE'.split()
def data(name):return base64.b64encode((root/name).read_bytes()[72:-2]).decode()
src=(folder/'console.js').read_text().replace('__Z80__',data('NOVACAS.8xp')).replace('__MOD__',data('NVMATH.8xv')).replace('__FLASH__',json.dumps({name:data(name+'.8xv') for name in (root/'build/archives.txt').read_text().split()})).replace('__LAB__',str({k:symbols[k] for k in keep}))
palette=[line.split('|') for line in (root/'src/commands9.txt').read_text().splitlines() if line and line[0]!='#']
assert len(palette)==54
src=src.replace('__PAL9__',json.dumps(palette)).replace('__SLOTS__',data('NVSLOTS.8xv'))
ops=re.findall(r'"([A-Z]+\()"',(root/'src/opnames.inc').read_text())
functions=re.findall(r'"([A-Z0-9]+\(?)"',(root/'src/xnames.inc').read_text())
guides=[line.split('|') for line in (root/'src/guides.txt').read_text().splitlines()]
assert len(ops)==len(guides) and len(functions)==26
src=src.replace('__TOKENS__',json.dumps(functions)).replace('__OPS__',json.dumps(ops)).replace('__GUIDES__',json.dumps(guides))
worksheets=[]
for block in (root/'src/tasks.txt').read_text().split('#')[1:]:
    header,*rows=block.splitlines()
    page=int(header.split('|')[0])
    assert page in (10,11) and len(rows)==9
    for index,row in enumerate(rows,1):
        title,button,_,example=row.split('|')
        worksheets.append([example,'right' if page==10 else 'left',str(index),
                           {'ENTER':'enter','WINDOW':'deep','STAT':'stat','TRACE':'trace'}[button]])
assert len(worksheets)==18
src+='\n'+(folder/'controller.js').read_text()+'\n'+(folder/'commands.js').read_text()
src+='\n'+(folder/'keyguide.js').read_text().replace('__WORKSHEETS__',json.dumps(worksheets))
# Bundle an allowlist of editable exercises, never the recorded displays.
index=json.loads((folder/'exercises.json').read_text())
lessons={'example/'+key:value for key,value in index.items()}
assert len(lessons)==len(index)==115
starts=json.loads((folder/'chapters.json').read_text())
for name,count in zip('ABC',[39,54,59]):
    for i in range(count):
        _,_,expr,prep=max(r for r in starts if r[0]==name and r[1]<=i)
        tag=name+str(i).zfill(2)
        lessons['watch/'+tag]=[expr,'enter',prep]
recent=json.loads((folder/'session91.json').read_text())['topics']
for i in range(111):
    _,_,_,expr,_=max(t for t in recent if t[0]<=i)
    tag='D'+str(i).zfill(3)
    lessons['watch/'+tag]=[expr,'enter','']
topics=json.loads((folder/'session92.json').read_text())['topics']
for i in range(171):
    _,_,_,expr,_,prep=max(t for t in topics if t[0]<=i)
    tag='E'+str(i).zfill(3)
    lessons['watch/'+tag]=[expr,'enter',prep]
topics=json.loads((folder/'session93.json').read_text())['topics']
for i in range(169):
    _,_,_,expr,_=max(t for t in topics if t[0]<=i)
    tag='F'+str(i).zfill(3)
    lessons['watch/'+tag]=[expr,'enter','']
topics=json.loads((folder/'session94.json').read_text())['topics']
for i in range(195):
    _,_,_,expr,_=max(t for t in topics if t[0]<=i)
    tag='G'+str(i).zfill(3)
    lessons['watch/'+tag]=[expr,'enter','']
assert len(lessons)==913
integrals=json.loads((folder/'integrals.json').read_text())
buttons=[]
for example in integrals:
    slug='example/'+example['id']
    assert slug not in lessons
    expr=example['input']
    lessons[slug]=[expr,'enter','']
    buttons.append(f'<button data-formula="{html.escape(expr)}">{html.escape(example["title"])}</button>')
assert all(re.fullmatch('[A-Z0-9.():+!*/^-]{1,69}',q[0]) for q in lessons.values())
src=src.replace('__EXERCISES__',json.dumps(lessons,separators=(',',':')))
result=subprocess.run([str(modules/'.bin/esbuild'),'--bundle','--minify','--format=iife'],input=src,text=True,env={**os.environ,'NODE_PATH':str(modules)},capture_output=True,check=True)
license_text=(modules/'z80-emulator/LICENSE').read_text()
assert license_text==(modules/'z80-base/LICENSE').read_text()
js='/*! z80-emulator 2.3.0 and z80-base 2.0.1\n'+license_text+'*/\n'+result.stdout
assert '</script' not in js
(root/'NovaCAS.html').write_text((folder/'template.html').read_text().replace('__INTEGRAL_BUTTONS__','\n'.join(buttons)).replace('__SCRIPT__',js))
