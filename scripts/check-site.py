#!/usr/bin/env python3
"""Static company/product boundary and accessible-content regression checks."""
from pathlib import Path
from html.parser import HTMLParser
import json,re,hashlib
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'data/site-navigation.json').read_text())
assert [x['label']for x in d['company']]==['Home','Products','About','Contact']
assert [x['label']for x in d['product']]==['Overview','Features','Roadmap','Support','Privacy','Aflow Labs']
assert [x['label']for x in d['footerGroups']]==['Aflow Read','DwellCheck','Company']
class Page(HTMLParser):
 def __init__(self):
  super().__init__()
  self.h1=0
  self.main=0
  self.summaries=0
  self.images=[]
  self.canonical=[]
  self.structured=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='h1':self.h1+=1
  if t=='main':self.main+=1
  if t=='summary':self.summaries+=1
  if t=='img':assert a.get('alt')is not None;self.images.append(a)
  if t=='link' and a.get('rel')=='canonical':
   self.canonical.append(a['href'])
  if t=='script':
   if a=={'type':'application/ld+json'}:
    self.structured.append(a)
   else:
    assert a.get('src')=='/assets/navigation.js' and 'defer' in a
  assert not any(k.lower().startswith('on')for k in a),'unclassified inline behavior'
canonical_urls = []
for rel in ['index.html','aflow-read/index.html','aflow-read/roadmap/index.html','support/aflow-read/index.html','legal/aflow-read/privacy/index.html','privacy/index.html','support/index.html','terms/index.html']:
 text=(ROOT/rel).read_text();p=Page();p.feed(text)
 assert p.h1==1 and p.main==1,rel
 canonical = 'https://aflowlabs.com/' + rel.removesuffix('index.html')
 assert p.canonical == [canonical], rel
 canonical_urls.append(canonical)
 assert not p.structured or rel == 'aflow-read/index.html', rel
 assert 'Skip to content'in text and 'shared-shell-header'in text and 'shared-shell-footer'in text,rel
 assert p.summaries>=1 and 'aria-label='in text,rel
home=(ROOT/'index.html').read_text()
assert home.index('id="products"')<home.index('id="dwellcheck"')
assert 'In development'in home
product=(ROOT/'aflow-read/index.html').read_text()
publication=json.loads((ROOT/'data/aflow-read-roadmap.json').read_text())['publication']
if publication['phase']=='prelaunch':
 assert 'Preparing for launch'in home and 'Preparing for launch'in product
assert 'bookshelf-landscape-768.jpeg' in product and 'iphone-appearance-384.jpeg' in product
assert 'does not automatically synchronize your library or reading state'in product
for page in [home,product]:
 assert 'Available now on the App Store'in page and 'Preparing for launch'not in page
 assert 'download-on-the-app-store.svg'in page and 'https://apps.apple.com/app/id6806921026'in page
 assert all(term in page for term in ['EPUB','PDF','CBZ','CBR'])
assert product.count('https://apps.apple.com/app/id6806921026')>=2
assert 'They do not unlock features or start a subscription.' in product
formats = re.search(r'<p class="product-formats">(.*?)</p>', product)
assert formats and formats[1].split(' · ') == publication['availableFormats']
schema = re.findall(r'<script type="application/ld\+json">(.*?)</script>', product, re.S)
assert len(schema) == 1
app = json.loads(schema[0])
assert app['@context'] == 'https://schema.org' and app['@type'] == 'SoftwareApplication'
assert app['name'] == 'Aflow Read' and app['publisher']['name'] == 'Aflow Labs Limited'
assert app['url'] == 'https://aflowlabs.com/aflow-read/'
assert app['downloadUrl'] == publication['acceptedPublicRelease']['appStoreURL']
assert app['softwareVersion'] == publication['acceptedPublicRelease']['version']
assert not ({'aggregateRating','review','offers'} & app.keys())
support=(ROOT/'support/aflow-read/index.html').read_text()
assert all(x in support for x in ['Link Folder','Show books with multiple files','Consolidation Stopped','Saving Library',
                                  'Reconnect Folder','Go back to','Settings → Send Feedback','Lock Hidden Books','Read Incognito'])
assert 'Settings → Buy Us a Coffee' in support

sitemap_url = 'https://aflowlabs.com/sitemap.xml'
assert (ROOT/'robots.txt').read_text().splitlines() == ['User-agent: *', 'Allow: /', f'Sitemap: {sitemap_url}']
ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
sitemap = ET.parse(ROOT/'sitemap.xml').getroot()
assert sitemap.tag == ns + 'urlset'
entries = [element.text for element in sitemap.findall(f'{ns}url/{ns}loc')]
assert sorted(entries) == sorted(canonical_urls)
print('Canonical pages, sitemap, robots and version-bound SoftwareApplication metadata: PASS')
print(json.dumps({'status':'PASS','scope':'static hierarchy, generated shells, truthful public-release boundaries and semantic content','pages':8},indent=2))

# Aflow Read branding must use the actual accepted app asset, not a substitute mark.
icon = '/assets/aflow-read/app-icon.png'
assert hashlib.sha256((ROOT/icon.lstrip('/')).read_bytes()).hexdigest() == 'a0e91faa7a0a3709de3d9b0bda6c0561e2b5c1cadfac15d72cc735e7577fa580'
for relative in ['index.html','aflow-read/index.html','aflow-read/roadmap/index.html','support/aflow-read/index.html','legal/aflow-read/privacy/index.html']:
    text = (ROOT/relative).read_text()
    assert icon in text and '/assets/aflow-read/mark.svg' not in text, relative
compact_icon = '/assets/aflow-read/app-icon-96.png'
assert hashlib.sha256((ROOT/compact_icon.lstrip('/')).read_bytes()).hexdigest() == '6bd6eb998c65eda2df661c281c26de0001e95f575ef0a0eb5b4df828c5119c87'
for relative in ['aflow-read/index.html','aflow-read/roadmap/index.html','support/aflow-read/index.html','legal/aflow-read/privacy/index.html']:
    assert compact_icon in (ROOT/relative).read_text()
print('Accepted app-icon identity, compact derivative and active placements: PASS')
