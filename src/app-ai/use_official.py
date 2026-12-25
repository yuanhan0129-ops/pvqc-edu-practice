"""以官方 Demo 錄音產生 audio.json，並把拼寫替代答案補進 vocab.json。先跑 extract_demo.py。"""
import base64, json, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here = Path(__file__).resolve().parent
demo = json.loads((here / 'demo-vocab.json').read_text()); words = json.loads((here / 'vocab.json').read_text())
by_en = {d['en']: d for d in demo}  # 兩份順序不同，一律用英文對應
assert set(by_en) == {w['en'] for w in words} and len(demo) == len(words)
for w in words:
    d = by_en[w['en']]; w['alternate'] = d['alternate'].replace('artificiali ', 'artificial ')
(here / 'vocab.json').write_text(json.dumps(words, ensure_ascii=False, indent=1))
out = here / 'demo-mp3'; out.mkdir(exist_ok=True)
def enc(w):
    p = out / f'{w["number"]:03d}.mp3'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'ogg', '-i', str(here / 'demo-ogg' / f'{by_en[w["en"]]["number"]:03d}.ogg'), '-map', '0:a:0', '-map_metadata', '-1', '-c:a', 'libmp3lame', '-ac', '1', '-b:a', '48k', str(p)], check=True)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(p), '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', e).groups()
    return base64.b64encode(p.read_bytes()).decode(), float(s) + 60 * int(m), float(re.search(r'max_volume: ([-\d.]+)', e)[1])
with ThreadPoolExecutor(6) as p: R = list(p.map(enc, words))
(here / 'audio.json').write_text(json.dumps([r[0] for r in R], separators=(',', ':')))
d = [r[1] for r in R]; v = [r[2] for r in R]
print(len(R), '秒', min(d), max(d), '峰值', min(v), max(v), '相異', len({r[0] for r in R}), [(w['en'], r[1], r[2]) for w, r in zip(words, R) if r[2] < -15 or r[1] < .4 or r[1] > 4])
