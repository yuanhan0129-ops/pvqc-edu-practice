"""產生單一離線檔與網頁 App。用法：python3 -I build.py"""
import hashlib, json
from pathlib import Path
here = Path(__file__).resolve().parent
work = here.parent
site = here / 'site'
site.mkdir(exist_ok=True)
rows = json.loads((work / 'vocab.json').read_text())
# scenes.json：15 類情境分組，字序即練習順序；每個字必須剛好出現一次
scenes, rank = {}, 0
for i, theme in enumerate(json.loads((here / 'scenes.json').read_text()), 1):
    for j, part in enumerate(theme['parts'], 1):
        for en in part['words']:
            rank += 1
            assert en not in scenes, en
            scenes[en] = {'scene': f'{i}-{j}', 'rank': rank, 'theme': theme['theme'], 'part': part['name']}
assert set(scenes) == {r['en'] for r in rows}
words = json.dumps([{**{k: r[k] for k in ('en', 'zh', 'pos', 'alternate', 'number')}, **scenes[r['en']]} for r in rows], ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
def supplement(folder, names):
    """補充資料放獨立檔案，不動官方字表；標「待確認」的不放進頁面"""
    hints, phrases, confusables = (json.loads((folder / f'{name}.json').read_text()) for name in ('hints', 'phrases', 'confusables'))
    assert {*hints, *phrases, *(en for group in confusables for en in group)} <= names
    hints = {en: item for en, item in hints.items() if 'status' not in item}
    official = json.loads((folder / 'official.json').read_text())  # 原廠程式的字序、釋義、避開清單、級別與假字替換表
    assert {row[0] for row in official['words']} == names
    return json.dumps({'hints': hints, 'phrases': phrases, 'confusables': confusables, 'official': official}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
page = (here / 'template.html').read_text()
for key, value in (('__WORD_DATA__', words), ('__AUDIO_DATA__', (work / 'audio.json').read_text()), ('__SPELL_DATA__', (work / 'spell-audio.json').read_text()),
                   ('__EXTRA_DATA__', supplement(here, {r['en'] for r in rows}))):
    assert page.count(key) == 1, key
    page = page.replace(key, value)
head = '''<meta name="robots" content="noindex,nofollow">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-180.png">
<meta name="apple-mobile-web-app-title" content="教育英文">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#122943">
'''
script = '''  /* ---------- 離線使用 ---------- */
  if ('serviceWorker' in navigator) {
    byId('offline-state').textContent = '正在存入離線資料，請先不要關閉。';
    navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready)
      .then(() => { byId('offline-state').textContent = '已可離線使用。'; navigator.storage?.persist?.(); })
      .catch(() => { byId('offline-state').textContent = '離線資料沒有存成功，請連上網路後重新開啟。'; });
  }
'''
single = page.replace('__APP_HEAD__', '').replace('__APP_JS__', '')
web = page.replace('__APP_HEAD__', head).replace('__APP_JS__', script)
(site / 'index.html').write_text(web)
sw = (here / 'sw.js').read_text()
(site / 'sw.js').write_text(sw.replace('__VERSION__', hashlib.sha256((web + sw).encode()).hexdigest()[:12]))
(site / 'manifest.webmanifest').write_text(json.dumps({
    'name': 'PVQC 教育英文練習', 'short_name': '教育英文', 'lang': 'zh-Hant', 'start_url': './', 'scope': './', 'display': 'standalone',
    'background_color': '#122943', 'theme_color': '#122943',
    'icons': [{'src': f'icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png', 'purpose': 'any maskable'} for n in (192, 512)]}, ensure_ascii=False, indent=2))
out = work.parent / 'outputs' / 'PVQC-教育類-Mac離線練習-v2.html'
out.write_text(single)
print(out.stat().st_size, (site / 'index.html').stat().st_size)
