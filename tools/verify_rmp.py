#!/usr/bin/env python3
"""
Verify every SnR: line in a ROMPatcher+ .rmp file against a directory of stock Symbian binaries.
Checks: exact match count == 1, equal old/new byte length, and valid hex encoding.
"""
import argparse
import os
import sys


def verify_rmp(rmp_path, bin_dir):
    lines = open(rmp_path, 'r', encoding='latin-1').read().splitlines()
    checked = 0
    errors = 0
    for idx, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith(';'):
            continue
        if not line.lower().startswith('snr:'):
            print(f'Line {idx}: skipping non-SnR directive: {line[:60]}')
            continue
        parts = line.split(':')
        if len(parts) != 4:
            print(f'[FAIL] Line {idx}: malformed SnR line: {line}')
            errors += 1
            continue
        _, target_rel, old_hex, new_hex = parts
        bn = os.path.basename(target_rel.replace('\\', '/'))
        bin_path = os.path.join(bin_dir, bn)
        if not os.path.isfile(bin_path):
            print(f'[FAIL] Line {idx}: binary not found in {bin_dir}: {bn}')
            errors += 1
            continue
        old_b = bytes.fromhex(old_hex)
        new_b = bytes.fromhex(new_hex)
        if len(old_b) != len(new_b):
            print(f'[FAIL] Line {idx}: length mismatch ({len(old_b)} vs {len(new_b)})')
            errors += 1
            continue
        data = open(bin_path, 'rb').read()
        cnt = data.count(old_b)
        if cnt != 1:
            print(f'[FAIL] Line {idx} ({bn}): expected 1 match, found {cnt}')
            errors += 1
            continue
        off = data.index(old_b)
        diffs = [(off + i, old_b[i], new_b[i]) for i in range(len(old_b)) if old_b[i] != new_b[i]]
        diff_str = ', '.join(f'0x{o:05x}: {a:02X}->{b:02X}' for o, a, b in diffs)
        print(f'[PASS] Line {idx} ({bn} @ 0x{off:05x}, {len(old_b)}B, unique): {diff_str}')
        checked += 1

    print(f'\nSummary: {checked} SnR patches passed, {errors} errors.')
    return 0 if errors == 0 and checked > 0 else 1


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Verify ROMPatcher+ .rmp SnR patterns against stock binaries')
    ap.add_argument('rmp', help='Path to .rmp patch file')
    ap.add_argument('bin_dir', help='Directory containing stock binaries (sysstart.exe, starterclient.dll, etc.)')
    args = ap.parse_args()
    sys.exit(verify_rmp(args.rmp, args.bin_dir))
