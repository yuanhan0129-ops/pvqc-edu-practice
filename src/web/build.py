"""產生同一網址可選教育或人工智慧類的手機版。先跑 ../app/build.py 與 ../app-ai/build.py。
用法：python3 -I build.py 教育類.html 人工智慧類.html 輸出資料夾"""
import hashlib, json, re, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
edu, ai, site = map(Path, sys.argv[1:4])
for name in ('edu', 'ai'): (site / name).mkdir(parents=True, exist_ok=True)
def swap(page, old, new):
    assert page.count(old) == 1, (old, page.count(old))
    return page.replace(old, new)
def head(root): return f'''<meta name="robots" content="noindex,nofollow">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="icon" href="{root}icon-192.png">
<link rel="apple-touch-icon" href="{root}icon-180.png">
<meta name="apple-mobile-web-app-title" content="PVQC 英文">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#122943">
'''
offline = (here / 'offline.js').read_text()
def split_audio(page, name):
    """把語音移出頁面另存檔案，頁面才能馬上打開；檔名帶內容版本，語音沒變就不用重抓"""
    listed = []
    for part, empty in (('audio', '[]'), ('spell', '{"spell":[],"zh":[]}')):
        found = re.findall(rf'<script id="{part}-data" type="application/json">(.*?)</script>', page, re.S)
        assert len(found) == 1, part
        data = found[0].encode()
        (site / name / f'{part}.json').write_bytes(data)
        page = page.replace(found[0], empty)
        listed.append({'path': f'{part}.json?v={hashlib.sha256(data).hexdigest()[:12]}', 'size': len(data)})
    return page, json.dumps(listed)
pages = {}
for name, source in (('edu', edu), ('ai', ai)):
    page, audio = split_audio(source.read_text(), name)
    page = swap(page, "<script>try { const mode", head('../') + "<script>try { const mode")
    page = swap(page, '</h1><select id="theme"', '</h1><a class="theme swap" href="../">切換類別</a><select id="theme"')
    page = swap(page, "</style>\n</head>", "  .swap { margin-left:auto; text-decoration:none; white-space:nowrap; display:inline-flex; align-items:center; }\n  #audio-alert:not(:empty) { position:fixed; z-index:6; inset:auto 14px calc(76px + env(safe-area-inset-bottom)); width:auto; height:auto; margin:0 auto; max-width:420px; padding:10px 14px; clip-path:none; white-space:normal; border-radius:10px; background:var(--fill); color:#fff; text-align:center; }\n</style>\n</head>")
    pages[name + '/'] = swap(page, "  /* ---------- 啟動 ---------- */", offline + swap((here / 'audio.js').read_text(), '__AUDIO_FILES__', audio) + "  /* ---------- 啟動 ---------- */")
style = re.search(r'<style>\n(.*?)</style>', pages['edu/'], re.S)[1]
home = (here / 'home.html').read_text()
for key, value in (('__HEAD__', head('')), ('__STYLE__', style), ('__OFFLINE__', offline)): home = swap(home, key, value)
pages[''] = home
for path, page in pages.items(): (site / path / 'index.html').write_text(page)
subprocess.run(['swift', str(here / 'icon.swift'), str(site)], check=True)
(site / 'manifest.webmanifest').write_text(json.dumps({
    'name': 'PVQC 專業英文練習', 'short_name': 'PVQC 英文', 'lang': 'zh-Hant', 'start_url': './', 'scope': './', 'display': 'standalone',
    'background_color': '#122943', 'theme_color': '#122943',
    'icons': [{'src': f'icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png', 'purpose': 'any maskable'} for n in (192, 512)]}, ensure_ascii=False, indent=2))
order = ['', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'ai/', 'edu/']
files = {p: hashlib.sha256((site / p / 'index.html' if p == '' or p.endswith('/') else site / p).read_bytes()).hexdigest()[:12] for p in order}
(site / 'sw.js').write_text(swap((here / 'sw.js').read_text(), '__FILES__', json.dumps(files)))
print(files)
