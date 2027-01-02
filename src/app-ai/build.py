"""由教育類的 template.html 產生 AI 類單一離線檔。用法：python3 -I build.py 輸出檔.html"""
import json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
rows = json.loads((here / 'vocab.json').read_text())
page = (here.parent / 'app' / 'template.html').read_text()
def swap(old, new, count=1):
    global page
    assert page.count(old) == count, (old, page.count(old))
    page = page.replace(old, new)
swap('<p class="subject">PVQC 教育類專業級 DEMO</p>', '<p class="subject">PVQC 人工智慧類專業級</p>')
swap('<title>PVQC 教育類專業級｜離線練習</title>', '<title>PVQC 人工智慧類專業級｜離線練習</title>')
swap('<h1>教育英文離線練習</h1>', '<h1>AI 英文離線練習</h1>')
swap('每天 4 組，6 天走完 550 字，最後一天做完整模擬測驗。', '每天 4 組，4 天走完 349 字，最後一天做完整模擬測驗。')
swap('詞彙與單字發音取自 GLAD 官方 Demo，字母與中文發音為 Mac 語音合成。', '詞彙與單字發音取自 GLAD 官方 AI 專業級資料，字母與中文發音為 Mac 語音合成。')
swap('pvqc-edu-v2', 'pvqc-ai-v1', page.count('pvqc-edu-v2'))
swap('<option value="phr.">片語</option></select>', '<option value="phr.">片語</option><option value="abbr.">縮寫</option></select>')
# scenes.json：12 類情境分組，字序即練習順序；每個字必須剛好出現一次
scenes, rank = {}, 0
for i, theme in enumerate(json.loads((here / 'scenes.json').read_text()), 1):
    for j, part in enumerate(theme['parts'], 1):
        for en in part['words']:
            rank += 1
            assert en not in scenes, en
            scenes[en] = {'scene': f'{i}-{j}', 'rank': rank, 'theme': theme['theme'], 'part': part['name']}
assert set(scenes) == {r['en'] for r in rows}
data = json.dumps([{**{k: r[k] for k in ('en', 'zh', 'pos', 'alternate', 'number')}, **scenes[r['en']]} for r in rows], ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
swap('__WORD_DATA__', data)
swap('__AUDIO_DATA__', (here / 'audio.json').read_text())
swap('__SPELL_DATA__', (here / 'spell-audio.json').read_text())
def supplement(folder, names):
    """補充資料放獨立檔案，不動官方字表；標「待確認」的不放進頁面"""
    hints, phrases, confusables = (json.loads((folder / f'{name}.json').read_text()) for name in ('hints', 'phrases', 'confusables'))
    assert {*hints, *phrases, *(en for group in confusables for en in group)} <= names
    hints = {en: item for en, item in hints.items() if 'status' not in item}
    official = json.loads((folder / 'official.json').read_text())  # 原廠程式的字序、釋義、避開清單、級別與假字替換表
    assert {row[0] for row in official['words']} == names
    return json.dumps({'hints': hints, 'phrases': phrases, 'confusables': confusables, 'official': official}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
swap('__EXTRA_DATA__', supplement(here, {r['en'] for r in rows}))
swap('__APP_HEAD__', ''); swap('__APP_JS__', '')
import re
left = re.findall(r'.{20}(?:教育|550).{10}', re.sub(r'<script id="(?:words|audio|spell)-data".*?</script>', '', page, flags=re.S))
print('殘留字樣', left)
out = Path(sys.argv[1]); out.write_text(page); print(out.stat().st_size)
