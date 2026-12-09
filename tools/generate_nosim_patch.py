#!/usr/bin/env python3
"""
Auto-generator & porting tool for Symbian S60v3 FP2 / S60v5 pure-XIP No-SIM Profile patches.

Given a device's stock Z:\\sys\\bin\\sysstart.exe and Z:\\sys\\bin\\starterclient.dll,
this script locates:
  1. sysstart.exe: KPSSimStatus = ESimNotPresent (0x68) -> ESimUsable (0x65)
  2. sysstart.exe: KPSSimStatus = ESimNotReady   (0x69) -> ESimUsable (0x65)
  3. starterclient.dll: RStarterSession::SetState IPC SendReceive -> movs r0, #0; movs r0, #0

and emits a verified ROMPatcher+ v3.1 (.rmp) patch with unique SnR patterns.
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from disasm_symbian import disasm_thumb, is_e32_image, parse_rom_header


def is_thumb_bl(data, off):
    if off + 4 > len(data):
        return False
    hw1, hw2 = struct.unpack('<2H', data[off:off+4])
    return (hw1 >> 11) == 0x1E and (hw2 >> 11) in (0x1F, 0x1D)


def make_unique_snr(data, patch_off, old_bytes, new_bytes, min_len=14, avoid_bl=False):
    assert data[patch_off:patch_off+len(old_bytes)] == old_bytes
    # If avoid_bl is True, find nearest trailing BL after patch_off so we stay firmware-version-independent
    max_end = len(data)
    if avoid_bl:
        for probe in range(patch_off + len(old_bytes), min(len(data) - 4, patch_off + 16), 2):
            if is_thumb_bl(data, probe):
                max_end = probe
                break
        # Try growing backward from max_end first (BL-free!)
        for total_len in range(max(min_len, len(old_bytes) + 4), 48, 2):
            end = max_end
            start = max(0, end - total_len)
            if start > patch_off:
                continue
            orig_chunk = data[start:end]
            if data.count(orig_chunk) == 1:
                patched = bytearray(orig_chunk)
                rel = patch_off - start
                patched[rel:rel+len(old_bytes)] = new_bytes
                return start, orig_chunk, bytes(patched)

    # Fallback: grow symmetric context window around patch_off until unique in binary
    for total_len in range(max(min_len, len(old_bytes) + 4), 48, 2):
        pre = (total_len - len(old_bytes)) // 2
        pre = (pre // 2) * 2
        start = max(0, patch_off - pre)
        end = min(len(data), start + total_len)
        orig_chunk = data[start:end]
        if data.count(orig_chunk) == 1:
            patched = bytearray(orig_chunk)
            rel = patch_off - start
            patched[rel:rel+len(old_bytes)] = new_bytes
            return start, orig_chunk, bytes(patched)
    raise RuntimeError(f'Could not find unique SnR window around offset 0x{patch_off:x}')


def find_sysstart_sim_patches(ss):
    """Locate KPSSimStatus (key 0x31) publishers writing 0x68 (NotPresent) and 0x69 (NotReady)."""
    found = {}
    for pos in range(0x78, len(ss) - 16, 2):
        # Look for movs r0, #0x31 (0x2031 -> bytes 31 20) followed closely by BL
        if ss[pos:pos+2] != b'\x31\x20':
            continue
        # Check BL within +2..+6 bytes
        has_bl = any(is_thumb_bl(ss, pos + d) for d in (2, 4, 6))
        if not has_bl:
            continue
        # Scan backward up to 14 bytes for movs r1, #0x68 (68 21) or movs r1, #0x69 (69 21)
        for back in range(2, 16, 2):
            p = pos - back
            if p < 0x78:
                break
            b2 = ss[p:p+2]
            if b2 == b'\x68\x21' and 'not_present' not in found:
                # Confirm nearby movs r0, #0x64 (ESimStatusUninitialized) or str r1, [r*, #4]
                window = ss[max(0x78, p-6):pos+8]
                if b'\x64\x20' in window or b'\x61\x60' in window or b'\x41\x60' in window:
                    found['not_present'] = p
            elif b2 == b'\x69\x21' and 'not_ready' not in found:
                window = ss[max(0x78, p-10):pos+8]
                if b'\x64\x29' in window or b'\x41\x60' in window or b'\x61\x60' in window:
                    found['not_ready'] = p
    return found


def find_starterclient_setstate(sc):
    """Locate RStarterSession::SetState(TGlobalSystemState) SendReceive call (IPC opcode #1)."""
    # Pattern: str r1, [sp, #0] (00 91); movs r1, #0 (00 21); str r1, [sp, #0x10] (04 91);
    #          movs r1, #1 (01 21); mov r2, sp (6A 46); bl SendReceive
    exact_prefix = b'\x00\x91\x00\x21\x04\x91\x01\x21\x6a\x46'
    idx = sc.find(exact_prefix)
    if idx != -1 and is_thumb_bl(sc, idx + len(exact_prefix)):
        return idx + len(exact_prefix)

    # Fallback: search for movs r1, #1 (01 21) + mov r2, sp (6A 46) + BL within starterclient
    for pos in range(0x78, len(sc) - 8, 2):
        if sc[pos:pos+4] == b'\x01\x21\x6a\x46' and is_thumb_bl(sc, pos + 4):
            return pos + 4
    return None


def main():
    ap = argparse.ArgumentParser(description='Generate pure-XIP AllowProfileNoSIM .rmp patch for Symbian S60v3/S60v5')
    ap.add_argument('--sysstart', required=True, help='Path to stock Z:\\sys\\bin\\sysstart.exe')
    ap.add_argument('--starterclient', required=True, help='Path to stock Z:\\sys\\bin\\starterclient.dll')
    ap.add_argument('--device', default='S60v3', help='Device label for comments (e.g. E72, E52, E71, N86)')
    ap.add_argument('--out', required=True, help='Output .rmp path')
    args = ap.parse_args()

    ss = open(args.sysstart, 'rb').read()
    sc = open(args.starterclient, 'rb').read()

    if is_e32_image(ss) or is_e32_image(sc):
        print('[WARNING] One of the inputs is an E32Image (ROFS2), not a raw XIP TRomImageHeader!')
        print('          Pure-XIP Shadow RAM patches require XIP ROM binaries from CORE (Z:\\sys\\bin\\).')

    ss_hdr = parse_rom_header(ss)
    sc_hdr = parse_rom_header(sc)
    print(f'sysstart.exe:      {len(ss)} bytes, code_addr=0x{ss_hdr["code_addr"]:08x}')
    print(f'starterclient.dll: {len(sc)} bytes, code_addr=0x{sc_hdr["code_addr"]:08x}')

    sim_hits = find_sysstart_sim_patches(ss)
    if 'not_present' not in sim_hits or 'not_ready' not in sim_hits:
        print(f'[ERROR] Could not locate both KPSSimStatus spots in sysstart.exe! Found: {sim_hits}')
        sys.exit(1)

    bl_off = find_starterclient_setstate(sc)
    if bl_off is None:
        print('[ERROR] Could not locate RStarterSession::SetState BL in starterclient.dll!')
        sys.exit(1)

    p1_off = sim_hits['not_present']
    p2_off = sim_hits['not_ready']

    s1_start, s1_old, s1_new = make_unique_snr(ss, p1_off, b'\x68\x21', b'\x65\x21', min_len=14, avoid_bl=True)
    s2_start, s2_old, s2_new = make_unique_snr(ss, p2_off, b'\x69\x21', b'\x65\x21', min_len=14, avoid_bl=True)
    s3_start, s3_old, s3_new = make_unique_snr(sc, bl_off, sc[bl_off:bl_off+4], b'\x00\x20\x00\x20', min_len=18)

    print('\n=== Patch 1: sysstart.exe ESimNotPresent (0x68) -> ESimUsable (0x65) ===')
    for l in disasm_thumb(ss, s1_start, s1_start + len(s1_old), base_addr=ss_hdr['code_addr'], code_off=0x78):
        print(' ', l)

    print('\n=== Patch 2: sysstart.exe ESimNotReady (0x69) -> ESimUsable (0x65) ===')
    for l in disasm_thumb(ss, s2_start, s2_start + len(s2_old), base_addr=ss_hdr['code_addr'], code_off=0x78):
        print(' ', l)

    print('\n=== Patch 3: starterclient.dll RStarterSession::SetState -> return KErrNone (0) ===')
    for l in disasm_thumb(sc, s3_start, s3_start + len(s3_old), base_addr=sc_hdr['code_addr'], code_off=0x78):
        print(' ', l)

    rmp_lines = [
        f'; Allow switching out of Offline profile without SIM on {args.device} (PURE XIP ROM version)',
        '; Targets: Z:\\sys\\bin\\sysstart.exe (XIP) + Z:\\sys\\bin\\starterclient.dll (XIP)',
        '; Generated by tools/generate_nosim_patch.py',
        '; Apply via ROMPatcher+ v3.1 Full -> Add to auto (DomainSrv) -> Reboot.',
        '; Turn OFF & reboot when inserting a real SIM card for cellular service.',
        '',
        f'; 1. sysstart.exe (XIP, off 0x{p1_off:05x}): publish KPSSimStatus = ESimUsable (0x65) instead of ESimNotPresent (0x68)',
        f'SnR:sys\\bin\\sysstart.exe:{s1_old.hex().upper()}:{s1_new.hex().upper()}',
        '',
        f'; 2. sysstart.exe (XIP, off 0x{p2_off:05x}): publish KPSSimStatus = ESimUsable (0x65) instead of ESimNotReady (0x69)',
        f'SnR:sys\\bin\\sysstart.exe:{s2_old.hex().upper()}:{s2_new.hex().upper()}',
        '',
        f'; 3. starterclient.dll (XIP, off 0x{bl_off:05x}): RStarterSession::SetState returns KErrNone (0) without touching RF',
        f'SnR:sys\\bin\\starterclient.dll:{s3_old.hex().upper()}:{s3_new.hex().upper()}',
        '',
    ]

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, 'wb') as f:
        f.write('\r\n'.join(rmp_lines).encode('ascii'))
    print(f'\n[OK] Wrote verified patch to {args.out}')


if __name__ == '__main__':
    main()
