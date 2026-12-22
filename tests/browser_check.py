"""Open every page in headless Chromium/Chrome, use it as a student would, and check math, layout, and accessibility.

Usage: python3 tests/browser_check.py [page ...]   (needs chromium or google-chrome on PATH; no network)

Each page is loaded in a frame at the width of a phone. The script shows every hint, opens every worked step, submits
one wrong answer everywhere and one right answer, and then requires that

* MathJax reports no error, and every formula carries MathML for screen readers;
* axe-core (tests/vendor/axe.min.js) finds nothing against WCAG 2.1 Level A or AA, nor against its best practices;
* every answer box in a question has its own name, and every wrong answer is explained in the live region;
* at 320 px (which is 400% zoom on a 1280 px screen) and with the wider text spacing of WCAG 1.4.12, nothing scrolls
  sideways and no text is cut off.
"""
import http.server, json, os, re, shutil, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
AXE = ROOT / 'tests' / 'vendor' / 'axe.min.js'
SPACING = '*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}'
RUNNER = """<!doctype html><html lang="en"><title>runner</title><body style="margin:0"><script>
const wait=ms=>new Promise(r=>setTimeout(r,ms));
function open(width){return new Promise(resolve=>{
 const f=document.createElement('iframe');f.style.cssText='border:0;height:900px;width:'+width+'px';f.src='PAGE';document.body.append(f);
 f.onload=async()=>{for(let i=0;i<200&&!f.contentDocument.documentElement.dataset.mathReady;i++)await wait(100);resolve(f);};
});}
const past=d=>[...d.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>d.documentElement.clientWidth+2&&!e.closest('.scrolls,.table-wrap,.matrix-wrap,.sr-only,nav,mjx-assistive-mml')).map(e=>(e.closest('mjx-container')||e)).map(e=>(e.className||e.tagName)+' in '+(e.closest('[id]')||e).id+': '+e.textContent.trim().slice(0,30));
const sideways=d=>(d.documentElement.scrollWidth>d.documentElement.clientWidth+1?['the page scrolls sideways']:[]).concat(past(d).slice(0,4));
(async()=>{
 const out={};
 const f=await open(390),d=f.contentDocument,w=f.contentWindow;
 for(const b of d.querySelectorAll('[data-hint]'))for(let k=0;k<5&&b.getAttribute('aria-disabled')!=='true';k++)b.click();
 for(const x of d.querySelectorAll('details'))x.open=true;
 const expected=new Map((w.WORKBOOK?.weeks||[]).flatMap(k=>k.problems).flatMap(p=>p.questions).map(q=>[q.id,q]));
 const silent=[],unnamed=[];let first=true;
 for(const form of d.querySelectorAll('[data-answer-form]')){
  const q=expected.get(form.dataset.answerForm),cells=[...form.querySelectorAll('[data-cell]')],names=cells.map(c=>c.getAttribute('aria-label'));
  if(names.some(n=>!n||/[$\\\\_{}^]/.test(n))||new Set(names).size!==names.length)unnamed.push(q.id+': '+names.join(' | '));
  const right=q.kind==='choice'?null:q.kind==='matrix'?q.expected.flat():q.fields.map(x=>x.expected);
  if(q.kind==='choice')form.querySelectorAll('input')[q.expected==='0'?1:0].checked=true;
  else{cells.forEach((c,i)=>c.value=first?right[i]:'987654');first=false;}
  form.requestSubmit();
  if(!form.querySelector('.feedback').textContent.trim())silent.push(q.id);
 }
 await w.typesetCoastalMath();await wait(300);
 out.errors=d.querySelectorAll('mjx-merror').length;
 out.nomathml=[...d.querySelectorAll('mjx-container')].filter(m=>!m.querySelector('mjx-assistive-mml math')).length;
 out.formulas=d.querySelectorAll('mjx-container').length;out.silent=silent;out.unnamed=unnamed;
 out.right=d.querySelectorAll('.question.correct').length;out.forms=d.querySelectorAll('form').length;
 out.phone=sideways(d);
 const s=d.createElement('script');s.src='axe.min.js';d.head.append(s);await new Promise(r=>s.onload=r);
 const r=await w.axe.run(d,{runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','best-practice'],resultTypes:['violations','incomplete']});
 out.violations=r.violations.map(v=>({id:v.id,impact:v.impact,count:v.nodes.length,first:v.nodes.slice(0,3).map(n=>n.target.join(' ')+' :: '+(n.any[0]?.message||n.all[0]?.message||n.none[0]?.message||''))}));
 out.unsure=r.incomplete.map(v=>v.id+' ('+v.nodes.length+')');out.rules=r.passes?.length;
 f.remove();
 const g=await open(320),e=g.contentDocument;for(const x of e.querySelectorAll('details'))x.open=true;await wait(200);
 out.small=sideways(e);
 const style=e.createElement('style');style.textContent='SPACING';e.head.append(style);await wait(300);
 out.spaced=sideways(e).concat([...e.querySelectorAll('main p,main li,main h1,main h2,main h3,main h4,main button,main summary,main label,main a')].filter(x=>{const c=getComputedStyle(x);return (c.overflowX==='hidden'||c.overflowY==='hidden')&&(x.scrollWidth>x.clientWidth+1||x.scrollHeight>x.clientHeight+1)&&!x.closest('.sr-only');}).map(x=>x.className||x.tagName).slice(0,5));
 localStorage.clear();
 const p=document.createElement('pre');p.id='probe';p.textContent='PROBE'+JSON.stringify(out)+'END';document.body.replaceChildren(p);
})().catch(err=>{const p=document.createElement('pre');p.textContent='PROBE'+JSON.stringify({crash:String(err.stack||err)})+'END';document.body.replaceChildren(p);});
</script></body></html>"""


def faults(out, week):
    if 'crash' in out:
        return [out['crash']]
    bad = [f"axe {v['id']} ({v['impact']}, {v['count']}×): {v['first']}" for v in out['violations']]
    bad += [f'{out["errors"]} MathJax errors'] if out['errors'] else []
    bad += [f'{out["nomathml"]} formulas without MathML'] if out['nomathml'] else []
    bad += [f'no feedback for {out["silent"]}'] if out['silent'] else []
    bad += [f'unclear box names: {out["unnamed"]}'] if out['unnamed'] else []
    bad += ['the right answer was not accepted'] if week and out['right'] != 1 else []
    bad += [f'{label}: {out[key]}' for key, label in (('phone', 'past the edge at 390 px'), ('small', 'past the edge at 320 px'), ('spaced', 'cut off with wide text spacing')) if out[key]]
    return bad


def main():
    browser = shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome')
    if not browser:
        sys.exit('No Chromium or Chrome found.')
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp) / 'site'
        shutil.copytree(DIST, site)
        shutil.copy(AXE, site / 'axe.min.js')
        pages = sys.argv[1:] or sorted(p.name for p in DIST.glob('*.html'))
        for name in pages:
            (site / f'run-{name}').write_text(RUNNER.replace('PAGE', name).replace('SPACING', SPACING))

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args):
                super().__init__(*args, directory=str(site))
            def log_message(self, *args):
                pass

        def check(name):
            dom = subprocess.run([browser, '--headless=new', '--disable-gpu', '--no-sandbox', '--disable-dev-shm-usage', '--window-size=1000,1000', f'--user-data-dir={tmp}/{name}', '--virtual-time-budget=120000',
                                  '--dump-dom', f'http://127.0.0.1:{port}/run-{name}'], capture_output=True, text=True, timeout=400).stdout
            found = re.search(r'PROBE(\{.*?\})END', dom, re.S)
            import html
            return name, json.loads(html.unescape(found[1])) if found else {'crash': 'the page never finished'}

        failed = False
        with http.server.ThreadingHTTPServer(('127.0.0.1', 0), Quiet) as httpd:
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            port = httpd.server_address[1]
            with ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 1, len(pages))) as pool:
                for name, out in pool.map(check, pages):
                    bad = faults(out, name.startswith('week-'))
                    failed |= bool(bad)
                    print(f'{name}: ' + ('; '.join(bad) if bad else f'ok ({out["formulas"]} formulas, {out["forms"]} questions)') + (f' [to judge by eye: {", ".join(out["unsure"])}]' if out.get('unsure') else ''))
            httpd.shutdown()
    if failed:
        sys.exit('FAIL')
    print(f'PASS: {len(pages)} pages: math, MathML, WCAG 2.1 A and AA rules of axe-core, box names, feedback, 320 px, and wide text spacing.')


if __name__ == '__main__':
    main()
