"""Offline checks for the deployed static pages. python build/check.py dist"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import sys

root = Path(sys.argv[1] if len(sys.argv)>1 else 'dist').resolve()
files = [p for p in root.rglob('*.html') if '_build' not in p.relative_to(root).parts]
class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.urls, self.refs, self.headings, self.forms, self.buttons = [], [], [], [], [], []
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if t=='h1':self.headings.append(t)
        if t=='img':assert a['alt'] and a['width'] and a['height']
        if t=='form':self.forms.append(a['data-kind'])
        if a.get('name')=='channel':self.buttons.append(a.get('value'))
        for key in ('aria-labelledby','aria-describedby','aria-controls','for'):
            if key in a: self.refs.extend(a[key].split())
        for key in ('src','href','action'):
            if key in a:self.urls.append(a[key])
reports={}
for f in files:
    html=f.read_text()
    parser=Check()
    parser.feed(html)
    reports[f]=parser
    assert len(parser.ids)==len(set(parser.ids)), (f,Counter(parser.ids))
    assert len(parser.headings)==1, f
    assert not set(parser.refs)-set(parser.ids), (f,set(parser.refs)-set(parser.ids))
    assert parser.buttons==['tg','vb']*len(parser.forms), f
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

