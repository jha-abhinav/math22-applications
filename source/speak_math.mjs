#!/usr/bin/env node
/* Put every formula of workbook.json into words, for the screen-reader tags of the PDFs.

   Writes source/speech.json, a list "TeX": "words" that is kept in the repository, so that building the PDFs needs Node
   packages only when a formula is new:  npm install --prefix source && node source/speak_math.mjs
   The words come from the Speech Rule Engine (its ClearSpeak rules). The two lists below change its reading where a
   mathematician would say something else. */
import {readFileSync, writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
const require = createRequire(import.meta.url);
const {mathjax} = require('mathjax-full/js/mathjax.js'), {TeX} = require('mathjax-full/js/input/tex.js');
const {AllPackages} = require('mathjax-full/js/input/tex/AllPackages.js'), {liteAdaptor} = require('mathjax-full/js/adaptors/liteAdaptor.js');
const {RegisterHTMLHandler} = require('mathjax-full/js/handlers/html.js'), {SerializedMmlVisitor} = require('mathjax-full/js/core/MmlTree/SerializedMmlVisitor.js');
const {STATE} = require('mathjax-full/js/core/MathItem.js');
const SRE = require('speech-rule-engine');
const here = new URL('.', import.meta.url);

const word = w => `\\text{ ${w} }`;
const NAMES = {tr: 'trace of', Nul: 'null space of', Col: 'column space of', rank: 'rank of', span: 'span of'};

/* before: what the TeX means here */
const chemistry = t => {
  let found = false;
  t = t.replace(/\\mathrm\{((?:[^{}]|\{[^{}]*\})*)\}/g, (all, body) => {
    if (!/[A-Z]/.test(body)) return all;
    found = true;
    return word(body.replace(/\\to/g, ' yields ').replace(/\+/g, ' plus ').replace(/\\tfrac12/g, ' one half ').replace(/\\cdot/g, ' dot ')
      .replace(/_\{?(\d+)\}?/g, ' $1 ').replace(/([a-z\d])(?=[A-Z])/g, '$1 ').replace(/([A-Z])(?=[A-Z])/g, '$1 ').trim());
  });
  return found ? t.replace(/\\to/g, word('yields')).replace(/\+/g, word('plus')) : t;
};
const before = t => chemistry(t)
  .replace(/\\,|\\;|\\!/g, ' ')
  .replace(/(\\mathbf \w|\\rangle|\\nabla \w|\\overrightarrow\{\w+\}|\))\s*\\cdot(?=\s*(\\mathbf|\\langle|\\overrightarrow|\(-?(?:\\mathbf|\\langle)))/g, '$1\\star')  // a dot product
  .replace(/\\nabla (\w)\s*\\cdot/g, '\\nabla $1\\star')
  .replace(/(\\mathbf \w|\\overrightarrow\{\w+\})\s*\\times/g, '$1\\ast')                    // a cross product
  .replace(/\\overrightarrow\{(\w)(\w)\}/g, '\\mathbf{$1}\\mathbf{$2}')
  .replace(/((?:\\varphi|\\lambda|\\lambda M|\\pi(?:\^2)?|\\circ|\be\^\{-1\}|(?<![\^\\_])\b(?:A(?:\^\w)?|R(?:\^T)?|K|H|D|N|x|y|a|ab|k|a b|[cx]_\d)|\dx|\\pi D|\)H)\s*)(?=\\big\(|\\left\(|\(|\\langle)/g, '$1\\times ')  // not a function
  .replace(/(c)(?=\(N)|(T)(?=\(S-)/g, '$1$2\\times ')
  .replace(/\\operatorname\{(\w+)\}/g, (_, x) => word(NAMES[x] || x))
  .replace(/\\mid/g, word('augmented by'));

/* after: how it sounds */
const after = s => s
  .replace(/lamda/g, 'lambda').replace(/almost equals/g, 'is approximately').replace(/partial differential/g, 'partial').replace(/\bl n\b/g, 'natural log of')
  .replace(/star operator|\bstar\b/g, 'dot').replace(/asterisk operator|\basterisk\b|\bast\b/g, 'cross').replace(/\bnormal /g, '')
  .replace(/(raised )?to the composed with power/g, 'degrees')
  .replace(/(raised )?to the T power/g, 'transpose')
  .replace(/([A-Z](?: sub \d)?|close paren) to the negative 1 power/g, '$1 inverse')
  .replace(/bold 0/g, 'the zero vector').replace(/bold r( prime)?( times| of)? (open paren )?t( close paren)?(?!\w)/g, 'vector r$1 of t').replace(/bold P bold ([QR])/g, 'vector P $1').replace(/bold (italic )?/g, 'vector ')
  .replace(/the absolute value of (vector \w(?! dot)|left angle bracket|the gradient)/g, 'the length of $1')
  .replace(/nabla (\w) of (?=open paren)/g, 'the gradient of $1 at ').replace(/nabla/g, 'the gradient of')
  .replace(/lim over (.*?) right arrow (.*?) of /g, 'the limit as $1 approaches $2 of ').replace(/ colon /g, ' to ').replace(/triangle/g, 'delta')
  .replace(/\b([LT]) times open paren (?=vector|r vector)/g, '$1 of open paren ').replace(/\bg of (?=T|vector)/g, 'g ').replace(/(\d) the arc/g, '$1 times the arc')
  .replace(/ (of )?slash /g, ' divided by ')
  .replace(/\s+/g, ' ').trim();

RegisterHTMLHandler(liteAdaptor());
const doc = mathjax.document('', {InputJax: new TeX({packages: AllPackages.filter(p => p !== 'bussproofs')})}), mathml = new SerializedMmlVisitor();
await SRE.setupEngine({locale: 'en', domain: 'clearspeak', style: 'Matrix_SpeakColNum', modality: 'speech'}); await SRE.engineReady();

const files = process.argv.slice(2), formulas = new Set();
const collect = x => typeof x === 'string' ? [...x.matchAll(/\$([^$]+)\$/g)].forEach(m => formulas.add(m[1])) : x && typeof x === 'object' && Object.values(x).forEach(collect);
collect(JSON.parse(readFileSync(files[0] || new URL('../workbook.json', here))));
const said = {};
for (const t of [...formulas].sort()) {
  const m = mathml.visitTree(doc.convert(before(t), {display: false, end: STATE.CONVERT}));
  if (m.includes('merror')) throw new Error(`Cannot read ${t}`);
  said[t] = after(SRE.toSpeech(m));
}
writeFileSync(files[1] || new URL('speech.json', here), JSON.stringify(said, null, 0).replace(/","/g, '",\n"') + '\n');
console.log(`Put ${formulas.size} formulas into words.`);
