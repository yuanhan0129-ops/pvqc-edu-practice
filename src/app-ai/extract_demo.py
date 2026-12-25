"""從官方 AI 專業級學評 Demo 讀出字表與錄音（只讀檔，不執行 Demo）。"""
import json, sys
from collections import Counter
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.append(str(here.parent))
from extract_vocab import FIRST_FIELDS, GLOSS, int_from
from dotnet_strings import user_strings
from inspect_unity import asset_name, unity_objects
import struct
src = here / 'demo-download' / 'x'
dll, = src.rglob('Assembly-CSharp.dll')
data = dll.read_bytes(); strings = dict(user_strings(data))
seq = list(FIRST_FIELDS.finditer(data))
layouts = Counter(tuple(m.group(i) for i in (1, 2, 5, 7, 9)) for m in seq if strings.get(int_from(m[4])) == 'algorithm')
print('strings', len(strings), 'seq', len(seq), 'layouts', len(layouts))
layout, = layouts
rows = []
for m in seq:
    if tuple(m.group(i) for i in (1, 2, 5, 7, 9)) != layout: continue
    number = m[3][0] - 0x16 if len(m[3]) == 1 else int_from(m[3][1:])
    if not number: continue
    raw = strings[int_from(m[6])]; parts = GLOSS.fullmatch(raw)
    pos, zh = parts.groups() if parts else ('', raw)
    rows.append({'number': number, 'en': strings[int_from(m[4])], 'pos': pos, 'zh': zh, 'audio': strings[int_from(m[8])], 'alternate': strings[int_from(m[10])] if m[10] else ''})
nums = [r['number'] for r in rows]
print(len(rows), '連號', nums == list(range(1, len(rows) + 1)), Counter(r['pos'] for r in rows))
clips = {}
path, = src.rglob('resources.assets')
for _, cat, obj in unity_objects(path.read_bytes()):
    if cat != 83: continue
    name, b = asset_name(obj); size, = struct.unpack_from('<I', obj, b + 16)
    s = obj[b + 20:b + 20 + size]
    if not s.startswith(b'OggS') or len(s) != size: print('非 ogg', name); continue
    clips[name] = s
print('clips', len(clips), '缺錄音', [r['audio'] for r in rows if r['audio'] not in clips])
(here / 'demo-vocab.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1))
out = here / 'demo-ogg'; out.mkdir(exist_ok=True)
for r in rows:
    if r['audio'] in clips: (out / f'{r["number"]:03d}.ogg').write_bytes(clips[r['audio']])
pdf = {r['en']: r for r in json.loads((here / 'vocab.json').read_text())}
demo = {r['en']: r for r in rows}
print('重複', len(rows) - len(demo), '\nPDF 有 Demo 無', sorted(set(pdf) - set(demo)), '\nDemo 有 PDF 無', sorted(set(demo) - set(pdf)))
norm = lambda t: t.replace(';', '；').replace(' ', '').strip('；，')
for k in pdf:
    if k in demo:
        if norm(pdf[k]['zh']) != norm(demo[k]['zh']): print('義', k, '|', pdf[k]['zh'], '|', demo[k]['zh'])
        if pdf[k]['pos'] != demo[k]['pos'].replace(' ', ''): print('性', k, pdf[k]['pos'], demo[k]['pos'])
print([ (r['en'], r['alternate']) for r in rows if r['alternate']])
print([ (r['en'], r['audio']) for r in rows if r['en'] != r['audio']][:40])
