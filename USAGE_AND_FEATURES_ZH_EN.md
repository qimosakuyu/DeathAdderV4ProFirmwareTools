# DeathAdderV4ProFirmwareTools 炼狱蝰蛇 V4 Pro 固件解放工具箱
> DeathAdderV4ProFirmwareTools — Razer DeathAdder V4 Pro Firmware Unlock Toolkit

## 1. 仓库定位与硬件范围 / Overview & Hardware Scope

- **适用型号 / Supported Models**: Razer DeathAdder V4 Pro（炼狱蝰蛇 V4 Pro，USB 0x00DC / 无线 0x00DD） / Razer DeathAdder V4 Pro (USB 0x00DC / Wireless 0x00DD)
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
2. 刷写前请关闭雷云（Razer Synapse）和所有鼠标控制软件，确保鼠标与接收器电量充足且直连主板 USB 口（不要经过不稳定拓展坞）。
3. 按刷写器提示分别完成接收器与鼠标本体的更新；刷写过程中切勿拔线或断电。
4. 刷完后配合配套轻量驱动（https://github.com/qimosakuyu/RazerConfig）即可调节所有解锁的底层寄存器功能。
5. **一键回滚官方原厂**：任何时候想恢复原厂固件，直接运行配套的 `Rollback` / `StockRollback` 官方回滚包即可 100% 还原官方代码段。

### English Flashing & Rollback Guide
1. Following our zero-vendor-binary policy, **no pre-built EXE is distributed in Releases**. Obtain the official Razer stock updater independently, run `stage10/dav4_dispatch/patch_dav4_updater.py` (or `build_dav4_offline.py`) locally to synthesize the unlock and rollback updaters, and verify SHA-256 checksums against `packages-manifest.json` / `SHA256SUMS_PACKAGES.txt`.
2. Close Razer Synapse and any mouse utilities before flashing. Plug the mouse/dongle directly into a motherboard USB port with sufficient battery charge.
3. Follow the on-screen updater prompts for dongle and mouse. Never unplug during flashing.
4. Pair with the companion lightweight driver (https://github.com/qimosakuyu/RazerConfig) to configure unlocked sensor features.
5. **Stock Rollback**: Run the companion `Rollback` / `StockRollback` updater at any time to restore 100% unmodified official firmware.

> **验证说明 / Verification Notice**: 所有构建、反汇编/模拟测试及校验均在离线环境完成；未标注实机验证的版本默认 `physical_confirmation: false`，刷机前请务必保留对应官方回滚包。 / All builds, emulation tests, and checksum audits are performed offline; unless explicitly stated otherwise, `physical_confirmation: false`—always keep the stock rollback package on hand.
