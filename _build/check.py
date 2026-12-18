"""Offline checks for the deployed static pages. python build/check.py dist"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import sys
import re

root = Path(sys.argv[1] if len(sys.argv)>1 else 'dist').resolve()
files = [p for p in root.rglob('*.html') if '_build' not in p.relative_to(root).parts]
class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.urls, self.refs, self.headings, self.forms, self.buttons = [], [], [], [], [], []
        self.robots, self.descriptions = [], []
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=='html':assert a.get('lang')=='ru-BY'
        if t=='meta' and a.get('name')=='robots':self.robots.append(a['content'])
        if t=='meta' and a.get('name')=='description':self.descriptions.append(a['content'])
        if 'id' in a:self.ids.append(a['id'])
        if t=='h1':self.headings.append(t)
        if t=='img':assert a['alt'] and a['width'] and a['height']
        if t=='form':self.forms.append(a['data-kind'])
        if t=='button' and a.get('type')=='submit': self.buttons.append(t)
        for key in ('aria-labelledby','aria-describedby','aria-controls','for'):
            if key in a: self.refs.extend(a[key].split())
        for key in ('src','href','action'):
            if key in a:self.urls.append(a[key])
reports={}
titles, descriptions = set(), set()
for f in files:
    html=f.read_text()
    parser=Check()
    parser.feed(html)
    reports[f]=parser
    if f==root/'index.html':
        assert html.count('id="parking-brake"')==1 and html.count('name="parking-type"')==2
        assert html.count('class="guide-link"')==2 and html.count('class="step-mark"')==4
        assert 'тросов ручного и электронного стояночного тормоза' in html
    for form in re.findall('<form .*?</form>',html,re.S):
        assert 'method="post"' in form and 'mailto:' not in html and 'disabled>Отправить' in form and '<select' not in form
        assert re.findall(' name="(.*?)"',form)==['phone','model','issue'],f
        assert form.count('<button')==1 and '>Отправить</button>' in form
        assert 'readonly' not in form and form.count(' required ')==3 and 'type="tel"' in form
    assert 'section information"><div class="wrap split">' not in html
    if f.name=='remont-trosov.html':
        assert html.count('class="advice"')==3 and html.count('<details>')==6
    assert len(parser.ids)==len(set(parser.ids)), (f,Counter(parser.ids))
    assert len(parser.headings)==1, f
    title=re.findall(r'<title>([^<]+)</title>',html)
    assert len(title)==1 and title[0].strip() and title[0] not in titles,f
    titles.add(title[0])
    assert parser.robots==['noindex,follow'],('preview must stay noindex',f)
    assert len(parser.descriptions)==1 and parser.descriptions[0].strip() and parser.descriptions[0] not in descriptions,f
    descriptions.add(parser.descriptions[0])
    assert not set(parser.refs)-set(parser.ids), (f,set(parser.refs)-set(parser.ids))
    assert len(parser.buttons)==len(parser.forms), f
    assert 'data-number="+375295708247"' in html and 'https://t.me/+375295708247' in html and 'viber://chat?number=%2B375295708247' in html
    assert 'github.com/' not in html and '@/' not in html
for f,parser in reports.items():
    for href in parser.urls:
        parts=urlsplit(href)
        if parts.scheme in ('https','tel','viber'):continue
        assert not parts.scheme and not href.startswith('/'),(f,href)
        target=(f.parent/parts.path).resolve() if parts.path else f
        assert target.is_relative_to(root) and target.is_file(),(f,href)
        if parts.fragment:assert parts.fragment in reports[target].ids,(f,href)
print(len(files),'pages,',sum(len(p.urls) for p in reports.values()),'URLs,',sum(len(p.forms) for p in reports.values()),'form instances. Checks passed.')

