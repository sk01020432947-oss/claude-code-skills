#!/usr/bin/env python3
"""R5: 5레벨·두자리 넘버링 점검 (읽기 전용). 아무것도 옮기거나 바꾸지 않는다.
사용: python3 -I r5_level_audit.py <폴더> [--max-level 5] [--plan 계획.md]
--plan 을 주면 최상위 폴더에 붙일 번호안(10,20,..; 99=아카이브) 대조표를 쓴다."""
import os, re, sys, unicodedata
from collections import Counter
SKIP = {'node_modules', '.git', 'venv', '.venv', 'site-packages', '__pycache__', 'dist', 'build', '.obsidian'}
NUM = re.compile(r'^\d{2}[ ._-]')
ARCH = re.compile(r'(archive|아카이브|backup|_backup|보관|old|기타)', re.I)

def audit(root, max_level=5):
    depth, deep, top = Counter(), [], []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if not d.startswith('.') and d not in SKIP]
        rel = os.path.relpath(dp, root)
        lv = 0 if rel == '.' else rel.count(os.sep) + 1
        if lv == 0:
            top = sorted(unicodedata.normalize('NFC', d) for d in dns)
        for f in fns:
            if f.startswith('.'):
                continue
            depth[lv + 1] += 1
            if lv + 1 > max_level:
                deep.append(os.path.join(rel, f))
    return top, depth, deep

def plan(top):
    rows, n = [], 10
    for d in top:
        if NUM.match(d):
            rows.append((d, d, '이미 번호 있음'))
        elif ARCH.search(d):
            rows.append((d, '99_아카이브/' + d, '아카이브 후보'))
        else:
            rows.append((d, f'{n:02d}_{d}', '번호 제안')); n = min(n + 10, 90) if n < 90 else 90
    return rows

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'selftest':
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            for p in ['a/b/c/d/e/f/x.txt', '10_일/y.txt', 'backup/z.txt']:
                os.makedirs(os.path.join(t, os.path.dirname(p)), exist_ok=True); open(os.path.join(t, p), 'w').close()
            top, depth, deep = audit(t)
            assert len(deep) == 1 and depth[7] == 1, (depth, deep)
            r = dict((x[0], x[2]) for x in plan(top))
            assert r['10_일'] == '이미 번호 있음' and r['backup'] == '아카이브 후보' and r['a'] == '번호 제안'
        print('selftest ok'); sys.exit()
    root = os.path.expanduser(a[0]); ml = int(a[a.index('--max-level') + 1]) if '--max-level' in a else 5
    top, depth, deep = audit(root, ml); tot = sum(depth.values())
    print(f'최상위 폴더 {len(top)}개 / 번호 붙은 것 {sum(1 for d in top if NUM.match(d))}개')
    print(f'파일 {tot:,}개 / {ml}레벨 초과 {len(deep):,}개 ({len(deep)/max(tot,1):.1%}) / 최대 깊이 {max(depth) if depth else 0}')
    print('레벨별 파일 수', dict(sorted(depth.items())))
    for p in deep[:10]: print('  깊음:', p)
    if '--plan' in a:
        out = a[a.index('--plan') + 1]
        with open(out, 'w') as f:
            f.write(f'# 번호안 (실행 안 함) — {root}\n\n| 지금 | 제안 | 판단 |\n|---|---|---|\n')
            for r in plan(top): f.write('| ' + ' | '.join(r) + ' |\n')
        print('번호안:', out)
