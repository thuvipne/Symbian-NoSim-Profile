# Porting Guide — Other Nokia Symbian Phones (S60v3 FP2 / S60v5 / FP1)

This guide explains how to port `AllowProfileNoSIM_XIP` to another Symbian device (such as **Nokia E52, E55, E73, N86, N96, N79, N78, 5320, 6220c, 5800, N97, C5-00**, or **S60v3 FP1** devices like **E71, E63, N82, N95**).

---

## Step 1: Dump Stock XIP Binaries from Target Phone
On the hacked target phone (with `Open4All` enabled in ROMPatcher+):
1. Open **X-plore** and navigate to `Z:\sys\bin\`.
2. Copy these files to your PC:
   - **`sysstart.exe`** *(on S60v3 FP1 devices like E71/E63/N82/N95, look for **`starter.exe`** if `sysstart.exe` does not exist)*
   - **`starterclient.dll`**
3. Put both files in a new folder, e.g. `binaries/<model>_stock/`.

---

## Step 2: Run the Auto-Generator (S60v3 FP2 / S60v5)
```bash
python tools/generate_nosim_patch.py \
  --sysstart binaries/<model>_stock/sysstart.exe \
  --starterclient binaries/<model>_stock/starterclient.dll \
  --device <MODEL> \
  --out patches/AllowProfileNoSIM_XIP_<MODEL>.rmp
```

The script automatically:
1. Checks `TRomImageHeader` to confirm the files are uncompressed XIP CORE binaries.
2. Scans `sysstart.exe` for `KPSSimStatus` (`0x31`) publishers storing `0x68` (`ESimNotPresent`) and `0x69` (`ESimNotReady`) and replaces them with `0x65` (`ESimUsable`).
3. Scans `starterclient.dll` for `RStarterSession::SetState` (IPC opcode `#1`) and replaces the 4-byte `BL SendReceive` with `movs r0, #0; movs r0, #0` (`00 20 00 20`).
4. Expands each `SnR:` window until it has **exactly 1 unique match** in the binary and prints the before/after Thumb-1 disassembly.

---

## Step 3: Verify the Generated Patch
```bash
python tools/verify_rmp.py patches/AllowProfileNoSIM_XIP_<MODEL>.rmp binaries/<model>_stock
```
Confirm it reports `3 SnR patches passed, 0 errors.`

---

## Step 4: Manual Analysis (If Auto-Generator Doesn't Match — e.g., S60v3 FP1)
If a firmware uses slightly different register allocation or S60v3 FP1 (`starter.exe`):
1. Use `tools/disasm_symbian.py` to inspect the binary:
   - Search for `movs r*, #0x31` (`KPSSimStatus` key) near `0x68` (`ESimNotPresent`) / `0x69` (`ESimNotReady`) / `0x65` (`ESimUsable`).
   - In `starterclient.dll`, inspect its export table (`TRomImageHeader.export_dir`) and disassemble the short wrapper functions (only ~200–400 bytes of code total) to locate the one passing IPC opcode `#1` (`SetState`) to `RSessionBase::SendReceive`.
2. Verify uniqueness with `tools/verify_rmp.py`.

---

## Step 5: Test Safely on Device
1. Always install `domainsrv.exe` on **`E:\sys\bin\domainsrv.exe`** (memory card), NOT `C:\sys\bin\` — if anything misbehaves at boot, removing the memory card recovers the device immediately.
2. Put the 20-byte SHA-1 hash at `C:\sys\hash\domainsrv.exe`.
3. Copy the `.rmp` to `E:\patches\`, test **Apply** first (must turn green), then set **Add to auto (DomainSrv)** and reboot.
