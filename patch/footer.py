"""Footer links: white, turn red on hover (they were turning black on the black footer)."""
import os
OLD = 'footer a{color:#fff;border-bottom:1px solid var(--red)}'
NEW = OLD + 'footer a:hover{color:var(--red)}'
n = 0
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ('.git', 'media')]
    for f in files:
        if not f.endswith(('.html', '.css')): continue
        p = os.path.join(root, f)
        try: t = open(p, encoding='utf-8').read()
        except Exception: continue
        if OLD in t and NEW not in t:
            open(p, 'w', encoding='utf-8').write(t.replace(OLD, NEW)); n += 1
print('files changed:', n)
