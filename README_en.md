# ASUS PRIME Z690-P D4 Hackintosh OpenCore EFI

> Language: [简体中文](README.md) ｜ **English**

Custom OpenCore EFI for the **ASUS PRIME Z690-P D4** (non-WiFi) with Intel 13th-gen i7-13700KF + AMD RX 6600.

**This branch is the macOS 15 (Sequoia) configuration** (upgraded from macOS 13 Ventura); the macOS 13 (Ventura) build is preserved at [v1.0.0](https://github.com/seaurching/ASUS-PRIME-Z690-P/releases/tag/v1.0.0). GPU acceleration, audio, Ethernet, WiFi, Bluetooth and sleep all working.

**Current version**: OpenCore **1.0.8** (updated 2026-09-28) ｜ Kexts fully updated as well (Lilu 1.7.3 / VirtualSMC 1.3.9 / AppleALC 1.9.9 / CpuTopologyRebuild 2.0.2 etc.)

---

## Table of Contents

- [Hardware](#hardware)
- [Feature Status](#feature-status)
- [BIOS Setup](#bios-setup)
- [Repository Layout](#repository-layout)
- [Configuration Notes](#configuration-notes)
  - [SMBIOS](#smbios)
  - [Boot-args](#boot-args)
  - [Kexts](#kexts)
  - [ACPI](#acpi)
  - [Important Quirks](#important-quirks)
  - [UEFI Drivers & Tools](#uefi-drivers--tools)
  - [Boot Picker Font (OpenCanopy)](#boot-picker-font-opencanopy)
- [Installation](#installation)
- [Unlocking CFG Lock (required)](#unlocking-cfg-lock-required)
- [Notes & Known Issues](#notes--known-issues)
- [Disclaimer](#disclaimer)
- [Credits](#credits)

---

## Hardware

| Component | Model |
| --- | --- |
| Motherboard | ASUS PRIME Z690-P D4 (no WiFi) |
| BIOS | PRIME Z690-P D4 BIOS 2014 (latest official: 4003, see CFG Lock offset table below) |
| CPU | Intel Core i7-13700KF (13th gen, no iGPU) |
| RAM | Asgard Freyr 32GB (8G×4) DDR4 3200MHz |
| SSD 1 | HIKSEMI C4000 CEO PCIe 4.0 512G (macOS) |
| SSD 2 | HIKVISON CRIUS C2000 PRO PCIe 3.0 1TB (Windows 11 250G + APFS macOS data disk) |
| HDD | 8TB × 1 |
| GPU | ASUS DUAL RX 6600 8GB |
| Audio | Realtek ALC897 |
| Ethernet | Realtek PCIe 2.5GbE (RTL8125) |
| Wireless | BCM943602CS (natively supported) |
| CPU Cooler | Thermalright air cooler, 14 heatpipes |
| Display | Huawei Smart Screen V55 (2019) |
| PSU | CoolerMaster GX650 BLACK |
| Input | Bluetooth mouse + Bluetooth keyboard |

## Feature Status

| Feature | Status | Notes |
| --- | --- | --- |
| GPU acceleration (RX 6600) | ✅ | Natively supported, no WhateverGreen needed; custom PowerPlay table injected |
| Audio (ALC897) | ✅ | AppleALC, `layout-id = 66` |
| Ethernet (RTL8125) | ✅ | LucyRTL8125Ethernet |
| WiFi (BCM943602CS) | ✅ | AirportBrcmFixup, natively supported card |
| Bluetooth | ✅ | BrcmPatchRAM3 + BlueToolFixup 2.7.3 |
| Sleep / Wake | ✅ | SSDT-EC_USBX_Desktop fix; SSDT-USBW + USBWakeFixup for wake |
| USB ports | ✅ | 15-port limit removed; no custom port map required |
| NVRAM | ✅ | Native |
| GPU fan stop | ✅ | Custom `PP_PhmSoftPowerPlayTable` disables fan auto-spin |
| Boot picker Chinese font | ✅ | LXGW WenKai Mono baked into OpenCanopy bitmap font (2x) |
| iMessage / FaceTime | ⚠️ | Generate your own SMBIOS with OpenCore Configurator / GenSMBIOS |
| macOS 15 Sequoia | ✅ | Current branch (upgraded from macOS 13 Ventura) |

## BIOS Setup

| Option | Value |
| --- | --- |
| Secure Boot | Disabled |
| Resizable BAR | Enabled |
| XMP | Enabled |
| CFG Lock | **Disabled** (not exposed in BIOS — unlock with RU.efi, see below) |

## Repository Layout

```
EFI/
├── APPLE/UPDATERS/MULTIUPDATER/   # MacPro7,1 firmware update support
├── BOOT/BOOTx64.efi               # UEFI boot entry
└── OC/
    ├── ACPI/                      # SSDT patches (includes DSDT dump for reference)
    ├── Drivers/                   # UEFI drivers
    ├── Kexts/                     # Kernel extensions
    ├── Tools/                     # Maintenance tools (incl. CFG Lock check/unlock)
    ├── Resources/                 # OpenCanopy GUI picker resources (incl. baked LXGW WenKai font)
    ├── config.plist               # Main config
    └── oldConfig.plist            # Old config backup
RU/                                # RU.efi UEFI variable editor (for CFG Lock unlock)
解锁CFG_Lock.mp4                    # CFG Lock unlock tutorial video
tools/
└── bake_opencanopy_font.py        # TTF → OpenCanopy bitmap font baker (custom boot picker font)
```

---

## Configuration Notes

### SMBIOS

- Model: **MacPro7,1** (`SecureBootModel = j160`, `CustomSMBIOSGuid = true`)
- The `EFI/APPLE/` folder provides firmware update support for MacPro7,1
- ⚠️ The serial / MLB / UUID in this repo are placeholders — **generate your own SMBIOS with [OpenCore Configurator](https://mackie100projects.altervista.org/opencore-configurator/) or GenSMBIOS before installing**
- `RestrictEvents` injects `revcpuname = Intel Core i7-13700KF` so "About This Mac" shows the correct CPU
- SIP status: `csr-active-config = FF0F0000` (SIP disabled)

### Boot-args

| Argument | Purpose |
| --- | --- |
| `keepsyms=1` | Keep kernel symbols on panic for log analysis |
| `swd_panic=1` | Turn shutdown/sleep watchdog timeout into a panic (helps debug sleep issues) |
| `-ctrsmt` | CpuTopologyRebuild: rebuild CPU topology for 12th/13th-gen hybrid (P-core + E-core) |
| `-cpufbeta` | CPUFriend: relax loading restrictions (loads on beta OS versions too) |

### Kexts

**Core**

| Kext | Version | Purpose |
| --- | --- | --- |
| Lilu | 1.7.3 | Patching framework (dependency of other kexts) |
| VirtualSMC | 1.3.9 | SMC emulation (required) |
| SMCProcessor / SMCSuperIO | 1.3.9 | CPU / motherboard sensors |
| CPUFriend + CPUFriendDataProvider | 1.3.1 / 1.0.1 | CPU power management data |
| CpuTopologyRebuild | 2.0.2 | Hybrid core topology rebuild (12th/13th gen) |
| AppleSSD_NVMe | 2.8.0 | Z690 NVMe recognition injector |
| NVMeFix | 1.1.4 | NVMe power management fix |
| ECEnabler | 1.0.6 | EC field reading support |

**GPU / Sensors**

| Kext | Version | Purpose |
| --- | --- | --- |
| RadeonSensor + SMCRadeonGPU | 0.3.3 | AMD GPU temperature / fan monitoring |

**Audio / Network / Wireless**

| Kext | Version | Purpose |
| --- | --- | --- |
| AppleALC (incl. AppleALCU) | 1.9.9 | ALC897 audio (layout-id 66) |
| LucyRTL8125Ethernet | 1.1.0 | RTL8125 2.5G Ethernet |
| AirportBrcmFixup | 2.2.2 | Broadcom WiFi support |
| BrcmPatchRAM3 + BrcmFirmwareData | 2.7.3 | Broadcom Bluetooth firmware upload |
| BlueToolFixup | 2.7.3 | Bluetooth fix for macOS 12+ |
| BrcmBluetoothInjector | 2.7.3 | Bluetooth injector (≤ macOS 11, `MaxKernel 20.99.99`) |

**USB / Power / Misc**

| Kext | Version | Purpose |
| --- | --- | --- |
| USBToolBox + UTBMap | 1.1.1 / 1.1 | USB port mapping |
| USBXHCIFixup | 1.0.0 | Removes macOS 15-port USB limit |
| USBWakeFixup | 1.0 | USB wake fix (with SSDT-USBW) |
| HibernationFixup | 1.5.5 | Hibernation fix |
| RTCMemoryFixup | 1.0.8 | CMOS offset fix (prevents BIOS reset) |
| RestrictEvents | 1.1.7 | Restriction bypass / CPU name display |
| VoodooPS2Controller | 2.3.8 | PS/2 keyboard/mouse |
| SMCBatteryManager / SMCLightSensor | 1.3.9 | Battery / light sensor emulation |

> The Kexts folder also contains **WhateverGreen, VoodooHDA, CodecCommander, USBInjectAll, BrcmBluetoothInjectorLegacy** — not enabled in config.plist; enable them only if you know you need them.

### ACPI

**SSDTs (as per enabled state in config)**

| SSDT | Status | Purpose |
| --- | --- | --- |
| SSDT-DTPG | ✅ | Provides DTGP helper method for other SSDTs |
| SSDT-AWAC | ✅ | Sets `STAS=1` in `_INI`: disables AWAC clock, enables legacy RTC |
| SSDT-PLUG-ALT | ✅ | CPU power management (plugin-type, CP00-CP63) |
| SSDT-EC_USBX_Desktop | ✅ | Fake EC + USBX power for desktops (sleep fix; includes USBX, so SSDT-USBX is not needed) |
| SSDT-USBW | ✅ | USB wake fix (with USBWakeFixup.kext, delegates to `_SB.PC00.XHCI._PRW`) |
| SSDT-RHUB | ✅ | Hides XHCI root hub (for USB mapping; CondRefOf probes three namings) |
| SSDT-DMAR | ✅ | Custom DMAR table (with original DMAR deleted) |
| SSDT-DMAC | ✅ | DMA controller |
| SSDT-SMBUS-MCHC | ✅ | MCHC + SMBus (BUS0/DVL0) for AppleSMBus |
| SSDT-ALS0 | ✅ | Fake ambient light sensor |
| SSDT-NPMC | ✅ | PMC (APP9876) device for NVRAM (PC00 path variant) |
| SSDT-PNLF | ✅ | Backlight device (needs WhateverGreen; WEG not loaded here, kept as spare) |
| SSDT-USBX | ⛔ disabled | Duplicate `_SB.USBX` with EC_USBX_Desktop — keep only one |
| SSDT-IMEI | ⛔ disabled | DSDT already has HECI at 00:16.0 — IMEI would duplicate _ADR |
| SSDT-HPET | ⛔ disabled | `_CRS` collides with DSDT (needs companion rename patch); skip unless IRQ conflicts appear |
| SSDT-ARTC | ⛔ disabled | `_STA` collides with DSDT RTC (needs companion rename patch); BIOS-reset protection covered by DisableRtcChecksum + RTCMemoryFixup |
| SSDT-PMCR | ⛔ disabled | Duplicate of SSDT-NPMC (PCI0 twin) — keep only one |

**ACPI Patch / Delete**

| Type | Content | Status | Purpose |
| --- | --- | --- | --- |
| Patch | `GPRW(0x6D,0x04) → GPRW(0x6D,0x00)` | ✅ | Fixes "instant wake after sleep": disables S4 wake on GPE 0x6D |
| Patch | `Method(GPRW,2,N) → XPRW` | ⛔ disabled | Renames only the definition (not 89 call sites); without a GPRW wrapper SSDT it breaks all _PRW — kept disabled |
| Delete | Remove stock DMAR table | ✅ | Pairs with SSDT-DMAR custom DMAR |

> **Namespace note**: this board's DSDT root bridge is `_SB.PC00` (not `PCI0`). An SSDT cannot redefine names that already exist in the DSDT (`AE_ALREADY_EXISTS` rejects the whole table), nor modify existing objects — "overriding" requires a rename patch first. All enabled tables verified conflict-free.
>
> The `ACPI/` folder also contains `DSDT.aml` / `dsdt.dsl` (full DSDT dump, reference only — not loaded by config) and `.dsl` sources for each SSDT (edit paths and recompile with iasl).

### Important Quirks

**Kernel**

| Quirk | Value | Notes |
| --- | --- | --- |
| `AppleXcpmCfgLock` | `false` | ⚠️ Requires CFG Lock unlocked (see below) |
| `AppleCpuPmCfgLock` | `false` | Same as above |
| `Cpuid1Data` | `0x0A0655` | CPUID spoof to Comet Lake (MinKernel 20.0.0) — required for 12th/13th gen |
| `DisableIoMapper` | `true` | Bypass VT-d / DMAR issues |
| `CustomSMBIOSGuid` | `true` | ASUS SMBIOS GUID fix |
| `ThirdPartyDrives` | `true` | Third-party SSD TRIM / fixes |
| Kernel Patch | `Enable TRIM for SSD` | TRIM for SATA SSDs |
| `ProvideCurrentCpuInfo` | `true` | Accurate CPU info (TSC / topology) |
| `DisableRtcChecksum` | `true` | Prevents CMOS checksum writes (BIOS reset) |
| `ExtendBTFeatureFlags` | `true` | Extended Bluetooth features (AirDrop etc.) |
| `XhciPortLimit` | `false` | Port limit removed by USBXHCIFixup kext instead |

**Booter / UEFI**

| Quirk | Value | Notes |
| --- | --- | --- |
| `ResizeAppleGpuBars` / `ResizeGpuBars` | `0` / `-1` | With Resizable BAR enabled in BIOS |
| `RebuildAppleMemoryMap` | `true` | Rebuild memory map (required on ASUS BIOS) |
| `RequestBootVarRouting` | `true` | Boot variable routing |
| `PointerSupportMode` | `ASUS` | ASUS BIOS mouse support |
| PickerMode | `External` | OpenCanopy graphical boot picker |
| `PlayChime` | `Enabled` | Startup chime (AudioDxe) |
| `UIScale` | `2` | Force 2x picker assets (4K display; the `UIScale` variable under `4D1EDE05-…`) |

### UEFI Drivers & Tools

**Enabled drivers**: OpenRuntime, OpenCanopy, AudioDxe, HfsPlus, CrScreenshotDxe, ResetNvramEntry, UsbMouseDxe, NvmExpressDxe

**Useful tools** in `Tools/` (only OpenShell enabled by default; enable others in Misc → Tools):

| Tool | Purpose |
| --- | --- |
| OpenShell.efi | UEFI Shell |
| CFGLock.efi / ControlMsrE2.efi / VerifyMsrE2.efi | CFG Lock (MSR 0xE2) check & unlock |
| modGRUBShell.efi | GRUB Shell (setup_var) |
| CleanNvram.efi / ResetSystem.efi | NVRAM cleanup / reboot |
| RtcRw.efi / TpmInfo.efi | RTC read/write / TPM info |
| memtest/ | Memory test |

### Boot Picker Font (OpenCanopy)

OpenCanopy **does not support TTF** (there is no font rasteriser in the UEFI environment). It only loads `EFI/OC/Resources/Font/Font_1x.bin+png` / `Font_2x.bin+png` — AngelCode **BMFont v3 bitmap fonts** (grayscale PNG atlas + .bin metrics).

- This repo bakes **LXGW WenKai Mono (霞鹜文楷 Mono)** into a CJK bitmap font: **7182 glyphs** (ASCII / Latin-1 / common punctuation / CJK punctuation / fullwidth forms / all 6763 GB2312 hanzi); 1x = 12 px glyphs, 2x = 24 px glyphs
- `UEFI → Output → UIScale = 2`: forces 2x assets (recommended for 4K displays). This is the source of the `UIScale` variable under GUID `4D1EDE05-38C7-4A6A-9CC6-4BCCA8B38C14`, which decides whether OpenCanopy uses `Font_1x` or `Font_2x` (`0` = auto by resolution, `1` = 1x)
- **Changing the font**: replace the TTF in `Resources/Font/` and run `python3 tools/bake_opencanopy_font.py` (requires Pillow) to re-bake. Hard constraint: `max(yoffset+height)` must equal `10 × Scale` **exactly**, otherwise `Font init failed` and the GUI picker won't start — the script validates this
- `UEFI → Output → ConsoleFont` only accepts **.hex bitmap** fonts (8×16, for the text console); a TTF there is ignored

---

## Installation

1. **Create a macOS USB installer** (see the [Dortania OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/))
2. **Copy EFI**: copy this repo's `EFI/` to the USB ESP partition
3. **Generate SMBIOS**: use [OpenCore Configurator](https://mackie100projects.altervista.org/opencore-configurator/) or GenSMBIOS to generate a MacPro7,1 serial and replace the placeholders in `config.plist` → `PlatformInfo`
4. **BIOS setup**: per the table above (Secure Boot off, Resizable BAR on, XMP on)
5. **Unlock CFG Lock**: see below (required — the system will not boot properly otherwise)
6. Boot the USB in UEFI mode, install, then copy the EFI to the internal disk ESP

## Unlocking CFG Lock (required)

This EFI uses the native approach with `AppleXcpmCfgLock` / `AppleCpuPmCfgLock` set to `false`, so **CFG Lock must be unlocked in firmware**. ASUS boards don't expose this switch — use RU.efi to modify the UEFI variable.

**Tools** (bundled with this repo; official source: [JamesAmiTw/ru-uefi](https://github.com/JamesAmiTw/ru-uefi), zip password `dfbfa9ca-3b05-436d-9794-00c8ce98807c`, from the [RU blog](http://ruexe.blogspot.com/)):

| Platform | File |
| --- | --- |
| x64 UEFI (this motherboard) | [`RU/5.42.0435/X64/RU.efi`](RU/5.42.0435/X64/RU.efi) |
| IA32 UEFI | [`RU/5.42.0435/IA32/RU32.efi`](RU/5.42.0435/IA32/RU32.efi) |
| AARCH64 UEFI | [`RU/5.42.0435/AARCH64/RU.efi`](RU/5.42.0435/AARCH64/RU.efi) |
| Windows / DOS | [`RU/5.42.0435/RU.EXE`](RU/5.42.0435/RU.EXE) |

**Steps** (see the demo video for details):

1. Prepare a FAT32 USB drive; disable Secure Boot in BIOS
2. Copy `RU.efi` to the USB drive (run it from UEFI Shell, or rename it to `BOOTX64.EFI` in `EFI\BOOT\` to boot it directly)
3. In RU press `Alt + =` to open the UEFI variable editor
4. Look up the variable and offset in the "CFG Lock offset reference" table below (both 2014 / 4003: `CpuSetup` offset `0x44`), change `01` → `00`
5. Press `Ctrl + W` to write and save, then reboot
6. Verify: run `EFI/OC/Tools/VerifyMsrE2.efi` or `ControlMsrE2.efi` to confirm MSR 0xE2 is unlocked

**Demo video**: [`解锁CFG_Lock.mp4`](解锁CFG_Lock.mp4) (backed up in this repo in case the online version goes down) ｜ Online: [bilibili BV1LV4y1N7jF](https://www.bilibili.com/video/BV1LV4y1N7jF)

**CFG Lock offset reference** (reverse-engineered from the official BIOS CAP's IFR):

| BIOS version | Variable | GUID | Offset | Type & change |
| --- | --- | --- | --- | --- |
| **4003 (latest official, 2026-05)** | `CpuSetup` | `{B08F97FF-E6E8-4193-A997-5E9E9B0ADB32}` | **`0x44`** | One Of switch: `Enabled=01` (locked by default) → set `Disabled=00` |
| 2014 (factory-tested on this machine) | `CpuSetup` | same | **`0x44`** | same |

> ⚠️ **Do NOT touch `0xCB`**: that is `EC Guard Band Value` (an EC thermal parameter, a 1–20 numeric) — changing it won't unlock anything and breaks the EC parameter.
> ⚠️ Offsets are **identical on 2014 and 4003** (both `CpuSetup+0x44`), but other versions/models are not guaranteed — note it is NOT in the `Setup` variable commonly cited by older guides, so re-verify when changing versions. **CFG Lock resets after every BIOS flash** — re-unlock afterwards.

> Tip: RU 5.42.0435 is a Beta release. If it fails to start (e.g. crashes back to Ventoy), run it from UEFI Shell first, or use the stable [5.34.0426](https://github.com/JamesAmiTw/ru-uefi) (password `cc92d99a-ab87-43c3-99df-a5957ea53be9`).

## Notes & Known Issues

- **Replace the SMBIOS**: never use the repo's serial / MLB / UUID as-is — generate your own, otherwise iMessage / FaceTime will be affected.
- **CFG Lock resets after every BIOS flash** — re-unlock after updating the BIOS.
- WhateverGreen / VoodooHDA / CodecCommander / USBInjectAll / BrcmBluetoothInjectorLegacy in the Kexts folder are not mounted — kept as spares (VoodooHDA overlaps with AppleALC, USBInjectAll with USBToolBox; never enable both). The PNLF backlight SSDT is only useful with WhateverGreen.
- The 5 disabled SSDTs each have a reason (see the "Status" column in the ACPI table) — do not re-enable blindly; ARTC/HPET need companion rename patches to work safely.
- The boot picker font does not support TTF: `Resources/Font/LXGWWenKaiMono-Regular.ttf` is only the baking source; what actually loads is `Font_1x/2x.bin+png`. Re-bake after changing fonts (see "Boot Picker Font").
- `oldConfig.plist` is a historical backup — do not use it as a boot config.
- This branch targets **macOS 15 (Sequoia)**; the macOS 13 (Ventura) configuration is preserved at [v1.0.0](https://github.com/seaurching/ASUS-PRIME-Z690-P/releases/tag/v1.0.0).

## Disclaimer

- This EFI is provided "as-is". Modifying UEFI variables with RU.efi and flashing BIOS carries risk — back up your BIOS and important data first. Use at your own risk.
- For learning and research only; not for commercial use.

## Credits

- [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) / [Lilu](https://github.com/acidanthera/Lilu) / [AppleALC](https://github.com/acidanthera/AppleALC) / [VirtualSMC](https://github.com/acidanthera/VirtualSMC) etc. — [acidanthera](https://github.com/acidanthera)
- [Dortania OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/)
- [RU.efi](https://github.com/JamesAmiTw/ru-uefi) — James Wang (AMI)
- [USBToolBox](https://github.com/USBToolBox) ｜ [CpuTopologyRebuild](https://github.com/b00t0x/CpuTopologyRebuild) ｜ [RadeonSensor](https://github.com/aluveitie/RadeonSensor) ｜ [LucyRTL8125Ethernet](https://github.com/Mieze/LucyRTL8125Ethernet)
