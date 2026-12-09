# Project Handoff — Symbian No-SIM Profile Switcher

Use this file to resume work immediately on **another PC**, **another Symbian phone**, or a **fresh AI assistant session** without needing prior chat history.

## 1. Current State (All 4 Devices Verified Working on Real Hardware)
1. **Nokia E72 (RM-530, S60v3 FP2 / Symbian 9.3, multiple firmware versions):**
   - Patch: `patches/AllowProfileNoSIM_XIP_E72_Universal.rmp` (BL-free `sysstart.exe` patterns + `starterclient.dll`)
   - Tested & verified on two distinct E72 firmwares (`sysstart.exe` 56,152 B and 56,112 B).
   - Requires: ROMPatcher+ v3.1 Full + `DomainSrv` (`E:\sys\bin\domainsrv.exe` + `C:\sys\hash\domainsrv.exe`, SHA-1 `1983e07972b451790e43c0ce4c0f258f2aa53de0`).
2. **Nokia E5-00 (RM-632, S60v3 FP2 / Symbian 9.3):**
   - Patch: `patches/AllowProfileNoSIM_XIP_E5.rmp` (identical 3 `SnR:` lines to `AllowProfileNoSIM_XIP_E72_Universal.rmp` — verified 3/3 unique!).
   - Same architecture as E72 (`SysAp.exe` 75,796 B is ROFS2 E32Image; `sysstart.exe` 56,152 B & `starterclient.dll` 868 B are XIP CORE).
   - Requires: ROMPatcher+ v3.1 Full + `DomainSrv`.
3. **Nokia E63 (RM-437) & Nokia E71 (RM-346, S60v3 FP1 / Symbian 9.2):**
   - Patch: `patches/AllowProfileNoSIM_XIP_E63.rmp` (confirmed working on BOTH E63 and E71!)
   - Target: `Z:\sys\bin\SysAp.exe` (XIP CORE ROM, 65,668 B) — patches `CSysApOfflineModeController` (`GoOnlineIfPossibleL`, `SwitchFromOfflineToOnlineModeL`, `SwitchFromOnlineToOfflineModeL`).
   - **No DomainSrv required!** Works **immediately on Apply** in ROMPatcher+ (or normal `Add to auto` across reboots).

## 2. Key Technical Takeaways
- **Always check `SysAp.exe` FIRST (`is_e32_image`) on any new device:**
  - If `SysAp.exe` is **XIP CORE ROM** (e.g., E63, likely E71 & other S60v3 FP1 models), patching `CSysApOfflineModeController` directly inside `SysAp.exe` is vastly better: instant live Apply, no reboot, no DomainSrv!
  - If `SysAp.exe` is **ROFS2 E32Image** (e.g., E72, E5-00), patch XIP `sysstart.exe` (`KPSSimStatus` key `0x31` under `0x101F8766`: `0x68`/`0x69` → `0x65`) + XIP `starterclient.dll` (`RStarterSession::SetState` → return `KErrNone`) and run via **DomainSrv**.
- **Always avoid volatile `BL` bytes in `SnR:` patterns:**
  - Trailing `BL` relative offsets shift between firmware versions (`sysstart.exe` 56,152 B vs 56,112 B shifted by `0x10` bytes). `tools/generate_nosim_patch.py` now trims trailing `BL` instructions automatically (`avoid_bl=True`).
- **Always turn patches OFF before dumping `Z:\sys\bin\` binaries** — otherwise X-plore reads already-patched XIP Shadow RAM!

## 3. Next Devices / Directions
- **Other S60v3 FP1 models (N82, N95, E51...):** Test `patches/AllowProfileNoSIM_XIP_E63.rmp` (already verified on both E63 & E71); if Spot 3's `BL` differs, dump `Z:\sys\bin\SysAp.exe` and replace Spot 3 with a BL-free pattern.
- **Nokia E52 (091.003, S60v3 FP2):** Dump stock `sysstart.exe`, `starterclient.dll`, `SysAp.exe` and run `tools/generate_nosim_patch.py`.
- **CFW Cooking:** See `docs/CFW_COOKING.md`.
