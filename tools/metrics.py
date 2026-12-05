#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""metrics.py -- SDD-Plus metrics snapshot (plan section 8, M2 E2-3).

Auto-collected (from tools and evidence markers):
  corpus registration  : corpus-run --check-only (subprocess)
  corpus execution     : latest sync-window report marker CORPUS
  fixedpoint pass rate : all sync-window report markers FIXEDPOINT
  sync window rate     : found windows / planned (CLI, default=found)
  baseline drift       : latest baseline report marker BASELINE-DRIFT
Carried forward (marker block of the previous snapshot; first run seeds
from M0/M1 evidence, see --seed-* defaults and results/m1-verification.md):
  gate first-pass rate / regression convergence rounds / attribution mix

Usage:
  metrics.py --write [--planned-windows N]
  metrics.py --write --seed-gate "M0 5/5; M1 hooks 7/9" \
                    --seed-convergence 1 --seed-attribution "env1 tool2 prod0"

Output: results/metrics-<date>.md ending in a METRIC marker block.
Exit codes: 0 written; 2 usage error.
"""
import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RESULTS = REPO / 'results'
PY = sys.executable

CARRIED_KEYS = ('gate_first_pass', 'convergence_rounds', 'attribution')


def run_corpus_check():
    script = REPO / 'tools' / 'corpus-run.py'
    proc = subprocess.run([PY, str(script), '--check-only'],
                          cwd=str(REPO), capture_output=True, timeout=120)
    text = proc.stdout.decode('utf-8', errors='replace')
    entries = diff = None
    m = re.search(r'corpus entries: (\d+)', text)
    if m:
        entries = int(m.group(1))
    m = re.search(r'registration diff: (\d+)', text)
    if m:
        diff = int(m.group(1))
    return entries, diff, proc.returncode


def scan_windows():
    found = []
    if RESULTS.exists():
        for p in sorted(RESULTS.glob('sync-window-*.md')):
            text = p.read_text(encoding='utf-8', errors='replace')
            fp = re.search(r'^FIXEDPOINT: (\S+)', text, re.M)
            cor = re.search(r'^CORPUS: (\S+)', text, re.M)
            found.append({'file': p.name,
                          'fixedpoint': fp.group(1) if fp else 'SKIP',
                          'corpus': cor.group(1) if cor else 'SKIP'})
    return found


def latest_baseline_drift():
    if not RESULTS.exists():
        return None
    # drift markers live in baseline-check reports (and legacy snapshots);
    # pick the most recently written file carrying a marker
    cands = list(RESULTS.glob('baseline-check-*.md'))
    cands += list(RESULTS.glob('baseline-tbs-tbf-*.md'))
    if not cands:
        return None
    for p in sorted(cands, key=lambda q: q.stat().st_mtime, reverse=True):
        m = re.search(r'^BASELINE-DRIFT: (\d+)', p.read_text(
            encoding='utf-8', errors='replace'), re.M)
        if m:
            return int(m.group(1))
    return None


def previous_snapshot(exclude):
    if not RESULTS.exists():
        return None
    cands = sorted(RESULTS.glob('metrics-*.md'))
    cands = [p for p in cands if p.name != exclude]
    return cands[-1] if cands else None


def parse_carried(path):
    carried = {}
    if not path:
        return carried
    text = path.read_text(encoding='utf-8', errors='replace')
    for key in CARRIED_KEYS:
        m = re.search(r'^METRIC %s: (.+)$' % key, text, re.M)
        if m:
            carried[key] = m.group(1).strip()
    return carried


def main():
    ap = argparse.ArgumentParser(description='SDD-Plus metrics snapshot')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--planned-windows', type=int, default=None)
    ap.add_argument('--seed-gate',
                    default='M0 判据 5/5 一次过；M1 提交钩子 9 次执行（2 拦截+7 放行），构建 2 轮（第 1 轮环境根因失败）')
    ap.add_argument('--seed-convergence', default='1（M1 单轮全绿）')
    ap.add_argument('--seed-attribution',
                    default='环境类 1（msys pwd 路径）；工具类 2（注解正则、参数连写）；产品代码 0')
    args = ap.parse_args()
    if not args.write:
        ap.print_help()
        sys.exit(2)

    today = date.today().isoformat()
    out_name = 'metrics-%s.md' % today
    seq = 1
    while (RESULTS / out_name).exists():
        seq += 1
        out_name = 'metrics-%s-%d.md' % (today, seq)
    out_path = RESULTS / out_name

    entries, diff, corpus_rc = run_corpus_check()
    windows = scan_windows()
    fp_ok = sum(1 for w in windows if w['fixedpoint'] == 'OK')
    fp_total = sum(1 for w in windows if w['fixedpoint'] in ('OK', 'FAIL'))
    planned = args.planned_windows if args.planned_windows else len(windows)
    carried = parse_carried(previous_snapshot(out_name))
    if 'gate_first_pass' not in carried:
        carried['gate_first_pass'] = args.seed_gate
    if 'convergence_rounds' not in carried:
        carried['convergence_rounds'] = args.seed_convergence
    if 'attribution' not in carried:
        carried['attribution'] = args.seed_attribution
    corpus_exec = windows[-1]['corpus'] if windows else 'SKIP'

    out = []
    out.append('# 度量快照 %s（results/）' % today)
    out.append('')
    out.append('> 产出者：tools/metrics.py（计划 §八/E2-3）。自动采集项由工具与证据标记直接计算；'
               '结转项（Gate 一次通过率/收敛轮次/归因分布）自上一快照 METRIC 标记块结转，'
               '首账种子取自 M0/M1 证据（results/m1-verification.md 度量小样）。')
    out.append('')
    out.append('## 指标表')
    out.append('')
    out.append('| 指标 | 口径来源 | 值 |')
    out.append('|---|---|---|')
    out.append('| 语料执行率 | 最新窗口 CORPUS 标记 | %s |' % corpus_exec)
    out.append('| 语料注册差集 | corpus-run --check-only（本次实跑） | %s（条目 %s，退出码 %s） |'
               % (diff, entries, corpus_rc))
    out.append('| 固定点通过率 | 全部窗口 FIXEDPOINT 标记 | %d/%d |' % (fp_ok, fp_total))
    out.append('| 同步窗口执行率 | 窗口报告数 ÷ 计划数 | %d/%d |'
               % (len(windows), planned))
    out.append('| 官方基线漂移 | 最新 baseline BASELINE-DRIFT 标记 | %s |'
               % latest_baseline_drift())
    out.append('| Gate 一次通过率 | 结转（证据摘录） | %s |' % carried['gate_first_pass'])
    out.append('| 全量回归收敛轮次 | 结转（证据摘录） | %s |' % carried['convergence_rounds'])
    out.append('| 缺陷归因分布 | 结转（证据摘录） | %s |' % carried['attribution'])
    out.append('')
    out.append('## 窗口清单')
    out.append('')
    if windows:
        out.append('| 窗口报告 | FIXEDPOINT | CORPUS |')
        out.append('|---|---|---|')
        for w in windows:
            out.append('| %s | %s | %s |'
                       % (w['file'], w['fixedpoint'], w['corpus']))
    else:
        out.append('（暂无窗口报告）')
    out.append('')
    out.append('## METRIC 标记块（下份快照结转用）')
    out.append('')
    out.append('```')
    out.append('METRIC corpus_entries: %s' % entries)
    out.append('METRIC corpus_diff: %s' % diff)
    out.append('METRIC corpus_exec: %s' % corpus_exec)
    out.append('METRIC fixedpoint: %d/%d' % (fp_ok, fp_total))
    out.append('METRIC windows: %d/%d' % (len(windows), planned))
    out.append('METRIC baseline_drift: %s' % latest_baseline_drift())
    out.append('METRIC gate_first_pass: %s' % carried['gate_first_pass'])
    out.append('METRIC convergence_rounds: %s' % carried['convergence_rounds'])
    out.append('METRIC attribution: %s' % carried['attribution'])
    out.append('```')
    out.append('')
    out.append('> AI生成')
    out.append('')
    RESULTS.mkdir(exist_ok=True)
    out_path.write_text('\n'.join(out), encoding='utf-8')
    print('WROTE %s' % out_path.relative_to(REPO).as_posix())
    print('corpus %s entries/diff=%s/%s  fixedpoint %d/%d  windows %d/%d'
          % (corpus_exec, entries, diff, fp_ok, fp_total, len(windows), planned))
    sys.exit(0)


if __name__ == '__main__':
    main()
