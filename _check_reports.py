import io, os
BASE = r'D:\学习\一年级\weekly'
files = ['weekly-2026-11-08.html', 'weekly-2026-11-15.html', 'weekly-2026-11-22.html',
         'weekly-2026-11-29.html', 'monthly-2026-11-30.html']
keys = ['class="summary', 'class="ov-row', 'class="chart', 'class="sleep', 'class="hab',
        'weak-card', 'class="ins', 'class="todo', 'class="advice', 'class="foot']
for f in files:
    t = io.open(os.path.join(BASE, f), encoding='utf-8').read()
    print(f, len(t))
    print('  ', [(k.replace('class="', ''), t.count(k)) for k in keys])
    for bad in ['None', '{{', '}}', 'nan']:
        if bad in t:
            print('   !! found', bad)
