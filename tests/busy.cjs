// Optional offline Chrome test of real asynchronous submission and stopping.
// Dispatch the stop during the first event-loop yield to avoid click races
// on fast machines. No simulated code is patched or timed out by the test.
const {chromium}=require('playwright-core');
const path=require('node:path'),{pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--no-first-run']});
try{
for(const width of [1340,390,320]){
    const page=await browser.newPage({viewport:{width,height:830},offline:true});
    const errors=[];
    page.on('pageerror',e=>errors.push(String(e)));
    page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
    await page.goto(pathToFileURL(path.resolve('NovaCAS.html')).href);
    const loc=s=>page.locator(s),field=loc('#formula');
    const ready=()=>loc('#workspace[aria-busy]').waitFor({state:'detached',timeout:5500});
    const saved=await loc('#runs button').count();
    for(const cancel of ['Escape','button','clear']){
        const raw=cancel==='button'?' 2^3321 ':cancel==='Escape'?'449!':'ROOTS(X^5-X-1)';
        await field.fill(raw);
        const before=await page.evaluate(how=>{
            const $=s=>document.querySelector(s);
            $('#formula').setSelectionRange(1,3);
            $('#edit').requestSubmit();
            const info={
                busy:$('#workspace').getAttribute('aria-busy'),ro:$('#formula').readOnly,
                stop:$('#submit').textContent,msg:$('#subtitle').textContent,
                length:document.body.scrollWidth,lock:$('#guide').disabled,
                clear:$('[data-key=clear]').disabled,canedit:$('#echo').hidden
            };
            if(!info.busy)return info;
            // A writer arriving after calculation starts must not run.
            $('[data-key=del]').click();
            if(how==='button')$('#submit').click();
            else if(how==='clear')$('[data-key=clear]').click();
            else document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true,cancelable:true}));
            info.stopping=$('#subtitle').textContent;
            return info;
        },cancel);
        assert.deepEqual(before,{busy:'true',ro:true,stop:'Stop',msg:'Calculating…',length:width,lock:true,clear:false,canedit:true,stopping:'Stopping…'});
        await ready();
        assert.equal(await field.inputValue(),raw);
        assert.equal(await loc('#warn').textContent(),'Stopped. Your expression is still here.');
        assert.equal(await loc('#runs button').count(),saved);
        assert.deepEqual(await field.evaluate(f=>[f.readOnly,f.selectionStart,f.selectionEnd]),[false,1,3]);
        assert(await loc('#guide').isEnabled());
        await loc('[data-key=del]').click();
        assert.equal(await field.inputValue(),raw.slice(0,1)+raw.slice(3));
    }
    // MODE must stay live during a calculation. A request may also
    // arrive while CLEAR is still unwinding. Never finish as STOPPED.
    for(const clearFirst of [false,true]){
        await field.fill('449!');
        const timing=await page.evaluate(first=>{
            const $=s=>document.querySelector(s);
            $('#edit').requestSubmit();
            const ok=$('#workspace').getAttribute('aria-busy')==='true'&&!$('[data-key=mode]').disabled;
            if(first)$('[data-key=clear]').click();
            $('[data-key=mode]').click();
            return [ok,$('#subtitle').textContent];
        },clearFirst);
        assert.deepEqual(timing,[true,'Exiting NOVA…']);
        await ready();
        assert.equal(await loc('#subtitle').textContent(),'Exited');
        assert.equal(await loc('#runs button').count(),saved);
        assert.equal(await loc('#warn').textContent(),'');
        assert.equal(await loc('dd').count(),0);
        assert(await loc('[data-key=enter]').isEnabled());
        await loc('[data-key=enter]').click();
    }
    for(const seq of [['apps'],['apps','enter'],['help','right'],['catalog','left'],['enter','apps','down'],['enter','ans']]){
        await page.evaluate(keys=>{
            const send=k=>document.querySelector('[data-key='+k+']').click();
            for(const k of keys[0]==='enter'?['enter']:keys)send(k);
        },seq);
        await ready();
        if(seq[0]==='enter'){
            for(const k of seq.slice(1))await loc('[data-key='+k+']').click();
        }
        await loc('[data-key=mode]').click();
        assert.equal(await loc('#subtitle').textContent(),'Exited');
        await loc('[data-key=enter]').click();
    }
    const prev=await loc('#runs button').count();
    await field.fill('449!');
    await field.press('Enter');
    await ready();
    const ans=Array.from({length:449},(_,i)=>BigInt(i+1)).reduce((x,y)=>x*y,1n);
    assert.equal(await loc('dd').first().textContent(),ans.toString());
    assert.equal(await loc('#runs button').count(),prev+1);
    await field.fill('X^2-1');await field.press('Enter');await ready();
    assert.equal(await loc('dd').nth(2).textContent(),'2X');
    assert.equal(await loc('#submit').textContent(),'Analyze ↵');
    assert.deepEqual(errors,[]);
    console.log('PASS',width,'MODE during calculation, cancellation and subpages. Esc, CLEAR, selection, history, 449! and next calculation');
    await page.close();
}
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
