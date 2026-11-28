# INVENTORY.md — ServerCN 汉化包与文件盘点

盘点日期：2026-11-28。方法：只读遍历 `sources/`、`mods/`、`build/`、`glossary/`、`reports/`；不运行构建，不访问服务器。

统计口径：

- “CN JSON”指路径中包含 `/Translate/CN/` 且扩展名为 `.json` 的文件。
- “key 数”是文件内顶层 JSON 键数量；同一 key 出现在多个来源时分别计数。
- 体积优先给精确字节数；目录总大小用 `du -sh` 的四舍五入值。
- 未在包内找到的 ID 一律写“未记录”，不补猜。

## 1. 五个来源包

| 优先级 | 包名 | Mod ID | Workshop ID | 源路径 | 安装路径 | 用途 | 参与构建 | CN JSON | key 数 | CN JSON 体积 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1（最低） | CatLangFor42 | `CatLangFor42` | 未记录 | `sources/CatLangFor42/Translate/CN/` | `mods/MinidoracatLangFor42/42/` | 基础游戏主翻译 | 是（文本层 1） | 41 | 50,979 | 3,696,620 B（3.53 MiB） |
| 2 | B42Trans_CN | `B42Trans_CN` | 未记录 | `sources/B42Trans_CN/Translate/CN/` | `mods/B42Trans_CN_As1/42.0/` | 基础游戏兜底；只补缺失 key | 是（文本层 2，只补缺） | 43 | 48,052 | 3,581,201 B（3.42 MiB） |
| 3 | CatModLangFor42 | `CatModLangFor42` | 未记录 | `sources/CatModLangFor42/Translate/CN/` | `mods/MinidoracatModLangFor42/42/` | 其他 MOD 的翻译 | 是（文本层 3） | 194 | 347,866 | 27,895,743 B（26.60 MiB） |
| 4 | CodexPatches | 52 个子包，ID 见 1.3 | 本地补丁集合，无单一 Workshop ID | `sources/CodexPatches/mods/*/` | `mods/CodexPatches/mods/*/` | 定向兼容/文本补丁 | 是（文本层 4） | 58 | 1,282 | 110,114 B（107.5 KiB） |
| 5（最高） | UnifiedCarts-CN | `UnifiedCarts-CN` | 原模组 `3841311674`；汉化包自身未记录 | `sources/UnifiedCarts-CN/mods/UnifiedCarts-CN/42/` | `mods/UnifiedCarts-CN/mods/UnifiedCarts-CN/42/` | 购物车/推车定向汉化 | 是（文本层 5） | 8 | 637 | 68,368 B（66.8 KiB） |
| 合计 |  |  |  |  |  |  | **5 层** | **344** | **448,816** | **35,352,046 B（33.71 MiB）** |

说明：

- UnifiedCarts-CN 的 `mod.info` 描述写的是“需先订阅原模组（工坊 ID 3841311674）”，该 ID 是**原模组**的 ID，不是这个汉化包自身的 Workshop ID。
- 所有来源包内都没有 `workshop.txt`；除上述 ID 外，其余 Workshop ID 需要从 Steam 订阅记录人工补齐。
- `sources/` 与 `mods/` 中对应包的 CN JSON 文件名集合一致；`mods/` 是安装副本，构建只读 `sources/`。

### 1.1 各来源解析难度

| 包名 | 严格 JSON | 尾逗号容错 | 正则兜底 | 备注 |
|---|---:|---:|---:|---|
| CatLangFor42 | 41 | 0 | 0 | 全部严格合法 |
| B42Trans_CN | 25 | 18 | 0 | 18 个文件含尾逗号；另有 CJK 字符间空格 |
| CatModLangFor42 | 194 | 0 | 0 | 含 78 个元数据/注释 key |
| CodexPatches | 58 | 0 | 0 | 全部严格合法 |
| UnifiedCarts-CN | 8 | 0 | 0 | 全部严格合法 |

元数据/注释 key 统计：`$schema` 5 个、`___note_to_translators` 1 个、`_AM_*_comment_N` 等 72 个，共 78 个，全部来自 CatModLangFor42。这些 key 不应进入输出。

### 1.2 已安装副本（运行时）

| 目录 | 文件数 | 目录总大小 | CN JSON | 说明 |
|---|---:|---:|---:|---|
| `mods/MinidoracatLangFor42` | 1,086 | 942 MB | 41 | 含大量字体/贴图；只有 CN JSON 参与合并 |
| `mods/MinidoracatModLangFor42` | 411 | 60 MB | 194 | 同上 |
| `mods/B42Trans_CN_As1` | 504 | 767 MB | 43 | 版本目录为 `42.0`；源包为扁平 `Translate/CN` |
| `mods/CodexPatches` | 328 | 3.5 MB | 58 | 52 个子 MOD |
| `mods/UnifiedCarts-CN` | 10 | 432 KB | 8 | 单包 |
| `mods/ServerCN` | 521 | 243 MB | 209 | 原型输出，含字体；见第 3 节 |

### 1.3 CodexPatches 子包（含 CN JSON 的 30 个）

| 子包目录 | Mod ID | CN JSON 数 |
|---|---|---:|
| `AmmoBox_CN_4221_LocalFix` | `Codex_AmmoBox_CN_TextFix_4221` | 1 |
| `ChineseCrop_Tooltip_4221_LocalFix` | `Codex_ChineseCrop_Tooltip_4221` | 1 |
| `CodexCharacterMenuTweaks_4221` | `CodexCharacterMenuTweaks_4221` | 1 |
| `CodexNarcotics_CN_4221` | `CodexNarcotics_CN_4221` | 9 |
| `Codex_NarcoticsStatus_4221` | `Codex_NarcoticsStatus_4221` | 1 |
| `CodexXFACTION_CN_4221` | `CodexXFACTION_CN_4221` | 2 |
| `DAMN_VanillaTires_4221_LocalCompat` | `Codex_DAMN_VanillaTires_4221` | 1 |
| `SuQingBoatCraftFromFloor_4221` | `SuQingBoatCraftFromFloor_4221` | 1 |
| `SuQingBoatRVRoomGuard_4221` | `SuQingBoatRVRoomGuard_4221` | 1 |
| `SuQingChumMassProduction` | `SuQingChumMassProduction` | 3 |
| `SuQingKnoxwaveAudioFix_4222` | `SuQingKnoxwaveAudioFix_4222` | 2 |
| `SuQingLeatherRackSpeed_4222` | `SuQingLeatherRackSpeed_4222` | 1 |
| `SuQingLiveWireISACompat_4221` | `SuQingLiveWireISACompat_4221` | 2 |
| `SuQingLiveWireLongCable` | `SuQingLiveWireLongCable` | 2 |
| `SuQingLiveWireWaterBridge` | `SuQingLiveWireWaterBridge` | 1 |
| `SuQingLuckyStrikeMenuFix_4221` | `SuQingLuckyStrikeMenuFix_4221` | 1 |
| `SuQingMeleeUpgrade_4222` | `SuQingMeleeUpgrade_4222` | 1 |
| `SuQingMeleeWeaponWipe_4222` | `SuQingMeleeWeaponWipe_4222` | 1 |
| `SuQingMethadoneReset_4221` | `SuQingMethadoneReset_4221` | 1 |
| `SuQingMFSAmmo38NamesCN_4222` | `SuQingMFSAmmo38NamesCN_4222` | 1 |
| `SuQingMFSAmmoWeight_4222` | `SuQingMFSAmmoWeight_4222` | 1 |
| `SuQingMFSFirearmUpgrade_4221` | `SuQingMFSFirearmUpgrade_4221` | 4 |
| `SuQingMustangProtectionRepair` | `SuQingMustangProtectionRepair` | 1 |
| `SuQingPortableVirusDetector_4222` | `SuQingPortableVirusDetector_4222` | 1 |
| `SuQingProjectIronCN_4221` | `SuQingProjectIronCN_4221` | 10 |
| `SuQingProteinTrainingBoost` | `SuQingProteinTrainingBoost` | 1 |
| `SuQingVanillaPryUpgrade` | `SuQingVanillaPryUpgrade` | 2 |
| `SuQingViewpointAimEnhancement_4222` | `SuQingViewpointAimEnhancement_4222` | 1 |
| `SuQingViewpointSimulation_4222` | `SuQingViewpointSimulation_4222` | 2 |
| `TheyKnew_CN_TextFix_4221` | `Codex_TheyKnew_CN_TextFix_4221` | 1 |

其余 22 个 Codex 子包没有 `/Translate/CN/*.json`，不参与文本合并；它们仍可能提供 Lua/兼容功能，但 ServerCN 不负责这些功能。

## 2. 字体盘点

| 项 | 值 |
|---|---|
| 源目录 | `sources/fonts/` |
| 输出目录 | `mods/ServerCN/42/media/fonts/CN/` |
| 文件数 | 310 |
| 总字节 | 220,823,362 B |
| 总大小 | 210.59 MiB（`du` 显示 212 MB） |
| 配置 | `fonts.txt` |
| 缩放档 | `1x/` 44 文件、`2x/` 59、`3x/` 77、`4x/` 98；根目录 32 个文件 |
| 字体族 | `zomboidSmallCatLang`、`zomboidMediumCatLang`、`zomboidLargeCatLang`；每档含 `.fnt` 与 PNG 图集 |
| 来源一致性 | `sources/fonts/` 与 `mods/ServerCN/42/media/fonts/CN/` 文件数、总字节一致 |

`fonts.txt` 引用但 CN 目录中不存在的文件：

- `mainfont.fnt`、`mainfont_0.png`
- `mainfont2.fnt`、`mainfont2_0.png`
- `zomboidCode.fnt`、`zomboidCode_0.png`

这 6 个引用需要在客户端试运行前确认由基础游戏提供，或补齐。未确认前不能声称字体完全自包含。

## 3. ServerCN 原型产物

| 项 | 值 |
|---|---|
| MOD 根 | `mods/ServerCN/` |
| Mod ID | `ServerCN` |
| 名称 | `ServerCN 简体中文合并` |
| 版本 | `1.0.0` |
| 文本目录 | `mods/ServerCN/42/media/lua/shared/Translate/CN/` |
| JSON 文件数 | 209 |
| 总 key 数 | 400,396 |
| JSON 总字节 | 31,620,701 B |
| JSON 总大小 | 30.16 MiB |
| 字体文件数 | 310 |
| 字体总字节 | 220,823,362 B |
| 总文件数 | 521（209 JSON + 310 字体 + `README.md` + `mod.info`） |
| 目录总大小 | 约 243 MiB |

### 3.1 输出 key 数最多的分类

| 文件 | key 数 | 大小 |
|---|---:|---:|
| `IG_UI.json` | 99,485 | 7.71 MiB |
| `ItemName.json` | 85,123 | 5.12 MiB |
| `UI.json` | 74,733 | 5.82 MiB |
| `Sandbox.json` | 47,501 | 4.92 MiB |
| `Recipes.json` | 20,682 | 1.11 MiB |
| `Tooltip.json` | 17,396 | 1.53 MiB |
| `RadioData.json` | 14,841 | 1.25 MiB |
| `ContextMenu.json` | 11,010 | 0.63 MiB |
| `Recorded_Media.json` | 7,667 | 0.66 MiB |
| `SurvivorNames.json` | 6,015 | 0.23 MiB |

完整 209 个文件不再逐一列出；以目录实际内容为准。

### 3.2 原型抽样

| 文件 | key | 当前值 |
|---|---|---|
| `ItemName.json` | `Base.GlassChampagne` | `香槟杯` |
| `UI.json` | `HighlightStreet` | `高亮街道` |
| `IG_UI.json` | `Amperage_BaseAlwaysOn` | `基础负载 (始终开启)` |
| `Recipes.json` | `.45` | `制作 .45 弹匣` |
| `Sandbox.json` | `AdultAnimationPlayback` | `成人动画播放` |
| `Moodles.json` | `Moodles_Unhappy_lvl1` | `有点不开心` |

`Moodles_Unhappy_lvl1` 当前是“有点不开心”，而概念表草案首选词是“忧郁”，说明术语表**尚未应用**。

## 4. 术语表与报告现状

### 4.1 `glossary/`

| 文件 | 行数/条目 | 状态 |
|---|---:|---|
| `concepts.csv` | 8 个概念 | 全部 `draft` |
| `concepts.draft.csv` | 10 个概念 | 早期草案，未合并 |
| `variants.csv` | 4 条变体 | `zombie/丧尸`、`unhappy/抑郁`、`depression/忧郁`、`trait/特性` |
| `overrides.csv` | 0 条 | 只有表头 |
| `locked.csv` | 不存在 | 专名/锁定表尚未建立 |
| `scan_terms.py` | 1 个脚本 | 概念规则硬编码；输出路径指向不存在的根目录 `ServerCN` |

`concepts.csv` 当前 8 条：

| concept_id | english | preferred_zh | status |
|---|---|---|---|
| `zombie` | Zombie | 僵尸 | draft |
| `unhappy` | Unhappy / Unhappiness | 忧郁 | draft |
| `depression` | Depression | 抑郁 | draft |
| `trait` | Trait | 特质 | draft |
| `skill` | Skill | 技能 | draft |
| `infection` | Infection | 感染 | draft |
| `bandage` | Bandage | 绷带 | draft |
| `antibiotics` | Antibiotics | 抗生素 | draft |

### 4.2 `reports/`

| 文件 | 大小 | 内容 | 注意 |
|---|---:|---|---|
| `term_scan.csv` | 101,018 B | 570 行变体命中；主要是 `zombie/丧尸` 366 处、`trait/特性` 190 处、`unhappy/抑郁` 1 处 | 由硬编码规则生成，未读取 `concepts.csv` |
| `key_conflicts.csv` | 392,430 B | 同一文件名+key 在不同来源中译法不同的样本 | 脚本只保留前 2,000 条；不能当作全量冲突数 |

这两个报告是当前工作副本中的历史产物。由于 `scan_terms.py` 的 `OUT=<根>/ServerCN` 不存在，直接重跑会把 `term_scan.csv` 覆盖为空，并重新生成 `key_conflicts.csv`；运行前必须备份并修正路径。

## 5. 工具链现状

| 脚本 | 预期输入 | 预期输出 | 实际路径问题 |
|---|---|---|---|
| `build/build_servercn.py` | `sources/` | `mods/ServerCN/.../Translate/CN/*.json` | `ROOT` 取到 `build/`，实际读 `build/sources`、写 `build/ServerCN` |
| `build/verify_servercn.py` | `mods/ServerCN/...` | PASS/FAIL | `MOD=build/ServerCN`，检查错误路径 |
| `glossary/scan_terms.py` | `mods/ServerCN/...` | `reports/*.csv` | `OUT=<根>/ServerCN`，该目录不存在 |

结论：当前 `mods/ServerCN` 是已有原型，**不是当前脚本可复现的构建结果**。在修复路径前，不应把任何构建/校验/扫描结果当作有效证据。

## 6. 未记录/缺失项

1. CatLangFor42、B42Trans_CN、CatModLangFor42 的 Workshop ID 未记录。
2. CodexPatches 是 52 个本地子 MOD 的集合，没有单一 Workshop ID。
3. 没有 `workshop.txt`。
4. 没有 `glossary/locked.csv`。
5. `overrides.csv` 为空。
6. 8 个概念全部未批准。
7. 字体 `fonts.txt` 有 6 个引用文件不在 CN 目录中。
8. `mods/ServerCN/README.md` 声称“text-only、不含字体”，与实际 310 个字体文件矛盾。
9. Git 已初始化（`main`，初始提交 `bda69d1`）；`mods/`、`sources/` 等大型资产不入 Git；详见 `ASSETS.md`。
10. 服务器未启用 ServerCN，未重启；本项目未对服务器做任何变更。
