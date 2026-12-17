// Optional headless layout/interaction test of the offline key-guide dialog.
// Its body also runs as an isolated WebKit page test on macOS.
async function exerciseGuide({expected,width}){
    const $=id=>document.getElementById(id),click=id=>$(id).click();
    const field=$('formula'),modal=$('keyGuide');
    const ok=(condition,label)=>{if(!condition)throw Error(label+' / '+width)};
    const key=(name)=>modal.dispatchEvent(new KeyboardEvent('keydown',{key:name,bubbles:true,cancelable:true}));
    const focusStep=i=>{$('lessonRange').value=String(i);$('lessonRange').dispatchEvent(new Event('input'))};
    const update=raw=>{field.value=raw;field.setSelectionRange(1,3);field.dispatchEvent(new Event('input',{bubbles:true}))};
    const delay=ms=>new Promise(yes=>setTimeout(yes,ms));
    const idle=async ()=>{
        const start=performance.now();
        while(modal.hasAttribute('aria-busy')&&performance.now()-start<15000)await delay(12);
        ok(!modal.hasAttribute('aria-busy'),'preview timeout');
        ok($('lessonFrame').textContent!=='Stopped',$('lessonFollowing').textContent);
    };
    const open=raw=>{update(raw);click('teach');ok(modal.open,'open');};
    const main=()=>[field.value,field.selectionStart,field.selectionEnd,$('lcd').toDataURL(),$('subtitle').textContent,$('runs').children.length].join(' ');
    const bytes=()=>{
        const pixels=$('lessonLCD').getContext('2d').getImageData(0,0,96,64).data;
        let result='';
        for(let i=0;i<6144;i+=8){
            let n=0;
            for(let j=0;j<8;j++)n=n*2+Number(pixels[(i+j)*4]<140);
            result+=String.fromCharCode(n);
        }
        return btoa(result);
    };
    let checks=0;
    const fits=label=>{
        for(const node of [modal,$('lessonText'),$('lessonList'),$('workspace'),document.documentElement]){
            if(node.clientWidth)ok(node.scrollWidth<=node.clientWidth+1,label+' overflows '+node.id+' '+node.scrollWidth+' > '+node.clientWidth);
        }
        const b=$('lessonNext').getBoundingClientRect();
        ok(b.bottom<=innerHeight+1&&b.left>0&&b.right<=innerWidth,label+' next button offscreen');
        checks++;
    };
    open('abs(2x+1)=3');
    ok($('lessonAction').disabled&&$('lessonFormula').textContent==='EQ(ABS(2X+1):3)','equation');
    const saved=main();
    ok(+$('lessonRange').max===16,'expected exact route');
    for(let i=1;i<=16;i++){
        focusStep(i);await idle();
        fits('EQ '+i);
        if(i===2)ok($('lessonCaps').textContent==='2nd0','combination');
        if(i===4)ok($('lessonHint').textContent.includes('page 4'),'algebra page');
        if(i===9)ok($('lessonCaps').textContent==='X,T,θ,n','variable');
    }
    ok(bytes()===expected[56],'equation LCD');
    key('Home');await idle();ok($('lessonRange').value==='1','home');
    key('ArrowRight');ok($('lessonRange').value==='2','next');
    key('ArrowLeft');ok($('lessonRange').value==='1','back');
    $('lessonPath').open=true;
    $('lessonList').children[12].click();
    ok($('lessonCaps').textContent==='PRGM','colon');
    fits('expanded keys');click('closeKeys');ok(main()===saved,'draft preserved');
    open('2:1:1:2');
    ok($('lessonAction').value==='deep','matrix operation');
    click('lessonAlternate');
    ok(+$('lessonRange').max===4,'worksheet');
    key('End');await idle();fits('matrix');
    ok(bytes()===expected[16],'matrix');
    $('lessonAction').value='enter';$('lessonAction').dispatchEvent(new Event('change'));
    ok($('lessonAlternate').hidden,'no wrong shortcut');
    key('End');await idle();ok(bytes()!==expected[16],'different operation');
    click('closeKeys');
    open('SIN(COS(X');
    key('End');await idle();
    ok($('lessonFollowing').textContent.includes('2 closing parentheses'),'automatic completion '+$('lessonFollowing').textContent+' '+$('lessonLines').textContent+' '+$('lessonLCD').getAttribute('aria-label'));
    click('closeKeys');
    open('449!');
    const preserved=main();
    key('End');click('closeKeys');
    ok(main()===preserved,'discard pending isolated CPU');
    open('X+'.repeat(34)+'X');
    key('End');key('Home');await idle();
    ok($('lessonRange').value==='1','interrupt long jump');
    key('End');await idle();fits('69 characters');
    ok($('lessonRange').value==='71','long input');
    click('closeKeys');
    open('X^8*EXP(X)*COS(X)');
    key('End');await idle();
    ok(bytes()===expected[75],'long result');
    key('ArrowDown');ok(bytes()===expected[76],'line down');
    key('ArrowUp');ok(bytes()===expected[77],'line up');
    click('lessonPageDown');ok(bytes()===expected[78],'last page');
    ok($('lessonPageDown').disabled&&$('lessonLines').textContent.includes('4–11'),'footer');
    fits('last page');
    click('lessonPageUp');ok(bytes()===expected[79],'first page');
    click('lessonLast');ok(bytes()===expected[78]&&$('lessonLast').disabled,'2nd right to bottom');
    click('lessonFirst');ok(bytes()===expected[79]&&$('lessonFirst').disabled,'2nd left to top');
    click('lessonPrev');ok($('lessonScroll').hidden,'hide scroll on edit step');
    click('lessonNext');ok(bytes()===expected[75],'cached result');
    await delay(25);
    ok(bytes()===expected[75],'discarded job stayed discarded');
    click('closeKeys');
    update('x<3<4');click('teach');
    ok(!modal.open&&$('warn').textContent.includes('Compare one pair'),'reject invalid draft');
    // Check the full page again after modal focus restoration. Leave the
    // long result on screen to inspect the mobile view in the test runner.
    open('X^8*EXP(X)*COS(X)');key('End');await idle();
    click('lessonPageDown');fits('last page reopened');
    return {width,checks};
}
function options(width){
    const fs=require('node:fs'),root='hardware/v8/',frames=JSON.parse(fs.readFileSync(root+'manifest.json')).frames;
    const expected={};
    for(const n of [16,56,75,76,77,78,79])expected[n]=require('./legacy9.cjs')(fs.readFileSync(root+frames[n].name+'.bin')).toString('base64');
    return {width,expected};
}
module.exports={exerciseGuide,options};
if(require.main===module)(async()=>{
    const browser=await require('playwright-core').chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--no-first-run']});
    const path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
    try{
        for(const [width,height] of [[1340,880],[390,844],[320,640],[740,940],[960,720]]){
            const page=await browser.newPage({viewport:{width,height},offline:true}),errors=[];
            page.on('pageerror',e=>errors.push(String(e)));
            page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
            await page.goto(pathToFileURL(path.resolve('NovaCAS.html')).href);
            console.log(await page.evaluate(exerciseGuide,options(width)));
            await page.keyboard.press('Escape');
            assert(!await page.locator('#keyGuide').isVisible());
            assert.equal(await page.locator('#formula').inputValue(),'X^8*EXP(X)*COS(X)');
            assert.deepEqual(errors,[]);
            await page.close();
        }
    }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
