# Cooking Into CFW / ROM (Nokia E72 RM-530)

## Critical Warnings Before Cooking
1. **Do NOT hex-edit `.C00` (CORE) directly:** `sysstart.exe` and `starterclient.dll` live in the RSA-signed CORE partition. Modifying bytes inside `.C00` on Nokia E72 will fail signature verification and prevent the phone from booting.
2. **Real SIM caveat:** Hard-patching `starterclient.dll` or `SysAp.exe` permanently without a toggle prevents cellular RF from activating when a real SIM is later inserted.

---

## Option 1 (Recommended): Cook ROMPatcher+ v3.1 + DomainSrv + Patch into ROFS2/UDA
Safe (never touches CORE), works immediately after flashing, and remains toggleable if you ever insert a real SIM.

1. Open stock **ROFS2** (`.Vxx`) in **Nokia Cooker**:
   - Add ROMPatcher+ v3.1 `For Cookers\` files (`PatcherS3.ldd`, `PatcherShadow.ldd`, `ROMPatcherPlus.exe`, `0RPAutoStart.exe`, resources/registration files).
   - Add `domainsrv.exe` (from `For Cookers\`) into `ROFS2\sys\bin\` *(when loaded from Z:/ROFS2, no `C:\sys\hash\domainsrv.exe` is needed)*.
2. Open **UDA** (`.fpsx`) in **Nokia Cooker**:
   - Place `patches/AllowProfileNoSIM_XIP_E72.rmp` in `patches\AllowProfileNoSIM_XIP_E72.rmp`.
   - Include a pre-configured `RPPlus.dat` (copied from a working E72 after enabling *Add to auto (DomainSrv)*) so the patch auto-enables on first boot.
3. Save firmware in **Nokia Cooker** and flash with **Phoenix** or **Infinity BEST**.

---

## Option 2 (Permanent / No-SIM-Only Device): Patch `SysAp.exe` in ROFS2
If you want zero ROMPatcher+ dependency on a dedicated Wi-Fi/collection E72:
1. Extract `sys\bin\SysAp.exe` from **ROFS2** using **Nokia Cooker**.
2. Decompress the E32Image (`petran -nocompress`) if compressed.
3. Apply the 3 branch patches documented in `docs/TECHNICAL.md` (Section 4) — or inspect `binaries/e72_patched_ref/SysAp_patched_ref.exe` (which is already verified against E72 stock `SysAp.exe` 75,796 bytes).
4. Place the patched `SysAp.exe` back into `ROFS2\sys\bin\`, save with **Nokia Cooker**, and flash with **Phoenix** / **Infinity BEST**.
