#!/usr/bin/env python3
"""
Standalone zero-dependency Thumb-1 (ARMv5T) disassembler & Symbian binary helper
for Nokia S60v3 / S60v5 / Symbian^3 XIP (TRomImageHeader) and ROFS2 (E32Image) binaries.
"""
import struct

REGS = ['r0','r1','r2','r3','r4','r5','r6','r7','r8','r9','r10','r11','r12','sp','lr','pc']
CONDS = ['eq','ne','cs','cc','mi','pl','vs','vc','hi','ls','ge','lt','gt','le','al','nv']


def reglist_str(mask, extra=None):
    rs = [REGS[i] for i in range(8) if (mask >> i) & 1]
    if extra:
        rs.append(extra)
    return '{' + ','.join(rs) + '}'


def is_e32_image(data):
    """Return True if data starts with an EPOC E32Image header (ROFS2/RAM binary)."""
    return len(data) >= 0x80 and data[0x10:0x14] == b'EPOC'


def parse_rom_header(data):
    """Parse Symbian TRomImageHeader (XIP CORE ROM binary)."""
    hdr = struct.unpack('<20I', data[:0x50])
    return {
        'uid1': hdr[0],
        'uid2': hdr[1],
        'uid3': hdr[2],
        'uid_csum': hdr[3],
        'entry': hdr[4],
        'code_addr': hdr[5],
        'data_addr': hdr[6],
        'code_size': hdr[7],
        'text_size': hdr[8],
        'data_size': hdr[9],
        'bss_size': hdr[10],
        'export_cnt': hdr[15],
        'export_dir': hdr[16],
    }


def disasm_thumb(data, start, end, base_addr=0, code_off=0):
    """Disassemble Thumb-1 instructions from file offset start to end."""
    out = []
    pos = start
    while pos < end:
        if pos + 2 > len(data):
            break
        hw, = struct.unpack('<H', data[pos:pos+2])
        va = base_addr + (pos - code_off)
        raw = f'{hw:04x}'
        insn = None
        note = ''
        step = 2

        op5 = hw >> 11
        op6 = hw >> 10
        op4 = hw >> 12

        if op5 in (0, 1, 2):
            mn = ['lsls', 'lsrs', 'asrs'][op5]
            imm5 = (hw >> 6) & 0x1F
            rm = (hw >> 3) & 7
            rd = hw & 7
            insn = f'{mn} {REGS[rd]}, {REGS[rm]}, #{imm5}'
        elif op5 == 3:
            sub = (hw >> 9) & 3
            rn = (hw >> 3) & 7
            rd = hw & 7
            rm_imm = (hw >> 6) & 7
            if sub == 0: insn = f'adds {REGS[rd]}, {REGS[rn]}, {REGS[rm_imm]}'
            elif sub == 1: insn = f'subs {REGS[rd]}, {REGS[rn]}, {REGS[rm_imm]}'
            elif sub == 2: insn = f'adds {REGS[rd]}, {REGS[rn]}, #{rm_imm}'
            else: insn = f'subs {REGS[rd]}, {REGS[rn]}, #{rm_imm}'
        elif op5 in (4, 5, 6, 7):
            mn = ['movs', 'cmp', 'adds', 'subs'][op5 - 4]
            rd = (hw >> 8) & 7
            imm8 = hw & 0xFF
            insn = f'{mn} {REGS[rd]}, #0x{imm8:x}'
        elif op6 == 0x10:
            alu_ops = ['ands','eors','lsls','lsrs','asrs','adcs','sbcs','rors',
                       'tst','negs','cmp','cmn','orrs','muls','bics','mvns']
            op = (hw >> 6) & 0xF
            rm = (hw >> 3) & 7
            rd = hw & 7
            insn = f'{alu_ops[op]} {REGS[rd]}, {REGS[rm]}'
        elif op6 == 0x11:
            op = (hw >> 8) & 3
            h1 = (hw >> 7) & 1
            h2 = (hw >> 6) & 1
            rm = ((hw >> 3) & 7) | (h2 << 3)
            rd = (hw & 7) | (h1 << 3)
            if op == 0: insn = f'add {REGS[rd]}, {REGS[rm]}'
            elif op == 1: insn = f'cmp {REGS[rd]}, {REGS[rm]}'
            elif op == 2: insn = f'mov {REGS[rd]}, {REGS[rm]}'
            else: insn = f'{"blx" if h1 else "bx"} {REGS[rm]}'
        elif op5 == 9:
            rd = (hw >> 8) & 7
            imm8 = hw & 0xFF
            target_va = ((va + 4) & ~3) + imm8 * 4
            target_off = target_va - base_addr + code_off
            if 0 <= target_off <= len(data) - 4:
                val, = struct.unpack('<I', data[target_off:target_off+4])
                note = f' ; [0x{target_va:x} (off 0x{target_off:x})] = 0x{val:08x}'
            insn = f'ldr {REGS[rd]}, [pc, #0x{imm8*4:x}]'
        elif op4 == 5:
            op = (hw >> 9) & 7
            mns = ['str','strh','strb','ldrsb','ldr','ldrh','ldrb','ldrsh']
            rm = (hw >> 6) & 7
            rn = (hw >> 3) & 7
            rd = hw & 7
            insn = f'{mns[op]} {REGS[rd]}, [{REGS[rn]}, {REGS[rm]}]'
        elif op4 in (6, 7):
            b = (hw >> 12) & 1
            l = (hw >> 11) & 1
            imm5 = (hw >> 6) & 0x1F
            rn = (hw >> 3) & 7
            rd = hw & 7
            sc = 1 if b else 4
            mn = ('ldr' if l else 'str') + ('b' if b else '')
            insn = f'{mn} {REGS[rd]}, [{REGS[rn]}, #0x{imm5*sc:x}]'
        elif op4 == 8:
            l = (hw >> 11) & 1
            imm5 = (hw >> 6) & 0x1F
            rn = (hw >> 3) & 7
            rd = hw & 7
            insn = f'{"ldrh" if l else "strh"} {REGS[rd]}, [{REGS[rn]}, #0x{imm5*2:x}]'
        elif op4 == 9:
            l = (hw >> 11) & 1
            rd = (hw >> 8) & 7
            imm8 = hw & 0xFF
            insn = f'{"ldr" if l else "str"} {REGS[rd]}, [sp, #0x{imm8*4:x}]'
        elif op4 == 10:
            sp_bit = (hw >> 11) & 1
            rd = (hw >> 8) & 7
            imm8 = hw & 0xFF
            if sp_bit:
                insn = f'add {REGS[rd]}, sp, #0x{imm8*4:x}'
            else:
                target_va = ((va + 4) & ~3) + imm8 * 4
                insn = f'add {REGS[rd]}, pc, #0x{imm8*4:x}'
                note = f' ; = 0x{target_va:x}'
        elif op4 == 11:
            if (hw >> 8) == 0xB0:
                sub = (hw >> 7) & 1
                imm7 = hw & 0x7F
                insn = f'{"sub" if sub else "add"} sp, #0x{imm7*4:x}'
            elif (hw >> 9) == 0x5A:
                r = (hw >> 8) & 1
                insn = f'push {reglist_str(hw & 0xFF, "lr" if r else None)}'
            elif (hw >> 9) == 0x5E:
                r = (hw >> 8) & 1
                insn = f'pop {reglist_str(hw & 0xFF, "pc" if r else None)}'
            elif (hw >> 8) == 0xBE:
                insn = f'bkpt #0x{hw & 0xFF:x}'
            else:
                insn = f'.hword 0x{hw:04x}'
        elif op4 == 12:
            l = (hw >> 11) & 1
            rn = (hw >> 8) & 7
            insn = f'{"ldmia" if l else "stmia"} {REGS[rn]}!, {reglist_str(hw & 0xFF)}'
        elif op4 == 13:
            cond = (hw >> 8) & 0xF
            imm8 = hw & 0xFF
            if cond == 15:
                insn = f'swi #0x{imm8:x}'
            elif cond == 14:
                insn = f'udf #0x{imm8:x}'
            else:
                soff = imm8 if imm8 < 128 else imm8 - 256
                target = va + 4 + soff * 2
                insn = f'b{CONDS[cond]} 0x{target:x}'
        elif op5 == 0x1C:
            imm11 = hw & 0x7FF
            soff = imm11 if imm11 < 1024 else imm11 - 2048
            target = va + 4 + soff * 2
            insn = f'b 0x{target:x}'
        elif op5 == 0x1E and pos + 4 <= len(data):
            hw2, = struct.unpack('<H', data[pos+2:pos+4])
            op2 = hw2 >> 11
            if op2 in (0x1F, 0x1D):
                imm11_hi = hw & 0x7FF
                if imm11_hi & 0x400:
                    imm11_hi -= 0x800
                imm11_lo = hw2 & 0x7FF
                off = (imm11_hi << 12) + (imm11_lo << 1)
                if op2 == 0x1D:
                    target = ((va + 4) + off) & ~3
                    insn = f'blx 0x{target:x}'
                else:
                    target = (va + 4) + off
                    insn = f'bl 0x{target:x}'
                raw = f'{hw:04x} {hw2:04x}'
                step = 4
            else:
                insn = f'.hword 0x{hw:04x}'
        else:
            insn = f'.hword 0x{hw:04x}'

        out.append(f'0x{va:08x} (off 0x{pos:05x}): {raw:<9s}  {insn}{note}')
        pos += step
    return out


def find_pc_ldr_refs(data, target_offs, start, end, base_addr=0, code_off=0):
    """Find all Thumb PC-rel LDR instructions referencing any file offset in target_offs."""
    tset = set(target_offs)
    hits = []
    for pos in range(start, end - 1, 2):
        hw, = struct.unpack('<H', data[pos:pos+2])
        if (hw >> 11) == 9:
            imm8 = hw & 0xFF
            va = base_addr + (pos - code_off)
            tva = ((va + 4) & ~3) + imm8 * 4
            toff = tva - base_addr + code_off
            if toff in tset:
                hits.append((pos, va, toff))
    return hits
