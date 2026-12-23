"""재정 보고 (직원 없이 프로그램이 센다). python3 tools/finance.py [며칠치=2]
날마다, 일별로 쓴 토큰. 비중은 가정(다시 저장 2, 다시 읽기 0.1, 새로 쓰기 5)이라 실제 청구액이 아니다."""
import json, glob, os, collections, sys
R = '/root/.claude/projects/'
AREA = [('검토 (부대표 등)', ('vice-president', 'reviewer', 'review')), ('캐릭터', ('character', 'mellow', 'face rigger')),
        ('소품·배경', ('소품', 'props', '배경', 'lighting', 'set ')), ('콘티', ('storyboard', 'staging')),
        ('움직임', ('animator', 'motion', '영상개발', 'acting')), ('그림체', ('look-dev', 'look dev')), ('소리', ('sound', 'voice'))]
def area(first, sub):
    if not sub: return '총괄 (대표님과 대화)'
    t = first.lower()
    hits = [(t.find(k), a) for a, ks in AREA for k in ks if 0 <= t.find(k) < 400]
    return min(hits)[1] if hits else '그 밖'
tot = collections.defaultdict(collections.Counter)
for f in glob.glob(R + '**/*.jsonl', recursive=True):
    first, seen = '', {}
    for l in open(f, errors='ignore'):
        try: d = json.loads(l)
        except ValueError: continue
        m = d.get('message') if isinstance(d.get('message'), dict) else {}
        if not first and d.get('type') == 'user': first = str(m.get('content'))
        u = m.get('usage')
        if d.get('type') == 'assistant' and u and d.get('timestamp'):
            w = u.get('input_tokens', 0) + 2 * u.get('cache_creation_input_tokens', 0) + .1 * u.get('cache_read_input_tokens', 0) + 5 * u.get('output_tokens', 0)
            k = m.get('id')
            if w > seen.get(k, (0,))[0]: seen[k] = (w, d['timestamp'][:10])
    a = area(first, 'subagents' in f)
    for w, day in seen.values(): tot[day][a] += w
for day in sorted(tot)[-int((sys.argv + ['2'])[1] if len(sys.argv) > 1 else 2):]:
    T = sum(tot[day].values()); print(f'{day}  합계 {T / 1e6:.0f}백만')
    for a, w in tot[day].most_common(): print(f'  {a:<14} {w / 1e6:6.1f}  {100 * w / T:4.0f}%')
