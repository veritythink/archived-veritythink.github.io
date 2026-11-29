import re, pathlib
n = 0
pat = re.compile(r'(<span class="sm">.*?</span>)', re.S)
contact = re.compile(r'<a href="[^"]*contact/?"[^>]*>Contact</a>')
for f in pathlib.Path('.').rglob('*.html'):
    if '.git' in f.parts or 'media' in f.parts:
        continue
    try:
        s = f.read_text(encoding='utf-8')
    except Exception:
        continue
    t = pat.sub(lambda m: contact.sub('', m.group(1)), s)
    if t != s:
        f.write_text(t, encoding='utf-8')
        n += 1
print('files changed:', n)
