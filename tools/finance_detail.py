"""직원별 사용량과 '다시 깨우기' 횟수. python3 tools/finance_detail.py [날짜 UTC, 예 2026-12-29]
비중은 finance.py와 같은 가정(기억 다시 저장 2, 다시 읽기 0.1, 새로 쓰기 5). 실제 청구액이 아니다."""
import json, glob, os, sys, collections
from datetime import datetime, timezone
from multiprocessing import Pool
R = '/root/.claude/projects'
DAY = sys.argv[1] if len(sys.argv) > 1 else datetime.now(timezone.utc).strftime('%Y-%m-%d')
def one(f):
    seen = {}
    for l in open(f, errors='ignore'):
        if '"usage"' not in l or DAY not in l: continue
        try: d = json.loads(l)
        except ValueError: continue
        m, t = d.get('message'), d.get('timestamp') or ''
        if d.get('type') == 'assistant' and isinstance(m, dict) and m.get('usage') and t[:10] == DAY:
            s = datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()
            seen[m.get('id')] = (seen.get(m.get('id'), (s,))[0], m['usage'])
    if not seen: return None
    c, prev = collections.Counter(), None
    for s, u in sorted(seen.values(), key=lambda x: x[0]):
        g = lambda k: u.get(k) or 0
        w = g('cache_creation_input_tokens')
        c['total'] += g('input_tokens') + 2 * w + .1 * g('cache_read_input_tokens') + 5 * g('output_tokens')
        c['memory'] = max(c['memory'], w + g('cache_read_input_tokens'))
        if prev is not None and s - prev > 300 and w > 50000: c['wakes'] += 1; c['wakecost'] += 2 * w
        prev = s
    return c['total'], os.path.basename(f)[:24], c['wakes'], c['wakecost'], c['memory']
if __name__ == '__main__':
    first = datetime.fromisoformat(DAY + 'T00:00:00+00:00').timestamp()
    fs = [f for f in glob.glob(R + '/**/*.jsonl', recursive=True) if os.path.getmtime(f) >= first]
    out = sorted((x for x in Pool(3).map(one, fs) if x), reverse=True)
    print(f'{DAY}  합계 {sum(o[0] for o in out)/1e6:.0f}백만, 다시 깨우기 {sum(o[2] for o in out)}번 = {sum(o[3] for o in out)/1e6:.0f}백만')
    for o in out: print(f'  {o[1]:<26}{o[0]/1e6:6.1f}백만  깨우기 {o[2]:>3}번 {o[3]/1e6:6.1f}백만  기억 {o[4]//1000}천')
