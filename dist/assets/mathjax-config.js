/* Self-hosted MathJax: no CDN, API key, or root-relative paths. */
(function(){
 const base=new URL('assets/vendor/mathjax/',document.baseURI).href.replace(/\/$/,'');
 window.MathJax={
  loader:{paths:{mathjax:base},load:['input/tex-full','output/chtml','a11y/assistive-mml']},
  tex:{inlineMath:[['\\(','\\)'],['$','$']],displayMath:[['\\[','\\]'],['$$','$$']],processEscapes:true,tags:'none'},
  chtml:{fontURL:base+'/output/chtml/fonts/woff-v2',scale:1,matchFontHeight:false},
  options:{renderActions:{addMenu:[0,'','']}},
  startup:{ready(){
   MathJax.startup.defaultReady();
   MathJax.startup.promise.then(()=>{
    document.documentElement.dataset.mathReady='true';
    document.dispatchEvent(new CustomEvent('coastal-math-ready'));
    makeScrollersReachable();
   });
  }}
 };
 // A formula or table that is wider than its place scrolls sideways; then the keyboard must be able to reach it.
 function makeScrollersReachable(){
  for(const box of document.querySelectorAll('mjx-container,.matrix-wrap,.table-wrap')){
   if(box.closest('[aria-hidden]'))continue;
   const wide=box.scrollWidth>box.clientWidth+1;
   box.classList.toggle('scrolls',wide);
   if(wide)box.tabIndex=0;else box.removeAttribute('tabindex');
  }
 }
 addEventListener('resize',makeScrollersReachable);document.addEventListener('toggle',makeScrollersReachable,true);
 document.fonts?.addEventListener('loadingdone',makeScrollersReachable);  // a math font changes the widths when it arrives
 window.typesetCoastalMath=function(element){
  if(window.MathJax&&MathJax.startup&&MathJax.startup.promise){
   return MathJax.startup.promise.then(()=>MathJax.typesetPromise(element?[element]:undefined)).then(makeScrollersReachable).catch(()=>{});
  }
  return Promise.resolve();
 };
})();
