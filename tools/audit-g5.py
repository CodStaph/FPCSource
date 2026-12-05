#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit-g5.py -- G5-08 closing consistency audit (plan section 12.4).

Cross-checks at the tag point (sdd/q1-close == HEAD):
  plan checkboxes <-> tag <-> task-numbered commits <-> evidence reports
Three check families (status / counts / registry), zero FAIL required.

Checks:
  A1 plan    : milestones M0..M7 all checked in the plan table
  A2 tag     : tag sdd/q1-close exists and points exactly at HEAD
  A3 commits : every commit on sdd/engagement since origin/main carries a
               task-numbered subject ^M<digits>; merge commits exempt
  A4 evidence: required evidence files for M0..M7 all exist
  A5 status  : registry statuses -- M0..M6 band rows and M7 REQ-0504..0506
               all "已完成"; problem-band rows in {已完成, 进行中, 观察池}
  A6 counts  : registry row count == expected; corpus file count on disk
               == registry corpus-column file count
  A7 registry: corpus registration diff == 0 (corpus-run --check-only)
  A8 freeze  : freeze gate zero failures
Output: results/m7-audit-<date>.md. Exit 0 iff zero FAIL.
All tool output is ASCII.
"""
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RESULTS = REPO / 'results'
TAG = 'sdd/q1-close'
PY = sys.executable

EVIDENCE = {
    'M0': ['results/m0-hook-proof.md'],
    'M1': ['results/fixedpoint-2026-12-05.md'],
    'M2': ['results/sync-window-2026-12-06-1.md',
           'results/sync-window-2026-12-06-2.md'],
    'M3': ['results/m3-verification.md', 'results/m3-defects-2026-12-06.md',
           'results/m3-fix-42162-2026-12-06.md'],
    'M4': ['results/m4-verification.md', 'results/m4-defects-2026-12-06.md',
           'results/m4-coupling-survey-2026-12-06.md'],
    'M5': ['results/m5-verification.md', 'results/m5-readiness-2026-12-06.md'],
    'M6': ['results/m6-verification.md', 'results/upgrade-impact.md'],
    'M7': ['results/m7-verification.md', 'results/sync-window-2026-12-06-3.md',
           'results/metrics-2026-12-06-2.md'],
}
EXPECTED_REGISTRY_ROWS = 52
COMMIT_RE = re.compile(r'^M\d+(\.\d+)?\s+\w+\(')


def git(args):
    proc = subprocess.run(['git'] + args, cwd=str(REPO),
                          capture_output=True, timeout=60)
    return proc.returncode, proc.stdout.decode('utf-8', errors='replace')


def check(checks, cid, name, ok, detail):
    checks.append((cid, name, bool(ok), detail))


def main():
    checks = []

    # A1 plan checkboxes
    plan = (REPO / 'FPC-SDD开发进度计划.md').read_text(encoding='utf-8')
    ms = re.findall(r'^\| (M\d) [^|]+\|[^|]+\|[^|]+\|[^|]+\|[^|]+\|[^|]+\|[^|]+\| (☑|☐)', plan, re.M)
    plan_ok = len(ms) == 8 and all(v == '☑' for _, v in ms)
    check(checks, 'A1', 'plan M0..M7 all checked', plan_ok,
          'milestones=%d, unchecked=%d' % (len(ms), sum(1 for _, v in ms if v == '☐')))

    # A2 tag
    rc, tag_rev = git(['rev-parse', TAG])
    rc2, head_rev = git(['rev-parse', 'HEAD'])
    tag_ok = rc == 0 and tag_rev.strip() == head_rev.strip()
    check(checks, 'A2', 'tag %s == HEAD' % TAG, tag_ok,
          'tag=%s head=%s' % (tag_rev.strip()[:12], head_rev.strip()[:12]))

    # A3 task-numbered commits
    rc, log = git(['log', 'origin/main..HEAD', '--format=%s'])
    subjects = [s for s in log.splitlines() if s.strip()]
    bad = [s for s in subjects
           if not s.startswith('Merge ') and not COMMIT_RE.match(s)]
    merges = sum(1 for s in subjects if s.startswith('Merge '))
    check(checks, 'A3', 'all commits task-numbered', not bad,
          'commits=%d merges=%d bad=%d %s'
          % (len(subjects), merges, len(bad), bad[:3]))

    # A4 evidence files
    missing = []
    for band, files in EVIDENCE.items():
        for f in files:
            if not (REPO / f).is_file():
                missing.append('%s:%s' % (band, f))
    check(checks, 'A4', 'milestone evidence files exist', not missing,
          'required=%d missing=%d %s'
          % (sum(len(v) for v in EVIDENCE.values()), len(missing), missing[:4]))

    # A5/A6 registry
    reg = (REPO / 'spec' / 'registry.md').read_text(encoding='utf-8')
    rows = [dict(zip(
        ('req', 'src', 'type', 'ac', 'pos', 'neg', 'task', 'status'),
        [c.strip() for c in line.split('|')[1:-1]]))
        for line in reg.splitlines() if line.startswith('| REQ-')]
    # A5: bands complete
    band_prefixes = ('REQ-000', 'REQ-010', 'REQ-030', 'REQ-040',
                     'REQ-0501', 'REQ-0502', 'REQ-0503', 'REQ-0504',
                     'REQ-0505', 'REQ-0506')
    not_done = [r['req'] for r in rows
                if r['req'].startswith(band_prefixes)
                and r['status'] != '已完成']
    problem_bad = [r['req'] for r in rows
                   if r['req'].startswith('REQ-02')
                   and r['status'] not in ('已完成', '进行中', '观察池')]
    check(checks, 'A5', 'registry statuses consistent',
          not not_done and not problem_bad,
          'pending=%s problem_bad=%s' % (not_done, problem_bad))
    # A6: counts
    corpus_files = set()
    for d in ('tests/conformance/accept', 'tests/conformance/reject'):
        p = REPO / d
        if p.exists():
            for f in p.iterdir():
                if f.suffix in ('.pas', '.pp'):
                    corpus_files.add(f)
    reg_files = set()
    for r in rows:
        for col in ('pos', 'neg'):
            if r[col] and r[col] != '—':
                for item in r[col].split(','):
                    item = item.strip()
                    if item:
                        reg_files.add(REPO / item)
    reg_missing = sorted(str(p) for p in reg_files if not p.is_file())
    counts_ok = (len(rows) == EXPECTED_REGISTRY_ROWS
                 and len(corpus_files) == len(reg_files)
                 and not reg_missing)
    check(checks, 'A6', 'counts: registry rows and corpus files',
          counts_ok,
          'rows=%d(expected %d) corpus=%d registered=%d missing=%d'
          % (len(rows), EXPECTED_REGISTRY_ROWS, len(corpus_files),
             len(reg_files), len(reg_missing)))

    # A7 corpus registration diff
    proc = subprocess.run([PY, str(REPO / 'tools' / 'corpus-run.py'),
                           '--check-only'], cwd=str(REPO),
                          capture_output=True, timeout=180)
    out = proc.stdout.decode('utf-8', errors='replace')
    m = re.search(r'registration diff: (\d+)', out)
    diff = int(m.group(1)) if m else -1
    check(checks, 'A7', 'corpus registration diff == 0',
          diff == 0 and proc.returncode == 0, 'diff=%s rc=%d' % (diff, proc.returncode))

    # A8 freeze gate
    proc = subprocess.run([PY, str(REPO / 'tools' / 'freeze-hash.py'),
                           '--check'], cwd=str(REPO),
                          capture_output=True, timeout=120)
    out = proc.stdout.decode('utf-8', errors='replace')
    m = re.search(r'CHECK: (\d+) entries, (\d+) failed', out)
    failed = int(m.group(2)) if m else -1
    check(checks, 'A8', 'freeze gate zero failures',
          failed == 0 and proc.returncode == 0,
          'entries=%s failed=%s' % (m.group(1) if m else '?', failed))

    # report
    today = date.today().isoformat()
    fails = sum(1 for c in checks if not c[2])
    lines = []
    lines.append('# G5-08 收官一致性审计（results/m7-audit-%s.md）' % today)
    lines.append('')
    lines.append('> 产出者：tools/audit-g5.py（计划 §十二.4）。审计于 tag `%s` 提交点执行；'
                 '本报告自身与其后收官文档为 tag 后提交（收官文档轨）。' % TAG)
    lines.append('')
    lines.append('## 检查结果')
    lines.append('')
    lines.append('| 检查 | 内容 | 结果 | 明细 |')
    lines.append('|---|---|---|---|')
    for cid, name, ok, detail in checks:
        lines.append('| %s | %s | %s | %s |'
                     % (cid, name, 'PASS' if ok else 'FAIL', detail))
    lines.append('')
    lines.append('## 结论')
    lines.append('')
    lines.append('三查（状态/计数/登记面）＋计划/tag/提交/证据交叉核对：'
                 '**%d 项检查，%d FAIL**。%s'
                 % (len(checks), fails,
                    'G5-08 通过。' if fails == 0 else '存在 FAIL，不得收官。'))
    lines.append('')
    lines.append('> AI生成')
    lines.append('')
    out_path = RESULTS / ('m7-audit-%s.md' % today)
    RESULTS.mkdir(exist_ok=True)
    out_path.write_text('\n'.join(lines), encoding='utf-8')
    print('WROTE %s' % out_path.relative_to(REPO).as_posix())
    for cid, name, ok, detail in checks:
        print('%s %s %s -- %s' % ('PASS' if ok else 'FAIL', cid, name, detail))
    print('AUDIT: %s (%d checks, %d FAIL)'
          % ('PASS' if fails == 0 else 'FAIL', len(checks), fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
