// Run the shipped page, including the modal's event handlers, in a local VM.
// Capture what it tells a reader to press. No access to emulated internals.
const {readFileSync:read}=require('node:fs');
const vm=require('node:vm'),assert=require('node:assert/strict');
const sha=bytes=>require('node:crypto').createHash('sha256').update(bytes).digest('hex');
const html=read('NovaCAS.html','utf8'),nodes={};
const main=Buffer.alloc(768),guide=Buffer.alloc(768);
function context(target,scale){
    return {fillRect(left,top,w){
        if(w===96*scale){target.fill(0);return;}
        const x=left/scale,y=top/scale;
        target[12*y+(x>>3)]|=128>>(x&7);
    }};
}
function element(id){
    return {dataset:{},children:[],on:{},attrs:{},value:'',textContent:'',open:false,selectionStart:0,selectionEnd:0,
        getContext(){return id==='lessonLCD'?context(guide,1):context(main,5)},
        setAttribute(name,v){this.attrs[name]=v},removeAttribute(name){delete this.attrs[name]},
        replaceChildren(){this.children=[]},append(...children){this.children.push(...children)},
        addEventListener(k,f){this.on[k]=f},focus(){},blur(){},select(){},
        setSelectionRange(a,b){this.selectionStart=a;this.selectionEnd=b},
        showModal(){this.open=true},close(){this.open=false;this.on.close?.()},
        getBoundingClientRect(){return {top:0,bottom:0}}
    };
}
const $=id=>nodes[id]??=element(id),document={...element(),getElementById:$,createElement:()=>element(),querySelectorAll:()=>[]};
const sandbox=vm.createContext({document,atob,console});
vm.runInContext(html.split('<script>')[1].split('</script>')[0],sandbox,{timeout:8000});
function click(id){assert(!$(id).disabled,id);$(id).on.click()}
const draft=(raw)=>{$('formula').value=raw;$('formula').setSelectionRange(0,raw.length);$('formula').on.input()};
const inputs=[],frames=JSON.parse(read('hardware/v8/manifest.json')).frames,measurements=new Set();
function archived(row){
    const b=read('hardware/v8/'+row.name+'.bin');
    assert.equal(sha(b),row.sha256);
    return require('./legacy9.cjs')(b);
}
function collect(raw,{fast=false,action='',drafting=true,measure=null,justType=false}={}){
    if(drafting)draft(raw);
    const current=()=>[$('formula').value,$('formula').selectionStart,$('formula').selectionEnd,$('subtitle').textContent,
        $('note').textContent,sha(main),$('runs').children.length];
    const before=current();
    click('teach');assert($('keyGuide').open,[raw,$('warn').textContent]);
    if(action&&action!==$('lessonAction').value){
        assert(!$('lessonAction').disabled);$('lessonAction').value=action;$('lessonAction').on.change();
    }
    if(fast){
        assert.equal($('lessonAlternate').hidden,false,raw);
        click('lessonAlternate');
    }
    const expr=$('lessonFormula').textContent;
    const steps=$('lessonList').children;
    assert.equal(steps.length,Number($('lessonRange').max));
    const keys=[],hashes=[];
    for(let i=0;i<steps.length-(justType?1:0);i++){
        if(i)click('lessonNext');
        const step=steps[i];
        assert.equal($('lessonRange').value,String(i+1));
        assert.equal(step.attrs['aria-current'],'step');
        assert.equal(step.textContent,$('lessonCaps').children.map(k=>k.textContent).join(' '));
        assert($('lessonHint').textContent,raw);
        assert.notEqual($('lessonFrame').textContent,'Stopped',[raw,$('lessonFollowing').textContent]);
        assert(!Object.hasOwn($('keyGuide').attrs,'aria-busy'));
        keys.push(step.textContent);hashes.push(sha(guide));
    }
    assert.equal(keys[0],fast&&keys[0]==='ZOOM'?'ZOOM':'CLEAR');
    if(measure!==null){
        const frame=frames[measure];
        assert.equal(hashes.at(-1),sha(archived(frame)),[raw,measure,keys]);
        assert.deepEqual(guide,archived(frame));
        measurements.add(measure);
        if(measure===75){
            assert.equal($('lessonScroll').hidden,false);
            for(const [j,id] of ['LineDown','LineUp','PageDown','PageUp'].entries()){
                click('lesson'+id);
                assert.equal(sha(guide),sha(archived(frames[76+j])));
                assert.deepEqual(guide,archived(frames[76+j]));
                measurements.add(76+j);
            }
            assert.equal($('lessonLines').textContent,'Lines 1–8 of 11');
        }
    }
    const last=hashes.length-1;
    if(last>=2){
        click('lessonPrev');assert.equal(sha(guide),hashes[last-1]);
        $('lessonRange').value='1';$('lessonRange').on.input();assert.equal(sha(guide),hashes[0]);
        steps[last].on.click();assert.equal(sha(guide),hashes[last]);
        if(!justType){click('lessonNext');assert.equal(sha(guide),hashes[0])}
    }
    click('closeKeys');
    assert.deepEqual(current(),before,[raw,'primary machine changed']);
    inputs.push({expr,keys,hashes,justType});
    return keys;
}
for(const i of [4,8,12,16,20,24,28,32,38,41,56,60,64,75,82]){
    const {input,key}=frames[i],action=key==='window'?'deep':key;
    collect(i===38?'sin(x':i===56?'abs(2x+1)=3':input,{action,measure:i});
}
for(const row of read('src/tasks.txt','utf8').trim().split('\n').filter(s=>s[0]!=='#')){
    const [,action,,expr]=row.split('|');
    const seq=collect(expr,{fast:true});
    assert.equal(seq[0],'ZOOM');assert.equal(seq.at(-1),action);assert.equal(seq.length,4);
}
for(const row of read('src/guides.txt','utf8').trim().split('\n')){
    const seq=collect(row.split('|')[1].slice(9),{fast:true});
    assert(seq.includes('Y=')||seq.includes('ZOOM'));
}
for(let i=0;i<104;i++){
    click('guide');
    assert.equal($('commandList').children.length,104);
    $('commandList').children[i].on.click();
    const sample=$('sample').textContent;
    const route=$('keyRoute').textContent;
    click('insertSample');assert.equal($('formula').value,sample);
    const seq=collect(sample,{drafting:false});
    assert(route.includes(seq.at(-1)),[sample,route,seq.at(-1)]);
}
assert.deepEqual(collect('sin(x)=1/2'),['CLEAR','2nd 0','←','←','8','SIN','X,T,θ,n',')','PRGM','1','÷','2',')','ENTER']);
assert.deepEqual(collect('X²≤4'),['CLEAR','2nd 0','←','←','5','X,T,θ,n','x²','PRGM','4',')','ENTER']);
assert.deepEqual(collect('x^20'),['CLEAR','X,T,θ,n','^','2','0','ENTER']);
assert.deepEqual(collect('π+asin(x)'),['CLEAR','2nd ^','+','2nd SIN','X,T,θ,n',')','ENTER']);
collect('SIN(COS(X',{action:'scan'});
assert.deepEqual(collect('100!'),['CLEAR','1','0','0','STO→','ENTER']);
collect('X+'.repeat(34)+'X');
collect('2.5×√(X)−INV(X)+LN(X)');
collect('::EXP(-X^2):-∞:∞');
for(const raw of ['DEF(F:1/COS(X))','SHOW(F)','DEL(F)','DEF(H:INT(SIN(T)/T:T:0:X))','LIM(F(X):PI/4)','INT(1/(B^2+Z^2*U^2):U)','SUM(X^2:1:N)','DER(INT(X^2*SIN(X)))','WITH(SIMP(LN(X*Y)-LN(X)):X:Y)','AT(H(X):2)','GT(B:0)'])collect(raw);
for(const raw of ['x<1<2','Q','X'.repeat(70),'','?','SQRT(X)=1)']){
    draft(raw);click('teach');assert(!$('keyGuide').open);
    assert($('warn').textContent);assert.equal($('formula').value,raw);
}
const funcs=['SIN','ASIN','ACOS','TAN','ATAN','ABS','COS','EXP','SQRT','INV','LN','ERF','FRESNELS','SIGN','CONJ','IM','W'];
for(let i=0;i<96;i++){
    const e=(i*17+33)%19-8,fn=funcs[i%funcs.length],g=funcs[(i*7+2)%funcs.length];
    const src=fn+'('+g+'(X^'+(i%6+1)+')+'+(i%9+1)+'Y)'+['=','≠','≤','>','<','>='][i%6]+e;
    collect(src,{justType:true});
}
// Closing a guide must preserve real underlying memory, not only painted text.
$('undo').on.click();
assert.equal($('formula').value,'(X-1)(X+2)');
$('keys').children.find(b=>b.dataset.key==='del').on.click();
assert.equal($('formula').value,'(X-1)(X+2');
assert.equal(measurements.size,19);
const start=hash=>{
    for(const k in nodes)delete nodes[k];
    vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document,atob,console,location:{hash}},{timeout:8000});
};
for(const hash of ['#try/first/4','#try/integrate/0','#try/roots/1/other','#try/unknown/1','#try/constructor/1','#try/X^99/1']){
    start(hash);
    assert.equal($('practiceBack').attrs.href,undefined);
    assert.equal($('formula').value,'(X-1)(X+2)');
}
if(process.argv.includes('--verify-exercises')){
    const runs=JSON.parse(read('build/compare90.json','utf8'));
    const examples=JSON.parse(read('preview/exercises.json','utf8'));
    const tested=new Set();
    for(const k of Object.keys(examples)){
        const r=runs[k];
        start('#example/'+k);
        assert.equal($('practiceBack').attrs.href,'?');
        assert.equal($('formula').value,r.evaluated,k+' '+$('warn').textContent);
        assert.deepEqual(main,Buffer.from(r.shots[0][1],'base64'),k);
        tested.add(k);
    }
    assert.equal(tested.size,115);
    const problems=JSON.parse(read('preview/integrals.json','utf8'));
    assert.equal(problems.length,17);
    for(const [i,item] of problems.entries()){
        start('#example/'+item.id);
        assert.equal($('formula').value,item.input,item.id+' '+$('warn').textContent);
        const file='hardware/v96/case-'+String(i+1).padStart(2,'0')+'-0.bin';
        assert.deepEqual(main,read(file),item.id+' differed from its TI-84 Plus screen');
    }
    console.log('All 17 integration examples matched the first result screen from the calculator.');
    for(const hash of ['#example/__proto__','#example/constructor','#example/DEF(F:1)','#watch/A39','#watch/B-1','#watch/D00']){
        start(hash);assert.equal($('practiceBack').attrs.href,undefined);
    }
    const liveCases=JSON.parse(read('preview/chapters.json','utf8'));
    const expected=['A01-onekey','A09-bounds','A17-derive','A32-called',null,'B16-chain','B21-forgot','B29-branches','B51-solved','C14-quad','C36-gauss','C57-trig'];
    for(const [j,[k,i,expr]] of liveCases.entries()){
        const tag=k+String(i).padStart(2,'0');
        start('#watch/'+tag);
        assert.equal($('practiceBack').attrs.href,'?');
        assert.equal($('formula').value,expr);
        if(expected[j])assert.deepEqual(main,read('hardware/v9/'+expected[j]+'.bin'),tag);
    }
    const topics=JSON.parse(read('preview/session91.json','utf8')).topics;
    const physical=JSON.parse(read('hardware/v91/D-keys.json','utf8'));
    assert.equal(physical.length,111);
    for(const [i,,,expr,at] of topics){
        const tag='D'+String(i).padStart(3,'0'),f=physical[at];
        start('#watch/'+tag);
        assert.equal($('practiceBack').attrs.href,'?');
        assert.equal($('formula').value,expr,tag+' '+$('warn').textContent);
        if(at===83){
            // The 9.1 playback remains byte-accurate. 9.2 gives the
            // same numeric value and a different antiderivative layout.
            assert.deepEqual(main,read('hardware/v92/E150-root.bin'),tag);
        }else assert.deepEqual(main,read('hardware/v91/D'+String(at).padStart(3,'0')+'-'+f.label+'.bin'),tag);
    }
    const latest=JSON.parse(read('preview/session92.json','utf8')).topics;
    const measured=JSON.parse(read('hardware/v92/E-keys.json','utf8'));
    assert.equal(latest.length,13);assert.equal(measured.length,171);
    for(const [i,,,expr,at] of latest){
        const tag='E'+String(i).padStart(3,'0'),f=measured[at];
        start('#watch/'+tag);
        assert.equal($('practiceBack').attrs.href,'?');
        assert.equal($('formula').value,expr,tag+' '+$('warn').textContent);
        assert.deepEqual(main,read('hardware/v92/E'+String(at).padStart(3,'0')+'-'+f.label+'.bin'),tag);
    }
    const ftopics=JSON.parse(read('preview/session93.json','utf8')).topics;
    const fkeys=JSON.parse(read('hardware/v93/F-keys.json','utf8'));
    assert.equal(ftopics.length,9);assert.equal(fkeys.length,169);
    for(const [i,,,expr,at] of ftopics){
        const tag='F'+String(i).padStart(3,'0'),f=fkeys[at];
        start('#watch/'+tag);
        assert.equal($('practiceBack').attrs.href,'?');
        assert.equal($('formula').value,expr,tag+' '+$('warn').textContent);
        assert.deepEqual(main,read('hardware/v93/F'+String(at).padStart(3,'0')+'-'+f.label+'.bin'),tag);
    }
    const gtopics=JSON.parse(read('preview/session94.json','utf8')).topics;
    const gkeys=JSON.parse(read('hardware/v94/G-keys.json','utf8'));
    assert.equal(gtopics.length,9);assert.equal(gkeys.length,195);
    for(const [i,,,expr,at] of gtopics){
        const tag='G'+String(i).padStart(3,'0'),f=gkeys[at];
        start('#watch/'+tag);
        assert.equal($('practiceBack').attrs.href,'?');
        assert.equal($('formula').value,expr,tag+' '+$('warn').textContent);
        assert.deepEqual(main,read('hardware/v94/G'+String(at).padStart(3,'0')+'-'+f.label+'.bin'),tag);
    }
    console.log('Recomputed 115 comparison paths and 50 replay links. 49 results matched a measured screen.');
}
const counts=[inputs.length,inputs.reduce((n,s)=>n+s.keys.length,0),measurements.size];
if(process.argv.includes('--export'))process.stdout.write(JSON.stringify(inputs));
else console.log('Key guide plans, visible steps and physical result comparisons:',...counts);
