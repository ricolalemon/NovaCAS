// Desktop editing is separate from the physical keypad. The calculator
// only ever evaluates input that has been entered via the emulated keys.
const field=$('formula'), warn=$('warn');
const actionNames={enter:'Analyze',scan:'Analyze',deep:'Expand',trace:'Numeric',stat:'Limits'};
const stored=[];
let drafting=false,intent=false,previous=null;
function normalize(raw){
    let s=raw.normalize('NFC').toUpperCase().replace(/\s+/g,'')
        .replaceAll('²','^2').replaceAll('³','^3').replaceAll('×','*').replaceAll('·','*')
        .replaceAll('÷','/').replaceAll('−','-').replaceAll('Π','PI').replaceAll('∞','INF')
        .replaceAll('₁F₁(','KUM(').replaceAll('HYP1F1(','KUM(').replaceAll('Γ(','GAMMA(').replaceAll('Ψ(','PSI(').replaceAll('W₋₁(','WM(')
        .replaceAll('＝','=').replaceAll('＞','>').replaceAll('＜','<')
        .replaceAll('≠','!=').replaceAll('≥','>=').replaceAll('≤','<=').replaceAll('（','(').replaceAll('）',')').replaceAll('：',':').replaceAll('√(','SQRT(')
        .replace(/(\d)E([+-]?\d+)/g,'$1*10^($2)');
    if(!s.includes('KUM('))return s;
    const stack=[];
    let expr='';
    for(const ch of s){
        if(ch==='(')stack.push(expr.endsWith('KUM'));
        else if(ch===')')stack.pop();
        expr+=stack.at(-1)&&',，;；'.includes(ch)?':':ch;
    }
    return expr;
}
const words=['EIN(','KUM(',...palWords,...operations,...catalogue,...Object.keys(keys).filter(k=>k.endsWith('(')), 'INF']
    .sort((a,b)=>b.length-a.length);
// Translate just one top-level relation into keys found on the calculator.
// Preserve every domain restriction on each side. Never interpret a chain
// as a two-sided comparison or cut across an existing command's fields.
function relation(s){
    const matches=[...s.matchAll(/!=|>=|<=|=|>|</g)];
    if(!matches.length)return {s};
    if(matches.length>1)return {message:'Compare one pair of expressions at a time.'};
    const [{index:i,0:sign}]=matches,left=s.slice(0,i),right=s.slice(i+sign.length);
    if(!left||!right)return {message:'Enter an expression on each side.'};
    for(const half of [left,right]){
        let level=0;
        for(const t of half){
            if(t==='(')level++;
            if(t===')')level--;
            if(level<0)break;
        }
        if(level||half.includes(':'))return {message:'Balance the parentheses and put the comparison outside them, as in sin(x)=1/2.'};
    }
    const op={'=':'EQ','!=':'NE','>':'GT','>=':'GE','<':'LT','<=':'LE'}[sign];
    return {s:op+'('+left+':'+right+')',relation:true};
}
function parseKeys(raw){
    const {s,message,relation:comparison}=relation(normalize(raw));
    if(message)return {message};
    if(!s)return {message:'Enter an expression such as X^2-1.'};
    if(s.length>69)return {message:'The normalized expression has '+s.length+' characters. The limit is 69.'};
    const tokens=[];
    for(let i=0;i<s.length;){
        const t=words.find(k=>s.startsWith(k,i))||(/[0-9.XYA+*/^():!-]/.test(s[i])?s[i]:null);
        if(!t){
            const msg={'=':'For a real equation, try EQ(X^2:4).', ',':'Separate arguments with a colon, as in GCD(36:48).','，':'Separate arguments with a colon, as in GCD(36:48).','<':'Use LT(F:G) or LE(F:G).','>':'Use GT(F:G) or GE(F:G).'}[s[i]];
            return {message:msg||('At character '+(i+1)+', check “'+s.slice(i,i+6)+'”. Check the function name and opening parenthesis. Variables are X, Y, A, B, T, Z, U and N.')};
        }
        tokens.push(t);i+=t.length;
    }
    return {s,tokens,comparison};
}
function snapshot(){
    const raw=field.value;
    return {raw,a:field.selectionStart??raw.length,b:field.selectionEnd??raw.length};
}
function hasDraft(){return drafting||field.value!==str(labels.INPUT)}
function echoDraft(){
    if($('echo').hidden)return;
    const {raw,a,b}=snapshot();
    $('before').textContent=raw.slice(0,a);
    $('sel').textContent=raw.slice(a,b);
    $('after').textContent=raw.slice(b);
    $('echoCount').textContent=$('length').textContent;
    const line=$('echoText'),mark=$('sel');
    if(line.scrollHeight>line.clientHeight){
        line.scrollTop=Math.max(0,mark.offsetTop-line.offsetTop-line.clientHeight/2);
    }
}
function updateControls(){
    if(pending)return;
    const draft=hasDraft(),page=halted?0:mem[labels.HELPOPEN],raw=normalize(field.value);
    const transformed=draft?relation(raw):{s:raw};
    const len=(transformed.s||raw).length;
    $('length').textContent=len+' / 69';
    $('length').dataset.full=len>69?'1':'0';
    const entry=!halted&&!page&&mem[labels.ENTRYPARK+1]>0&&mem[labels.ENTRYPARK+1]<=69;
    $('undo').hidden=!draft&&!previous&&!entry;
    $('undo').textContent=draft?'Cancel edit':previous?'Restore draft':'Previous';
    $('undo').title=draft?'Return to the last result':previous?'Restore the draft':'Recall the previous expression and cursor with 2nd ENTER';
    $('workspace').dataset.draft=draft&&!page?'1':'0';
    $('draft').hidden=$('echo').hidden=!draft||!!page;
    echoDraft();
    const longResult=!halted&&!page&&!draft&&mem[labels.EDITING]&&mem[labels.LINES]>8;
    $('ends').hidden=!longResult;
    $('toStart').disabled=!longResult||mem[labels.SCROLL]===0;
    $('toEnd').disabled=!longResult||mem[labels.SCROLL]+8>=mem[labels.LINES];
    $('lcdInfo').textContent=draft&&!page?(transformed.relation?'Device command '+transformed.s.split('(')[0]+'(left:right)':'Draft'):longResult?
        ('At character '+(mem[labels.SCROLL]+1)+'–'+(mem[labels.SCROLL]+8)+' of '+mem[labels.LINES]+' lines'):'96 × 64  /  Z80';
    $('lcd').setAttribute?.('aria-label',draft&&!page?'Editing '+field.value:$('subtitle').textContent+' '+str(labels.INPUT));
}
function draftAt(raw,a=raw.length,b=a){
    field.value=raw;
    field.setSelectionRange?.(a,b);
    drafting=true;
    intent=true;
    warn.textContent='';
    updateControls();
}
function leaveDraft(){
    if(mem[labels.HELPOPEN])advance(keys.clear);
    drafting=intent=false;
    previous=null;
    warn.textContent='';
    paint();
    updateControls();
}
function savePrevious(){
    if(hasDraft())previous=snapshot();
}
function remember(expr,action){
    if(!expr||!mem[labels.EDITING]||mem[labels.HELPOPEN])return;
    const existing=stored.findIndex(r=>r.expr===expr&&r.action===action);
    if(existing>=0)stored.splice(existing,1);
    stored.unshift({expr,action});
    if(stored.length>12)stored.pop();
    renderHistory();
}
function renderHistory(){
    $('history').hidden=!stored.length;
    $('runs').replaceChildren();
    for(const {expr,action} of stored){
        const b=document.createElement('button'),name=document.createElement('span'),label=document.createElement('code');
        name.textContent=actionNames[action]||'Analyze';
        label.textContent=expr;
        b.append(name,label);
        b.title='Run again '+expr;
        b.addEventListener('click',()=>{if(scan(expr,action))$('history').open=false});
        $('runs').append(b);
    }
}
// Preserve a complete local wait state across a timeout or malformed
// token. Never leave a half-entered expression or a stale result visible.
let pending=null;
function cancelCurrent(exit=false){
    if(!pending||pending.exit||(pending.cancel&&!exit))return;
    pending.cancel=true;
    pending.exit=exit;
    // Publish a physical scan. The Z80 restores the resident program
    // before it returns to the system or preserves a cancelled input.
    mem[0x843f]=exit?0x37:0x0f;
    $('subtitle').textContent=exit?'Exiting NOVA…':'Stopping…';
    $('submit').textContent='Stopping';
}
function markBusy(job){
    pending=job;
    job.expr=str(labels.INPUT);
    job.locked=[...document.querySelectorAll('main button:enabled:not(#submit):not([data-key="clear"]):not([data-key="mode"])')];
    job.locked.forEach(b=>b.disabled=true);
    field.readOnly=true;
    field.value=job.expr;
    $('workspace').dataset.draft='0';
    $('workspace').setAttribute('aria-busy','true');
    $('draft').hidden=$('echo').hidden=true;
    $('submit').textContent='Stop';
    $('length').textContent=job.expr.length+' / 69';
    $('subtitle').textContent='Calculating…';
    $('results').replaceChildren();
    $('note').textContent='Press Esc or CLEAR to stop and keep the expression. MODE exits NOVA.';
    $('ends').hidden=true;
    $('lcdInfo').textContent='Working';
    $('lcd').setAttribute('aria-label','Calculating '+job.expr);
    paintLCD(job.frame);
}
function markReady(){
    if(!pending)return;
    pending.locked.forEach(b=>b.disabled=false);
    field.readOnly=false;
    $('submit').textContent='Analyze ↵';
    $('workspace').removeAttribute('aria-busy');
    pending=null;
}
function safe(fn,{keep=null,record=null}={}){
    if(pending)return false;
    const snap=mem.slice(),savedDisplay=displayed,savedCPU=cpu,regs={...cpu.regs},stopped=halted;
    const old=snapshot(),wasDraft=hasDraft(),wasIntent=intent;
    const source=relation(normalize(old.raw)).s||normalize(old.raw);
    const matchesInput=s=>source===s||source&&s.startsWith(source)&&/^\)+$/.test(s.slice(source.length));
    warn.textContent='';
    function rollback(e){
        markReady();
        cpu=savedCPU;Object.assign(cpu.regs,regs);halted=stopped;mem.set(snap);displayed=savedDisplay;
        paint();
        drafting=wasDraft;intent=wasIntent;
        field.value=old.raw;field.setSelectionRange?.(old.a,old.b);
        updateControls();warn.textContent=e.message;
        return false;
    }
    function finish(job){
        markReady();
        if(job?.exit){
            if(!halted)throw Error('NOVA could not finish exiting.');
            drafting=intent=false;
            paint();
            updateControls();
            return true;
        }
        if(job?.cancel&&mem[labels.FIRSTERR]+256*mem[labels.FIRSTERR+1]!==labels.MSGSTOPPED){
            // A request during the last LCD copy may miss the final
            // checkpoint. Do not apply CLEAR to the following input.
            rollback(Error(''));
            if(!matchesInput(job.expr))draftAt(job.expr);
            warn.textContent='Stopped. Your expression is still here.';
            return true;
        }
        drafting=intent=false;
        paint();
        if(job?.cancel&&matchesInput(job.expr)&&(wasDraft||wasIntent)){
            draftAt(old.raw,old.a,old.b);
            warn.textContent='Stopped. Your expression is still here.';
            field.focus?.({preventScroll:true});
            return true;
        }
        if(record&&!job?.cancel){
            const value=str(labels.INPUT);
            remember(value,record);
            if(['enter','scan'].includes(record)&&source&&matchesInput(value)&&value.length>source.length){
                $('note').textContent='Added '+(value.length-source.length)+(value.length-source.length===1?' closing parenthesis. ':' closing parentheses. ')+$('note').textContent;
            }
        }
        if(keep)draftAt(keep.raw,keep.a,keep.b);
        else updateControls();
        return true;
    }
    try{
        const job=fn();
        if(!job?.cooperate)return finish(null);
        markBusy(job);
        function resume(){
            if(pending!==job)return;
            try{
                if(runSlice(job))finish(job);
                else setTimeout(resume,0);
            }catch(e){rollback(e)}
        }
        setTimeout(resume,0);
        return true;
    }catch(e){return rollback(e)}
}
function scan(raw,action='enter'){
    if(pending)return false;
    const {s,tokens,message,comparison}=parseKeys(raw);
    if(comparison&&action!=='enter'&&action!=='scan'){
        warn.textContent='Press ENTER to solve comparisons. For other operations, enter the function alone.';
        return false;
    }
    if(message){warn.textContent=message;updateControls();return false}
    if(hasDraft()&&raw!==field.value)savePrevious();
    const ok=safe(()=>{
        if(halted)startup();
        if(mem[labels.HELPOPEN])advance(keys.clear);
        advance(keys.clear);
        for(const k of tokens)enterToken(k);
        if(str(labels.INPUT)!==s)throw Error('The keys produced a different expression. The previous screen is unchanged.');
        return advance(keys[action],true);
    },{record:action});
    if(ok&&previous&&normalize(previous.raw)===s)previous=null;
    updateControls();
    return ok;
}
function editText(k,edit=snapshot()){
    const {raw}=edit;
    let {a,b}=edit;
    if(k==='home'||k==='end')k=k==='home'?'up':'down';
    if(k==='left'||k==='right'||k==='up'||k==='down'){
        const p=k==='up'?0:k==='down'?raw.length:k==='left'?Math.max(0,a-Number(a===b)):Math.min(raw.length,b+Number(a===b));
        draftAt(raw,p);return;
    }
    const selected=raw.slice(a,b);
    let token=k;
    if(k==='del'){if(a===b)a=Math.max(a-1,0);token=''}
    else if(k==='square')token=selected?'('+selected+')^2':'^2';
    else if(k.endsWith('(')&&selected)token=k+selected+')';
    const next=raw.slice(0,a)+token+raw.slice(b);
    if(k!=='del'&&normalize(next).length>69&&normalize(next).length>normalize(raw).length){
        warn.textContent='Expressions can have up to 69 characters.';return;
    }
    draftAt(next,a+token.length);
}
function press(k){
    if(pending){if(k==='clear'||k==='mode')cancelCurrent(k==='mode');return}
    if(k==='mode'){
        if(halted)return;
        savePrevious();
        return safe(()=>advance(keys.mode));
    }
    const page=halted?0:mem[labels.HELPOPEN];
    const edit=hasDraft()||intent&&!halted;
    const held=edit?snapshot():null;
    if(held&&!page&&k==='apps'){
        const {s,tokens,message}=parseKeys(held.raw);
        if(!held.raw)return safe(()=>{if(halted)startup(); advance(keys.clear);advance(keys.apps)});
        if(message){warn.textContent=message;return false}
        return safe(()=>{
            if(halted)startup();
            advance(keys.clear);
            for(const word of tokens)enterToken(word);
            if(str(labels.INPUT)!==s)throw Error('Check the multiplication signs and try again.');
            if(normalize(held.raw)===s)for(let i=held.a;i<s.length;i++)advance(keys.left);
            advance(keys.apps);
        });
    }
    if(held&&page>=10&&/^[1-9]$/.test(k)){
        savePrevious();
        return safe(()=>advance(keys[k]));
    }
    if(held&&page){
        const word=menuTokens[page]?.[Number(k)-1];
        if(word){
            if(safe(()=>advance(keys.clear),{keep:held}))editText(word,held);
            return;
        }
        const inserting=page===2&&/^[1-9]$/.test(k);
        if(safe(()=>advance(keys[k]),{keep:held})&&inserting&&!mem[labels.HELPOPEN]){
            const picked=str(labels.INPUT);
            editText(held.raw&&held.a===held.b?'('+picked+')':picked,held);
        }
        return;
    }
    if(held&&Object.hasOwn(actionNames,k))return scan(held.raw,k);
    if(held&&['help','catalog','ans'].includes(k))return safe(()=>{if(halted)startup();advance(keys[k])},{keep:held});
    if(held&&!['clear','mode','apps','demo'].includes(k))return editText(k,held);
    if(held)savePrevious();
    safe(()=>{if(halted)startup();else return advance(keys[k],!page&&(Object.hasOwn(actionNames,k)||((k==='left'||k==='right')&&!!mem[labels.EDITING])))},{record:!page&&Object.hasOwn(actionNames,k)?k:null});
}
for(const [i,[k,s]] of layout.entries()){
    const b=document.createElement('button');b.textContent=s;b.dataset.key=k;
    const hint={left:'Left or previous page',right:'Right or next page',down:'Down',up:'Up',ans:'Reuse an answer',catalog:'Function catalog',del:'Backspace',clear:'Clear',apps:'CAS menu or math view',deep:'Expand and factor',stat:'Limits and series',trace:'Numerical evaluation',mode:'Exit',scan:'Recalculate',demo:'Load an example',help:'Key help'}[k];
    if(hint){b.title=hint;b.setAttribute?.('aria-label',s+' '+hint)}
    if(i<5)b.className='top';else if(i>=35)b.className='small';else if(i<15)b.className='fn';else if(i%5>=3)b.className='op';
    b.addEventListener('mousedown',e=>{if(document.activeElement===field)e.preventDefault()});
    b.addEventListener('click',()=>press(k));$('keys').append(b);
}
for(const [id,k] of [['toStart','home'],['toEnd','end']]){
    $(id).addEventListener('click',()=>{
        if(!pending&&!$('ends').hidden&&!$(id).disabled){
            intent=false;press(k);
        }
    });
}
$('apps').addEventListener('click',()=>press('apps'));
$('edit').addEventListener('submit',e=>{e.preventDefault();if(pending)cancelCurrent();else if(scan(field.value))field.blur()});
field.addEventListener('focus',()=>{intent=true});
field.addEventListener('select',echoDraft);
field.addEventListener('click',echoDraft);
field.addEventListener('keyup',echoDraft);
document.addEventListener('selectionchange',()=>{if(document.activeElement===field)echoDraft()});
field.addEventListener('input',()=>{
    drafting=true;intent=true;warn.textContent='';
    if(!halted&&mem[labels.HELPOPEN])safe(()=>advance(keys.clear),{keep:snapshot()});
    updateControls();
});
field.addEventListener('keydown',e=>{if(!pending&&e.key==='Escape'&&!e.isComposing){e.preventDefault();leaveDraft();field.blur()}});
$('undo').addEventListener('click',()=>{
    if(hasDraft())leaveDraft();
    else if(previous){const {raw,a,b}=previous;previous=null;draftAt(raw,a,b);field.focus?.()}
    else if(!halted&&!mem[labels.HELPOPEN])safe(()=>advance(keys.entry));
});
$('forget').addEventListener('click',()=>{stored.length=0;renderHistory()});
document.querySelectorAll('[data-formula]').forEach(b=>b.addEventListener('click',()=>scan(b.dataset.formula,b.dataset.action||'enter')));
document.addEventListener('keydown',e=>{
    if(e.defaultPrevented||e.isComposing||$('commands').open||$('keyGuide').open)return;
    if(pending){
        if(e.key==='Escape'){e.preventDefault();if(!e.repeat)cancelCurrent()}
        else if(['Enter',' '].includes(e.key)&&(e.repeat||e.target!==$('submit')&&!['clear','mode'].includes(e.target.dataset?.key)))e.preventDefault();
        return;
    }
    if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();openCommands();return}
    if(['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName)||e.ctrlKey||e.metaKey||e.altKey)return;
    if(['BUTTON','SUMMARY'].includes(e.target.tagName)&&['Enter',' '].includes(e.key))return;
    if(e.key==='Escape'&&hasDraft()){e.preventDefault();leaveDraft();return}
    const k=({Home:'home',End:'end',ArrowRight:'right',ArrowLeft:'left',ArrowUp:'up',ArrowDown:'down',Enter:'enter',Backspace:'del',Delete:'del',x:'X',y:'Y',a:'A',',':'Y',Escape:'clear'})[e.key]||e.key;
    if(Object.hasOwn(keys,k)){e.preventDefault();press(k)}
});
startup();advance(5);paint();updateControls();
$('exampleQuery').addEventListener('input',()=>{
    const term=$('exampleQuery').value.trim().toLowerCase();
    let found=0;
    document.querySelectorAll('#examples [data-formula]').forEach(b=>{
        b.hidden=!(b.textContent+' '+b.dataset.formula).toLowerCase().includes(term);
        if(!b.hidden)found++;
    });
    $('noExample').hidden=found>0;
});
