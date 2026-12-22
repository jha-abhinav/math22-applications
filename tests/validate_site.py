"""Validate static pages, assets, downloads, content consistency, and project-subpath links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, urljoin, unquote
import json, re
ROOT = Path(__file__).resolve().parents[1]; DIST = ROOT / 'dist'
assert not list(DIST.glob('browser-qa*.html')), 'Remove temporary QA pages'
data = json.loads((ROOT / 'workbook.json').read_text())  # full content; the site ships a slim copy
raw = (DIST / 'assets/workbook.js').read_text(); slim = json.loads(re.sub(r';\s*$', '', re.sub(r'^window\.WORKBOOK=', '', raw)))
assert slim == {'weeks': [{'week': w['week'], 'problems': [{'id': p['id'], 'questions': [{k: v for k, v in q.items() if k != 'prompt'} for q in p['questions']]} for p in w['problems']]} for w in data['weeks']]}, 'assets/workbook.js is out of date'
assert [w['week'] for w in data['weeks']] == list(range(2, 11))
used = {k for w in data['weeks'] for p in w['problems'] for k in p['sources']}
assert set(data['sources']) == used, ('unused or missing sources', set(data['sources']) ^ used)
for w in data['weeks']:
    assert {k for p in w['problems'] for k in p['sources']} == set(w['sources']), ('week source list', w['week'])
def text(step):
    return step['scene'] + ' ' + step['algebra']
def words(text):
    return len(re.sub(r'\$[^$]*\$', 'x', text).split())
WORDS = {w: float(n) for n, w in enumerate('one two three four five six seven eight nine ten'.split(), 1)} | {'half': 0.5}
def numbers(text):
    text = re.sub(r'\\[td]?frac(\d)(\d)', r'\1 \2', text)  # \tfrac29 is 2 over 9
    return {n for w, n in WORDS.items() if re.search(rf'\b{w}\b', text, re.I)} | {float(x) for x in re.findall(r'(?<![\d.])\d+(?:\.\d+)?', re.sub(r'(?<=\d)(\{,\}|,)(?=\d{3})', '', text))}
def unshown(p, s, alone=False):
    """Numbers a stored answer is computed from that the student has not met: not published at the top of the problem, not in
    this step, not in an earlier one. With alone=True, only the step itself counts."""
    checks = [q for q in p['questions'] if q['id'] in s['checks']]
    earlier = [t for e in p['steps'][:p['steps'].index(s)] for t in [text(e), *e['worked'], *(q['prompt'] for q in p['questions'] if q['id'] in e['checks'])]]
    before = [] if alone else [*p['modelSpec']['data'], *p['modelSpec']['assume'], *earlier]
    shown = numbers(' '.join([*before, text(s), *(q['prompt'] for q in checks)]))
    shown |= {x / 100 for x in shown} | {24.0, 100.0, 1000.0, 180.0}  # hours, percentages, unit conversions, degrees
    if any('_{' in t for t in [text(s), *earlier]): shown |= {1.0, 2.0}  # atoms per molecule, read from a formula such as CO2
    formulas = [e for q in checks if q['kind'] in ('number', 'fields') for e in ([q['expected']] if q['kind'] == 'number' else [f['expected'] for f in q['fields']])]
    formulas += [e for q in checks if q['kind'] == 'matrix' for row in q['expected'] for e in row]
    formulas = [re.sub(r'\d+\.\d{10,}|\^\(?-?[\d.]+', '', e) for e in formulas]  # exponents, and full-precision values: computed results, checked in validate_math.py
    return {x for e in formulas if re.search(r'\d\S*[-+*/]', e) and not re.fullmatch(r'-?\d+/\d+', e) for x in numbers(e) - shown}
problems = [p for w in data['weeks'] for p in w['problems']]
questions = [q for p in problems for q in p['questions']]
assert len(problems) == 27 and len({q['id'] for q in questions}) == len(questions)
assert all(1 <= len(q['hints']) <= 2 if 'steps' in p else len(q['hints']) == 2 for p in problems for q in p['questions'])
for p in problems:
    if 'steps' in p:  # one line of reasoning: every paragraph of paper work is followed by its own check
        assert p['modelSpec'].get('data') and p['modelSpec'].get('assume'), (p['id'], 'starting values')
        assert 'model' not in p['modelSpec'], (p['id'], 'the model is what the first step asks for; do not print it above')
        assert 'work' not in p and 'reflection' not in p, (p['id'], 'paper work belongs in a checked step')
        assert [c for s in p['steps'] for c in s['checks']] == [q['id'] for q in p['questions']], (p['id'], 'checks out of order')
        assert sum(s['picture'] for s in p['steps']) == 1, (p['id'], 'the figure belongs to exactly one step')
        assert len(p['views']) == 2, (p['id'], 'names for the two sides of the problem')
        for s in p['steps']:
            assert s['checks'] and s['worked'] and s['title'], (s['id'], 'needs a check and a worked version')
            assert 5 <= words(s['scene']) <= 45 and words(s['algebra']) <= 50, (s['id'], 'paragraph words', words(s['scene']), words(s['algebra']))
            assert max(words(q['prompt']) for q in p['questions'] if q['id'] in s['checks']) <= 45, (s['id'], 'question too long')
            assert sum(map(words, s['worked'])) <= 90, (s['id'], 'worked step words')
            assert not unshown(p, s), (s['id'], 'needs numbers that are neither published values nor results of an earlier step', unshown(p, s))
            asked = text(s) + ' '.join(q['prompt'] for q in p['questions'] if q['id'] in s['checks'])
            assert s is p['steps'][0] or '[[data]]' in asked or re.search(r'Steps? \d', asked) or not unshown(p, s, alone=True), (s['id'], 'does not say where its data is')
        assert any(s['algebra'] for s in p['steps']), (p['id'], 'no step shows the linear algebra')
        assert any(re.search(r'\bwhy\b', q['prompt'], re.I) for q in p['questions']), (p['id'], 'ask at least one why')
        assert p['closing'] and words(p['closing']) <= 60 and p['model'], p['id']
        for q in p['questions']:  # a row with one nonzero entry matches every other such row, so it cannot be compared up to a multiple
            if q['kind'] == 'matrix' and q['compare'] == 'rows':
                assert all(row[-1] in ('0',) or any(x != '0' for x in row[:-1]) for row in q['expected']), (q['id'], 'compare entries instead')
    else:
        assert all(p['modelSpec'].get(k) for k in ('data', 'assume', 'model')), (p['id'], 'model panel')
        assert 3 <= len(p['work']) <= 6, (p['id'], 'checklist length')
        assert p['solution'] and p['reflection'] and p['discussionSolution'] and p['model'], p['id']
    assert (DIST / 'assets/figures' / (p['figure']['file'] + '.svg')).is_file() and p['figure']['alt'], (p['id'], 'figure')
    ph = p.get('photo') or {}
    assert all(ph.get(k) for k in ('file', 'alt', 'credit', 'license', 'page')) and 'licenseUrl' in ph, (p['id'], 'photo metadata')
    assert ph['license'] in {'Public domain', 'CC0', 'CC BY 2.0', 'CC BY 3.0', 'CC BY 4.0', 'CC BY-SA 2.0', 'CC BY-SA 2.5', 'CC BY-SA 3.0', 'CC BY-SA 4.0'}, (p['id'], 'photo license', ph['license'])
    assert ph['page'].startswith('https://commons.wikimedia.org/wiki/File:'), (p['id'], 'photo source page')
    assert (ph['licenseUrl'].startswith('https://creativecommons.org/') if ph['license'] != 'Public domain' else not ph['licenseUrl']), (p['id'], 'photo license URL')
    assert ph['file'] == p['id'] + '.jpg', (p['id'], 'photo file name')
    photo_path = DIST / 'assets/photos' / ph['file']
    assert photo_path.is_file() and photo_path.stat().st_size > 1000 and photo_path.read_bytes().startswith(b'\xff\xd8'), (p['id'], 'photo file')
    n_words = len(re.sub(r'\$[^$]*\$', 'x', p['context']).split()); assert (30 if 'steps' in p else 60) <= n_words <= (70 if 'steps' in p else 140), (p['id'], 'context words', n_words)
    for q in p['questions']:
        if q['kind'] == 'choice': assert 0 <= int(q['expected']) < len(q['options'])
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []; self.ids = []; self.forms = []; self.images = []; self.solutions = []; self.discussions = 0
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if 'id' in d: self.ids.append(d['id'])
        for a in ('href', 'src'):
            if a in d: self.links.append(d[a])
        if tag == 'img': self.images.append(d)
        if 'data-answer-form' in d: self.forms.append(d['data-answer-form'])
        if 'data-solution' in d: self.solutions.append(d['data-solution'])
        if 'discussion-answer' in (d.get('class') or ''): self.discussions += 1
pages = {}
for path in DIST.glob('*.html'):
    parser = Page(); parser.feed(path.read_text()); pages[path.name] = parser
    assert len(parser.ids) == len(set(parser.ids)), (path, 'duplicate IDs')
    assert all(image.get('alt') for image in parser.images), (path, 'missing alt')
    assert '<iframe' not in path.read_text(), (path, 'external embed')
assert len(pages) == 12, (len(pages), 'expected home, sources, acknowledgements, and nine weeks')
assert len(list((DIST / 'assets/photos').glob('*.jpg'))) == len(problems), 'photo files'
links = 0
for filename, page in pages.items():
    for link in page.links:
        parsed = urlparse(link)
        if parsed.scheme or parsed.netloc: continue
        assert not parsed.path.startswith('/'), (filename, 'root-relative link breaks project Pages', link)
        resolved = (DIST / unquote(parsed.path or filename)).resolve()
        assert resolved.is_relative_to(DIST.resolve()), (filename, 'link escapes site', link)
        assert resolved.is_file(), (filename, 'missing file', link)
        hosted = urljoin('https://example.github.io/math22-applications/' + filename, link)
        assert urlparse(hosted).path.startswith('/math22-applications/'), (filename, 'project subpath', link)
        if parsed.fragment and resolved.suffix == '.html':
            assert unquote(parsed.fragment) in pages[resolved.name].ids, (filename, 'missing anchor', link)
        links += 1
for week in data['weeks']:
    n = week['week']; page = pages[f'week-{n:02d}.html']
    assert page.forms == [q['id'] for p in week['problems'] for q in p['questions']]
    want = [i for p in week['problems'] for i in ([s['id'] for s in p['steps']] if 'steps' in p else [p['id']])]
    assert page.solutions == want and page.discussions == sum('steps' not in p for p in week['problems']), (n, 'solutions')
    html = (DIST / f'week-{n:02d}.html').read_text(encoding='utf-8')
    assert 'class="week-idea"' in html and 'Key facts' in html, (n, 'week overview')
    assert html.count('class="problem-photo"') == 3, (n, 'problem photos')
    ow = len(re.sub(r'\$[^$]*\$', 'x', week['overview']).split()); assert (30 <= ow <= 80) if any('steps' in p for p in week['problems']) else (100 <= ow <= 180), (n, 'overview words', ow)
    for suffix in ('', '_solutions'):
        pdf = DIST / 'downloads' / f'application_worksheet_week_{n:02d}{suffix}.pdf'
        assert pdf.read_bytes().startswith(b'%PDF-'), pdf
for key in data['sources']: assert (DIST / 'downloads/data' / f'{key}.csv').is_file()
assert (DIST / '.nojekyll').exists() and (DIST / 'LICENSE.txt').is_file()
assert 'image-credits' in pages['sources.html'].ids and (DIST / 'sources.html').read_text().count('Resized for this site.') == len(problems), 'image credits'
for file in DIST.rglob('*'): assert not file.is_symlink(), file
MJ = DIST / 'assets/vendor/mathjax'; manifest = json.loads((MJ / 'manifest.json').read_text())
for name, size in manifest['files'].items(): assert (MJ / name).is_file() and (MJ / name).stat().st_size == size, ('MathJax bundle', name)
config = (DIST / 'assets/mathjax-config.js').read_text()
for component in re.findall(r"'((?:input|output)/[\w-]+)'", config): assert (MJ / (component + '.js')).is_file(), ('MathJax component', component)
assert not re.search(r'https?:|//[a-z]', config), 'MathJax must stay self-hosted'
ML = DIST / 'assets/vendor/mathlive'
assert (ML / 'mathlive.min.js').is_file() and (ML / 'LICENSE.txt').is_file() and len(list((ML / 'fonts').glob('*.woff2'))) >= 19, 'MathLive bundle'
assert 'math22-several-variables-v1' in (DIST / 'assets/app.js').read_text(), 'storage key must differ from the Math 23B site (same github.io origin)'
print(f"PASS: 12 pages, 27 problems, 27 photos, {len(questions)} answer checks, 18 PDF downloads, {len(data['sources'])} CSV datasets, {links} local links/assets, and GitHub project-subpath compatibility.")
