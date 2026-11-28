# TASKS.md — ServerCN 分阶段任务

状态图例：`✅ 已完成`、`🟡 部分完成`、`⬜ 待开始`、`⛔ 阻塞`。

所有任务默认只读 `sources/`。任何写 `mods/`、`build/`、`glossary/`、`reports/` 的动作都需要在对应任务下获得明确批准。

## 阶段总览

| 阶段 | 目标 | 当前状态 |
|---|---|---|
| P0 来源盘点 | 冻结 5 个来源，确认路径、ID、数量、工具链 | 🟡 |
| P1 术语候选/冲突报告 | 生成可信的候选词和高频冲突清单 | 🟡 |
| P2 人工定表 | 确认首选词、变体、key 例外、专名 | ⬜ |
| P3 应用词表 | 让构建脚本真正读取并应用术语表 | ⬜ |
| P4 全量构建 | 生成可复现的 `mods/ServerCN` | ⛔ |
| P5 校验 | 结构、术语、占位符、字体、传统字全通过 | ⛔ |
| P6 客户端/服务端试运行 | 实机验证并准备回滚 | ⬜ |
| P7 收尾 | 文档、归档、清理临时产物 | ⬜ |
| P8 鲁棒性层 | 公共、抽象、独立的运行时基础 | 🟡 框架已建，待业务接入 |
| P9 初级菜单/字体 MOD | 静态菜单汉化 + 自包含字体，先验证再全量 | 🟡 已构建，待客户端验证 |

### P8-1 鲁棒性层框架

| 项 | 内容 |
|---|---|
| 输入 | `AGENTS.md` 第 15 节、来源 MOD 的鲁棒性模式 |
| 输出 | `mods/ServerCN/.../ServerCN/Robust/*.lua`、`tests/robustness_spec.lua`、`ROBUSTNESS.md` |
| 验收 | Lua 5.1 语法通过；91 项单测通过；无 `OnTick`/加载期日志；`verify_servercn.py` PASS |
| 状态 | ✅ 框架已完成；尚未接入具体业务 hook |

### P9-1 初级菜单/字体 MOD

| 项 | 内容 |
|---|---|
| 输入 | `AGENTS.md` 第 16 节、`sources/fonts/`、ServerCN 的 7 个菜单/UI JSON |
| 输出 | `mods/ServerCN_MenuFont/`、`build/build_menu_font.py`、`build/verify_menu_font.py` |
| 验收 | 321 个文件、231.42 MiB；310 个 CN 字体 + 2 个 code 字体；7 个 JSON；无 Lua；字体引用全解析；确定性 PASS |
| 状态 | 🟡 本地构建/校验通过；未做客户端实机验证，未部署服务器 |

---

## P0 来源盘点

### P0-1 冻结并登记 5 个来源

| 项 | 内容 |
|---|---|
| 输入 | `sources/CatLangFor42`、`sources/B42Trans_CN`、`sources/CatModLangFor42`、`sources/CodexPatches`、`sources/UnifiedCarts-CN` |
| 输出 | `INVENTORY.md` 中的来源表 |
| 验收 | 每个来源都有路径、Mod ID、CN JSON 数、key 数、体积、优先级；未记录的 Workshop ID 明确写“未记录” |
| 依赖 | 无 |
| 状态 | ✅ 已完成（本次盘点） |

### P0-2 统计源文件与 key

| 项 | 内容 |
|---|---|
| 输入 | 5 个来源的 `/Translate/CN/*.json` |
| 输出 | 每层文件数/key 数/字节数；总数 344 文件、448,816 key、35,352,046 字节 |
| 验收 | 统计脚本只读；数字可由 `INVENTORY.md` 复算；不把重复 key 当成独立翻译 |
| 依赖 | P0-1 |
| 状态 | ✅ 已完成 |

### P0-3 补齐 Workshop ID 与安装来源

| 项 | 内容 |
|---|---|
| 输入 | 各来源 `mod.info`、README、Steam 订阅记录（人工提供） |
| 输出 | `INVENTORY.md` 的 Workshop ID 列补全；记录原模组与汉化包的对应关系 |
| 验收 | 每个 ID 有来源；不得猜测；UnifiedCarts-CN 区分“原模组 ID 3841311674”和“汉化包自身 ID 未记录” |
| 依赖 | 人工提供订阅信息 |
| 状态 | 🟡 仅 UnifiedCarts-CN 原模组 ID 有记录，其余待补 |

### P0-4 审计构建/校验/扫描脚本路径

| 项 | 内容 |
|---|---|
| 输入 | `build/build_servercn.py`、`build/verify_servercn.py`、`glossary/scan_terms.py` |
| 输出 | 路径缺陷清单；建议统一根目录为项目根，输出指向 `mods/ServerCN` |
| 验收 | 三个脚本的 `ROOT`/`OUT`/`MOD` 常量与实际目录一致；试运行不写错位置 |
| 依赖 | P0-1 |
| 状态 | ✅ 已完成审计；修复未做（属 P4-1） |

### P0-5 建立可回滚基线

| 项 | 内容 |
|---|---|
| 输入 | 当前 `mods/ServerCN`、`glossary/`、`reports/` |
| 输出 | 项目外备份或校验和清单（至少记录文件数、总字节、关键文件 sha256） |
| 验收 | 不修改源目录；备份可恢复；记录备份路径 |
| 依赖 | 人工批准写项目外路径 |
| 状态 | ✅ 已完成：Git `main` 初始提交 `bda69d1`；`mods/`、`sources/` 大型资产由 `.gitignore` 排除，见 `ASSETS.md` |

---

## P1 术语候选与冲突报告

### P1-1 让术语扫描读取 CSV 而不是硬编码

| 项 | 内容 |
|---|---|
| 输入 | `glossary/concepts.csv`、`variants.csv`、`glossary/scan_terms.py` |
| 输出 | 扫描脚本从 CSV 读取概念/变体/作用域；不再内置 4 条固定规则 |
| 验收 | 改 CSV 后扫描结果随之变化；CSV 新增变体无需改 Python |
| 依赖 | P0-4 |
| 状态 | ⬜ 待开始（当前脚本硬编码 4 条规则） |

### P1-2 修正扫描输出路径并重生成报告

| 项 | 内容 |
|---|---|
| 输入 | `glossary/scan_terms.py`、`mods/ServerCN/.../Translate/CN` |
| 输出 | 新的 `reports/term_scan.csv`、`reports/key_conflicts.csv` |
| 验收 | 扫描确实读取 209 个输出 JSON；报告行数与脚本统计一致；运行前已备份旧报告 |
| 依赖 | P1-1、P0-5 |
| 状态 | ⛔ 当前脚本 `OUT=<根>/ServerCN` 不存在，直接运行会把 `term_scan.csv` 覆盖为空并重写 `key_conflicts.csv` |

### P1-3 按分类提取术语候选

| 项 | 内容 |
|---|---|
| 输入 | 合并后的文本、英文 key、MOD 英文名、物品 ID |
| 输出 | `reports/term-candidates.csv`（概念候选、频次、所在文件、上下文） |
| 验收 | 至少覆盖 Moodles、UI、IG_UI、ItemName、Tooltip、Recipes、Sandbox、Fluids、Vehicle/载具相关 key |
| 依赖 | P1-2 |
| 状态 | ⬜ 待开始 |

### P1-4 冲突分级

| 项 | 内容 |
|---|---|
| 输入 | `reports/key_conflicts.csv`、`reports/term_scan.csv` |
| 输出 | 分级清单：必须人工定夺 / 可按来源优先级自动解决 / 专名锁定 |
| 验收 | 每个高影响冲突有文件、key、各来源值、建议动作；不直接改文本 |
| 依赖 | P1-2 |
| 状态 | 🟡 已有 392 KB 冲突样本，未分级 |

### P1-5 输出高影响词短名单

| 项 | 内容 |
|---|---|
| 输入 | P1-3、P1-4 |
| 输出 | 第一批 30–50 个概念：情绪、医疗、UI、物品、制作、载具、供水 |
| 验收 | 每条有英文、候选中文、出现位置、与相邻概念的区别 |
| 依赖 | P1-3、P1-4 |
| 状态 | ⬜ 待开始 |

---

## P2 人工定表

### P2-1 确认第一批高影响概念

| 项 | 内容 |
|---|---|
| 输入 | P1-5 短名单、`GLOSSARY_PLAN.md` |
| 输出 | `glossary/concepts.csv` 中第一批 `status=approved` |
| 验收 | 每个概念只有一个 `preferred_zh`；`unhappy`/`depression`、`skill`/`trait`、`backpack`/`container` 明确分开；理由写入 `notes` |
| 依赖 | 人工确认 |
| 状态 | ⬜ 当前 8 条全部 `draft` |

### P2-2 建立锁定表

| 项 | 内容 |
|---|---|
| 输入 | 人名、地名、品牌、物品专名、不可译 UI 标记 |
| 输出 | `glossary/locked.csv`（`term,scope,reason`） |
| 验收 | 专名不被变体替换；每个锁定项有原因；与 `overrides.csv` 不冲突 |
| 依赖 | P2-1 |
| 状态 | ⬜ `locked.csv` 尚不存在 |

### P2-3 建立 key 级例外

| 项 | 内容 |
|---|---|
| 输入 | 冲突报告中无法用全局概念解释的 key |
| 输出 | `glossary/overrides.csv` 非空，至少覆盖已确认的特殊 key |
| 验收 | 每条有 `file`、`key`、`value`、`reason`；`value` 通过保护字符检查 |
| 依赖 | P2-1 |
| 状态 | ⬜ 当前只有表头 |

### P2-4 变体表定稿

| 项 | 内容 |
|---|---|
| 输入 | `reports/term_scan.csv`、人工判断 |
| 输出 | `glossary/variants.csv` 覆盖 `replace`/`forbid`/`allow`，作用域精确 |
| 验收 | 不再使用无边界的“全局把 X 换成 Y”；`抑郁`/`忧郁` 这类高风险词有明确 scope |
| 依赖 | P2-1、P2-2 |
| 状态 | 🟡 已有 4 条，未定稿 |

### P2-5 审核全部 draft 概念

| 项 | 内容 |
|---|---|
| 输入 | `glossary/concepts.csv`、`concepts.draft.csv` |
| 输出 | 所有保留概念均有明确状态；废弃概念有说明 |
| 验收 | 不残留“待审”但被构建使用的情况；`draft` 不会被应用 |
| 依赖 | P2-1 |
| 状态 | ⬜ 待开始 |

---

## P3 应用词表

### P3-1 构建脚本加载术语表

| 项 | 内容 |
|---|---|
| 输入 | `glossary/concepts.csv`、`variants.csv`、`overrides.csv`、`locked.csv` |
| 输出 | `build/build_servercn.py` 中的加载与校验逻辑 |
| 验收 | 只加载 `approved`/`locked`；CSV 缺列、重复 `concept_id`、空 `preferred_zh` 时构建失败 |
| 依赖 | P2-1、P2-3、P2-4 |
| 状态 | ⬜ 当前构建脚本完全不读术语表 |

### P3-2 实现保护与替换顺序

| 项 | 内容 |
|---|---|
| 输入 | 合并后的 value、locked、variants、overrides |
| 输出 | 保护 → 最长匹配替换 → key 覆盖 → 二次保护的流水线 |
| 验收 | 占位符/标签/颜色码/URL/数字/专名数量不变；替换日志可追溯 |
| 依赖 | P3-1 |
| 状态 | ⬜ 待开始 |

### P3-3 应用 override 与二次禁用检查

| 项 | 内容 |
|---|---|
| 输入 | `overrides.csv`、`variants.csv` 中 `forbid` 项 |
| 输出 | 最终值；违规清单 |
| 验收 | override 命中准确；禁用变体在非例外范围为 0；冲突时构建失败而非静默通过 |
| 依赖 | P3-2 |
| 状态 | ⬜ 待开始 |

### P3-4 术语应用幂等性测试

| 项 | 内容 |
|---|---|
| 输入 | 构建输出 |
| 输出 | 二次运行结果与首次一致；替换日志无重复叠加 |
| 验收 | 同一输入两次构建字节级一致；不会把“抗抑郁药”改成“抗抑郁药”以外的形式 |
| 依赖 | P3-3 |
| 状态 | ⬜ 待开始 |

### P3-5 字体打包确认

| 项 | 内容 |
|---|---|
| 输入 | `sources/fonts/`、`mods/ServerCN/42/media/fonts/CN/`、`fonts.txt` |
| 输出 | 字体清单与缺失引用结论 |
| 验收 | 310 个文件、220,823,362 字节一致；`mainfont*`、`zomboidCode*` 的去留有明确结论 |
| 依赖 | 无 |
| 状态 | 🟡 文件已复制；6 个被引用文件缺失，待试运行确认 |

### P3-6 修正 mod.info 与 mod README

| 项 | 内容 |
|---|---|
| 输入 | `mods/ServerCN/42/mod.info`、`mods/ServerCN/README.md` |
| 输出 | 与实际交付一致的说明：含字体、来源、优先级、非 text-only |
| 验收 | README 不再声称“不含字体”；mod.info 的 name/id/description/version 完整 |
| 依赖 | P3-5 |
| 状态 | ⬜ 当前 README 与字体目录矛盾 |

---

## P4 全量构建

### P4-1 修复三个脚本的根路径

| 项 | 内容 |
|---|---|
| 输入 | `build/build_servercn.py`、`build/verify_servercn.py`、`glossary/scan_terms.py` |
| 输出 | 统一 `ROOT=项目根`、`OUT=mods/ServerCN/...`、`MOD=mods/ServerCN` |
| 验收 | 在项目根执行时读写路径正确；不生成 `build/ServerCN` 或根目录 `ServerCN` |
| 依赖 | P0-4、人工批准修改 `build/` |
| 状态 | ⬜ 待开始（当前脚本路径错误） |

### P4-2 执行全量构建

| 项 | 内容 |
|---|---|
| 输入 | 冻结 sources、已批准 glossary、修复后的构建脚本 |
| 输出 | `mods/ServerCN/42/media/lua/shared/Translate/CN/*.json` |
| 验收 | 209+ 文件、40 万+ key；合法 JSON；无元数据 key；输出可复现 |
| 依赖 | P3-1 至 P3-4、P4-1、P0-5 |
| 状态 | ⛔ 阻塞于工具链和术语表 |

### P4-3 生成构建差异报告

| 项 | 内容 |
|---|---|
| 输入 | 构建前原型、构建后输出、术语替换日志 |
| 输出 | `reports/build-diff.csv` 或等价报告：file/key/before/after/concept/reason |
| 验收 | 可抽查每一条术语变化；异常变化可定位到规则 |
| 依赖 | P4-2 |
| 状态 | ⬜ 待开始 |

---

## P5 校验

### P5-1 修正并运行 verify

| 项 | 内容 |
|---|---|
| 输入 | `build/verify_servercn.py`、构建输出 |
| 输出 | PASS/FAIL 报告 |
| 验收 | 对 `mods/ServerCN` 运行；无脚本异常；失败项可复现 |
| 依赖 | P4-1、P4-2 |
| 状态 | ⛔ 当前脚本指向 `build/ServerCN` |

### P5-2 结构与编码校验

| 项 | 内容 |
|---|---|
| 输入 | 输出 JSON |
| 输出 | 文件数、key 数、字节数、重复 key、排序、BOM、末尾换行 |
| 验收 | 全部通过；与 `INVENTORY.md` 的统计口径一致 |
| 依赖 | P5-1 |
| 状态 | ⬜ 待开始 |

### P5-3 术语一致性校验

| 项 | 内容 |
|---|---|
| 输入 | 输出 JSON、concepts/variants/overrides/locked |
| 输出 | 禁用变体计数、跨文件同概念不一致清单 |
| 验收 | 非例外范围禁用变体为 0；不一致项为 0 或有 override 解释 |
| 依赖 | P5-1、P3-3 |
| 状态 | ⬜ 待开始 |

### P5-4 占位符/标签/专名保护校验

| 项 | 内容 |
|---|---|
| 输入 | 源值、输出值 |
| 输出 | 占位符与标签差异清单 |
| 验收 | `%1`、`%d`、`<RGB:...>`、`<LINE>`、`\n`、URL、数字口径数量一致 |
| 依赖 | P5-1 |
| 状态 | ⬜ 待开始 |

### P5-5 字体引用校验

| 项 | 内容 |
|---|---|
| 输入 | `fonts.txt`、字体目录 |
| 输出 | 引用/实际文件对照表 |
| 验收 | 每个引用有来源；缺失项由基础游戏提供或有补齐记录 |
| 依赖 | P3-5 |
| 状态 | ⬜ 待开始 |

---

## P6 客户端/服务端试运行

### P6-1 客户端试运行

| 项 | 内容 |
|---|---|
| 输入 | 完整 `mods/ServerCN`、客户端 Mod 列表 |
| 输出 | 截图/记录：主菜单、UI、物品、Moodle、医疗、制作、载具、供水 |
| 验收 | 无缺字/方框；无英文残留（允许专名）；术语一致；无报错 |
| 依赖 | P5 全部通过 |
| 状态 | ⬜ 待开始 |

### P6-2 服务端试运行

| 项 | 内容 |
|---|---|
| 输入 | 服务端 `data/mods/ServerCN`、服务器配置备份 |
| 输出 | 启用记录、重启记录、回滚步骤 |
| 验收 | 经明确批准；启用前备份；重启后客户端文本正常；可一键回滚 |
| 依赖 | P6-1、人工批准 |
| 状态 | ⬜ 待开始（当前禁止操作服务器） |

### P6-3 回滚演练

| 项 | 内容 |
|---|---|
| 输入 | 备份配置、旧 Mod 列表 |
| 输出 | 回滚步骤与验证结果 |
| 验收 | 不依赖 ServerCN 也能恢复原汉化链；配置无残留 |
| 依赖 | P6-2 |
| 状态 | ⬜ 待开始 |

---

## P7 收尾

### P7-1 文档定稿

| 项 | 内容 |
|---|---|
| 输入 | 实际构建、校验、试运行结果 |
| 输出 | 更新 `README.md`、`INVENTORY.md`、`TASKS.md`、`AGENTS.md` |
| 验收 | 数字与产物一致；不再有“待确认”却已上线的内容 |
| 依赖 | P6 |
| 状态 | ⬜ 待开始 |

### P7-2 归档临时产物

| 项 | 内容 |
|---|---|
| 输入 | 旧报告、旧原型、临时日志 |
| 输出 | 归档目录或删除清单 |
| 验收 | 不删除唯一来源；不删除未备份的术语表；保留可追溯记录 |
| 依赖 | P7-1、P0-5 |
| 状态 | ⬜ 待开始 |

---

## 当前建议执行顺序

1. **P0-5**：先做备份/校验和，避免后续改脚本和术语表无法回滚。
2. **P4-1**：修复三个脚本路径；否则任何构建/校验/扫描都不可信。
3. **P1-1、P1-2**：让扫描读 CSV 并重新生成可信报告。
4. **P2-1 至 P2-4**：人工确认第一批概念、锁定表、override、变体。
5. **P3-1 至 P3-4**：把术语表接入构建，先小样本验证再全量。
6. **P4-2、P5**：全量构建并逐项验收。
7. **P6**：经批准后再做客户端/服务端试运行。
