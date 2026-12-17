// Optional end-to-end offline browser session. Requires Playwright Core
// and a local Chrome installation. No device, TI files or network access.
const {chromium}=require('playwright-core');
const path=require('node:path'),{pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--no-first-run']});
try{
for(const [w,h] of [[1340,880],[390,844],[320,640],[740,940]]){
const page=await browser.newPage({viewport:{width:w,height:h},offline:true});
page.setDefaultTimeout(3800);
const errors=[];
page.on('pageerror',e=>errors.push(String(e)));
page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
await page.goto(pathToFileURL(path.resolve('NovaCAS.html')).href);
let loc=s=>page.locator(s),field=loc('#formula'),key=k=>loc('#keys button[data-key="'+k+'"]').click();
const ready=()=>loc('#workspace[aria-busy]').waitFor({state:'detached'});
const values=async()=>{await ready();return loc('dd').allTextContents()},expr=async()=>{await ready();return field.inputValue()};
const snap=async n=>process.env.NOVA_SHOTS&&page.screenshot({path:path.join(process.env.NOVA_SHOTS,n+'-'+w+'.png'),fullPage:false});
try{
 await loc('#guide').click();
 await snap('guide');
 const howMany=await loc('#commandList button').count();
 console.log(w,howMany);
 const failures=[];
 if(w===1340)for(let i=0;i<howMany;i++){
    if(!await loc('#commands').isVisible())await loc('#guide').click();
    await loc('#commandList button').nth(i).click();
    const name=await loc('#itemName').innerText(),s=await loc('#sample').textContent(),msg=await loc('#validation').textContent();
    if(msg||await loc('#runCommand').isDisabled()){failures.push([i,name,s,msg]);continue;}
    await loc('#runCommand').click();
    await ready();const warn=await loc('#warn').textContent();
    if(warn||await expr()!==s||!await loc('dd').count()||await loc('#commands').isVisible())failures.push([i,name,s,warn,(await loc('#note').textContent()).slice(0,60)]);
 }
 assert.deepEqual(failures,[]);
 if(!await loc('#commands').isVisible())await loc('#guide').click();
 await loc('#findCommand').fill('Matrix');
 await loc('#commandList button').nth(1).click();
 await snap('matrix');
 await loc('#findCommand').fill('GB');
 await snap('gb');
 await loc('#insertSample').click();
 assert.equal(await expr(),'GB(X^2-Y:X^3-A)');
 await key('enter');assert.deepEqual(await values(),['X^2-Y','XY-A','XA-Y^2','Y^3-A^2']);
 await loc('#results .reuse').nth(3).click();
 assert.equal(await expr(),'Y^3-A^2');
 await field.fill('X^2+2');
 await field.press('ArrowLeft');
 await key('del');
 assert.equal(await expr(),'X^22');
 assert.equal(await loc('#echoText').textContent(),'X^22');
 await key('+');
 assert.equal(await expr(),'X^2+2');
 await field.fill('X+1');
 await field.selectText();
 await key('SIN(');
 assert.equal(await expr(),'SIN(X+1)');
 assert(await loc('#echo').isVisible());
 await key('enter');
 assert.equal((await values())[0],'SIN(X+1)');
 assert(await loc('#echo').isHidden());
 await field.fill('sin(cos(x');await field.press('Enter');
 assert.equal(await expr(),'SIN(COS(X))');
 assert.match(await loc('#note').textContent(),/Added 2/);
 await loc('#undo').click();assert.equal(await expr(),'SIN(COS(X');
 await field.fill('x² ≤ 4');
 assert.match(await loc('#lcdInfo').textContent(),/Device command LE/);
 await field.press('Enter');assert.deepEqual(await values(),['[-2,2]']);
 await field.fill('sin(x)=1/2');await field.press('Enter');assert.match((await values())[1],/ASIN/);
 await field.fill('1<x<2');await field.press('Enter');
 assert.match(await loc('#warn').textContent(),/Compare one pair/);
 await field.fill('x+');
 await key('catalog');await key('left');await key('7');
 assert.equal(await expr(),'x+DIFF(');
 await key('del');assert.equal(await expr(),'x+DIFF');
 await key('clear');assert.equal(await expr(),'');
 await loc('#undo').click();assert.equal(await expr(),'x+DIFF');
 await loc('#undo').click();assert.equal(await expr(),'');
 await field.fill('SIN（π÷2）');await field.press('Enter');assert.equal((await values())[0],'1');
 await field.fill('x+bad');await field.press('Enter');
 assert.equal(await expr(),'x+bad');
 assert(await loc('#warn').isVisible());
 await field.press('Escape');
 assert.equal(await expr(),'SIN(PI/2)');
 await field.fill('X'.repeat(70));await field.press('Enter');assert((await loc('#warn').textContent()).includes('69'));
 await field.fill('X^3+1');
 await field.press('Control+k');
 await loc('#findCommand').fill('DIFF');
 await loc('#fromEdit').click();
 await loc('#fields input').nth(1).fill('2');
 await loc('#fields input').nth(2).fill('3');
 await loc('#runCommand').click();
 assert.equal(await expr(),'DIFF(X^3+1:2:3)');
 assert.equal((await values())[0],'18');
 await loc('#history summary').click();assert(await loc('#runs button').count()<=12);
 await loc('#forget').click();assert(!await loc('#history').isVisible());
 await field.fill('x+0.5');await key('help');await key('left');await key('0');
 assert.equal(await expr(),'x+0.5');
 await key('help');await key('right');await key('3');
 assert.equal(await expr(),'SIN(X)/X:0');
 assert.match(await loc('#note').textContent(),/STAT/);
 await key('del');assert.equal(await expr(),'SIN(X)/X:');
 await key('demo');assert.equal(await expr(),'SIN(X)/X:0');
 await key('stat');assert((await values()).includes('1'));
 await loc('#undo').click();assert.equal(await expr(),'x+0.5');
 await loc('#undo').click();
 await key('help');await key('left');await key('6');
 assert.match(await loc('#note').textContent(),/WINDOW/);
 await key('deep');assert((await values()).some(v=>v.includes('1,3')));
 await loc('#examples summary').click();
 await loc('#exampleQuery').fill('limit');
 assert(await loc('#examples button:visible').count()>0);
 await loc('#exampleQuery').fill('ZQXW');
 assert(await loc('#noExample').isVisible());
 await field.fill('x+0.5');await key('help');await key('left');await key('0');
 assert.equal(await expr(),'x+0.5');
 await key('help');await key('right');await key('3');
 assert.equal(await expr(),'SIN(X)/X:0');
 assert.match(await loc('#note').textContent(),/STAT/);
 await key('del');assert.equal(await expr(),'SIN(X)/X:');
 await key('demo');assert.equal(await expr(),'SIN(X)/X:0');
 await key('stat');assert((await values()).includes('1'));
 await loc('#undo').click();assert.equal(await expr(),'x+0.5');
 await loc('#undo').click();
 await key('help');await key('left');await key('6');
 assert.match(await loc('#note').textContent(),/WINDOW/);
 await key('deep');assert((await values()).some(v=>v.includes('1,3')));
 await loc('#examples summary').click();
 for (const [s,answer] of [['AT((-8)^X:X:2/3)','4'],['AT(DER(X*ABS(X)):X:0)','0'],['X^0-1','X≠0']]) {
    await loc('[data-formula="'+s+'"]').click();
    assert.equal(await expr(),s);
    const rows=await values();
    assert(rows.includes(answer),[s,rows]);
    if(s==='X^0-1')await snap('domain');
 }
 await field.fill('x+0.5');await snap('draft');
 assert.equal(await page.evaluate(()=>document.body.scrollWidth),w);
 const {checkEnds}=require('./ends-web.cjs');
 await page.reload();
 await page.evaluate(checkEnds,{width:w});
 assert.deepEqual(errors,[]);
 console.log('PASS',w);
}catch(e){
 console.error(e,errors);process.exitCode=1;
 await snap('error');
}
await page.close()
}
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
