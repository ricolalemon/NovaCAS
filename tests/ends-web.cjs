/* Runs only against a local offline preview. The interspersed page
   changes and draft edits ensure jumps cannot rewrite the expression. */
async function checkEnds({width}){
    const $=id=>document.getElementById(id),field=$('formula');
    const check=(value,msg)=>{if(!value)throw Error(msg+' '+width)};
    const screen=()=>$('lcd').toDataURL();
    const key=k=>document.dispatchEvent(new KeyboardEvent('keydown',{key:k,bubbles:true,cancelable:true}));
    const update=s=>{field.value=s;field.dispatchEvent(new Event('input',{bubbles:true}));};
    const wait=n=>new Promise(r=>setTimeout(r,n));
    const solve=async s=>{
        update(s);
        $('edit').requestSubmit();
        for(let j=0;j<600&&$('workspace').hasAttribute('aria-busy');j++)await wait(20);
        check(!$('workspace').hasAttribute('aria-busy')&&field.value===s&&$('warn').textContent==='','analysis '+s);
    };
    await solve('449!');
    check(!$('ends').hidden&&$('toStart').disabled&&!$('toEnd').disabled,'home');
    const top=screen();
    key('End');
    const last=screen();
    check(top!==last&&$('toEnd').disabled&&$('lcdInfo').textContent.includes('36–43'),'End key');
    key('Home');check(screen()===top,'Home key');
    $('toEnd').click();check(screen()===last,'last');
    $('toStart').click();check(screen()===top,'first');
    key('Enter');check($('ends').hidden,'not a result');
    key('Home');check(field.selectionStart===0,'editable head');
    key('End');check(field.selectionStart===4,'editable end');
    update('26*X+3');
    key('Home');check(field.selectionStart===0&&field.value==='26*X+3','draft start');
    key('End');check(field.selectionStart===6&&field.value==='26*X+3','draft end');
    await solve('(6*X+5)*SIN(3*X^2+5*X+2)');
    check($('ends').hidden&&$('results').lastElementChild.textContent.includes('COS'),'short');
    const expr='(10/(X+4)^2)*EXP((3*X+2)/(X+4))';
    await solve(expr);
    check(!$('ends').hidden,'rational');
    $('toEnd').click();check($('toEnd').disabled&&field.value===expr,'rational end');
    const right=n=>n.getBoundingClientRect().right,left=n=>n.getBoundingClientRect().left;
    check([document.body,document.documentElement].every(n=>n.scrollWidth<=width+1),'page width');
    check(right($('ends'))<=left($('lcdInfo'))+1,'page buttons overlap');
    check(right(document.querySelector('.logo'))<=left(document.querySelector('header .fine'))+1,'header');
    check(document.querySelector('header').clientHeight<108,'header height');
    check(right($('lcdInfo'))<=right(document.querySelector('.device')),'page info clipped');
    if(width<740)document.querySelector('.device').scrollIntoView({block:'start'});
    await wait(60);
    return {width,checks:19};
}
if(typeof module!=='undefined')module.exports={checkEnds};
