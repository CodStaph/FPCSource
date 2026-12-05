#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""corpus-run.py -- SDD-Plus corpus execution and registration diff checks.

Implements (plan M0/M1):
  - corpus scan with first-line annotation parsing (spec/annotation.md)
  - registration diff: corpus <-> registry (G4-08 equivalence)
  - corpus compile/run vs oracle when --ppc given (G4-04/G5-01 equivalence)

Usage:
  corpus-run.py [--check-only] [--ppc PATH] [--rtl DIR] [--sync-registry]

Exit codes: 0 all pass and diff==0; 1 failures or diff!=0; 2 usage/env error.
All tool output is ASCII (Windows console safety).
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CORPUS_ROOT = REPO / 'tests' / 'conformance'
REJECT_DIR = CORPUS_ROOT / 'reject'
ACCEPT_DIR = CORPUS_ROOT / 'accept'
REGISTRY = REPO / 'spec' / 'registry.md'
TMP_ROOT = REPO / '.temp' / 'corpus'

ANN_RE = re.compile(
    r'^\{\s*'
    r'%REQ=([^%\s]+)\s+'
    r'%EXPECT=(pass|fail)\s+'
    r'%DIAG=([^%\s]+)\s+'
    r'%TARGET=([^%\s]+)\s+'
    r'%OPT=([^%}]*?)\s*'
    r'(?:%ISSUE=([^%\s]+)\s*)?'
    r'\}\s*$'
)

SUPPORTED_TARGETS = {'x86_64-win64'}
CORPUS_TYPES = {'问题', '特性'}
ACTIVE_STATUS = {'进行中', '已完成'}
DASH = {'—', '-'}


def parse_registry():
    """Return list of row dicts for REQ table lines (or [] if no registry)."""
    if not REGISTRY.exists():
        return []
    rows = []
    lines = REGISTRY.read_text(encoding='utf-8').splitlines()
    for i, line in enumerate(lines):
        if line.startswith('| REQ-'):
            cells = [c.strip() for c in line.split('|')]
            if len(cells) >= 9:
                rows.append({
                    'line_no': i, 'raw': line,
                    'req': cells[1], 'source': cells[2], 'type': cells[3],
                    'ac': cells[4], 'pos': cells[5], 'neg': cells[6],
                    'task': cells[7], 'status': cells[8],
                })
    return rows


def scan_corpus():
    entries = []
    errors = []
    for kind, d in (('reject', REJECT_DIR), ('accept', ACCEPT_DIR)):
        if not d.exists():
            continue
        for src in sorted(list(d.glob('*.pas')) + list(d.glob('*.pp'))):
            with open(src, encoding='utf-8', errors='replace') as f:
                first = f.readline().rstrip('\r\n')
            m = ANN_RE.match(first)
            if not m:
                errors.append('annotation invalid or missing: %s'
                              % src.relative_to(REPO).as_posix())
                continue
            req, expect, diag, target, opt, issue = m.groups()
            entries.append({
                'kind': kind, 'path': src, 'req': req, 'expect': expect,
                'diag': diag, 'target': target, 'opt': opt.strip(),
                'issue': issue or '',
            })
    return entries, errors


def diff_check(entries, errors, rows):
    problems = list(errors)
    reqs_in_registry = {r['req'] for r in rows}
    for e in entries:
        if e['req'] not in reqs_in_registry:
            problems.append('unregistered REQ: %s (%s)' % (e['req'], e['path'].name))
    for r in rows:
        if r['type'] in CORPUS_TYPES and r['status'] in ACTIVE_STATUS:
            if not any(e['req'] == r['req'] for e in entries):
                problems.append('status ahead of corpus: %s status=%s'
                                % (r['req'], r['status']))
        for col in ('pos', 'neg'):
            cell = r[col]
            if cell and cell not in DASH:
                for item in [x.strip() for x in cell.split(',') if x.strip()]:
                    if not (REPO / item).exists():
                        problems.append('dead anchor %s %s: %s'
                                        % (r['req'], col, item))
    return problems


def run_compiler(ppc, rtl, e):
    outdir = TMP_ROOT / e['path'].stem
    outdir.mkdir(parents=True, exist_ok=True)
    exe = outdir / (e['path'].stem + '.exe')
    if exe.exists():
        exe.unlink()
    # FPC wants file options attached: -Fu<path>, -FE<path>; -o is rejected
    # when passed as a separate argument (verified 2026-12-05).
    cmd = [str(ppc), '-n', '-B', '-Fu' + str(rtl), '-FE' + str(outdir)]
    if e['opt']:
        cmd += e['opt'].split()
    cmd.append(str(e['path']))
    # hang-safe: a defect may make the program loop forever (#42162)
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        return None, exe, outdir
    return proc, exe, outdir


def check_entry(ppc, rtl, e):
    """Return (ok, detail_ascii)."""
    if e['expect'] == 'fail':
        proc, _, _ = run_compiler(ppc, rtl, e)
        if proc is None:
            return False, 'compile timeout after 180s'
        if proc.returncode == 0:
            return False, 'compile succeeded but failure expected'
        out = (proc.stderr + proc.stdout).decode('utf-8', errors='replace')
        if e['diag'].startswith('IE-'):
            # internal errors print their number: strict digit match
            digits = ''.join(ch for ch in e['diag'] if ch.isdigit())
            if digits and digits not in out:
                return False, 'expected diag %s not found in compiler output' % e['diag']
        elif e['diag'] not in ('-',) and not e['diag'].isdigit():
            # text diag (spec/annotation.md v1.1): '_' encodes spaces;
            # case-insensitive substring match against compiler output
            text = e['diag'].replace('_', ' ')
            if text.lower() not in out.lower():
                return False, 'expected diag %r not found in compiler output' % e['diag']
        else:
            # '-' or a pure numeric error id: rejection alone is the oracle
            # (FPC prints error ids only for internal errors)
            pass
        return True, 'rejected as expected (diag %s)' % e['diag']
    proc, exe, outdir = run_compiler(ppc, rtl, e)
    if proc is None:
        return False, 'compile timeout after 180s'
    if proc.returncode != 0:
        err = (proc.stderr + proc.stdout).decode('utf-8', errors='replace').strip()[:300]
        return False, 'compile failed rc=%d: %s' % (proc.returncode, err)
    if not exe.exists():
        return False, 'exe not produced'
    # hang-safe: a defect may make the program loop forever (#42162)
    try:
        run = subprocess.run([str(exe)], cwd=str(outdir),
                             capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return False, 'run timeout after 60s (program does not terminate)'
    oracle = e['path'].with_suffix('.out')
    if not oracle.exists():
        return False, 'oracle missing: %s' % oracle.name
    want = oracle.read_bytes()
    got = run.stdout
    if got != want:
        return False, ('output mismatch: got %d bytes, want %d bytes'
                       % (len(got), len(want)))
    return True, 'output matches oracle (%d bytes)' % len(want)


def sync_registry(entries):
    if not REGISTRY.exists():
        print('ERROR: registry not found: spec/registry.md')
        sys.exit(2)
    by_req = {}
    for e in entries:
        by_req.setdefault(e['req'], {'pos': [], 'neg': []})
        col = 'pos' if e['kind'] == 'accept' else 'neg'
        by_req[e['req']][col].append(e['path'].relative_to(REPO).as_posix())
    lines = REGISTRY.read_text(encoding='utf-8').splitlines()
    for r in parse_registry():
        if r['req'] in by_req:
            d = by_req[r['req']]
            cells = [c.strip() for c in r['raw'].split('|')]
            if d['pos']:
                cells[5] = ', '.join(d['pos'])
            if d['neg']:
                cells[6] = ', '.join(d['neg'])
            lines[r['line_no']] = '| ' + ' | '.join(cells[1:-1]) + ' |'
    REGISTRY.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    ap = argparse.ArgumentParser(description='SDD-Plus corpus runner')
    ap.add_argument('--check-only', action='store_true',
                    help='annotation+diff checks only, no compiler run')
    ap.add_argument('--ppc', help='compiler under test, e.g. compiler/ppcx64.exe')
    ap.add_argument('--rtl', help='RTL units dir, e.g. rtl/units/x86_64-win64')
    ap.add_argument('--sync-registry', action='store_true',
                    help='rewrite corpus columns in spec/registry.md')
    args = ap.parse_args()

    entries, errors = scan_corpus()
    rows = parse_registry()
    problems = diff_check(entries, errors, rows)

    executed = 0
    failed = 0
    skipped = 0
    if not args.check_only and entries:
        if not (args.ppc and args.rtl):
            print('ERROR: --ppc and --rtl are required to execute corpus '
                  '(or use --check-only)')
            sys.exit(2)
        ppc = Path(args.ppc)
        rtl = Path(args.rtl)
        if not ppc.is_file():
            print('ERROR: ppc not found: %s' % ppc)
            sys.exit(2)
        if not rtl.is_dir():
            print('ERROR: rtl dir not found: %s' % rtl)
            sys.exit(2)
        for e in entries:
            if e['target'] not in SUPPORTED_TARGETS:
                print('SKIP %s %s target=%s not supported by provided compiler'
                      % (e['req'], e['path'].name, e['target']))
                skipped += 1
                continue
            ok, detail = check_entry(ppc, rtl, e)
            executed += 1
            if not ok:
                failed += 1
            print('%s %s %s expect=%s %s'
                  % ('PASS' if ok else 'FAIL', e['req'],
                     e['path'].name, e['expect'], detail))

    print('---')
    print('corpus entries: %d (reject=%d accept=%d)'
          % (len(entries),
             sum(1 for e in entries if e['kind'] == 'reject'),
             sum(1 for e in entries if e['kind'] == 'accept')))
    print('executed: %d  failed: %d  skipped: %d' % (executed, failed, skipped))
    print('registration diff: %d' % len(problems))
    for p in problems:
        print('  DIFF %s' % p)

    if args.sync_registry:
        sync_registry(entries)
        print('registry corpus columns synchronized')

    bad = failed + len(problems)
    print('RESULT: %s' % ('OK' if bad == 0 else 'NG'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
