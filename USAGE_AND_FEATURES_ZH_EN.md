# DeathAdderV4ProFirmwareTools 炼狱蝰蛇 V4 Pro 固件解放工具箱
> DeathAdderV4ProFirmwareTools — Razer DeathAdder V4 Pro Firmware Unlock Toolkit

## 1. 仓库定位与硬件范围 / Overview & Hardware Scope

- **适用型号 / Supported Models**: Razer DeathAdder V4 Pro（炼狱蝰蛇 V4 Pro，USB 0x00DC / 无线 0x00DD） / Razer DeathAdder V4 Pro (USB 0x00DC / Wireless 0x00DD)
- **光学传感器 / Optical Sensor**: Focus Pro 45K Gen-2 (PAW3950)
- **官方基线固件 / Stock Base Firmware**: Official Stock Updater
- **配套仓库 / Companion Repo**: https://github.com/qimosakuyu/RazerConfig
- **开源协议 / License**: 自定义非商用与实质二次开发协议（可自用/改 UI/优化底层，严禁商用与原样搬运换皮，详见 LICENSE） / Non-Commercial & Substantive Derivative License (see LICENSE)

## 2. 功能详解（开/关对比 + 专业术语 + 大白话 + English）

### 2.1 本仓库实际固件能力（炼狱蝰蛇 V4 Pro · 00BF/00BE · nRF54H20 SUIT）

- **实际能力**: 基于 SUIT #radio 的双 DPI / 阈值离线补丁与完整性校验（暂不含 0B:86 livehook 或硬件帧同步）。
- **配套驱动**: RazerConfig v1.0.7+（基础回报率/DPI 配置，PID 00BE 有线 / 00BF 无线）。
- **English**: Offline SUIT #radio threshold patch & integrity verifier for PID 00BF/00BE (no 0B:86 livehook or hardware Frame Sync). Pair with RazerConfig v1.0.7+.

### 2.2 SUIT #radio 离线双 DPI 与阈值补丁 / Offline SUIT #radio Dual-DPI & Threshold Patch

- **开了有什么用（ON）**: 在本仓离线生成并校验 DeathAdder V4 Pro（`00BF/00BE`）的 SUIT `#radio` 补丁包与原版回滚包，验证双 DPI / 阈值段完整性与哈希一致性（当前版本尚未包含 `0B:86` 实时 SPI 读写或硬件帧同步）。
- **关了有什么用（OFF）**: 使用原版回滚包：完整还原官方出厂固件镜像与默认传感器曲线，保持官方无线续航与出厂行为。
- **专业术语说明**: 针对 DeathAdder V4 Pro 无线/有线套件（`00BF/00BE`）执行离线 SUIT `#radio` 二进制精确替换（`count == 1` 单点校验）与 SHA-256 闭环核验；传感器高级实时寄存器读写需待后续独立逆向与离线仿真完成后才评估引入。
- **大白话说明**: 这个仓库目前是蝰蛇 V4 Pro 的离线补丁与原版回滚校验工具，只动验证过的阈值段，还没做实时 SPI 改寄存器或硬件帧同步，日常基础设置直接用 `RazerConfig` 即可。
- **English Guide**: **Offline Patch & Verifier:** Performs single-match (`count == 1`) offline SUIT `#radio` threshold patching and SHA-256 verification for DeathAdder V4 Pro (`00BF/00BE`), alongside a stock rollback builder. Live `0B:86` SPI tuning and hardware Frame Sync are not included in this release.

### 2.3 硬件移动同步 / Motion Sync (USB/RF Sync)

- **开了有什么用（ON）**: 开启 Motion Sync：传感器每次采样都对齐 USB/无线轮询节拍，微调和慢速跟枪的轨迹极其平滑均匀，消除采样与回报错位带来的微抖。
- **关了有什么用（OFF）**: 关闭 Motion Sync：传感器按自身自由频率出数，主机来查就直接拿最新值，理论极限延迟可少约半个轮询周期（8000Hz 下仅约 0.06ms，1000Hz 下约 0.5ms）。
- **专业术语说明**: 将光学传感器 SPI 帧采样周期与 USB SOF / 2.4GHz 射频发包时钟锁相，消除采样时钟与轮询时钟不同步导致的拍频抖动（Polling Interval Jitter），代价是引入不超过半个轮询周期的确定性相位等待延迟。
- **大白话说明**: 开了以后传感器踩着电脑节奏交作业，跟枪丝滑不抖；关了就是不等节拍直接抢跑，极客测试延迟略低一点点，但在 2K/4K/8K 回报率下这个延迟差几乎感觉不到，追求稳健跟枪建议开。
- **English Guide**: **ON:** Phase-locks sensor SPI sampling to USB/RF polling intervals, eliminating beat-frequency jitter for ultra-smooth tracking. **OFF:** Runs unsynchronized for ~0.5 poll period lower theoretical latency (0.5ms @ 1kHz, 0.06ms @ 8kHz) with slightly less uniform intervals.

### 2.4 禁用传感器休眠 / Disable Sensor Rest Mode

- **开了有什么用（ON）**: 开启禁用休眠：传感器永不进入 Rest1/Rest2/Rest3 低功耗降频态，架枪几秒不动再瞬间拉枪零唤醒延迟。
- **关了有什么用（OFF）**: 关闭禁用休眠（原厂默认）：鼠标静止片刻后自动降频休眠，大幅延长无线续航，轻微移动即可唤醒。
- **专业术语说明**: 置位光学传感器休眠禁止标志位（PAW3950 寄存器 0:0x40 bit7 对应 Run/Rest 休眠控制位），阻止内部状态机从 Run 态切入低帧率 Rest 态，彻底消除静止架点后的首帧唤醒延迟。
- **大白话说明**: 打狙架点不动时，原厂鼠标过一会儿会让传感器打个盹，突然出人拉枪那一下会慢半拍。开了禁用休眠就是让传感器一直瞪大眼睛不睡觉，架枪秒拉最跟手；代价是无线掉电会明显变快。
- **English Guide**: **ON:** Forces the sensor to stay in active Run mode (PAW3950 reg 0:0x40 bit7), eliminating wake-up lag after holding an angle stationary. **OFF (Stock):** Allows automatic Rest1/2/3 sleep states for much longer wireless battery life.

### 2.5 直线修正 / Angle Snapping

- **开了有什么用（ON）**: 开启直线修正：传感器内部算法会把接近水平或垂直的轻微手抖拉直，画直线、拉横向爆头线更稳。
- **关了有什么用（OFF）**: 关闭直线修正（FPS 推荐）：100% 输出真实手部微调轨迹，斜向微调和精细跟枪完全不被算法干预。
- **专业术语说明**: 使能光学传感器内部直线预测滤波器（PAW3950 寄存器 0:0x56 写入 0x0D，关闭为 0x00），对低幅值正交轴分量施加抑制阈值以拟合水平/垂直直线。
- **大白话说明**: 开了以后系统会帮你把歪一点的横线/竖线强行掰直，适合绘图或只拉纯水平线；但打 FPS 精细跟枪和斜着拉枪时会感觉被吸附发黏，竞技玩家默认关掉。
- **English Guide**: **ON:** Enables on-sensor straight-line prediction (PAW3950 reg 0:0x56 = 0x0D) to smooth out minor vertical/horizontal wobble. **OFF (Recommended for FPS):** Raw unmodified 1:1 tracking with zero line magnetism.

### 2.6 波纹控制 / Ripple Control

- **开了有什么用（ON）**: 开启波纹控制：对超高 DPI（如 6400+）下的高频光学噪点做平滑滤波，减少光标微小锯齿抖动。
- **关了有什么用（OFF）**: 关闭波纹控制（低中 DPI 推荐）：零滤波延迟，传感器原始位移直接输出，微调最干脆。
- **专业术语说明**: 启用传感器内部高 CPI 平滑滤波器以抑制超高分辨率下的抖动纹波，但会引入少量多帧均值平滑滞后。
- **大白话说明**: 只有你用超高 DPI 光标自己发颤时才需要开；平时用 400/800/1600/3200 DPI 的玩家务必关掉，关了才是最纯粹无延迟的原始手感。
- **English Guide**: **ON:** Smooths high-frequency jitter at very high DPIs (6400+), adding slight smoothing latency. **OFF (Recommended for 400–3200 DPI):** Zero smoothing, raw immediate sensor output.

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
