(function(){
'use strict';
const data=window.WORKBOOK;if(!data)return;
const questions=new Map(),weeks=new Map(),progress=[];
for(const w of data.weeks){weeks.set(w.week,w);for(const p of w.problems)for(const q of p.questions)questions.set(q.id,q);
 const labels=[...document.querySelectorAll('[data-week-progress="'+w.week+'"]')],bars=[...document.querySelectorAll('[data-progress-bar="'+w.week+'"]')];
 if(labels.length||bars.length)progress.push({qs:w.problems.flatMap(p=>p.questions),labels,bars});
}
const key=document.documentElement.dataset.store,sections=['answers','hints'];let state={answers:{},hints:{}};
const copy=value=>JSON.parse(JSON.stringify(value)),isMap=value=>value&&typeof value==='object'&&!Array.isArray(value);
const dirty={answers:new Set(),hints:new Set()};
try{const saved=JSON.parse(localStorage.getItem(key)||'null');if(isMap(saved))for(const k of sections)if(isMap(saved[k]))state[k]=saved[k];}catch(e){}
let baseline=copy(state);
function save(section,id){  // write only what changed on this page, so that two open tabs do not undo each other
 if(section)dirty[section].add(id);
 try{
  const stored=JSON.parse(localStorage.getItem(key)||'null'),merged={};
  for(const sec of sections){
   merged[sec]=isMap(stored?.[sec])?{...stored[sec]}:{};
   for(const qid of dirty[sec]){
    if(JSON.stringify(state[sec][qid])===JSON.stringify(baseline[sec][qid]))continue;
    if(qid in state[sec])merged[sec][qid]=state[sec][qid];else delete merged[sec][qid];
   }
  }
  const text=JSON.stringify(merged);localStorage.setItem(key,text);state=merged;baseline=JSON.parse(text);
 }catch(e){baseline=copy(state);}
 dirty.answers.clear();dirty.hints.clear();
}
window.addEventListener('storage',event=>{
 if(event.key!==key)return;
 try{const latest=JSON.parse(event.newValue);if(isMap(latest?.answers)&&isMap(latest?.hints)){state=latest;baseline=copy(state);dirty.answers.clear();dirty.hints.clear();updateProgress();}}catch(e){}
});
// An answer is a matrix (saved as rows of strings), a list of named boxes (saved as a list of strings), or a choice.
function cells(root){return [...root.querySelectorAll('[data-cell]')];}
function width(q){return q.kind==='matrix'?q.expected[0].length:1;}
function readAnswer(q,form){
 if(q.kind==='choice')return form.querySelector('input:checked')?.value??'';
 const values=cells(form).map(cell=>cell.value.trim());
 return q.kind==='matrix'?q.expected.map((_,i)=>values.slice(i*width(q),(i+1)*width(q))):values;
}
function writeAnswer(q,form,value){
 if(q.kind==='choice'){for(const radio of form.querySelectorAll('input'))radio.checked=radio.value===String(value);return;}
 const flat=Array.isArray(value)?value.flat():[];cells(form).forEach((cell,i)=>{cell.value=String(flat[i]??'');});
}
function markCells(q,section,result){  // point to the box in a list, but only to the row in a matrix
 const wrong=new Set(result?.wrong||[]),w=width(q);
 cells(section).forEach((cell,i)=>{const bad=wrong.has(Math.floor(i/w));cell.classList.toggle('cell-wrong',bad);if(bad)cell.setAttribute('aria-invalid','true');else cell.removeAttribute('aria-invalid');});
 const group=section.querySelector('[role=radiogroup]');if(group)group.setAttribute('aria-invalid',String(!!result&&!result.correct&&!result.invalid));
}
function listNames(names){return names.length<2?names.join(''):names.slice(0,-1).join(', ')+' and '+names[names.length-1];}
const checks=new Map();  // latest check per question, so typing does not re-evaluate every saved answer
function checked(q,value){const text=JSON.stringify(value),hit=checks.get(q.id);if(hit&&hit.text===text)return hit.result;const result=AnswerChecker.check(q,value);checks.set(q.id,{text,result});return result;}
const attempts={};  // wrong tries per part in this visit, so a repeated wrong answer visibly registers
function feedback(id,result,restoring){  // restoring: re-showing a saved check on page load (no attempt count, no animation)
 const section=document.querySelector('[data-question="'+id+'"]');if(!section)return;
 const line=section.querySelector('.feedback'),q=questions.get(id);
 section.classList.toggle('correct',!!result?.correct);section.classList.toggle('needs-work',!!result&&!result.correct&&!result.invalid);
 line.replaceChildren();line.className='feedback';markCells(q,section,result);
 if(!result)return;
 const head=document.createElement('strong'),body=document.createElement('span');line.append(head,' ',body);
 if(result.correct){head.textContent='Correct.';line.classList.add('success');}
 else if(result.invalid){head.textContent='Not checked yet:';body.textContent=result.message;line.classList.add('format-error');}
 else{
  if(!restoring)attempts[id]=(attempts[id]||0)+1;
  head.textContent='Incorrect'+(attempts[id]>1?' (try '+attempts[id]+').':'.');
  const wrong=(result.wrong||[]).map(i=>result.names[i]),rest=(result.names||[]).length-wrong.length;
  body.textContent=q.kind==='choice'?'That option is not the right one.':'Look again at '+listNames(wrong)+(rest?'; the rest is right.':'.');line.classList.add('retry');
  if(!restoring){void line.offsetWidth;line.classList.add('pulse');}  // restart the nudge animation on every wrong try
 }
}
function updateProgress(){
 for(const {qs,labels,bars} of progress){let count=0;for(const q of qs){const saved=state.answers[q.id];if(saved&&saved.checked&&checked(q,saved.value).correct)count++;}
  for(const e of labels)e.textContent=count+' of '+qs.length+' checked';
  for(const e of bars){e.max=qs.length;e.value=count;}
 }
}
function renderHints(id){
 const q=questions.get(id),count=Math.min(q.hints.length,Number(state.hints[id])||0),panel=document.getElementById('hints-'+id),button=document.querySelector('[data-hint="'+id+'"]');
 if(!panel)return;panel.hidden=count===0;button.setAttribute('aria-expanded',String(count>0));const list=panel.querySelector('ol');if(window.MathJax&&MathJax.typesetClear)MathJax.typesetClear([list]);list.replaceChildren();
 for(const hint of q.hints.slice(0,count)){const li=document.createElement('li');li.textContent=hint;list.append(li);}
 if(count&&window.typesetCoastalMath)window.typesetCoastalMath(list);  // hints may contain $...$ math
 button.textContent=count===0?'Need a hint?':count===q.hints.length?'All hints shown':'Another hint';button.setAttribute('aria-disabled',String(count===q.hints.length));  // not "disabled", which would drop the keyboard focus
}
for(const form of document.querySelectorAll('[data-answer-form]')){
 const id=form.dataset.answerForm,q=questions.get(id),saved=state.answers[id];
 if(saved){writeAnswer(q,form,saved.value);if(saved.checked)feedback(id,checked(q,saved.value),true);}
 form.addEventListener('submit',event=>{event.preventDefault();const value=readAnswer(q,form),result=checked(q,value);state.answers[id]={value,checked:!result.invalid};feedback(id,result);save('answers',id);updateProgress();});
 form.addEventListener('input',()=>{state.answers[id]={value:readAnswer(q,form),checked:false};feedback(id,null);save('answers',id);updateProgress();});
}
for(const button of document.querySelectorAll('[data-hint]')){
 const id=button.dataset.hint;renderHints(id);button.addEventListener('click',()=>{if(button.getAttribute('aria-disabled')==='true')return;state.hints[id]=(Number(state.hints[id])||0)+1;renderHints(id);save('hints',id);});
}
for(const button of document.querySelectorAll('[data-reset-week]'))button.addEventListener('click',()=>{
 const n=Number(button.dataset.resetWeek),w=weeks.get(n);if(!window.confirm('Clear saved answers and hints for Week '+n+' on this browser?'))return;
 for(const p of w.problems){for(const q of p.questions){delete state.answers[q.id];delete state.hints[q.id];dirty.answers.add(q.id);dirty.hints.add(q.id);const form=document.querySelector('[data-answer-form="'+q.id+'"]');if(form)form.reset();feedback(q.id,null);renderHints(q.id);}for(const details of document.querySelectorAll('[data-solution^="'+p.id+'"],[data-picture^="'+p.id+'"]'))details.open=false;}
 save();updateProgress();const toast=document.querySelector('.toast');toast.textContent='Week '+n+' reset.';setTimeout(()=>toast.textContent='',2500);
});
updateProgress();
})();
