"""由官方 PDF 解析結果整理成 vocab.json；只修正原檔的標點與筆誤，不改釋義。用法：python3 -I make_vocab.py rows.json"""
import json, re, sys
from pathlib import Path
fix = {
    'CIMS': '(電腦或現代)集成製造系統(簡稱)', 'DNC': '分散式數位控制(簡稱)', 'swarm behavior': '群體行為',
    'context': '背景情境；上下文；文章脈絡；來龍去脈', 'neuron': '神經元；神經單位；神經原(細胞)',
    'real': '真的；真實的；實際的；不動(產)的；實數的；實數', 'transducer': '感測器；傳感器；變頻器；變換器；換能器',
}
out = []
for i, r in enumerate(json.loads(Path(sys.argv[1]).read_text()), 1):
    zh = fix.get(r['en'], r['zh'])
    parts = [p.strip() for p in re.split('[;；]', zh) if p.strip()]
    zh = '；'.join(dict.fromkeys(parts))
    if zh != r['zh']: print(r['en'], '|', r['zh'], '→', zh)
    out.append({'number': i, 'en': r['en'], 'pos': r['pos'], 'zh': zh, 'alternate': ''})
(Path(__file__).resolve().parent / 'vocab.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(out))
