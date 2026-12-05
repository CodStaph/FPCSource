#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""freeze-hash.py -- SDD-Plus freeze fingerprint gate (G1-04).

Usage:
  freeze-hash.py --check          verify all manifest entries (exit 0/1)
  freeze-hash.py --add <path>     compute SHA-256 and register file (idempotent)
  freeze-hash.py --remove <path>  remove entry (change process, review first)
  freeze-hash.py --write          recompute all entries (change process only)

Manifest (spec/freeze-manifest.md) format: one entry per line:
  <sha256 hex>  <repo relative path>
Lines starting with '#' are comments. Managed by this tool only.
Exit codes: 0 ok, 1 verification failure, 2 usage/environment error.
"""
import argparse
import hashlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MANIFEST = REPO / 'spec' / 'freeze-manifest.md'
HEADER = '# freeze manifest -- managed by tools/freeze-hash.py, do not edit by hand'


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def norm_rel(path_arg):
    p = Path(path_arg)
    if p.is_absolute():
        try:
            rel = p.resolve().relative_to(REPO)
        except ValueError:
            print('ERROR: path outside repo: %s' % p)
            sys.exit(2)
    else:
        rel = Path(path_arg)
    return rel.as_posix()


def load_entries():
    if not MANIFEST.exists():
        return None
    entries = []
    for no, raw in enumerate(MANIFEST.read_text(encoding='utf-8').splitlines(), 1):
        line = raw.strip()
        # '#' header/comments; '>' trailing lines are tolerated verbatim
        # (e.g. platform AIGC watermark appended after commit).
        if not line or line.startswith('#') or line.startswith('>'):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            print('MANIFEST-FORMAT-ERROR line %d: %s' % (no, raw))
            sys.exit(2)
        entries.append((parts[0].lower(), parts[1].strip()))
    return entries


def write_entries(entries):
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    lines = [HEADER, '']
    lines += ['%s  %s' % (d, r) for d, r in entries]
    MANIFEST.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def cmd_check():
    entries = load_entries()
    if entries is None:
        print('ERROR: manifest not found: spec/freeze-manifest.md')
        sys.exit(2)
    if not entries:
        print('WARN: manifest is empty (no frozen files yet)')
        print('CHECK: 0 entries, 0 failed')
        sys.exit(0)
    fails = 0
    seen = set()
    for digest, rel in entries:
        if rel in seen:
            print('FAIL duplicate entry: %s' % rel)
            fails += 1
            continue
        seen.add(rel)
        p = REPO / rel
        if not p.is_file():
            print('FAIL dead anchor (file missing): %s' % rel)
            fails += 1
            continue
        actual = sha256_file(p)
        if actual != digest:
            print('FAIL fingerprint drift: %s' % rel)
            print('     manifest: %s' % digest)
            print('     actual  : %s' % actual)
            fails += 1
        else:
            print('PASS %s  %s' % (digest[:16], rel))
    print('CHECK: %d entries, %d failed' % (len(entries), fails))
    sys.exit(1 if fails else 0)


def cmd_add(path_arg):
    rel = norm_rel(path_arg)
    p = REPO / rel
    if not p.is_file():
        print('ERROR: file not found: %s' % rel)
        sys.exit(2)
    digest = sha256_file(p)
    entries = load_entries() or []
    for d, r in entries:
        if r == rel:
            if d == digest:
                print('OK already registered (idempotent): %s' % rel)
                sys.exit(0)
            print('ERROR: %s already frozen with different fingerprint' % rel)
            print('  manifest: %s' % d)
            print('  actual  : %s' % digest)
            print('  use the change process: review, then --write')
            sys.exit(2)
    entries.append((digest, rel))
    write_entries(entries)
    print('ADDED %s  %s' % (digest, rel))
    sys.exit(0)


def cmd_remove(path_arg):
    rel = norm_rel(path_arg)
    entries = load_entries() or []
    if not any(r == rel for _, r in entries):
        print('ERROR: not registered: %s' % rel)
        sys.exit(2)
    write_entries([(d, r) for d, r in entries if r != rel])
    print('REMOVED %s' % rel)
    sys.exit(0)


def cmd_write():
    entries = load_entries()
    if entries is None:
        print('ERROR: manifest not found')
        sys.exit(2)
    new = []
    for _, rel in entries:
        p = REPO / rel
        if not p.is_file():
            print('ERROR: file missing, abort --write: %s' % rel)
            sys.exit(2)
        new.append((sha256_file(p), rel))
    write_entries(new)
    print('REWRITTEN %d entries' % len(new))
    sys.exit(0)


def main():
    ap = argparse.ArgumentParser(description='SDD-Plus freeze fingerprint gate')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--add', metavar='FILE')
    ap.add_argument('--remove', metavar='FILE')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    n = sum(1 for v in (args.check, args.add, args.remove, args.write) if v)
    if n != 1:
        ap.print_help()
        sys.exit(2)
    if args.check:
        cmd_check()
    elif args.add:
        cmd_add(args.add)
    elif args.remove:
        cmd_remove(args.remove)
    else:
        cmd_write()


if __name__ == '__main__':
    main()
