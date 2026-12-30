# DeathAdderV4Pro · 2026-12-30 离线批次 / Offline inventory

未做真机验证。以下仅核对本批本地文件，不代表所有历史版本或其他构建环境。非官方项目，不提供厂商固件下载。

| 文件 / File | Bytes | SHA-256 | 证据 / Evidence |
|---|---:|---|---|
| `DeathAdderV4Pro_00BF00BE_Rollback_v1.21.00.exe` | 6022518 | `06553ea9f07de91912e1596af8bc2fbea8d254b5d360a912d9ab30f8e2d06bf2` | reference-match |
| `DeathAdderV4Pro_00BF00BE_Unlock_v1.99.00.exe` | 6016731 | `2403025a6e210b6c3e685fc1c2e7a02251b664202a1cf201ef1d4fed79474c46` | reference-match |

仅校验同名、同批次文件。PowerShell：`Get-FileHash -Algorithm SHA256 -LiteralPath 文件路径`。校验失败请停止使用。

**reference-match**：对应仓库既有 SHA-256，未在本轮重新构建。 / Matched the existing reference, not rebuilt in this round.

只采用 12 月 20 日与 22 日一致的历史参考。QQ 版和 27 日旧合集中的同名文件与用途记录冲突，不得按文件名替代。

[本批清单](SHA256SUMS_OFFLINE.txt) · [机器可读记录](offline-bundle.json) · [仓库说明](README.md)
