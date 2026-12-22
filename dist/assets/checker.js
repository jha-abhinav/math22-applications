/* Elementary expression parser. No eval, Function constructor, network, or dependencies. */
(function(root){
'use strict';
const functions={sqrt:Math.sqrt,sin:Math.sin,cos:Math.cos,tan:Math.tan,exp:Math.exp,log:Math.log,ln:Math.log,abs:Math.abs,asin:Math.asin,acos:Math.acos,atan:Math.atan};
const variables=new Set(['x','y','z','u','v','w','r','t','a','b','h','c','phi','theta','rho']);
function normalize(input){
 let text=String(input).trim();
 if(text.length>500)throw Error('Please use an expression shorter than 500 characters.');
 if(/\\placeholder/.test(text))throw Error('Fill in every empty box in your answer.');
 // Plain-text symbols students may paste or type.
 text=text.replace(/\$/g,'').replace(/[−–]/g,'-').replace(/[×·∙⋅]/g,'*').replace(/π/g,' pi ').replace(/θ/g,' theta ').replace(/[φϕ]/g,' phi ').replace(/ρ/g,' rho ').replace(/²/g,'^2').replace(/³/g,'^3').replace(/⁴/g,'^4').replace(/√\s*\(/g,' sqrt(').replace(/√\s*([0-9.]+|[a-z]+)/g,' sqrt($1)');
 // LaTeX, including what the visual math editor produces.
 text=text.replace(/\\(?:left|right|displaystyle|textstyle)(?![a-z])/gi,'').replace(/\\(?:[,;:! ]|q?quad(?![a-z]))/g,' ').replace(/\\(?:mathrm|operatorname|mathit|text)\s*\{([^{}]*)\}/g,' $1 ').replace(/\\exponentialE(?![a-z])/g,' e ').replace(/\\[dt]frac/g,'\\frac').replace(/\\(?:cdot|times|ast)(?![a-z])/g,'*').replace(/\\div(?![a-z])/g,'/');
 for(let i=0;i<12;i++){
  const before=text;
  text=text.replace(/\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g,'(($1)/($2))').replace(/\\sqrt\s*\[([^\[\]{}]*)\]\s*\{([^{}]*)\}/g,'(($2)^(1/($1)))').replace(/\\sqrt\s*\{([^{}]*)\}/g,' sqrt($1)');
  if(text===before)break;
 }
 text=text.replace(/\\(?:var)?(phi|theta|rho|pi)(?![a-z])/gi,(m,g)=>' '+g.toLowerCase()+' ').replace(/\\(sqrt|sin|cos|tan|exp|log|ln|abs|arcsin|arccos|arctan)(?![a-z])/g,(m,g)=>' '+({arcsin:'asin',arccos:'acos',arctan:'atan'}[g]||g)+' ').replace(/[{}]/g,m=>m==='{'?'(':')');
 const unknown=text.match(/\\[a-zA-Z]+/);
 if(unknown)throw Error('The checker does not know “'+unknown[0]+'”. Try plain forms such as sqrt(2), pi, phi, or 3/2.');
 return text.toLowerCase();
}
function tokenize(input){
 const text=normalize(input),tokens=[];let i=0;
 while(i<text.length){
  const rest=text.slice(i);if(/^\s/.test(rest)){i++;continue;}
  const num=rest.match(/^(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?/);
  if(num){tokens.push({type:'number',value:Number(num[0])});i+=num[0].length;continue;}
  const word=rest.match(/^[a-z]+/);
  if(word){
   const value=word[0];i+=value.length;
   if(value==='pi'||value==='e'||functions[value]||variables.has(value))tokens.push({type:'id',value});
   else if([...value].every(ch=>variables.has(ch)))for(const ch of value)tokens.push({type:'id',value:ch});
   else throw Error('Unknown name “'+value+'”. Use the stated variables and supported functions.');
   continue;
  }
  if('+-*/^()'.includes(text[i])){tokens.push({type:text[i],value:text[i]});i++;continue;}
  throw Error('Use numbers and mathematical expressions only; leave out units.');
 }
 tokens.push({type:'end'});return tokens;
}
function evaluate(input,env={}){
 const ts=tokenize(input);let pos=0,depth=0,ops=0;
 const peek=()=>ts[pos].type;
 function safe(fn){if(++depth>70||++ops>1500)throw Error('This expression is too complex.');try{return fn();}finally{depth--;}}
 function primary(){return safe(()=>{
  const token=ts[pos++];
  if(token.type==='number')return token.value;
  if(token.type==='('){const x=add();if(peek()!==')')throw Error('Check your parentheses.');pos++;return x;}
  if(token.type==='id'){
   if(token.value==='pi')return Math.PI;if(token.value==='e')return Math.E;
   if(functions[token.value]){if(peek()==='id'&&!functions[ts[pos].value]){const x=power();return functions[token.value](x);}if(peek()!=='(')throw Error('Use parentheses after '+token.value+'.');pos++;const x=add();if(peek()!==')')throw Error('Check your function parentheses.');pos++;return functions[token.value](x);}
   if(Object.prototype.hasOwnProperty.call(env,token.value))return env[token.value];
   throw Error('This answer should not contain the variable '+token.value+'.');
  }
  throw Error('Enter a complete expression, such as 3/2 or sqrt(2).');
 });}
 function power(){let x=primary();if(peek()==='^'){pos++;x=Math.pow(x,unary());}return x;}
 function unary(){return safe(()=>{if(peek()==='+'){pos++;return unary();}if(peek()==='-'){pos++;return -unary();}return power();});}
 function multiply(){let x=unary();while(true){if(peek()==='*'){pos++;x*=unary();}else if(peek()==='/'){pos++;x/=unary();}else if(['number','id','('].includes(peek())){x*=unary();}else break;}return x;}
 function add(){let x=multiply();while(peek()==='+'||peek()==='-'){const op=ts[pos++].type,y=multiply();x=op==='+'?x+y:x-y;}return x;}
 if(peek()==='end')throw Error('Enter an answer first.');const result=add();
 if(peek()!=='end')throw Error('Check for extra symbols or unmatched parentheses.');
 if(!Number.isFinite(result))throw Error('The expression is not finite at the values being checked.');return result;
}
// A numerical answer is correct when it agrees with the exact value to n decimal places,
// i.e. lies within half a unit of the n-th decimal place (default n = 2; a question may override).
function decimalClose(value,exact,places){
 return Math.abs(value-exact)<=0.5*Math.pow(10,-places)*(1+1e-9)+1e-12*Math.abs(exact);
}
// Two decimal places, except that answers smaller than 0.1 need two significant digits
// (otherwise 0 would count as correct for an answer like 0.002).
function defaultPlaces(exact){const a=Math.abs(exact);return a>=0.1||a===0?2:1-Math.floor(Math.log10(a));}
// Several boxes checked together. A cell that does not parse is reported by name and nothing is graded.
function readCell(text,name,env){
 try{return evaluate(text,env);}catch(error){throw Error(name+': '+error.message);}
}
// Matrices arrive as rows of strings. With compare 'rows', each row stands for an equation, so any nonzero
// multiple of the expected row is the same equation and is accepted; otherwise entries are compared one by one.
function checkMatrix(question,input){
 const rows=question.expected,name=i=>'row '+(question.rows?.[i]??i+1);
 const cells=rows.map((row,i)=>row.map((_,j)=>String(input?.[i]?.[j]??'').trim()));
 if(cells.every(row=>row.every(cell=>!cell)))return {correct:false,invalid:true,message:'Enter an answer first.'};
 if(cells.some(row=>row.some(cell=>!cell)))return {correct:false,invalid:true,message:'Fill in every entry; write 0 where a term is missing.'};
 const got=cells.map((row,i)=>row.map((cell,j)=>readCell(cell,name(i)+', entry '+(j+1)))),want=rows.map(row=>row.map(cell=>evaluate(cell)));
 const ok=want.map((row,i)=>{
  if(question.compare!=='rows')return row.every((x,j)=>decimalClose(got[i][j],x,question.decimals??defaultPlaces(x)));
  const k=row.reduce((best,x,j)=>Math.abs(x)>Math.abs(row[best])?j:best,0),scale=got[i][k]/row[k];
  return Math.abs(scale)>1e-9&&row.every((x,j)=>Math.abs(got[i][j]-scale*x)<=1e-6*Math.abs(scale*row[k]));
 });
 return {correct:ok.every(Boolean),invalid:false,wrong:ok.flatMap((v,i)=>v?[]:[i]),names:rows.map((_,i)=>name(i))};
}
// Named boxes: a number, or (when the box lists sample points) a formula compared at those points.
function checkFields(question,input){
 const fields=question.fields,cells=fields.map((_,i)=>String(input?.[i]??'').trim());
 if(cells.every(cell=>!cell))return {correct:false,invalid:true,message:'Enter an answer first.'};
 if(cells.some(cell=>!cell))return {correct:false,invalid:true,message:'Fill in every box.'};
 const ok=fields.map((field,i)=>{
  if(field.at){
   const at=field.at,want=at.map(env=>evaluate(field.expected,env)),size=Math.max(...want.map(Math.abs));
   return at.map(env=>readCell(cells[i],field.name,env)).every((x,k)=>Math.abs(x-want[k])<=1e-3*size);
  }
  const exact=evaluate(field.expected);return decimalClose(readCell(cells[i],field.name),exact,field.decimals??defaultPlaces(exact));
 });
 return {correct:ok.every(Boolean),invalid:false,wrong:ok.flatMap((v,i)=>v?[]:[i]),names:fields.map(field=>field.name)};
}
function check(question,input){
 try{
  if(question.kind==='choice'){
   if(input===null||input===undefined||input==='')return {correct:false,invalid:true,message:'Choose an answer first.'};
   return {correct:String(input)===String(question.expected),invalid:false};
  }
  if(question.kind==='matrix')return checkMatrix(question,input);
  if(question.kind==='fields')return checkFields(question,input);
  throw Error('Unknown kind of question.');
 }catch(error){return {correct:false,invalid:true,message:error.message};}
}
const api={evaluate,check,defaultPlaces};root.AnswerChecker=api;if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
