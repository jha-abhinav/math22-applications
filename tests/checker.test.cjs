const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const C=require('../dist/assets/checker.js');
const embedded=fs.readFileSync(path.resolve(__dirname,'../dist/assets/workbook.js'),'utf8');
const data=JSON.parse(embedded.replace(/^window\.WORKBOOK=/,'').replace(/;\s*$/,''));
let count=0;
// Several boxes: the stored answer passes, one wrong box is caught and named, a blank is not graded.
function checkBoxes(q){
 const rows=q.kind==='matrix',value=rows?q.expected:q.fields.map(f=>f.expected),copy=()=>JSON.parse(JSON.stringify(value));
 assert.equal(C.check(q,value).correct,true,q.id+' expected');
 assert.equal(C.check(q,[]).invalid,true,q.id+' empty');
 value.forEach((row,i)=>(rows?row:[row]).forEach((cell,j)=>{
  const bad=copy(),blank=copy();
  if(rows){bad[i][j]='('+cell+')*1.1+11';blank[i][j]='';}else{bad[i]='('+cell+')*1.1+11';blank[i]='';}
  const r=C.check(q,bad);assert.equal(r.correct,false,q.id+' wrong box');assert.deepEqual(r.wrong,[i],q.id+' names the wrong box');
  assert.equal(C.check(q,blank).invalid,true,q.id+' blank box');
 }));
 if(rows&&q.compare==='rows'){
  assert.equal(C.check(q,value.map((row,i)=>row.map(cell=>'('+cell+')*'+(i%2?100:-1)))).correct,true,q.id+' multiples of rows');
  assert.equal(C.check(q,value.map(row=>row.map(()=>'0'))).correct,false,q.id+' zero rows');
 }
}
for(const w of data.weeks)for(const p of w.problems)for(const q of p.questions){
 if(q.kind==='matrix'||q.kind==='fields'){checkBoxes(q);count++;continue;}
 const value=Array.isArray(q.expected)?q.expected.join(', '):q.expected;
 assert.equal(C.check(q,value).correct,true,q.id+' expected '+value);
 let wrong=q.kind==='choice'?String((Number(q.expected)+1)%q.options.length):q.kind==='vector'?q.expected.map((x,i)=>i?'('+x+')':'('+x+')*1.1+11').join(','):q.kind==='potential'?'('+q.expected+')+x+y':q.kind==='expression'?'('+q.expected+')*1.1+11':'('+q.expected+')*1.1+11';
 assert.equal(C.check(q,wrong).correct,false,q.id+' wrong answer');
 assert.equal(C.check(q,'').invalid,true,q.id+' empty');
 if(q.kind==='potential')assert.equal(C.check(q,q.expected+'+C+7').correct,true,q.id+' constant');
 count++;
}
for(const [input,want] of [['-2^2',-4],['2^-2',.25],['2^3^2',512],['2pi',2*Math.PI],['3(2+1)',9],['sqrt(2)^2',2],['sin(pi/2)',1],['ln(e)',1],['1e-3',.001],['\\frac{1}{2}',.5],['π/4',Math.PI/4],['2xy',12]])assert.ok(Math.abs(C.evaluate(input,{x:2,y:3})-want)<1e-10,input);
for(const bad of ['alert(1)','window.location','1/0','sqrt(-1)','exp(9999)','process.exit()','NaN','Infinity','2**3','<script>','constructor(1)','((((('])assert.throws(()=>C.evaluate(bad));
assert.deepEqual(C.splitVector('(0, (x+1)/2, 3)'),['0','(x+1)/2','3']);
assert.equal(C.check({kind:'vector',expected:['x','y','z'],tolerance:1e-6},'x,y').invalid,true);
// Rounded answers: every numerical answer, rounded to its required decimal places, is accepted.
let rounded=0;
for(const w of data.weeks)for(const p of w.problems)for(const q of p.questions){
 const boxes=q.kind==='number'?[q]:q.kind==='fields'?q.fields.filter(f=>!f.at):[];
 for(const box of boxes){
  const exact=C.evaluate(box.expected),places=box.decimals??C.defaultPlaces(exact),alone={...box,kind:'number'};
  const r=places>=0?exact.toFixed(places):String(Math.round(exact/10**-places)*10**-places);
  assert.equal(C.check(alone,r).correct,true,q.id+' rounded '+r);
  if(places<=1){const off=String(exact+0.6*10**-places);assert.equal(C.check(alone,off).correct,false,q.id+' outside its precision '+off);}
  rounded++;
 }
}
// Tolerance: two decimal places; answers below 0.1 need two significant digits.
for(const [expected,input,want] of [['6*pi*sqrt(37)','114.66',true],['6*pi*sqrt(37)','114.65',false],['6*pi*sqrt(37)','119.57',false],['0.002','0',false],['0.002','0.0020',true],['0.042412','0.04',false],['0','0.004',true],['0','0.01',false]])
 assert.equal(C.check({kind:'number',expected},input).correct,want,'tolerance '+expected+' vs '+input);
// LaTeX and Unicode input, as produced by the visual math editor or typed by hand.
const sphere={kind:'expression',expected:'6371^2*sin(phi)',tolerance:1e-5},cone={kind:'number',expected:'6*pi*sqrt(37)'},normal={kind:'vector',expected:['6*u*cos(v)','6*u*sin(v)','u'],tolerance:1e-5};
for(const [q,input] of [[sphere,'6371^{2}\\sin\\left(\\phi\\right)'],[sphere,'6371^2\\sin\\phi'],[sphere,'6371^2 sin phi'],[sphere,'6371^2\\cdot\\sin(\\varphi)'],[sphere,'6371^2·sin(φ)'],[cone,'6\\pi\\sqrt{37}'],[cone,'6π√37'],[cone,'\\frac{12\\pi\\sqrt{37}}{2}'],[cone,'6\\pi\\sqrt[2]{37}'],[normal,'\\left(6u\\cos v,\\,6u\\sin v,\\,u\\right)'],[normal,'\\langle 6u\\cos v,6u\\sin v,u\\rangle']])
 assert.equal(C.check(q,input).correct,true,'LaTeX/Unicode input '+input);
for(const [q,input,message] of [[sphere,'\\placeholder{}\\sin\\phi','Fill in every empty box'],[sphere,'\\Gamma(\\phi)','does not know'],[sphere,'6371^2 sin 2phi','parentheses after sin']]){
 const r=C.check(q,input);assert.equal(r.invalid,true,input);assert.ok(r.message.includes(message),input+' -> '+r.message);
}
// Formulas in a named box: equivalent and sensibly rounded forms pass; a dropped term, a constant, or another letter does not.
const blend={kind:'fields',fields:[{name:'u',expected:'150000/529+2*c/529',at:[{c:0},{c:50},{c:100},{c:150}]}]},upper={kind:'matrix',expected:[['-1','1','0','-3.5']],compare:'rows'},reduced={kind:'matrix',expected:[['1','-37/26']],compare:'entries'};
for(const [q,input,want] of [[blend,['283.55+0.0038c'],true],[blend,['(150-0.18*(50-0.26c)/0.46-0.10c)/0.46'],true],[blend,['283.55'],false],[blend,['283.55-0.0038c'],false],[upper,[['1','-1','0','3.5']],true],[upper,[['1','1','0','3.5']],false],[reduced,[['1','-1.42']],true],[reduced,[['2','-37/13']],false]])
 assert.equal(C.check(q,input).correct,want,'boxes '+JSON.stringify(input));
const slope={kind:'fields',fields:[{name:'the slope',expected:'2*x*y',at:[{x:1,y:3},{x:2,y:-1}]}]};
for(const [input,want] of [['2xy',true],['y*x*2',true],['2x',false],['x^2',false]])assert.equal(C.check(slope,[input]).correct,want,'two variables '+input);
assert.ok(C.check(blend,['283+x']).message.includes('u: This answer should not contain the variable x'));
console.log(`Passed ${rounded} rounded-decimal cases, tolerance edge cases, and LaTeX/Unicode input cases.`);
console.log(`Passed ${count} correct-answer cases, ${count} incorrect-answer cases, empty-input cases, equivalent potentials, parser precedence, and rejection tests.`);
