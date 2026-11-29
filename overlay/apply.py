#!/usr/bin/env python3
"""One-time overlay: put the new site on top of the old Publii repo.
Run from the root of the moved repo:  python3 apply.py /path/to/preview-clone
Deletions are only what overlay/remove.txt lists; git history keeps every old file."""
import os, re, shutil, subprocess, sys, json, glob
src = os.path.abspath(sys.argv[1]); dst = os.getcwd()
ov = os.path.join(src, 'overlay')
def lines(n): return [l for l in open(os.path.join(ov, n), encoding='utf-8').read().split('\n') if l]
remove, cited, keep = lines('remove.txt'), set(lines('cited.txt')), lines('keep.txt')
# safety: never remove a cited or kept file
bad = [p for p in remove if p in cited or p in set(keep)]
assert not bad, 'refusing: cited/kept file in remove list: %r' % bad[:5]
missing_keep_before = [k for k in keep if not os.path.exists(os.path.join(dst, k))]
print('keep files missing before:', len(missing_keep_before))
# 1. remove the not-kept files
n = 0
for p in remove:
    f = os.path.join(dst, p)
    if os.path.isfile(f): os.remove(f); n += 1
print('removed files:', n)
# 2. remove old Publii-only folders and files that have no equivalent
for d in ('assets', 'authors', 'page'):
    shutil.rmtree(os.path.join(dst, d), ignore_errors=True)
for f in ('search.html',):
    if os.path.exists(os.path.join(dst, f)): os.remove(os.path.join(dst, f))
# 3. copy the new site (tracked files of the preview repo)
tracked = subprocess.check_output(['git', '-C', src, 'ls-files', '-z'], text=True).split('\0')
skip = ('overlay/', '.github/workflows/import.yml', 'README.md')
copied = 0
for t in tracked:
    if not t or t.startswith(skip) or t in skip: continue
    s, d = os.path.join(src, t), os.path.join(dst, t)
    os.makedirs(os.path.dirname(d) or '.', exist_ok=True)
    shutil.copyfile(s, d); copied += 1
print('copied files:', copied)
# 4. noindex off, except the two utility pages
rx = re.compile(r'<meta name="robots" content="noindex[^"]*">')
stripped = 0
for root, _, fs in os.walk(dst):
    if '/.git' in root + '/': continue
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(root, f); rel = os.path.relpath(p, dst)
        if rel in ('404.html', 'files-unavailable/index.html'): continue
        t = open(p, encoding='utf-8', errors='surrogateescape').read()
        t2 = rx.sub('', t)
        if t2 != t:
            open(p, 'w', encoding='utf-8', errors='surrogateescape').write(t2); stripped += 1
print('noindex removed from pages:', stripped)
# 5. redirects, stubs for old listing pages, robots, sitemap, README, workflow guard
shutil.copyfile(os.path.join(ov, 'redirects.json'), os.path.join(dst, 'redirects.json'))
def stub(path, to):
    os.makedirs(os.path.dirname(os.path.join(dst, path)), exist_ok=True)
    open(os.path.join(dst, path), 'w').write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved | verity\u2022think</title><link rel="canonical" href="https://veritythink.com%s"><meta http-equiv="refresh" content="0; url=%s"></head><body><p>This page moved. <a href="%s">Continue</a>.</p></body></html>' % (to, to, to))
stub('authors/andrej-verity/index.html', '/about/')
for i in range(2, 11): stub('page/%d/index.html' % i, '/papers/')
open(os.path.join(dst, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: https://veritythink.com/sitemap.xml\n')
urls = []
for root, _, fs in os.walk(dst):
    if '/.git' in root + '/' or '/tools' in root: continue
    for f in fs:
        if f != 'index.html': continue
        rel = os.path.relpath(root, dst)
        if rel in ('files-unavailable', 'authors/andrej-verity') or rel.startswith('page/') or rel.startswith('media'): continue
        urls.append('https://veritythink.com/' + ('' if rel == '.' else rel + '/'))
urls.sort()
open(os.path.join(dst, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('<url><loc>%s</loc></url>\n' % u for u in urls) + '</urlset>\n')
print('sitemap urls:', len(urls))
open(os.path.join(dst, 'README.md'), 'w').write('# veritythink.com\n\nStatic site for veritythink.com. About page and cards update hourly from a private Google Doc and Sheet (.github/workflows/content.yml). Reading Room pages are built by tools/build.py. Old files that are no longer online show the "File not online" page (404.html + redirects.json). Git history keeps every old file.\n')
wf = os.path.join(dst, '.github/workflows/content.yml')
t = open(wf).read().replace("github.repository == 'veritythink/veritythink.github.io'", "github.repository == 'veritythink/veritythink'")
open(wf, 'w').write(t)
if not os.path.exists(os.path.join(dst, 'CNAME')): raise SystemExit('CNAME missing, abort')
# 6. checks
miss = [k for k in keep if not os.path.exists(os.path.join(dst, k))]
print('keep files missing after:', len(miss), miss[:5])
assert len(miss) <= len(missing_keep_before)
gone = [c for c in cited if not os.path.exists(os.path.join(dst, c))]
print('cited files missing after:', len(gone), gone[:5])
assert len(gone) <= len([c for c in cited if c in missing_keep_before])
print(open(os.path.join(dst, 'CNAME')).read().strip())
