"""
Inject data/cooc_data.json, data/word_groups.json and VERSION into src/template.html.
Run from the repository root:  python scripts/build.py
"""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()
template = read('src', 'template.html')
data = read('data', 'cooc_data.json').replace('</', '<\\/')
groups_path = os.path.join(ROOT, 'data', 'word_groups.json')
groups = json.load(open(groups_path, encoding='utf-8'))['groups'] if os.path.exists(groups_path) else []
groups = [g for g in groups if g.get('members')]
groups_js = json.dumps(groups, ensure_ascii=False).replace('</', '<\\/')
version = read('VERSION').strip()
assert template.count('__DATA__') == 1, 'placeholder __DATA__ missing or duplicated'
assert template.count('__GROUPS__') == 1, 'placeholder __GROUPS__ missing or duplicated'
assert template.count('__VERSION__') >= 1, 'placeholder __VERSION__ missing'
out = template.replace('__DATA__', data).replace('__GROUPS__', groups_js).replace('__VERSION__', version)
assert '__DATA__' not in out and '__GROUPS__' not in out and '__VERSION__' not in out
with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(out)
print(f'wrote index.html v{version} ({len(out)/1e6:.1f} MB)')
