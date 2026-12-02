"""Write a self-contained copy of index.html for a claude.ai artifact.

Run from the project folder, after build_site.py:
    python3 analysis/build_artifact.py <path to house.css> <output .html>

The artifact viewer cannot load the shared stylesheet or the files beside the page, so this copy
puts house.css inline and points every data and results link at the public page. It also drops the
document shell (doctype, html, head, body), which the viewer supplies.
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LIVE = 'https://joshgreenman1973.github.io/experiments/nyc-crime-drop-lab/'
css_path, out_path = sys.argv[1], sys.argv[2]
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
css = open(css_path, encoding='utf-8').read()
assert '</style' not in css and 'url(' not in css and '@import' not in css

for tag in ('<!doctype html>', '<html lang="en">', '<head>', '</head>', '<body>', '</body>', '</html>',
            '<meta charset="UTF-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">'):
    assert html.count(tag) == 1, tag
    html = html.replace(tag, '')
link = '<link rel="stylesheet" href="../house-style/house.css?v=5">'
assert html.count(link) == 1
html = html.replace(link, '<style>\n' + css + '\n</style>')
html, n = re.subn(r'href="(analysis/|data/)', lambda m: f'href="{LIVE}{m.group(1)}', html)
assert n >= 10, n
assert not re.search(r'(href|src)="(?!https://|#)', html), 'a relative link is left'
open(out_path, 'w', encoding='utf-8').write(html.lstrip())
print(out_path, len(html), 'bytes;', n, 'links pointed at the public page')
