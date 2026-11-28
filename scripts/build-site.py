#!/usr/bin/env python3
"""Build/check the static site without changing roadmap review dates or status."""
import argparse
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from site_shell import ROOT, e, header, footer, product_release_status, review_notice

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true')
parser.add_argument('--release-evidence', type=Path)
args = parser.parse_args()
evidence = ['--release-evidence', str(args.release_evidence)] if args.release_evidence else []

def run(script, flags=()):
    subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / script), *flags], check=True)

run('build-roadmap.py', (['--check'] if args.check else []) + evidence)
publication = json.loads((ROOT / 'data/aflow-read-roadmap.json').read_text())['publication']
pages = {
    'index.html': ('company', 'home'),
    'aflow-read/index.html': ('product', 'overview'),
    'aflow-read/roadmap/index.html': ('product', 'roadmap'),
    'support/aflow-read/index.html': ('product', 'support'),
    'legal/aflow-read/privacy/index.html': ('product', 'privacy'),
    'privacy/index.html': ('company', ''),
    'support/index.html': ('company', ''),
    'terms/index.html': ('company', ''),
}
def product_formats(publication):
    formats = publication['availableFormats']
    if not formats:
        return ''
    return f'<p class="product-formats">{e(" · ".join(formats))}</p>'


def product_structured_data(publication):
    release = publication['acceptedPublicRelease']
    if not release:
        return ''
    application = {
        '@context': 'https://schema.org',
        '@type': 'SoftwareApplication',
        'name': 'Aflow Read',
        'url': 'https://aflowlabs.com/aflow-read/',
        'downloadUrl': release['appStoreURL'],
        'operatingSystem': 'iOS and iPadOS',
        'description': 'A personal reading library for iPhone and iPad. Organize your own files and read locally available books offline.',
        'softwareVersion': release['version'],
        'publisher': {'@type': 'Organization', 'name': 'Aflow Labs Limited', 'url': 'https://aflowlabs.com/'},
    }
    data = json.dumps(application, ensure_ascii=True, indent=2).replace('<', r'\u003c')
    return f'<script type="application/ld+json">\n{data}\n</script>'


def write_or_check(path, rendered):
    if args.check:
        assert path.read_text() == rendered, 'generated site content stale: ' + str(path.relative_to(ROOT))
    else:
        path.write_text(rendered)


for relative, (scope, current) in pages.items():
    path = ROOT / relative
    original = path.read_text()
    rendered = re.sub(r'<!-- shared-shell-header -->.*?<!-- /shared-shell-header -->',
                      lambda _: header(scope, current), original, flags=re.S)
    rendered = re.sub(r'<!-- shared-shell-footer -->.*?<!-- /shared-shell-footer -->',
                      lambda _: footer(), rendered, flags=re.S)
    if current == 'overview':
        for marker, content in (
            ('product-release-status', product_release_status(publication)),
            ('release-review', review_notice(publication)),
            ('product-formats', product_formats(publication)),
            ('product-structured-data', product_structured_data(publication)),
        ):
            start, end = f'<!-- {marker} -->', f'<!-- /{marker} -->'
            rendered, count = re.subn(f'{start}.*?{end}', lambda _: start + content + end, rendered, flags=re.S)
            assert count == 1, 'expected one product status slot: ' + marker
    write_or_check(path, rendered)

sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for relative in sorted(pages):
    route = '/' + relative.removesuffix('index.html')
    ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = 'https://aflowlabs.com' + route
ET.indent(sitemap)
write_or_check(ROOT / 'sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(sitemap, encoding='unicode') + '\n')
run('check-roadmap.py', evidence)
run('check-site.py')
print('Static site, shared shells, roadmap and links: PASS')
