# DeathAdderV4ProFirmwareTools 炼狱蝰蛇 V4 Pro 固件解放工具箱
> DeathAdderV4ProFirmwareTools — Razer DeathAdder V4 Pro Firmware Unlock Toolkit

## 1. 仓库定位与硬件范围 / Overview & Hardware Scope

- **适用型号 / Supported Models**: Razer DeathAdder V4 Pro（炼狱蝰蛇 V4 Pro，USB 0x00BF / 无线 0x00BE） / Razer DeathAdder V4 Pro (USB 0x00BF / Wireless 0x00BE)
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

### 中文刷写与回滚步骤
1. 本仓库遵循零专有文件分发原则，**不在 Releases 分发预打包 EXE**。请先自备对应型号的雷蛇官方原版升级器，在本机运行 `stage10/dav4_dispatch/patch_dav4_updater.py`（或 `build_dav4_offline.py`）合成解锁包与官方回滚包，并核对 `packages-manifest.json` / `SHA256SUMS_PACKAGES.txt` 中的 SHA-256。
2. **关闭所有鼠标软件并有线直连**：刷写前请先完全退出 **Razer Synapse（雷云）**、**RazerConfig** 以及其他所有鼠标控制软件，避免占用 USB HID 通道；按更新器提示先关闭鼠标电源，再用随附 USB 线将鼠标直连电脑主板后置 USB 口（不要经过不稳定拓展坞）。
3. **只点右侧「鼠标」更新，严禁点左侧或接收器**：打开双设备更新器后，**只选择并点击右侧的鼠标本体进行更新，绝对不要点击左侧或无线接收器（Dongle）**（本项目补丁仅修改鼠标固件，接收器固件 100% 未动）；刷写过程中切勿拔线或断电。
4. **刷完直接关闭即可**：进度条走完 **1% → 100%** 并自动重启后，**无论界面显示「更新完成」还是重新退回「需要更新。」，都直接关闭更新器即可继续使用**（本型号为最小化改动未修改固件本体内上报的版本号，因此刷完重启后更新器退回「需要更新。」、**RazerConfig** 仍显示原厂版本号均属正常现象）。
5. **验证与使用**：打开配套轻量驱动 **RazerConfig**（https://github.com/qimosakuyu/RazerConfig），修改任意高级传感器项并点击「应用」，看到底部提示「已回读确认」即代表解锁固件已生效（切勿仅凭固件版本号判断是否刷成功）。
6. **一键回滚官方原厂**：任何时候想恢复原厂固件，关闭所有鼠标软件后运行配套的 `Rollback` / `StockRollback` 官方回滚包，同样只刷鼠标端，进度走到 100% 重启后关闭更新器即可 100% 还原官方代码段。

### English Flashing & Rollback Guide
1. Following our zero-vendor-binary policy, **no pre-built EXE is distributed in Releases**. Obtain the official Razer stock updater independently, run `stage10/dav4_dispatch/patch_dav4_updater.py` (or `build_dav4_offline.py`) locally to synthesize the unlock and rollback updaters, and verify SHA-256 checksums against `packages-manifest.json` / `SHA256SUMS_PACKAGES.txt`.
2. **Close all mouse software & connect wired directly**: Fully exit **Razer Synapse**, **RazerConfig**, and any other mouse utilities before flashing. Power the mouse off if prompted, then plug it directly into a motherboard rear USB port with the stock USB cable (avoid unstable USB hubs).
3. **Update the right-side Mouse tab ONLY — NEVER touch the left/Dongle side**: On dual-device updaters, **only select and update the mouse on the right; never click Update on the left/dongle side** (patches modify mouse firmware only; dongle firmware is 100% untouched). Never unplug during flashing.
4. **Close the updater once 100% finishes**: After progress runs **1% → 100%** and the mouse reboots, **close the updater regardless of whether it says "Update Complete" or loops back to "Update Required"** (For minimal-risk patching, this model intentionally leaves internal firmware version bytes untouched, so looping back to "Update Required" and showing the stock version in **RazerConfig** after reboot is normal.)
5. **Verify & configure**: Open **RazerConfig** (https://github.com/qimosakuyu/RazerConfig), apply an advanced sensor setting, and confirm readback verification succeeds (do not rely on the displayed firmware version alone).
6. **Stock Rollback**: To restore 100% unmodified official firmware at any time, close all mouse software, run the companion `Rollback` / `StockRollback` updater for the mouse only, and close the updater once 100% completes and the mouse reboots.

> **验证说明 / Verification Notice**: 所有构建、反汇编/模拟测试及校验均在离线环境完成；未标注实机验证的版本默认 `physical_confirmation: false`，刷机前请务必保留对应官方回滚包。 / All builds, emulation tests, and checksum audits are performed offline; unless explicitly stated otherwise, `physical_confirmation: false`—always keep the stock rollback package on hand.
