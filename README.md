# Symbian No-SIM Profile Switcher (Nokia E72, E5-00, E63, E71)

Pure-XIP **ROMPatcher+** patches, reverse-engineering tools, and an auto-porting generator that unlock exiting **Offline** mode into **General** (and freely switching between all profiles) **without a SIM card** on **Symbian S60 3rd Edition** phones — without activating cellular RF search (saving battery compared to inserting a dead/expired SIM).

> Tiếng Việt: xem [README.vi.md](README.vi.md).

Author: **thuvipne (zunzu)** (Việt Nam).

---

## Supported & Verified Devices

| Device | Platform | Patch File | Method | DomainSrv Needed? | Status |
|---|---|---|---|---|---|
| **Nokia E72** (RM-530, multi-FW) & **Nokia E5-00** (RM-632) | S60v3 FP2 (Symbian 9.3) | [**AllowProfileNoSIM_XIP_E72_E5_AutoOnline.rmp**](patches/AllowProfileNoSIM_XIP_E72_E5_AutoOnline.rmp) *(Recommended — keeps General across reboots!)*<br>[AllowProfileNoSIM_XIP_E72_Universal.rmp](patches/AllowProfileNoSIM_XIP_E72_Universal.rmp) / [AllowProfileNoSIM_XIP_E5.rmp](patches/AllowProfileNoSIM_XIP_E5.rmp) *(base)* | Pure-XIP `sysstart.exe` + `starterclient.dll` | **Yes** (`Add to auto (DomainSrv)`) | **Verified on real hardware** |
| **Nokia E63** (RM-437) & **Nokia E71** (RM-346) | S60v3 FP1 (Symbian 9.2) | [**AllowProfileNoSIM_XIP_E63_E71_AutoOnline.rmp**](patches/AllowProfileNoSIM_XIP_E63_E71_AutoOnline.rmp) *(AutoOnline — keeps General across reboots with DomainSrv)*<br>[AllowProfileNoSIM_XIP_E63.rmp](patches/AllowProfileNoSIM_XIP_E63.rmp) *(3-hunk base — instant Apply, no DomainSrv)* | Pure-XIP `SysAp.exe` (`CSysApOfflineModeController` + boot handler) | **Optional** (`Add to auto (DomainSrv)` only for AutoOnline) | **Verified on real hardware** |

---

## Why Switch from Offline to General Without a SIM?
1. **Full profile switching & shortcuts:** Switch freely between General, Silent, Meeting, Outdoor, Pager, timed profiles, and toggle Silent via long-press `#` (locked out in Offline mode).
2. **Fixes apps/games blocked by Offline mode:** Many Symbian/Java apps (browsers, maps, mail/time sync, Wi-Fi network apps) check `NetworkConnectionAllowed` and refuse to run or nag constantly in Offline mode.
3. **Less Wi-Fi / Bluetooth nagging:** Stops repeated *"Device is in Offline profile. Activate WLAN/Bluetooth?"* popups.
4. **Cleaner home screen:** Removes the *"Offline"* indicator on the standby screen.
5. **Better battery life than a dead SIM:** A dead/expired SIM keeps the GSM/3G radio searching in the background and throws *"SIM card registration failed"* errors. These patches keep cellular RF **completely OFF** while unlocking General mode.

> **Important:** Turn the patch **OFF** (and reboot on FP2 devices) whenever you insert a real SIM card for cellular calls, SMS, or mobile data.

---

## Quick Install

### A. Nokia E63 & Nokia E71 (S60v3 FP1)
Because `SysAp.exe` lives in XIP CORE ROM on E63/E71, Shadow RAM patching takes effect live immediately:
- **Instant mode (no DomainSrv needed):**
  1. Copy `patches/AllowProfileNoSIM_XIP_E63.rmp` to `E:\patches\`.
  2. Open **ROMPatcher+** → select `AllowProfileNoSIM_XIP_E63` → **Apply** (green checkmark) *(optional: normal **Add to auto**)*.
  3. No reboot required — tap **Power key → General → Yes**.
- **AutoOnline mode (keeps General / last chosen profile automatically after reboot):**
  1. Install DomainSrv (same 3 steps as section B below) and copy `patches/AllowProfileNoSIM_XIP_E63_E71_AutoOnline.rmp` to `E:\patches\`.
  2. In **ROMPatcher+ v3.1 (Full)**: **Apply** → **Options → Add to auto (DomainSrv)** → reboot.
  3. Switch to **General** once — every subsequent reboot stays in your chosen profile automatically!

### B. Nokia E72 & Nokia E5-00 (S60v3 FP2) — Requires ROMPatcher+ v3.1 Full + DomainSrv
Because `SysAp.exe` is in ROFS2 on E72/E5-00, the patch targets XIP `sysstart.exe` + `starterclient.dll` during early boot before `sysstart.exe` checks the SIM slot:
1. **Install DomainSrv** (with `Open4All` enabled in ROMPatcher+ and **X-plore**):
   - Copy `release/domainsrv/domainsrv.exe` (2,316 bytes) → `E:\sys\bin\domainsrv.exe` *(memory card `E:` is safest — remove card to recover if anything goes wrong)*.
   - Copy `release/domainsrv/C_sys_hash_domainsrv.exe` (20 bytes, SHA-1 verified) → `C:\sys\hash\` and rename it to **`domainsrv.exe`** (`C:\sys\hash\domainsrv.exe`).
   - Verify `C:\sys\bin\0RPAutoStart.exe` exists (if missing, copy `release/domainsrv/0RPAutoStart.exe` → `C:\sys\bin\`).
2. **Enable patch with DomainSrv:**
   - Copy `patches/AllowProfileNoSIM_XIP_E72_E5_AutoOnline.rmp` *(recommended — automatically remembers General/last profile across reboots!)* → `E:\patches\`.
   - Open **ROMPatcher+ v3.1 (Full)** → select patch → **Apply** (confirm green checkmark) → **Options → Add to auto (DomainSrv)** (blue/purple border).
3. **Reboot** (with no SIM inserted).
4. Open ROMPatcher+ v3.1 to verify the patch is already green on boot (`C:\FDomain\0RPAutostartTrue` is created when DomainSrv runs), then tap **Power key → General → Yes**. From the next reboot onward, your E72/E5-00 stays in General (or your last chosen profile) automatically!

*(DomainSrv binaries in `release/domainsrv/` are from Il.Socio's ROMPatcher+ v3.1 package, included for convenience.)*

---

## Porting to Other Nokia Symbian Models
Zero external Python dependencies required (Python 3.8+ standard library only).

Dump `Z:\sys\bin\sysstart.exe`, `Z:\sys\bin\starterclient.dll`, and `Z:\sys\bin\SysAp.exe` from the target phone (with patches turned OFF!), then run:

```bash
python tools/generate_nosim_patch.py \
  --sysstart path/to/sysstart.exe \
  --starterclient path/to/starterclient.dll \
  --device MODEL \
  --out patches/AllowProfileNoSIM_XIP_MODEL.rmp

python tools/verify_rmp.py patches/AllowProfileNoSIM_XIP_MODEL.rmp path/to/stock_dir
```

See [docs/PORTING_GUIDE.md](docs/PORTING_GUIDE.md) and [docs/TECHNICAL.md](docs/TECHNICAL.md) for full details on both S60v3 FP2 (`sysstart.exe` + `starterclient.dll`) and S60v3 FP1 (`SysAp.exe`).

---

## Repository Structure
```text
├── README.md                                        # English documentation
├── README.vi.md                                     # Vietnamese documentation
├── LICENSE                                          # MIT License
├── PROJECT_HANDOFF.md                               # Technical handoff & roadmap
├── patches/
│   ├── AllowProfileNoSIM_XIP_E72_E5_AutoOnline.rmp  # Recommended: E72 & E5-00 (FP2) + auto-keep profile on reboot
│   ├── AllowProfileNoSIM_XIP_E63_E71_AutoOnline.rmp # Recommended: E63 & E71 (FP1) + auto-keep profile on reboot
│   ├── AllowProfileNoSIM_XIP_E72_Universal.rmp      # Base Nokia E72 (multi-FW universal)
│   ├── AllowProfileNoSIM_XIP_E5.rmp                 # Base Nokia E5-00 (S60v3 FP2)
│   ├── AllowProfileNoSIM_XIP_E63.rmp                # Base Nokia E63 & E71 (S60v3 FP1, no DomainSrv needed)
│   └── legacy/
│       └── AllowProfileNoSIM_ROFS2_SysAp_E72.rmp    # Archived ROFS2 reference for CFW cooking
├── release/
│   └── domainsrv/                                   # Il.Socio RP+ v3.1 DomainSrv files + SHA-1 hash
├── tools/
│   ├── disasm_symbian.py                            # Zero-dependency Thumb-1 & Symbian binary disassembler
│   ├── generate_nosim_patch.py                      # Auto-generator for S60v3 FP2 / S60v5 XIP patches
│   └── verify_rmp.py                                # Verifies SnR uniqueness against stock binaries
└── docs/
    ├── TECHNICAL.md                                 # Boot sequence, P&S keys, Thumb-1 disassembly
    ├── PORTING_GUIDE.md                             # Porting to other Nokia S60v3/S60v5 phones
    ├── CFW_COOKING.md                               # Cooking into ROFS2/UDA CFW safely
    └── POSTS_SHARE.md                               # Ready-to-share Facebook & Telegram posts
```

---

## Support / Donate
If this project saved you time or brought your classic Nokia back to life, consider buying me a coffee ☕:

- **PayPal:** https://paypal.me/thuvipne

