# ASUS PRIME Z690-P D4 黑苹果 OpenCore EFI

> 语言：**简体中文** ｜ [English](README_en.md)

为 **ASUS PRIME Z690-P D4**（无 WiFi 版）定制的 OpenCore EFI，搭载 Intel 13 代 i7-13700KF + AMD RX 6600。

**当前分支为 macOS 15 (Sequoia) 配置**（由 macOS 13 Ventura 升级而来）；macOS 13 (Ventura) 版本见 [v1.0.0](https://github.com/seaurching/ASUS-PRIME-Z690-P/releases/tag/v1.0.0)。显卡、声卡、有线网卡、WiFi、蓝牙、睡眠均正常。

**当前版本**：OpenCore **1.0.8**（2026-09-28 更新）｜ Kext 全量同步更新（Lilu 1.7.3 / VirtualSMC 1.3.9 / AppleALC 1.9.9 / CpuTopologyRebuild 2.0.2 等）

---

## 目录

- [硬件配置](#硬件配置)
- [功能状态](#功能状态)
- [BIOS 设置](#bios-设置)
- [目录结构](#目录结构)
- [核心配置说明](#核心配置说明)
  - [SMBIOS](#smbios)
  - [Boot-args 启动参数](#boot-args-启动参数)
  - [内核驱动 Kexts](#内核驱动-kexts)
  - [ACPI 补丁](#acpi-补丁)
  - [重要 Quirks](#重要-quirks)
  - [UEFI Drivers 与 Tools](#uefi-drivers-与-tools)
  - [启动菜单字体（OpenCanopy）](#启动菜单字体opencanopy)
- [安装步骤](#安装步骤)
- [解锁 CFG Lock（必做）](#解锁-cfg-lock必做)
- [注意事项与已知问题](#注意事项与已知问题)
- [免责声明](#免责声明)
- [致谢](#致谢)

---

## 硬件配置

| 部件 | 型号 |
| --- | --- |
| 主板 | ASUS PRIME Z690-P D4（无 WiFi 版） |
| BIOS 版本 | PRIME Z690-P D4 BIOS 2014（官方最新版：4003，CFG Lock 偏移见下文） |
| CPU | Intel Core i7-13700KF（13 代，无核显） |
| 内存 | Asgard Freyr 32GB（8G×4）DDR4 3200MHz |
| 硬盘 1 | HIKSEMI C4000 CEO PCIe 4.0 512G（macOS） |
| 硬盘 2 | HIKVISON CRIUS C2000 PRO PCIe 3.0 1TB（Windows 11 250G + APFS macOS 数据盘） |
| 机械硬盘 | 8TB × 1 |
| 显卡 | ASUS DUAL RX 6600 8GB |
| 声卡 | Realtek ALC897 |
| 有线网卡 | Realtek PCIe 2.5GbE（RTL8125） |
| 无线网卡 | BCM943602CS（免驱） |
| CPU 散热 | 利民风冷 14 铜管逆重力散热 |
| 显示器 | 华为智慧屏 V55（2019 款） |
| 电源 | CoolerMaster GX650 BLACK |
| 输入设备 | 蓝牙鼠标 + 蓝牙键盘 |

## 功能状态

| 功能 | 状态 | 说明 |
| --- | --- | --- |
| 显卡加速（RX 6600） | ✅ | 免驱，无需 WhateverGreen；注入定制 PowerPlay 表 |
| 声卡（ALC897） | ✅ | AppleALC，`layout-id = 66` |
| 有线网卡（RTL8125） | ✅ | LucyRTL8125Ethernet |
| WiFi（BCM943602CS） | ✅ | AirportBrcmFixup，免驱卡 |
| 蓝牙 | ✅ | BrcmPatchRAM3 + BlueToolFixup 2.7.3 |
| 睡眠 / 唤醒 | ✅ | SSDT-EC_USBX_Desktop 修复，SSDT-USBW + USBWakeFixup 处理唤醒 |
| USB 端口 | ✅ | 已解除 macOS 15 端口限制，一般无需自行定制 |
| NVRAM | ✅ | 原生支持 |
| 独立显卡风扇停转 | ✅ | 定制 `PP_PhmSoftPowerPlayTable` 关闭风扇自动启转 |
| 启动菜单中文字体 | ✅ | 霞鹜文楷 Mono 烘焙为 OpenCanopy 位图字体（2x） |
| iMessage / FaceTime | ⚠️ | 需使用 OpenCore Configurator / GenSMBIOS 生成自己的 SMBIOS 序列号 |
| macOS 15 Sequoia | ✅ | 当前分支配置（由 macOS 13 Ventura 升级） |

## BIOS 设置

| 选项 | 设置 |
| --- | --- |
| Secure Boot | 关闭 |
| Resizable BAR | 开启 |
| XMP | 开启 |
| CFG Lock | **关闭**（BIOS 无此选项，需用 RU.efi 解锁，见下文） |

## 目录结构

```
EFI/
├── APPLE/UPDATERS/MULTIUPDATER/   # MacPro7,1 固件更新支持文件
├── BOOT/BOOTx64.efi               # UEFI 引导入口
└── OC/
    ├── ACPI/                      # SSDT 补丁（含 DSDT dump 供参考）
    ├── Drivers/                   # UEFI 驱动
    ├── Kexts/                     # 内核驱动（kext）
    ├── Tools/                     # 维护工具（含 CFG Lock 检测/解锁工具）
    ├── Resources/                 # OpenCanopy 图形启动界面资源（含霞鹜文楷位图字体）
    ├── config.plist               # 主配置
    └── oldConfig.plist            # 旧配置备份
RU/                                # RU.efi 变量编辑工具（解锁 CFG Lock 用）
解锁CFG_Lock.mp4                    # CFG Lock 解锁演示视频
tools/
└── bake_opencanopy_font.py        # TTF → OpenCanopy 位图字体烘焙（自定义启动菜单字体）
```

---

## 核心配置说明

### SMBIOS

- 机型：**MacPro7,1**（`SecureBootModel = j160`，`CustomSMBIOSGuid = true`）
- `EFI/APPLE/` 目录为 MacPro7,1 提供固件更新支持
- ⚠️ 仓库内的序列号 / MLB / UUID 仅供占位，**安装前务必用 [OpenCore Configurator](https://mackie100projects.altervista.org/opencore-configurator/) 或 GenSMBIOS 生成属于你自己的 SMBIOS**
- `RestrictEvents` 注入 `revcpuname = Intel Core i7-13700KF`，"关于本机" 中正确显示 CPU 型号
- SIP 状态：`csr-active-config = FF0F0000`（已关闭 SIP）

### Boot-args 启动参数

| 参数 | 作用 |
| --- | --- |
| `keepsyms=1` | 崩溃时保留内核符号，便于分析 panic 日志 |
| `swd_panic=1` | 关机 / 睡眠看门狗超时时输出 panic 信息（便于排查睡眠问题） |
| `-ctrsmt` | CpuTopologyRebuild 参数：重建 12/13 代混合架构（P 核 + E 核）CPU 拓扑 |
| `-cpufbeta` | CPUFriend 参数：放宽加载限制，Beta 版系统亦可加载 |

### 内核驱动 Kexts

**核心**

| Kext | 版本 | 用途 |
| --- | --- | --- |
| Lilu | 1.7.3 | 补丁框架（其他 kext 的依赖） |
| VirtualSMC | 1.3.9 | SMC 模拟（macOS 必需） |
| SMCProcessor / SMCSuperIO | 1.3.9 | CPU / 主板传感器监控 |
| CPUFriend + CPUFriendDataProvider | 1.3.1 / 1.0.1 | CPU 电源管理数据定制 |
| CpuTopologyRebuild | 2.0.2 | 12/13 代大小核拓扑重建 |
| AppleSSD_NVMe | 2.8.0 | Z690 NVMe 识别注入 |
| NVMeFix | 1.1.4 | NVMe 电源管理修复 |
| ECEnabler | 1.0.6 | EC 字段读取支持 |

**显卡 / 传感器**

| Kext | 版本 | 用途 |
| --- | --- | --- |
| RadeonSensor + SMCRadeonGPU | 0.3.3 | A 卡温度 / 风扇监控 |

**音频 / 网络 / 无线**

| Kext | 版本 | 用途 |
| --- | --- | --- |
| AppleALC（含 AppleALCU） | 1.9.9 | ALC897 声卡驱动（layout-id 66） |
| LucyRTL8125Ethernet | 1.1.0 | RTL8125 2.5G 有线网卡驱动 |
| AirportBrcmFixup | 2.2.2 | 博通 WiFi 支持 |
| BrcmPatchRAM3 + BrcmFirmwareData | 2.7.3 | 博通蓝牙固件上传 |
| BlueToolFixup | 2.7.3 | macOS 12+ 蓝牙修复 |
| BrcmBluetoothInjector | 2.7.3 | 蓝牙注入（≤ macOS 11，`MaxKernel 20.99.99`） |

**USB / 电源 / 其他**

| Kext | 版本 | 用途 |
| --- | --- | --- |
| USBToolBox + UTBMap | 1.1.1 / 1.1 | USB 端口映射 |
| USBXHCIFixup | 1.0.0 | 解除 macOS 15 个 USB 端口限制 |
| USBWakeFixup | 1.0 | USB 唤醒修复（配合 SSDT-USBW） |
| HibernationFixup | 1.5.5 | 休眠修复 |
| RTCMemoryFixup | 1.0.8 | CMOS 偏移修复（防止 BIOS 重置） |
| RestrictEvents | 1.1.7 | 系统事件限制绕过 / CPU 名称显示 |
| VoodooPS2Controller | 2.3.8 | PS/2 键鼠支持 |
| SMCBatteryManager / SMCLightSensor | 1.3.9 | 电池 / 光线传感器模拟 |

> Kexts 目录中还存在 **WhateverGreen、VoodooHDA、CodecCommander、USBInjectAll、BrcmBluetoothInjectorLegacy** 等 kext，但 config.plist 中未启用，可自行按需开启。

### ACPI 补丁

**SSDT（按 config 中的启用状态）**

| SSDT | 状态 | 用途 |
| --- | --- | --- |
| SSDT-DTPG | ✅ | 提供 DTGP 辅助方法（供其他 SSDT 注入调用） |
| SSDT-AWAC | ✅ | `_INI` 里设 `STAS=1`：禁用 AWAC 时钟、启用传统 RTC |
| SSDT-PLUG-ALT | ✅ | CPU 电源管理（plugin-type，CP00-CP63） |
| SSDT-EC_USBX_Desktop | ✅ | 台式机假 EC + USBX 供电（修复睡眠；自带 USBX，无需再挂 SSDT-USBX） |
| SSDT-USBW | ✅ | USB 唤醒修复（配合 USBWakeFixup.kext，委托 `_SB.PC00.XHCI._PRW`） |
| SSDT-RHUB | ✅ | 隐藏 XHCI Root Hub（配合 USB 映射，CondRefOf 三种命名探测） |
| SSDT-DMAR | ✅ | 自定义 DMAR 表（配合删除原厂 DMAR） |
| SSDT-DMAC | ✅ | DMA 控制器补全 |
| SSDT-SMBUS-MCHC | ✅ | MCHC + SMBus（BUS0/DVL0）补全，供 AppleSMBus |
| SSDT-ALS0 | ✅ | 伪装环境光传感器 |
| SSDT-NPMC | ✅ | PMC（APP9876）设备，NVRAM 支持（PC00 路径版） |
| SSDT-PNLF | ✅ | 背光设备（配合 WhateverGreen；本机未启用 WEG，留作备用） |
| SSDT-USBX | ⛔ 已禁用 | 与 EC_USBX_Desktop 的 USBX 重复定义，禁用其一即可 |
| SSDT-IMEI | ⛔ 已禁用 | DSDT 已有 HECI 占用 00:16.0，再加 IMEI 会重复 _ADR |
| SSDT-HPET | ⛔ 已禁用 | `_CRS` 与 DSDT 撞名（需配套 rename 才能生效），未遇到 IRQ 冲突可不启用 |
| SSDT-ARTC | ⛔ 已禁用 | `_STA` 与 DSDT RTC 撞名（需配套 rename 才能生效）；防 BIOS 重置由 DisableRtcChecksum + RTCMemoryFixup 兜底 |
| SSDT-PMCR | ⛔ 已禁用 | 与 SSDT-NPMC 重复（PCI0 路径双胞胎），留一即可 |

**ACPI Patch / Delete**

| 类型 | 内容 | 状态 | 用途 |
| --- | --- | --- | --- |
| Patch | `GPRW(0x6D,0x04) → GPRW(0x6D,0x00)` | ✅ | 治"睡眠后秒醒"：禁用 GPE 0x6D 的 S4 唤醒 |
| Patch | `Method(GPRW,2,N) → XPRW` | ⛔ 已禁用 | 仅改定义不改 89 处调用点，缺 GPRW 包装表时会导致 _PRW 失效，故禁用 |
| Delete | 删除原厂 DMAR 表 | ✅ | 配合 SSDT-DMAR 自定义 DMAR |

> **命名空间说明**：本机 DSDT 根桥是 `_SB.PC00`（非 `PCI0`）。SSDT 不能重定义 DSDT 已有的名字（会 `AE_ALREADY_EXISTS` 导致整表被拒），也不能改写已有对象——"覆盖"需先用 rename 补丁腾位。所有启用表已验证零冲突。
>
> `ACPI/` 目录下另有 `DSDT.aml` / `dsdt.dsl`（完整 DSDT dump，仅供参考，config 未加载）及各 SSDT 的 `.dsl` 源码（改路径后可用 iasl 重编译）。

### 重要 Quirks

**Kernel**

| Quirk | 值 | 说明 |
| --- | --- | --- |
| `AppleXcpmCfgLock` | `false` | ⚠️ 依赖 CFG Lock 已解锁（见下文） |
| `AppleCpuPmCfgLock` | `false` | 同上 |
| `Cpuid1Data` | `0x0A0655` | CPUID 仿冒 Comet Lake（MinKernel 20.0.0），使 12/13 代 CPU 正常工作 |
| `DisableIoMapper` | `true` | 规避 VT-d / DMAR 问题 |
| `CustomSMBIOSGuid` | `true` | 华硕主板 SMBIOS GUID 修复 |
| `ThirdPartyDrives` | `true` | 第三方 SSD TRIM / 缺陷修复 |
| Kernel Patch | `Enable TRIM for SSD` | SATA SSD 启用 TRIM |
| `ProvideCurrentCpuInfo` | `true` | 提供准确 CPU 信息（TSC / 拓扑） |
| `DisableRtcChecksum` | `true` | 禁止写 CMOS 校验和（防 BIOS 重置） |
| `ExtendBTFeatureFlags` | `true` | 增强蓝牙功能（隔空投送等） |
| `XhciPortLimit` | `false` | 由 USBXHCIFixup kext 解除端口限制 |

**Booter / UEFI**

| Quirk | 值 | 说明 |
| --- | --- | --- |
| `ResizeAppleGpuBars` / `ResizeGpuBars` | `0` / `-1` | 配合 BIOS 开启 Resizable BAR |
| `RebuildAppleMemoryMap` | `true` | 重建内存映射（华硕 BIOS 必需） |
| `RequestBootVarRouting` | `true` | 引导变量路由 |
| `PointerSupportMode` | `ASUS` | 华硕 BIOS 鼠标支持 |
| PickerMode | `External` | OpenCanopy 图形启动菜单 |
| `PlayChime` | `Enabled` | 启动音（AudioDxe） |
| `UIScale` | `2` | 启动界面强制 2x 资源（4K 显示器；即 `4D1EDE05-…` 下的 `UIScale` 变量） |

### UEFI Drivers 与 Tools

**已启用 Drivers**：OpenRuntime、OpenCanopy、AudioDxe、HfsPlus、CrScreenshotDxe、ResetNvramEntry、UsbMouseDxe、NvmExpressDxe

**Tools 目录实用工具**（config 仅默认启用 OpenShell，可在 Misc → Tools 中开启）：

| 工具 | 用途 |
| --- | --- |
| OpenShell.efi | UEFI Shell |
| CFGLock.efi / ControlMsrE2.efi / VerifyMsrE2.efi | CFG Lock（MSR 0xE2）状态检测与解锁 |
| modGRUBShell.efi | GRUB Shell（setup_var 改变量） |
| CleanNvram.efi / ResetSystem.efi | 清理 NVRAM / 重启 |
| RtcRw.efi / TpmInfo.efi | RTC 读写 / TPM 信息 |
| memtest/ | 内存测试 |

### 启动菜单字体（OpenCanopy）

OpenCanopy **不支持 TTF**（UEFI 环境没有字体光栅化器），只加载 `EFI/OC/Resources/Font/Font_1x.bin+png` / `Font_2x.bin+png` —— AngelCode **BMFont v3 位图字体**（灰度 PNG 图集 + .bin 度量）。

- 本仓库已把 **霞鹜文楷 Mono（LXGW WenKai Mono）** 烘焙成中文字体：**7182 字形**（ASCII / Latin-1 / 常用标点 / CJK 标点 / 全角 / GB2312 全部 6763 汉字）；1x = 12px 字形，2x = 24px 字形
- `UEFI → Output → UIScale = 2`：强制 2x 资源（4K 显示器建议）。这就是 GUID `4D1EDE05-38C7-4A6A-9CC6-4BCCA8B38C14` 下 `UIScale` 变量的来源，决定 OpenCanopy 用 `Font_1x` 还是 `Font_2x`（`0` = 按分辨率自动，`1` = 1x）
- **换字体**：替换 `Resources/Font/` 下的 TTF 后运行 `python3 tools/bake_opencanopy_font.py`（需 Pillow）重新烘焙。硬性约束：字形 `max(yoffset+height)` 必须**恰好**等于 `10 × Scale`，否则 `Font init failed` 图形菜单起不来——脚本已内置该校验
- `UEFI → Output → ConsoleFont` 只认 **.hex 点阵**（8×16，文本控制台用），填 TTF 无效

---

## 安装步骤

1. **制作 macOS 安装 U 盘**（参考 [Dortania OpenCore 安装指南](https://dortania.github.io/OpenCore-Install-Guide/)）
2. **拷贝 EFI**：将本仓库 `EFI/` 复制到 U 盘 ESP 分区
3. **生成 SMBIOS**：用 [OpenCore Configurator](https://mackie100projects.altervista.org/opencore-configurator/) 或 GenSMBIOS 生成 MacPro7,1 的序列号，替换 `config.plist` → `PlatformInfo` 中的占位信息
4. **BIOS 设置**：按上表设置（Secure Boot 关闭、Resizable BAR 开启、XMP 开启）
5. **解锁 CFG Lock**：见下文（必须完成，否则无法正常启动）
6. 从 U 盘 UEFI 模式启动安装，安装完成后将 EFI 写入硬盘 ESP 分区

## 解锁 CFG Lock（必做）

本 EFI 的 `AppleXcpmCfgLock` / `AppleCpuPmCfgLock` 均为 `false`（不打补丁的原生方案），因此**必须在 BIOS 中解锁 CFG Lock**。华硕主板 BIOS 中没有该开关，需使用 RU.efi 修改 UEFI 变量。

**工具**：RU.efi 已随仓库附带（为防止外部链接失效）：

| 平台 | 文件 |
| --- | --- |
| x64 UEFI（本主板适用） | [`RU/5.42.0435/X64/RU.efi`](RU/5.42.0435/X64/RU.efi) |
| IA32 UEFI | [`RU/5.42.0435/IA32/RU32.efi`](RU/5.42.0435/IA32/RU32.efi) |
| AARCH64 UEFI | [`RU/5.42.0435/AARCH64/RU.efi`](RU/5.42.0435/AARCH64/RU.efi) |
| Windows / DOS | [`RU/5.42.0435/RU.EXE`](RU/5.42.0435/RU.EXE) |

官方下载：[JamesAmiTw/ru-uefi](https://github.com/JamesAmiTw/ru-uefi)（zip 解压密码 `dfbfa9ca-3b05-436d-9794-00c8ce98807c`，来源：[RU 官方博客](http://ruexe.blogspot.com/)）

**步骤概要**（详细操作见演示视频）：

1. 准备一个 FAT32 格式 U 盘，BIOS 关闭 Secure Boot
2. 将 `RU.efi` 拷入 U 盘（经 UEFI Shell 运行，或重命名为 `BOOTX64.EFI` 放入 `EFI\BOOT\` 直接引导）
3. 进入 RU 后按 `Alt + =` 打开 UEFI 变量编辑
4. 按下方「CFG Lock 偏移对照」（2014 / 4003 均为 `CpuSetup` 偏移 `0x44`），将值 `01` 改为 `00`
5. `Ctrl + W` 写入保存，重启
6. 验证：运行 `EFI/OC/Tools/VerifyMsrE2.efi` 或 `ControlMsrE2.efi` 确认 MSR 0xE2 已解锁

**演示视频**：为防止网络视频下架，已将视频备份至仓库 [`解锁CFG_Lock.mp4`](解锁CFG_Lock.mp4) ｜ 网络版：[bilibili BV1LV4y1N7jF](https://www.bilibili.com/video/BV1LV4y1N7jF)

**CFG Lock 偏移对照**（从官方 BIOS CAP 逆向 IFR 核实）：

| BIOS 版本 | 变量 | GUID | 偏移 | 类型与改法 |
| --- | --- | --- | --- | --- |
| **4003（官方最新版，2026-05）** | `CpuSetup` | `{B08F97FF-E6E8-4193-A997-5E9E9B0ADB32}` | **`0x44`** | One Of 开关：`Enabled=01`（默认即锁定）→ 改 `Disabled=00` |
| 2014（本机出厂实测） | `CpuSetup` | 同上 | **`0x44`** | 同上 |

> ⚠️ **勿改 `0xCB`**：那是 `EC Guard Band Value`（EC 散热参数，1~20 数值），改它既解不了锁，还会破坏 EC 参数。
> ⚠️ 2014 与 4003 偏移**一致**（均 `CpuSetup+0x44`），但其它版本/型号不保证——注意它不在早期教程常见的 `Setup` 变量里，换版本建议重新核实；**每次刷写 BIOS 后 CFG Lock 会复位**，需重新解锁。

> 提示：RU 5.42.0435 为 Beta 版，若无法启动（如经 Ventoy 引导闪退），可先进 UEFI Shell 再运行，或改用稳定版 [5.34.0426](https://github.com/JamesAmiTw/ru-uefi)（密码 `cc92d99a-ab87-43c3-99df-a5957ea53be9`）。

## 注意事项与已知问题

- **SMBIOS 必须更换**：请勿直接使用仓库内的序列号 / MLB / UUID，使用自己的生成值，否则影响 iMessage / FaceTime。
- **CFG Lock 每次刷新 BIOS 后需重新解锁**（BIOS 更新会重置该变量）。
- Kexts 目录中的 WhateverGreen / VoodooHDA / CodecCommander / USBInjectAll / BrcmBluetoothInjectorLegacy 未挂载，属备用（VoodooHDA 与 AppleALC、USBInjectAll 与 USBToolBox 功能重叠，勿同时启用）。PNLF 背光表需要 WhateverGreen 才有意义。
- ACPI 表里被禁用的 5 张各有原因（见 ACPI 表格"状态"列），不要盲目重新启用——ARTC/HPET 需配套 rename 补丁才能安全生效。
- 启动菜单字体不支持 TTF：`Resources/Font/LXGWWenKaiMono-Regular.ttf` 仅是烘焙源文件，实际生效的是 `Font_1x/2x.bin+png`；更换字体后须重新烘焙（见「启动菜单字体」）。
- `oldConfig.plist` 为历史配置备份，勿作为引导配置使用。
- 本分支为 **macOS 15 (Sequoia)** 配置；macOS 13 (Ventura) 配置见 [v1.0.0](https://github.com/seaurching/ASUS-PRIME-Z690-P/releases/tag/v1.0.0)。

## 免责声明

- 本 EFI 按「原样」提供，使用 RU.efi 修改 UEFI 变量、刷写 BIOS 等操作存在风险，操作前请备份 BIOS 与重要数据，一切后果自负。
- 本仓库仅供学习与研究交流，请勿用于商业用途。

## 致谢

- [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) / [Lilu](https://github.com/acidanthera/Lilu) / [AppleALC](https://github.com/acidanthera/AppleALC) / [VirtualSMC](https://github.com/acidanthera/VirtualSMC) 等 — [acidanthera](https://github.com/acidanthera)
- [Dortania OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/)
- [RU.efi](https://github.com/JamesAmiTw/ru-uefi) — James Wang（AMI）
- [USBToolBox](https://github.com/USBToolBox) ｜ [CpuTopologyRebuild](https://github.com/b00t0x/CpuTopologyRebuild) ｜ [RadeonSensor](https://github.com/aluveitie/RadeonSensor) ｜ [LucyRTL8125Ethernet](https://github.com/Mieze/LucyRTL8125Ethernet)
