# DeathAdderV4ProFirmwareTools 炼狱蝰蛇 V4 Pro 固件解放工具箱

> **2026-12-30 · 离线校验 / Offline only** · [本批文件与验证范围](OFFLINE.md) · [SHA-256](SHA256SUMS_OFFLINE.txt) · [JSON](offline-bundle.json)
> 未做真机刷写、掉电或恢复验收。仓库不分发厂商二进制。 / No device or recovery test; no vendor binaries.

> DeathAdderV4ProFirmwareTools — Razer DeathAdder V4 Pro Firmware Unlock Toolkit

## 1. 仓库定位与硬件范围 / Overview & Hardware Scope

- **适用型号 / Supported Models**: Razer DeathAdder V4 Pro（炼狱蝰蛇 V4 Pro，USB 0x00BE / 无线 0x00BF） / Razer DeathAdder V4 Pro (USB 0x00BE / Wireless 0x00BF)
- **光学传感器 / Optical Sensor**: Focus Pro 45K Gen-2 (PAW3950)
- **官方基线固件 / Stock Base Firmware**: Official Stock Updater
- **配套仓库 / Companion Repo**: https://github.com/qimosakuyu/RazerConfig
- **开源协议 / License**: 自定义非商用与实质二次开发协议（可自用/改 UI/优化底层，严禁商用与原样搬运换皮，详见 LICENSE） / Non-Commercial & Substantive Derivative License (see LICENSE)

## 2. 功能详解（当前能力边界 + 专业术语 + 大白话 / Detailed Capabilities & Scope）

### 2.1 本仓库实际固件能力（炼狱蝰蛇 V4 Pro · 00BE 有线 / 00BF 无线 · nRF54H20 SUIT）
- **实际能力**: 基于 SUIT `#radio` 镜像的离线双 DPI / 阈值补丁（`audit` / `threshold` / `rollback` 模式）与严格完整性校验（单命中 `count == 1`、包内字节边界与哈希校验）。
- **明确边界（重要）**: 当前版本**不包含 `0B:86` 实时 SPI 寄存器通道**，也**不包含硬件帧同步（Frame Sync）**。因此，PAW3950 的实时 SPI 调参项（如 20,000 FPS 切档、落地响应、静止死区、高 DPI 4 档平滑、直线修正、禁用休眠）**目前不能通过本仓库固件解锁**。
- **日常基础设置怎么调**: 回报率（125–8000 Hz）、DPI 档位、抬鼠高度（LOD）、角度校准、无线休眠与低电量提醒等原厂协议功能，无需刷机，直接搭配 [RazerConfig](https://github.com/qimosakuyu/RazerConfig) 即可在原厂固件上开箱调节。
- **大白话解释**: 这个仓库目前是给炼狱蝰蛇 V4 Pro 做离线 SUIT 阈值补丁、只读审计和原厂回滚包合成的工具，还没上实时 SPI 钩子或帧同步。如果只是日常调 8K 回报率、DPI 和 LOD，直接用 RazerConfig 就够了，不需要刷这个实验补丁。
- **English**: Offline SUIT `#radio` threshold patcher (`audit` / `threshold` / `rollback`) and integrity verifier for DeathAdder V4 Pro (`00BE` USB / `00BF` Wireless). **Does NOT currently include a `0B:86` live SPI bridge or hardware Frame Sync.** Standard settings (DPI, 8K polling, LOD, rotation, sleep) work out of the box on stock firmware with RazerConfig.

## 3. 使用说明与安全回滚 / Usage & Safe Rollback Guide

### 中文离线研究与使用步骤
1. **仓库构建范围说明**：本仓库遵循零专有文件分发原则，**不在 Releases 分发预打包 EXE**，且当前公开脚本仅支持**离线生成与校验 `.suit2.bin` 固件镜像与 `.dfp` 差分补丁**（不提供直接合成可刷写更新器 EXE 的脚本；`packages-manifest.json` 中的历史 EXE 哈希仅作外部只读参考）。
2. **离线提取与审计**：自备官方原版 `DeathAdderV4Pro_00BF00BE_FirmwareUpdater_v1.21.00_r1.exe`，运行 `python stage10/dav4_dispatch/patch_dav4_updater.py --official <stock_updater.exe> audit` 对 `Suit2FWData` 做只读 SUIT 摘要链审计。
3. **生成/应用 `.suit2.bin` 与 `.dfp` 补丁**：使用 `python stage10/dav4_dispatch/patch_dav4_updater.py --official <stock_updater.exe> threshold` 生成离线阈值补丁镜像，或用 `make_dav4_patch.py` / `apply_dav4_patch.py` 生成与校验 `.dfp` 差分补丁（严格校验单命中与 `#top` / `#application` 未被篡改）。
4. **日常基础设置无需刷机**：本仓库目前不含 `0B:86` 实时 SPI 通道或硬件帧同步；日常调节 DPI、8K 回报率、LOD、角度校准和休眠，直接在原厂固件上使用 **RazerConfig**（https://github.com/qimosakuyu/RazerConfig）即可。
5. **官方原厂回滚**：任何时候如需恢复官方原厂状态，关闭所有鼠标软件后使用官方原版 `v1.21.00_r1` 升级器或 `python stage10/dav4_dispatch/patch_dav4_updater.py --official <stock_updater.exe> rollback` 输出的未改 `Suit2FWData` 镜像核对还原。

### English Offline Research & Usage Guide
1. **Repository build scope**: Following our zero-vendor-binary policy, **no pre-built EXE is distributed in Releases**, and the public scripts in this repo operate strictly on **offline `.suit2.bin` images and `.dfp` differential patches** (this repo does NOT synthesize flashable updater EXEs; legacy EXE hashes in `packages-manifest.json` are external reference records only).
2. **Offline audit**: Obtain the official `DeathAdderV4Pro_00BF00BE_FirmwareUpdater_v1.21.00_r1.exe` independently and run `python stage10/dav4_dispatch/patch_dav4_updater.py --official <stock.exe> audit` for read-only SUIT digest-chain verification.
3. **Generate & apply `.suit2.bin` / `.dfp` patches**: Run `python stage10/dav4_dispatch/patch_dav4_updater.py --official <stock.exe> threshold` or use `make_dav4_patch.py` / `apply_dav4_patch.py` to build and verify offline differential patches (enforcing single-hit matching and verifying `#top` / `#application` envelopes remain unchanged).
4. **No flashing required for standard settings**: This repo does NOT currently provide a `0B:86` live SPI bridge or hardware Frame Sync; use **RazerConfig** (https://github.com/qimosakuyu/RazerConfig) directly on stock firmware for DPI, 8K polling, LOD, rotation, and sleep.
5. **Stock rollback**: To verify or restore unmodified official firmware, close all mouse utilities and use the official `v1.21.00_r1` stock updater or `python stage10/dav4_dispatch/patch_dav4_updater.py --official <stock_updater.exe> rollback`.

> **验证说明 / Verification Notice**: 所有构建、反汇编/模拟测试及校验均在离线环境完成；未标注实机验证的版本默认 `physical_confirmation: false`，刷机前请务必保留对应官方回滚包。 / All builds, emulation tests, and checksum audits are performed offline; unless explicitly stated otherwise, `physical_confirmation: false`—always keep the stock rollback package on hand.
