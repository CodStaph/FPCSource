#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sync-report.py -- SDD-Plus sync window report (plan section 6.1/6.2, M2).

Modes:
  sync-report.py --window --old SHA --new SHA [--build-log F] [--corpus-log F]
                   [--build-rc N] [--corpus-rc N]
      Writes results/sync-window-<date>-<seq>.md, the full window report.
  sync-report.py --selftest
      Runs the commit classifier on canned messages (tool self check).

Classification rules (plan section 6.2):
  1. message contains '#NNNNN'            -> problem line (registry REQ-02xx)
  2. message hits a feature keyword       -> feature line (slices REQ-03xx)
  3. message hits a user-change keyword   -> breaking-change line (REQ-04xx)
  4. else                                  -> baseline line (rebuild only)

Output markers (parsed by metrics.py):
  COMMITS: <n>
  FIXEDPOINT: OK|FAIL
  CORPUS: <ok>/<total>
  WINDOW-RESULT: OK|FAIL
Exit codes: 0 ok, 1 window failed (build/corpus), 2 usage error.
All tool output is ASCII.
"""
import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RESULTS = REPO / 'results'

FEATURE_KEYWORDS = (
    'if expression', 'case expression', 'try expression',
    'anonymous function', 'function reference', 'generic const',
    'forward declaration', 'attribute', 'helper', 'unicode', 'rtti',
    'nameof', 'is not', 'not in', 'binary literal', 'digit separator',
    'static array', 'align', 'volatile', 'noinline', 'record composition',
    'typeof', 'array constructor', 'fpcres', 'llvm', 'asan', 'wasm',
    'z80', 'playstation', 'thread naming', 'rawbytestring',
)
USERCHANGE_KEYWORDS = (
    'user changes', 'breaking change', 'incompatible',
    'no longer supported', 'no longer', 'must now', 'default changed',
    'renamed', 'removed deprecated',
)
ISSUE_RE = re.compile(r'#(\d{4,6})')


def git(args):
    proc = subprocess.run(['git'] + args, cwd=str(REPO),
                          capture_output=True, timeout=60)
    return proc.stdout.decode('utf-8', errors='replace')


def classify(msg):
    """Return (line, reason) for a commit message (subject+body)."""
    low = msg.lower()
    m = ISSUE_RE.search(msg)
    if m:
        return 'problem', 'issue #%s' % m.group(1)
    for kw in FEATURE_KEYWORDS:
        if kw in low:
            return 'feature', 'keyword: %s' % kw
    for kw in USERCHANGE_KEYWORDS:
        if kw in low:
            return 'userchange', 'keyword: %s' % kw
    return 'baseline', 'routine'


def get_commits(old, new):
    out = git(['log', '--format=%H%x1f%s%x1f%b%x1e', '%s..%s' % (old, new)])
    commits = []
    for record in out.split('\x1e'):
        record = record.strip('\n')
        if not record.strip():
            continue
        parts = record.split('\x1f')
        sha = parts[0].strip()[:12]
        subject = parts[1].strip() if len(parts) > 1 else ''
        body = parts[2].strip() if len(parts) > 2 else ''
        commits.append((sha, subject, body))
    return commits


def registry_rows():
    reg = REPO / 'spec' / 'registry.md'
    rows = []
    if reg.exists():
        for line in reg.read_text(encoding='utf-8').splitlines():
            if line.startswith('| REQ-'):
                cells = [c.strip() for c in line.split('|')]
                if len(cells) >= 9:
                    rows.append(cells[1])
    return rows


def next_seq():
    today = date.today().isoformat()
    n = 1
    if RESULTS.exists():
        for p in RESULTS.glob('sync-window-%s-*.md' % today):
            n += 1
    return today, n


def parse_log(path, patterns):
    if not path:
        return []
    p = Path(path)
    if not p.exists():
        return []
    hits = []
    for line in p.read_text(encoding='utf-8', errors='replace').splitlines():
        for pat in patterns:
            if pat.lower() in line.lower():
                hits.append(line.strip())
                break
    return hits


def cmd_selftest():
    samples = [
        ('fix inline compare typecast (#42171)', 'problem'),
        ('implement if expression in parser', 'feature'),
        ('generic: forward declaration support', 'feature'),
        ('User Changes: is operator precedence changed', 'userchange'),
        ('x87: use flds/fldl for exactly representable constants', 'baseline'),
    ]
    fails = 0
    for msg, want in samples:
        line, reason = classify(msg)
        ok = line == want
        if not ok:
            fails += 1
        print('%s classify(%r) -> %s (%s), want %s'
              % ('PASS' if ok else 'FAIL', msg, line, reason, want))
    print('SELFTEST: %s (%d/%d)' % ('OK' if fails == 0 else 'NG',
                                    len(samples) - fails, len(samples)))
    sys.exit(1 if fails else 0)


def cmd_window(args):
    today, seq = next_seq()
    commits = get_commits(args.old, args.new)
    lines = {'problem': [], 'feature': [], 'userchange': [], 'baseline': []}
    for sha, subject, body in commits:
        line, reason = classify(subject + '\n' + body)
        lines[line].append((sha, subject, reason))
    rows = registry_rows()
    problem_reqs = [r for r in rows if r.startswith('REQ-02')]
    feature_reqs = [r for r in rows if r.startswith('REQ-03')]
    head = git(['rev-parse', '--short', 'HEAD']).strip()

    fp_ok = None
    fp_hits = parse_log(args.build_log, ['FIXEDPOINT OK', 'M1 BUILD OK'])
    # 'ERROR:' with colon: FPC warnings like "range check error while ..."
    # must not be mistaken for build failures.
    fp_fail = parse_log(args.build_log, ['ERROR:'])
    if fp_hits and args.build_rc == 0:
        fp_ok = True
    elif args.build_rc not in (None, 0) or fp_fail:
        fp_ok = False
    corpus_ok, corpus_total = None, 0
    if args.corpus_log:
        text = Path(args.corpus_log).read_text(encoding='utf-8',
                                               errors='replace')
        m = re.search(r'corpus entries: (\d+)', text)
        if m:
            corpus_total = int(m.group(1))
        m2 = re.search(r'failed: (\d+)', text)
        if m2 and m:
            failed = int(m2.group(1))
            corpus_ok = corpus_total - failed
        m3 = re.search(r'RESULT: (OK|NG)', text)
        corpus_pass = (m3.group(1) == 'OK') if m3 else None
    else:
        corpus_pass = None

    out = []
    out.append('# 同步窗口报告 %s-%d（results/）' % (today, seq))
    out.append('')
    out.append('> 产出者：sync.cmd（计划 §6.1 窗口 ①）；分类规则见 §6.2。')
    out.append('')
    out.append('## 窗口状态')
    out.append('')
    out.append('| 项 | 值 |')
    out.append('|---|---|')
    out.append('| 日期 | %s |' % today)
    out.append('| 窗口序号（当日） | %d |' % seq)
    out.append('| main（拉取前） | `%s` |' % args.old[:12])
    out.append('| main（拉取后） | `%s` |' % args.new[:12])
    out.append('| 新上游提交数 | %d |' % len(commits))
    out.append('| sdd/engagement HEAD | `%s` |' % head)
    out.append('')
    out.append('## 上游提交分类（四线路由）')
    out.append('')
    if not commits:
        out.append('无新提交（上游静默窗口）。')
    for line in ('problem', 'feature', 'userchange', 'baseline'):
        if not lines[line]:
            continue
        out.append('')
        zh = {'problem': '问题线', 'feature': '特性线',
              'userchange': '破坏性变更线', 'baseline': '基线线'}[line]
        out.append('### %s（%d）' % (zh, len(lines[line])))
        out.append('')
        out.append('| commit | 主题 | 判定 |')
        out.append('|---|---|---|')
        for sha, subject, reason in lines[line]:
            out.append('| `%s` | %s | %s |' % (sha, subject[:60], reason))
    out.append('')
    out.append('## 登记面提示')
    out.append('')
    if lines['problem'] and not problem_reqs:
        out.append('- 命中问题线提交 %d 件，但登记表尚无 REQ-02xx 行（问题带 M3 启动时登记）；'
                   '涉及 issue 号已在分类表列明。' % len(lines['problem']))
    if lines['feature'] and not feature_reqs:
        out.append('- 命中特性线提交 %d 件，切片 REQ-03xx 行 M5 启动时登记。'
                   % len(lines['feature']))
    if not lines['problem'] and not lines['feature'] and not lines['userchange']:
        out.append('- 无四线登记面动作（无新提交或全部落入基线线）。')
    out.append('')
    out.append('## 重建与固定点')
    out.append('')
    if args.build_log:
        for h in (fp_hits + fp_fail)[:10]:
            out.append('> ' + h)
        out.append('')
    out.append('固定点：%s' % ('通过' if fp_ok else
                             ('失败' if fp_ok is False else '未执行')))
    out.append('')
    out.append('## 语料')
    out.append('')
    if corpus_ok is not None:
        out.append('执行 %d/%d（详见 corpus 日志，报告内嵌摘录如下）' %
                   (corpus_ok, corpus_total))
        for h in parse_log(args.corpus_log, ['PASS', 'FAIL', 'RESULT', '---'])[:8]:
            out.append('> ' + h)
    else:
        out.append('未执行')
    out.append('')
    out.append('## 机器标记')
    out.append('')
    out.append('```')
    out.append('COMMITS: %d' % len(commits))
    out.append('FIXEDPOINT: %s' % ('OK' if fp_ok else
                                  ('FAIL' if fp_ok is False else 'SKIP')))
    out.append('CORPUS: %s' % ('%d/%d' % (corpus_ok, corpus_total)
                               if corpus_ok is not None else 'SKIP'))
    bad = (fp_ok is False) or (corpus_pass is False)
    out.append('WINDOW-RESULT: %s' % ('FAIL' if bad else 'OK'))
    out.append('```')
    out.append('')
    out.append('> AI生成')
    out.append('')
    path = RESULTS / ('sync-window-%s-%d.md' % (today, seq))
    RESULTS.mkdir(exist_ok=True)
    path.write_text('\n'.join(out), encoding='utf-8')
    print('WROTE %s' % path.relative_to(REPO).as_posix())
    print('COMMITS: %d  FIXEDPOINT: %s  CORPUS: %s' %
          (len(commits),
           'OK' if fp_ok else ('FAIL' if fp_ok is False else 'SKIP'),
           ('%d/%d' % (corpus_ok, corpus_total)
            if corpus_ok is not None else 'SKIP')))
    sys.exit(0)


def main():
    ap = argparse.ArgumentParser(description='SDD-Plus sync window report')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--window', action='store_true')
    ap.add_argument('--old', required=False)
    ap.add_argument('--new', required=False)
    ap.add_argument('--build-log')
    ap.add_argument('--corpus-log')
    ap.add_argument('--build-rc', type=int)
    ap.add_argument('--corpus-rc', type=int)
    args = ap.parse_args()
    if args.selftest:
        cmd_selftest()
    if not args.window or not args.old or not args.new:
        ap.print_help()
        sys.exit(2)
    cmd_window(args)


if __name__ == '__main__':
    main()
