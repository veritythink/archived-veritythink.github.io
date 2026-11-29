import re, pathlib
# 1. importer: also read the Workshop tab
p = pathlib.Path('tools/import_content.py')
s = p.read_text(encoding='utf-8')
if 'write_workshop' not in s:
    s = s.replace("A1:F60", "A1:H60")
    s = s.replace("OUT = os.path.join(", "WS_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content', 'workshop.json')\nOUT = os.path.join(", 1)
    new = '''def write_workshop():
    """Home page Workshop pills from the "Workshop" tab: Show on home = TRUE, sorted by Home order."""
    token = os.environ['GOOGLE_ACCESS_TOKEN']
    cfg = json.loads(os.environ['SITE_SOURCE_CONFIG'])
    try:
        rows = sheet(cfg['site_sheet_id'], 'Workshop', token)[1:]
    except Exception as e:
        print('NOTE: Workshop tab not read (%s). Home pills unchanged.' % type(e).__name__)
        return
    def num(v):
        try: return float(v)
        except Exception: return 999
    items = []
    for r in rows:
        r = r + [''] * (8 - len(r))
        link = clean_href(r[3].strip())
        if r[0].strip() and link and r[6].strip().lower() in ('true', 'yes', 'y', 'x'):
            items.append((num(r[7]), {'text': r[0].strip(), 'url': link}))
    items = [i[1] for i in sorted(items, key=lambda i: i[0])]
    if not items:
        print('NOTE: no Workshop rows marked Show on home. Home pills unchanged.')
        return
    new = json.dumps(items, ensure_ascii=False, indent=2) + '\\n'
    old = open(WS_OUT, encoding='utf-8').read() if os.path.exists(WS_OUT) else ''
    open(WS_OUT, 'w', encoding='utf-8').write(new)
    print('PASS: Workshop pills read (%d). %s' % (len(items), 'Changed.' if new != old else 'No change.'))

if __name__ == '__main__':
    main()
    write_workshop()
'''
    s = s.replace("if __name__ == '__main__':\n    main()\n", new)
    assert 'write_workshop()' in s
    p.write_text(s, encoding='utf-8')
# 2. home page reads the same-origin JSON instead of the old published sheet
h = pathlib.Path('index.html')
t = h.read_text(encoding='utf-8')
pat = re.compile(r"<script>fetch\('https://docs\.google\.com/spreadsheets/d/e/[^']*'\).*?</script>", re.S)
newjs = "<script>fetch('./content/workshop.json').then(r=>r.ok?r.json():[]).then(list=>{if(!list.length)return;const box=document.getElementById('wsPills');box.innerHTML='';list.forEach(i=>{const a=document.createElement('a');a.href=i.url;a.textContent=i.text;box.appendChild(a)})}).catch(()=>{})</script>"
t2, n = pat.subn(lambda m: newjs, t, count=1)
print('index replaced:', n)
h.write_text(t2, encoding='utf-8')
