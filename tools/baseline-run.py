#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""baseline-run.py -- official tbs/tbf sampling regression baseline (M2, E2-2).

Samples N files from tests/tbs (must compile) and tests/tbf (must fail,
official {%FAIL} semantics), compiles each with the given compiler/rtl/opt,
and writes results/baseline-tbs-tbf-<target>-<date>.md.

Sampling is deterministic: sorted file list + fixed seed 20261205.
The sampled file list is stored in the baseline; --check re-compiles the
STORED list (not a fresh sample) and reports verdict drift.

Usage:
  baseline-run.py --ppc PATH --rtl DIR --target x86_64-win64 [--n 30] [--opt -O2]
  baseline-run.py --ppc PATH --rtl DIR --target x86_64-win64 --check

Markers (parsed by metrics.py / window reports):
  BASELINE-TARGET: <target>
  BASELINE-TBS: <ok>/<total>
  BASELINE-TBF: <ok>/<total>
  BASELINE-UNEXPECTED: <n>
  BASELINE-DRIFT: <n>          (only with --check)
Exit codes: 0 report written; 1 unexpected failures present (still written);
2 usage/env error.
"""
import argparse
import random
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TBS = REPO / 'tests' / 'tbs'
TBF = REPO / 'tests' / 'tbf'
RESULTS = REPO / 'results'
TMP_ROOT = REPO / '.temp' / 'baseline'
SEED = 20261205


def sample_files(directory, n):
    files = sorted([p for p in directory.iterdir()
                    if p.suffix.lower() in ('.pp', '.pas')])
    if len(files) <= n:
        return files
    return sorted(random.Random(SEED).sample(files, n))


def official_opt(src):
    """Read the official per-test {%opt=...} annotation (first lines),
    e.g. tb0412 carries '{ %opt=-Oonoconstprop }' -- its runtime semantics
    require constprop to stay OFF, so the harness must honor it (M7)."""
    try:
        with open(src, encoding='utf-8', errors='replace') as f:
            head = [f.readline() for _ in range(5)]
    except OSError:
        return []
    flags = []
    for line in head:
        m = re.match(r'\s*\{\s*%opt=([^}]+)\}', line)
        if m:
            flags += [x for x in m.group(1).strip().split(',') if x]
            break
    return flags


def compile_one(ppc, rtl, opt, src, tag):
    outdir = TMP_ROOT / tag
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = [str(ppc), '-n', '-B', '-Fu' + str(rtl), '-FE' + str(outdir)]
    if opt:
        cmd += opt.split()
    cmd += official_opt(src)
    cmd.append(str(src))
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=90)
    except subprocess.TimeoutExpired:
        return 124, 'timeout after 90s'
    out = (proc.stderr + proc.stdout).decode('utf-8', errors='replace')
    errline = ''
    for line in out.splitlines():
        if re.search(r'(Error|Fatal|Fatal error)', line):
            errline = line.strip()[:100]
            break
    return proc.returncode, errline


def verdict_for(kind, rc):
    if kind == 'tbs':
        return 'OK' if rc == 0 else 'FAIL'
    return 'OK' if rc != 0 else 'FAIL'


def find_latest_baseline(target):
    if not RESULTS.exists():
        return None
    cands = list(RESULTS.glob('baseline-tbs-tbf-%s-*.md' % target))
    if not cands:
        return None
    # mtime, not name sort: sequenced names ('-2.md') would lose against
    # the unsequenced same-day name in plain string order
    return max(cands, key=lambda p: p.stat().st_mtime)


def parse_stored(path):
    """Return {relative posix path -> verdict}.
    Accepts the current format 'VERDICT tests/tbs/x.pp OK' and the
    legacy 3-token format 'VERDICT tbs x.pp OK' (parent name only,
    implicitly under tests/)."""
    stored = {}
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r'VERDICT (\S+) (OK|FAIL)$', line)
        if m:
            stored[m.group(1)] = m.group(2)
            continue
        m = re.match(r'VERDICT (\S+) (\S+) (OK|FAIL)$', line)
        if m:
            stored['tests/%s/%s' % (m.group(1), m.group(2))] = m.group(3)
    return stored


def main():
    ap = argparse.ArgumentParser(description='official tbs/tbf baseline')
    ap.add_argument('--ppc', required=True)
    ap.add_argument('--rtl', required=True)
    ap.add_argument('--target', required=True)
    ap.add_argument('--n', type=int, default=30)
    ap.add_argument('--opt', default='-O2')
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()

    ppc = Path(args.ppc)
    rtl = Path(args.rtl)
    if not ppc.is_file() or not rtl.is_dir():
        print('ERROR: --ppc/--rtl not found')
        sys.exit(2)
    today = date.today().isoformat()
    if args.check:
        # Check mode NEVER touches baseline snapshots (results/ is
        # append-only): it writes an independent drift report instead,
        # sequenced per day. "Previous" = latest snapshot, same day
        # included (fix-vs-baseline comparison on one day is the norm).
        seq = 1
        for p in RESULTS.glob('baseline-check-%s-%s-*.md' % (args.target, today)):
            seq += 1
        out_name = 'baseline-check-%s-%s-%d.md' % (args.target, today, seq)
        prev = find_latest_baseline(args.target)
        if prev is None:
            print('ERROR: no baseline for target %s' % args.target)
            sys.exit(2)
        stored = parse_stored(prev)
        files = [REPO / rel for rel in stored.keys()]
        print('CHECK against %s (%d files)' % (prev.name, len(files)))
    else:
        out_name = 'baseline-tbs-tbf-%s-%s.md' % (args.target, today)
        seq = 1
        while (RESULTS / out_name).exists():
            seq += 1
            out_name = 'baseline-tbs-tbf-%s-%s-%d.md' % (args.target, today, seq)
        files = sample_files(TBS, args.n) + sample_files(TBF, args.n)
        stored = {}
    out_path = RESULTS / out_name

    records = []
    unexpected = 0
    for src in files:
        kind = 'tbs' if 'tbs' in src.parent.name else 'tbf'
        tag = '%s-%s' % (kind, src.stem)
        rc, errline = compile_one(ppc, rtl, args.opt, src, tag)
        verdict = verdict_for(kind, rc)
        if verdict == 'FAIL':
            unexpected += 1
        records.append((kind, src, rc, verdict, errline))

    tbs_ok = sum(1 for r in records if r[0] == 'tbs' and r[3] == 'OK')
    tbs_total = sum(1 for r in records if r[0] == 'tbs')
    tbf_ok = sum(1 for r in records if r[0] == 'tbf' and r[3] == 'OK')
    tbf_total = sum(1 for r in records if r[0] == 'tbf')
    drift = 0
    if args.check:
        for kind, src, rc, verdict, err in records:
            key = src.relative_to(REPO).as_posix()
            old = stored.get(key)
            if old and old != verdict:
                drift += 1

    out = []
    out.append('# 官方语料抽样基线：%s（results/）' % args.target)
    out.append('')
    out.append('> 产出者：tools/baseline-run.py（计划 M2/E2-2）。抽样确定性：'
               '排序后文件表＋种子 %d；tbs 须编译成功、tbf 须编译失败'
               '（官方 {%%FAIL} 语义，仅编译不运行）。' % SEED)
    out.append('')
    out.append('| 项 | 值 |')
    out.append('|---|---|')
    out.append('| 日期 | %s |' % today)
    out.append('| 目标 | %s |' % args.target)
    out.append('| 编译器 | %s |' % ppc.as_posix())
    out.append('| RTL | %s |' % rtl.as_posix())
    out.append('| 编译开关 | %s |' % args.opt)
    out.append('| 抽样量 | tbs %d / tbf %d |' % (tbs_total, tbf_total))
    out.append('| 判定 | tbs %d/%d 通过；tbf %d/%d 如期拒绝；意外 %d |'
               % (tbs_ok, tbs_total, tbf_ok, tbf_total, unexpected))
    if args.check:
        out.append('| 对照基线 | 漂移 %d 件 |' % drift)
    out.append('')
    out.append('## 逐件判定（机器可读 VERDICT 行在文末）')
    out.append('')
    out.append('| 类 | 文件 | rc | 判定 | 首错误行 |')
    out.append('|---|---|---|---|---|')
    for kind, src, rc, verdict, err in records:
        rel = src.relative_to(REPO).as_posix()
        out.append('| %s | %s | %d | %s | %s |'
                   % (kind, rel, rc, verdict, err or '-'))
    out.append('')
    out.append('## 机器标记')
    out.append('')
    out.append('```')
    out.append('BASELINE-TARGET: %s' % args.target)
    out.append('BASELINE-TBS: %d/%d' % (tbs_ok, tbs_total))
    out.append('BASELINE-TBF: %d/%d' % (tbf_ok, tbf_total))
    out.append('BASELINE-UNEXPECTED: %d' % unexpected)
    if args.check:
        out.append('BASELINE-DRIFT: %d' % drift)
    for kind, src, rc, verdict, err in records:
        out.append('VERDICT %s %s' % (src.relative_to(REPO).as_posix(), verdict))
    out.append('```')
    out.append('')
    out.append('> AI生成')
    out.append('')
    RESULTS.mkdir(exist_ok=True)
    out_path.write_text('\n'.join(out), encoding='utf-8')
    print('WROTE %s' % out_path.relative_to(REPO).as_posix())
    print('BASELINE-TBS: %d/%d  BASELINE-TBF: %d/%d  UNEXPECTED: %d'
          % (tbs_ok, tbs_total, tbf_ok, tbf_total, unexpected))
    if args.check:
        print('BASELINE-DRIFT: %d' % drift)
        sys.exit(1 if drift else 0)
    sys.exit(1 if unexpected else 0)


if __name__ == '__main__':
    main()
