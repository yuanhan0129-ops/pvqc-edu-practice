"""用 Mac 語音產生單字、中文與逐字母拼讀。用法：python3 -I make_audio.py 暫存資料夾"""
import array, base64, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here = Path(__file__).resolve().parent
tmp = Path(sys.argv[1]); tmp.mkdir(parents=True, exist_ok=True)
W = json.loads((here / 'vocab.json').read_text())
N = {'-': 'hyphen'}; SR = 22050; B = 110
say_as = {'AIoT': 'A, I, O, T', 'IoT': 'I, O, T', 'IaaS': 'eye azz', 'SaaS': 'sass', 'PaaS': 'pass', 'EHRs': 'E, H, R\'s', 'EMRs': 'E, M, R\'s',
          'DENDRAL': 'dendral', 'CMOS': 'sea moss', 'OLAP': 'oh lap', 'eHealth': 'E health', 'TensorFlow': 'tensor flow', 'AlphaGo': 'alpha go',
          'Nike': 'nikey', 'AAAI': 'triple A, I'}
def english(w):
    e = w['en']
    if e in say_as: return say_as[e]
    return ', '.join(e) if e.isupper() else e
def chinese(w):
    t = re.sub(r'[（(\[][^）)\]]*[）)\]]', '', w['zh'])
    return re.sub('[；;/]', '，', t).strip('，') or w['zh']
def units(e): return [u for u in ([N.get(c, c.upper()) for c in x if c.isalpha() or c in N] for x in e.split()) if u]
def letters(w): return ', [[slnc 220]] '.join(', '.join(u) for u in units(w['en'])) + '.'
def segs(s, quiet):
    loud = [max(map(abs, s[i:i + B])) > 250 for i in range(0, len(s) - B, B)]
    out = []; st = None; last = 0
    for i, l in enumerate(loud):
        if l:
            if st is None: st = i
            elif i - last > quiet: out.append((st * B, (last + 1) * B)); st = i
            last = i
    if st is not None: out.append((st * B, (last + 1) * B))
    return out
def job(a):
    kind, voice, text, b, ws, rate = a
    f = tmp / f'{kind}{b}.aiff'
    text_all = ' [[slnc 1500]] '.join(text(w).rstrip('.') + '.' for w in ws)
    done = f.with_suffix('.txt')  # 可續跑：內容相同就沿用；say 偶爾會卡死，逾時重試
    if not (done.exists() and done.read_text() == text_all):
        for attempt in range(4):
            try: subprocess.run(['say', '-v', voice, '-o', str(f), text_all], check=True, timeout=120); break
            except subprocess.TimeoutExpired: print('重試', f.name, flush=True)
        else: raise RuntimeError(f.name)
        done.write_text(text_all)
    s = array.array('h', subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(f), '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout)
    parts = segs(s, int(1.1 * SR / B))
    assert len(parts) == len(ws), (kind, b, len(parts), len(ws))
    R = []
    for w, (x, y) in zip(ws, parts):
        c = s[max(0, x - 660):y + 1500]
        m = tmp / f'{kind}w{w["number"]}.mp3'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', rate, '-y', str(m)], input=c.tobytes(), check=True)
        r = {'n': w['number'], 'sec': round(len(c) / SR, 2), 'a': base64.b64encode(m.read_bytes()).decode()}
        if kind == 'S':
            k = sum(map(len, units(w['en'])))
            for q in (.12, .1, .15, .17, .08, .06):
                g = segs(c, int(q * SR / B))
                if len(g) == k: break
            r.update(k=k, g=len(g), t=[round((g[i][1] + g[i + 1][0]) / 2 / SR, 3) for i in range(len(g) - 1)])
        R.append(r)
    return R
J = [(k, v, t, i // 10, W[i:i + 10], r) for k, v, t, r in (('E', 'Samantha', english, '48k'), ('Z', 'Meijia', chinese, '32k'), ('S', 'Samantha', letters, '24k')) for i in range(0, len(W), 10)]
with ThreadPoolExecutor(8) as p: done = list(p.map(job, J))
res = {k: [r for j, x in zip(J, done) if j[0] == k for r in x] for k in 'EZS'}
for k, x in res.items():
    assert [r['n'] for r in x] == [w['number'] for w in W], k
    d = [r['sec'] for r in x]; print(k, len(x), 'sec', min(d), max(d), [(W[r['n'] - 1]['en'], r['sec']) for r in x if r['sec'] < .35])
bad = [(W[r['n'] - 1]['en'], r['k'], r['g']) for r in res['S'] if r['k'] != r['g']]
print('字母數不符', bad); assert not bad
(here / 'audio.json').write_text(json.dumps([r['a'] for r in res['E']], separators=(',', ':')))
(here / 'spell-audio.json').write_text(json.dumps({'zh': [r['a'] for r in res['Z']], 'spell': [{'a': r['a'], 't': r['t']} for r in res['S']]}, separators=(',', ':')))
