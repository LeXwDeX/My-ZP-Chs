# ASSETS — 大文件资产说明

本仓库是**代码、文档、术语表、构建脚本和 registry** 的版本库；以下大型资产保留在工作区，不进入 Git：

| 路径 | 内容 | 大小量级 | 恢复方式 |
|---|---|---:|---|
| `mods/` | 5 个来源 MOD 安装副本 + `ServerCN` 原型（含字体）+ `ServerCN_MenuFont` 初级包（231 MiB）；**例外：`mods/ServerCN/.../ServerCN/Robust/*.lua` 用 `git add -f` 跟踪** | 约 2.2 GB | 从服务端/Workshop 重新复制，见 `INVENTORY.md` |
| `sources/` | 5 个来源包的 `/Translate/CN/*.json`、CN 字体与 `sources/fonts/base/` 的 code 字体 | 约 250 MB | 从 `mods/` 对应目录提取，见 `INVENTORY.md` |
| `reports/` | 术语扫描、域分类、key 冲突报告 | 约 500 KB | 可由 `glossary/scan_terms.py`、`registry/classify_files.py` 重生成 |

## 约束

- 不要为了“让 Git 完整”而把 `mods/`、`sources/` 或字体强行加入普通 Git；如确需版本化，先评估 Git LFS/外部制品库。
- `mods/ServerCN` 是构建产物，不是源；源由 `sources/` + `glossary/` + `build/` 决定。
- 恢复大型资产后，先跑 `build/verify_servercn.py` 和 `registry/classify_files.py`，再继续修改术语。
- 本说明与 `AGENTS.md` 冲突时，以 `AGENTS.md` 为准。
