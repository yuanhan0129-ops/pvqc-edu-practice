"""2026-12-25 複查後的資料修正；重複執行結果相同。用法：python3 -I fix_data.py 暫存資料夾"""
import base64, json, subprocess, sys
from pathlib import Path
work = Path(__file__).resolve().parent.parent; tmp = Path(sys.argv[1]); tmp.mkdir(parents=True, exist_ok=True)
T = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,adelay=30,apad=pad_dur=0.07'
def say(voice, text, rate, name):
    a, m = tmp / f'{name}.aiff', tmp / f'{name}.mp3'
    subprocess.run(['say', '-v', voice, '-o', str(a), text], check=True, timeout=60)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(a), '-af', T, '-ac', '1', '-ar', '22050', '-b:a', rate, str(m)], check=True)
    return base64.b64encode(m.read_bytes()).decode()
def load(p): return json.loads(p.read_text())
def dump(p, d, **k): p.write_text(json.dumps(d, ensure_ascii=False, **k))
for folder, zh_fix, zh_say in ((work, {'Band-Aid': ('绷', '繃')}, {'measurement': '測量，衡量，測量法，尺寸，尺碼，大小，三圍。'}),
                               (work / 'app-ai', {'relationship': ('聯系', '聯繫')}, {'real': '真的，真實的，實際的，不動產的，實數的，實數。'})):
    words = load(folder / 'vocab.json'); index = {w['en']: i for i, w in enumerate(words)}
    for en, (old, new) in zh_fix.items(): words[index[en]]['zh'] = words[index[en]]['zh'].replace(old, new)
    dump(folder / 'vocab.json', words, indent=2 if folder == work else 1)
    spell = load(folder / 'spell-audio.json')
    for en, text in zh_say.items(): spell['zh'][index[en]] = say('Meijia', text, '32k', en)
    dump(folder / 'spell-audio.json', spell, separators=(',', ':'))
    if folder == work:  # 官方 miss 錄音唸成 Mississippi，改用 Mac 發音
        audio = load(folder / 'audio.json'); audio[index['miss']] = say('Samantha', 'miss', '48k', 'miss'); dump(folder / 'audio.json', audio, separators=(',', ':'))
print('ok')
