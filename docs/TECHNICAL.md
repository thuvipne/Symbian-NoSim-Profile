# Technical Reverse-Engineering Notes

## 1. Two Symbian Architectures Solved

### A. S60v3 FP2 (Symbian 9.3 — Nokia E72 & Nokia E5-00): Pure-XIP `sysstart.exe` + `starterclient.dll` (via DomainSrv)
On Nokia E72 and E5-00, `SysAp.exe` (75,796 bytes) resides in **ROFS2** as an `E32Image`, which ROMPatcher+'s XIP Shadow RAM driver (`PatcherShadow.ldd`) cannot patch directly without `c2zbin`. Instead, we patch the two **XIP CORE ROM** binaries that control SIM status publication and RF state switching:

1. **System Startup (`Z:\sys\bin\sysstart.exe`, XIP CORE):**
   - Publishes P&S property `KPSUidStartup` (`0x101F8766`) / `KPSSimStatus` (key **`0x31`** = 49):
     - `0x64` = `ESimStatusUninitialized`
     - `0x65` = `ESimUsable`
     - `0x66` = `ESimReadable`
     - `0x68` = `ESimNotPresent`
     - `0x69` = `ESimNotReady`
   - All SIM handlers call a shared `PublishProperty(key=r0, val=r1)` helper that loads `0x101F8766` and calls `RProperty::Set(0x101F8766, 0x31, val)`.
   - **Why DomainSrv is mandatory:** `sysstart.exe` runs immediately after `domainsrv.exe` during early boot and publishes `ESimNotPresent (0x68)` long before normal `0RPAutoStart.exe` (`Add to auto`) runs. `domainsrv.exe` injects the Shadow RAM patches *before* `sysstart.exe` executes.
2. **Starter Client (`Z:\sys\bin\starterclient.dll`, XIP CORE, 868 bytes):**
   - When `SysAp.exe` (`CSysApOfflineModeController::GoOnlineIfPossibleL`) sees `KPSSimStatus == 0x65`, it permits leaving Offline and calls `RStarterSession::SetState(ENormal)` (IPC opcode `#1` to Starter) to wake cellular RF.
   - Patching the 4-byte `BL SendReceive` at `0x00130` to `movs r0, #0; movs r0, #0` (`00 20 00 20`) returns `KErrNone (0)` cleanly: `SysAp` completes the profile switch and sets `KCoreAppUIsNetworkConnectionAllowed (0x101F877D)` = `1`, while GSM/3G radio stays completely powered off.

#### Verified Universal FP2 `SnR:` Patterns (BL-free for `sysstart.exe` — verified on E72 FW1, E72 FW2, and E5-00)
```text
; 1. sysstart.exe: ESimNotPresent (0x68) -> ESimUsable (0x65)
;    cmp r0,#0; beq +6; movs r0,#0x64; movs r1,#0x68->0x65; str r0,[r4,#8]; movs r0,#0x31; str r1,[r4,#4]
SnR:sys\bin\sysstart.exe:002806D064206821A06031206160:002806D064206521A06031206160

; 2. sysstart.exe: ESimNotReady (0x69) -> ESimUsable (0x65)
;    push {r4,lr}; ldr r1,[r0,#4]; cmp r1,#0x64; bne +4; movs r1,#0x69->0x65; str r1,[r0,#4]; movs r0,#0x31
SnR:sys\bin\sysstart.exe:10B54168642904D1692141603120:10B54168642904D1652141603120

; 3. starterclient.dll: RStarterSession::SetState -> return KErrNone (0) without IPC
SnR:sys\bin\starterclient.dll:00910021049101216A4600F011F902001000:00910021049101216A460020002002001000
```

#### AutoOnline Extension (FP2 — `patches/AllowProfileNoSIM_XIP_E72_E5_AutoOnline.rmp`)
Adds 1 byte in `sysstart.exe` (`MapToGlobalSystemState`, state 11): publishes `ESwStateNormalRfOn (0x6D)` instead of `ESwStateNormalRfOff (0x6E)` so `SysAp` automatically keeps the user's General/last profile across reboots while `sysstart.exe` still takes the safe no-SIM RF-off internal path:
```text
SnR:sys\bin\sysstart.exe:6D2000BD6E2000BD6F2000BD702000BD712000BD722000BD732000BD752000BD:6D2000BD6D2000BD6F2000BD702000BD712000BD722000BD732000BD752000BD
```

---

### B. S60v3 FP1 (Symbian 9.2 — Nokia E63 & Nokia E71): Direct XIP `SysAp.exe` (No DomainSrv Needed!)
On Nokia E63 (RM-437) and Nokia E71 (RM-346), `Z:\sys\bin\SysAp.exe` is **uncompressed XIP CORE ROM**.
Because ROMPatcher+ swaps XIP pages live in Shadow RAM at their exact virtual addresses, patching `CSysApOfflineModeController` takes effect **immediately on Apply** with no reboot and no DomainSrv:

1. **`GoOnlineIfPossibleL` (`0x80f7ce78`, patch at off `0x09bea`):**
   - Original: checks `r6 == 8` (FP1 SIM status) and `r5 == 1` (SIM present); jumps to `0x80f7cebe` ("Insert SIM card") on failure.
   - Patch: `01 D1` (`bne 0x80f7ceb0`) → `03 E0` (`b 0x80f7ceb4`), jumping directly to `ShowQueryL("Leave Offline profile?")`.
   - BL-free 16B pattern: `002801D1082E06D1012D04D1A0680221` → `002803E0082E06D1012D04D1A0680221`
2. **`SwitchFromOfflineToOnlineModeL` (`0x80f7cdee`, patch at off `0x09b38`):**
   - Original: checks `iDoNotActivateRF` (`[r0, #0x10]`); if `0`, calls RF activation (`0x80f75ec4`).
   - Patch: `0E D1` (`bne 0x80f7ce18`) → `0E E0` (`b 0x80f7ce18`), always taking Nokia's built-in `iDoNotActivateRF` branch (RF stays off, clears `iOfflineModeActive`, sets `KCoreAppUIsNetworkConnectionAllowed = 1`).
   - BL-free 14B pattern: `70B504000069002500280ED1A068` → `70B504000069002500280EE0A068`
3. **`SwitchFromOnlineToOfflineModeL` (`0x80f7cd56`, patch at off `0x09aae`):**
   - Original: calls `0x80f75b06` (RF deactivation); if non-zero error, aborts switch back to Offline.
   - Patch: `08 D0` (`beq 0x80f7cd82`) → `08 E0` (`b 0x80f7cd82`), allowing clean return to Offline anytime.
   - 16B pattern: `A0680421F8F7CDFE002808D0A0680021` → `A0680421F8F7CDFE002808E0A0680021`

---

## 2. Reference: Legacy ROFS2 `SysAp.exe` Offsets (E72, 75,796 bytes)
Kept in `patches/legacy/AllowProfileNoSIM_ROFS2_SysAp_E72.rmp` for CFW cooking reference:
- `0x093c4` (`GoOnlineIfPossibleL`): `09 D0` → `09 E0`
- `0x0933c` (`SwitchFromOfflineToOnlineModeL`): `0E D1` → `0E E0`
- `0x092cc` (`SwitchFromOnlineToOfflineModeL`): `08 D0` → `08 E0`
