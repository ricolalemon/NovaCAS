// Compute a path from a formula, never the other way around. Every frame is
// produced by the same Z80 bytes as the main calculator, on separate RAM.
const worksheets=__WORKSHEETS__;
let guideSuggestion=null,lesson=null;
const popup=$('keyGuide');
const panelKeys={
    catalog:['2nd','0'],'ASIN(':['2nd','SIN'],'ACOS(':['2nd','COS'],'ATAN(':['2nd','TAN'],
    PI:['2nd','^'],INF:['2nd',','],X:['X,T,θ,n'],Y:[','],A:['VARS'],':':['PRGM'],'!':['STO→'],
    'SQRT(':['MATH'],'EXP(':['LOG'],'INV(':['x⁻¹'],square:['x²'],'*':['×'],'/':['÷'],'-':['−'],
    'SIN(':['SIN'],'COS(':['COS'],'TAN(':['TAN'],'LN(':['LN'],
    apps:['APPS'],left:['←'],right:['→'],help:['ZOOM'],demo:['Y='],deep:['WINDOW'],scan:['GRAPH']
};
const keyTips={
    X:'The X key is next to ALPHA.',Y:'Use the comma key for Y.',A:'VARS enters A in NOVA.',
    ':':'PRGM separates arguments with a colon.','!':'STO→ enters a factorial sign.',
    'SQRT(':'MATH inserts SQRT( including the opening parenthesis.','INV(':'The reciprocal key inserts INV(.',
    'EXP(':'LOG inserts EXP( for an exponential with base e.',square:'The square key inserts ^2.',
    '-':'Use the subtraction key on the right, including for negative numbers.',PI:'Press 2nd and then ^ for PI.',
    INF:'Press 2nd and then the comma for INF.',
    enter:'Press ENTER to calculate.',scan:'GRAPH runs the main analysis.',
    deep:'WINDOW expands, factors or shows matrix eigenvalues.',stat:'STAT shows a limit or series.',
    trace:'TRACE runs a numerical calculation. CLEAR stops it.',
    clear:'CLEAR removes the current expression.',
    help:'ZOOM opens help. Picking an example replaces your input.',
    demo:'Y= loads the built-in example. Check it against the target.'
};
function keyNames(k){
    return panelKeys[k]||[k.toUpperCase()];
}
function physicalPlan(parsed,action){
    const {s,tokens}=parsed;
    const step=(k,hint=keyTips[k])=>{
        if(!Object.hasOwn(keys,k))throw Error('No key found for '+k);
        return {k,caps:keyNames(k),hint};
    };
    const manual=[step('clear')];
    function insert(path,k){
        if(path.length===1){
            const name=path[0],prefix=keyNames(name).length>1?'Press 2nd, then '+keyNames(name)[1]+'.':'';
            const hint=keyTips[name]||prefix+(k.endsWith('(')?'Enter '+k+' with its opening parenthesis.':'Enter '+k+'.');
            manual.push(step(name,hint));
            return;
        }
        if(path[0]==='apps'){
            const page=(k==='KUM('||k==='EIN(')?4:Math.floor(palWords.indexOf(k)/9)+1;
            manual.push(step('apps','Press APPS. Turn to page '+page+'.'));
            for(const arrow of path.slice(1,-1))manual.push(step(arrow,'Use the arrows to find '+k+'.'));
            manual.push(step(path.at(-1),'Press '+keyNames(path.at(-1)).join(' ')+' to enter '+k+'.'));
            return;
        }
        const sheet=[3,4,6,7,8].findIndex(slot=>menuTokens[slot].includes(k))+1;
        const symbol=k.endsWith('(')?k.slice(0,-1):k;
        manual.push(step('catalog','Press 2nd, then 0. Find '+symbol+' on page '+sheet+'.'));
        let page=1;
        for(const arrow of path.slice(1,-1)){
            page=arrow==='left'?(page===1?5:page-1):(page===5?1:page+1);
            manual.push(step(arrow,'Go to page '+page+'. '+(page===sheet?'Look for '+symbol+'.':'Turn one more page.')));
        }
        if(sheet!==page)throw Error('Unexpected catalog page.');
        manual.push(step(path.at(-1),'Press '+path.at(-1)+' to select '+symbol+' and insert '+k+'.'));
    }
    for(let i=0;i<tokens.length;i++){
        const t=tokens[i];
        if(t==='^'&&tokens[i+1]==='2'&&!/^[0-9.]$/.test(tokens[i+2]||'')){
            insert(['square'],'^2');i++;
        }else insert(tokenKeys(t),t);
    }
    manual.push(step(action));
    // Shortcuts come from the exact task and command text packaged with the
    // calculator. A different coefficient must not be silently substituted.
    const task=worksheets.find(([expr,,,op])=>expr===s&&op===action);
    let quick=null;
    if(task){
        const [,dir,digit]=task;
        quick=[step('help'),step(dir,'Open the '+(dir==='left'?'algebra':'calculus')+' examples and choose number '+digit+'.'),
            step(digit,'Load the example and check the input.'),step(action)];
    }else if(action==='enter'&&palItems.some(row=>row[4]===s&&row[1]===tokens[0]&&row[2]!=='!')&&!operations.includes(tokens[0])){
        quick=manual.slice(0,1+tokenKeys(tokens[0]).length);
        quick.push(step('demo'),step(action));
    }else if(action==='enter'&&guides.some(row=>row[1].slice(9)===s)){
        quick=manual.slice(0,1+tokenKeys(tokens[0]).length);
        quick.push(step('demo'),step(action));
    }
    return {manual,quick};
}
// Keep an interrupted calculation resumable. No job can run across an
// event-loop boundary without first putting the main state back in place.
function guideFrame(){
    return {pixels:displayed,expr:str(labels.INPUT),menu:mem[labels.HELPOPEN],
        mode:mem[labels.EDITING],lines:mem[labels.LINES],offset:mem[labels.SCROLL],
        error:!!(mem[labels.FIRSTERR]|mem[labels.FIRSTERR+1])};
}
function runLesson(part,scrollKey){
    const saved={mem,cpu,halted,displayed};
    const timed=typeof requestAnimationFrame==='function';
    const end=timed?performance.now()+10:Infinity;
    try{
        if(!part.ram){
            mem=new Uint8Array(65536);
            mem.set(saved.mem.subarray(slotAddress,slotAddress+slotImage.length),slotAddress);
            startup();
        }else{
            mem=part.ram;cpu=part.cpu;halted=part.halted;displayed=part.screen;
        }
        while(part.frames.length<=part.index){
            const i=part.frames.length,final=i===part.steps.length-1;
            if(!part.job){
                if(final&&str(labels.INPUT)!==part.s)throw Error('The key sequence produced a different expression.');
                part.job=advance(keys[part.steps[i].k],final);
                if(part.job)return false;
            }else{
                if(!runSlice(part.job))return false;
                part.job=null;
            }
            if(halted)throw Error('Reopen the simulator to continue.');
            part.frames.push(guideFrame());
            if(timed&&i<part.index&&performance.now()>=end)return false;
        }
        if(scrollKey&&part.index===part.steps.length-1&&mem[labels.EDITING]&&mem[labels.LINES]>8){
            if((scrollKey==='left'||scrollKey==='right')&&mem[labels.EDITING]!==1)return true;
            advance(keys[scrollKey]);
            part.frames[part.index]=guideFrame();
        }
        return true;
    }finally{
        part.ram=mem;part.cpu=cpu;part.screen=displayed;part.halted=halted;
        ({mem,cpu,halted,displayed}=saved);
    }
}
function showLessonLCD(pixels,label){
    const node=$('lessonLCD'),draw=node.getContext('2d');
    node.setAttribute('aria-label',label);
    draw.fillStyle='#c2d3b3';draw.fillRect(0,0,96,64);
    draw.fillStyle='#152d31';
    if(pixels)for(let i=0;i<6144;i++){
        if(pixels[i>>3]&(128>>(i&7)))draw.fillRect(i%96,Math.floor(i/96),1,1);
    }
}
function refreshLesson(part,scrollKey){
    if(lesson!==part||!popup.open)return;
    part.scheduled=false;
    const i=part.index,finish=i===part.steps.length-1;
    try{
        $('lessonScroll').hidden=true;
        if(!runLesson(part,scrollKey)){
            popup.setAttribute('aria-busy','true');
            $('lessonFrame').textContent=part.job?'Calculating…':'Typing…';
            showLessonLCD(part.job?.frame,'Drawing screen');
            part.scheduled=true;
            setTimeout(()=>refreshLesson(part),0);
            return;
        }
        const frame=part.frames[i];
        $('lessonFrame').textContent=finish?'Result · simulation':'After key · simulation';
        showLessonLCD(frame.pixels,(finish?'Result':'After key')+' on the simulator. '+(frame.menu?'Menu open. ':'')+(frame.expr?'Input '+frame.expr:'Empty input'));
        if(finish){
            const extra=frame.expr.length-part.s.length;
            const longResult=!frame.menu&&frame.mode&&frame.lines>8;
            const added=extra>0&&frame.expr.startsWith(part.s)?'Added '+extra+(extra===1?' closing parenthesis. ':' closing parentheses. '):'';
            const next=frame.error?'Check the message on the display.':
                longResult?((frame.mode===1?'↑ ↓ scroll by line. ← → change pages.':'↑ ↓ scroll by line.')+' Use 2nd then ← or → to jump to either end.'):'Press ENTER to edit the expression.';
            $('lessonFollowing').textContent=added+next;
            if(longResult){
                $('lessonScroll').hidden=false;
                $('lessonLines').textContent='Lines '+(frame.offset+1)+'–'+(frame.offset+8)+' of '+frame.lines+'';
                $('lessonPageUp').hidden=$('lessonPageDown').hidden=frame.mode!==1;
                $('lessonFirst').disabled=$('lessonLineUp').disabled=$('lessonPageUp').disabled=frame.offset===0;
                $('lessonLast').disabled=$('lessonLineDown').disabled=$('lessonPageDown').disabled=frame.offset+8>=frame.lines;
            }
        }
    }catch(err){
        showLessonLCD(null,'No preview');
        $('lessonFrame').textContent='Stopped';
        $('lessonFollowing').textContent=err.message;
    }
    popup.removeAttribute('aria-busy');
}
function focusPath(){
    const list=$('lessonList'),b=list.children[lesson.index];
    if(!$('lessonPath').open)return;
    const r=b.getBoundingClientRect(),box=list.getBoundingClientRect();
    if(r.top<box.top)list.scrollTop+=r.top-box.top;
    else if(r.bottom>box.bottom)list.scrollTop+=r.bottom-box.bottom;
}
function stepLesson(i){
    if(!lesson)return;
    const n=lesson.steps.length;
    i=lesson.index=Math.max(0,Math.min(i,n-1));
    const {caps,hint}=lesson.steps[i];
    popup.dataset.stage=i===0?'start':i===n-1?'result':'step';
    popup.dataset.action=lesson.steps.at(-1).k;
    $('lessonRange').value=String(i+1);
    $('lessonRange').setAttribute('aria-valuetext','Step '+(i+1)+' of '+n+'. '+caps.join(' then '));
    $('lessonPrev').disabled=i===0;
    $('lessonNext').textContent=i===n-1?'Restart':'Next';
    $('lessonCaption').textContent='Step '+(i+1)+' / '+n+' · '+(caps.length>1?'Press in order':'Press');
    $('lessonCaps').replaceChildren();
    for(const name of caps){
        const cap=document.createElement('kbd');
        cap.textContent=name;$('lessonCaps').append(cap);
    }
    $('lessonHint').textContent=hint;
    $('lessonFollowing').textContent=i===n-1?'Running the last step…':'Next key '+lesson.steps[i+1].caps.join(' then ');
    for(const [j,b] of Array.from($('lessonList').children).entries()){
        if(j===i)b.setAttribute('aria-current','step');
        else b.removeAttribute('aria-current');
    }
    focusPath();
    if(!lesson.scheduled)refreshLesson(lesson);
}
function choosePath(quick=false){
    const parsed=parseKeys($('lessonFormula').textContent),action=$('lessonAction').value;
    const paths=physicalPlan(parsed,action),steps=quick&&paths.quick||paths.manual;
    lesson={steps,index:0,frames:[],s:parsed.s,quick:steps===paths.quick};
    $('lessonAlternate').hidden=!paths.quick;
    $('lessonAlternate').textContent=lesson.quick?'Type from scratch · '+paths.manual.length+' steps':'Built-in example · '+(paths.quick?.length||0)+' steps';
    $('lessonRange').max=String(steps.length);
    $('lessonList').replaceChildren();
    steps.forEach(({caps,hint},i)=>{
        const b=document.createElement('button');
        b.textContent=caps.join(' ');
        b.title=hint;
        b.setAttribute('aria-label','Step '+(i+1)+'. '+caps.join(' then '));
        b.addEventListener('click',()=>stepLesson(i));
        $('lessonList').append(b);
    });
    stepLesson(0);
}
function openLesson(){
    if(pending||popup.open||palette.open)return;
    const parsed=parseKeys(field.value);
    if(parsed.message){warn.textContent=parsed.message;field.focus?.();return}
    warn.textContent='';
    $('lessonFormula').textContent=parsed.s;
    const active=!hasDraft()&&!halted&&!mem[labels.HELPOPEN]?mem[labels.EDITING]:0;
    const preferred=({1:'enter',2:'trace',3:'deep',4:'stat'})[active]||
        (guideSuggestion?.expr===parsed.s&&guideSuggestion.action)||worksheets.find(([expr])=>expr===parsed.s)?.[3]||'enter';
    const comparison=parsed.comparison||/^(EQ|NE|GT|GE|LT|LE)\(/.test(parsed.s);
    $('lessonAction').value=comparison?'enter':preferred;
    $('lessonAction').disabled=!!comparison;
    $('lessonPath').open=false;
    popup.showModal();
    popup.scrollTop=0;
    choosePath();
}
$('teach').addEventListener('click',openLesson);
$('closeKeys').addEventListener('click',()=>popup.close());
popup.addEventListener('close',()=>{if(!popup.open){lesson=null;popup.removeAttribute('aria-busy')}});
$('lessonPrev').addEventListener('click',()=>stepLesson(lesson.index-1));
$('lessonNext').addEventListener('click',()=>stepLesson((lesson.index+1)%lesson.steps.length));
$('lessonRange').addEventListener('input',()=>stepLesson(Number($('lessonRange').value)-1));
$('lessonAction').addEventListener('change',()=>choosePath());
$('lessonAlternate').addEventListener('click',()=>choosePath(!lesson.quick));
$('lessonPath').addEventListener('toggle',()=>{if(lesson)focusPath()});
for(const [id,key] of Object.entries({LineUp:'up',LineDown:'down',PageUp:'left',PageDown:'right',First:'home',Last:'end'})){
    $('lesson'+id).addEventListener('click',()=>{
        if(lesson&&!lesson.scheduled&&!$('lessonScroll').hidden)refreshLesson(lesson,key);
    });
}
popup.addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||e.isComposing||['INPUT','SELECT'].includes(e.target.tagName))return;
    if(!$('lessonScroll').hidden&&['ArrowDown','ArrowUp'].includes(e.key)){
        e.preventDefault();
        refreshLesson(lesson,e.key==='ArrowDown'?'down':'up');
        return;
    }
    const at={ArrowLeft:lesson.index-1,ArrowRight:lesson.index+1,Home:0,End:lesson.steps.length-1}[e.key];
    if(Number.isInteger(at)){e.preventDefault();stepLesson(at)}
});
// A replay can open the matching editable exercise. A fragment may select
// only a bundled lesson and step. Never load arbitrary expressions from URLs.
if(typeof location!=='undefined'){
    {
        const exercises=__EXERCISES__;
        const id=location.hash.slice(1);
        if(Object.hasOwn(exercises,id)){
            const [expr,action,definition]=exercises[id];
            $('localTag').hidden=true;
            $('practiceBack').hidden=false;
            $('practiceBack').setAttribute('href','?');
            $('practiceBack').textContent='New session';
            // Each page starts with a private calculator. Prepare the bundled
            // definition with the same key path before evaluating its caller.
            let ok=true;
            if(definition){
                const {tokens,message}=parseKeys(definition);
                ok=!message&&safe(()=>{
                    advance(keys.clear);
                    for(const k of tokens)enterToken(k);
                    if(str(labels.INPUT)!==definition)throw Error('Could not enter the definition');
                    advance(keys.enter);
                },{record:'enter'});
            }
            guideSuggestion={expr,action};
            if(ok)scan(expr,action);
        }
    }
}
