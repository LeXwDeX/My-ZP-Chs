# AGENTS.md — ServerCN 项目工作规则

本文件是 `/home/suntao/projects/ServerCN` 的最高优先级工作约定，也是**唯一权威设计源**。任何 Pi 会话、子代理或人工维护者在本项目内操作前，必须先读本文件，再读 `ARCHITECTURE.md`、`TASKS.md` 和 `INVENTORY.md`。

> 本项目是**树莓派上的本地项目**，不是 PZ 正式服工作区。正式服只作为只读来源和最终部署目标；项目内的设计、脚本、术语表、测试文档都在 `/home/suntao/projects/ServerCN` 内完成。

> `ARCHITECTURE.md`、`GLOSSARY_PLAN.md`、`TASKS.md`、`INVENTORY.md` 是详细说明或执行清单，不是本文件的替代品。它们与本文件冲突时，**一律以本文件为准**；如果本文件没有覆盖某个设计点，应先停止并向用户报告，不得自行补设计。

## 0. 设计权威与审核门（最高优先级）

### 0.1 设计权威

- 本文件包含项目的开发要求、架构设计、术语规则、来源优先级、构建/校验标准、文件边界和完成定义。
- 任何脚本、CSV、文档或 Pi 生成物都不能自行扩大或改变本文件的设计。
- 如果实现与本文件冲突，**实现必须改**，不能反过来改设计来迁就实现。
- 任何新增设计点必须先写进本文件，再写代码。

### 0.2 违反设计 = 停止任务

出现以下任一情况，必须**立即停止当前任务**，保留现场，向用户报告并等待明确审核；不得换路径、不得“先做一点点”、不得静默降级：

1. 需要修改 `sources/`、`mods/` 中已有文件，或删除/移动它们。
2. 需要修改 `build/`、`glossary/`、`registry/` 中的规则、脚本或已批准数据，但当前任务没有明确批准。
3. 需要让 `draft` 术语进入构建，或绕过 `approved` / `locked` 状态。
4. 需要修改翻译 key、文件名、Mod ID、Workshop ID，或改动占位符/标签/颜色码/URL/专名。
5. 需要做无边界全局替换，或把不同概念强行合并成一个词。
6. 需要改变五层来源优先级、改变 B42Trans 只补缺的规则、或改变字体自包含策略。
7. 需要访问服务器、修改 `MyZombie.ini`、重启服务、部署或启用 ServerCN。
8. 构建/校验/扫描脚本的输入输出路径、文件边界或写入范围与本文不一致。
9. 需要跳过 `verify_servercn.py`、跳过术语扫描、或把失败改成“看起来通过”。
10. 任务范围、目标文件、分支、服务器或资源归属不明确，继续执行可能影响其他工作。

### 0.3 审核流程

停止后按以下顺序报告，禁止先斩后奏：

1. 说明**将要做的事**和它违反了哪一条设计/规则。
2. 说明**影响范围**：文件、key、MOD、服务器、回滚点。
3. 给出**最小可行方案**和替代方案，不擅自选择高风险方案。
4. 明确写出**需要用户批准的具体动作**。
5. 只有收到用户明确的“批准/继续/按这个做”后，才执行**批准范围内的动作**。
6. 如果执行中范围变化，重新停止并重新审核。
7. 完成后报告实际改动、验证证据和未覆盖边界。

只读诊断、读取文件、生成不写盘的报告不算违反；一旦要写盘、改配置、改术语、部署或重启，就进入审核门。

### 0.4 环境隔离：生产环境 ≠ 测试环境

- **正式环境（生产）不是测试环境。** 禁止在正式服上做新构建、新术语、新字体、新 MOD、配置试验、首次加载、崩溃复现或玩法验证。
- **所有测试只看测试环境**：独立测试客户端、独立测试实例/测试目录、独立配置和测试存档。不得用生产存档、生产 `MyZombie.ini`、生产 RCON 或生产日志作为测试依据。
- 生产环境只允许做**经明确批准的发布和发布后验收**；发布后验收不等于“测试”，不得借验收名义在生产上试新东西。
- 测试环境必须与生产隔离：独立端口/目录/配置/MOD 列表；测试数据不得写回生产。
- 如果测试环境不存在、不可用或状态不明：**停止并报告**，不得退而求其次用正式环境测试。
- 测试报告必须注明环境；没有测试环境证据，不能写“测试通过”。

## 1. 项目目标

为 Project Zomboid Build 42 自建服制作**一个**自用简体中文汉化 MOD：`ServerCN`。

最终交付物必须满足：

- 只有一个 MOD：`ServerCN`，Mod ID 为 `ServerCN`。
- 文本和字体都随 `ServerCN` 交付，运行时不依赖 CatLangFor42、B42Trans_CN、CatModLangFor42、CodexPatches、UnifiedCarts-CN。
- 同一个英文概念在所有 UI、Moodle、物品、Tooltip、配方、沙盒选项、载具、供水等位置使用同一个中文词。
- 不同概念允许使用不同中文词。例如 `Unhappy`（游戏情绪）和 `Depression`（医学状态）必须按概念分开，不能因为字面相近就强行合并。
- 所有中文统一在**构建期**完成，游戏运行时只读取静态 JSON，不做逐帧扫描、运行时词典或 Lua 替换。

当前服务器**没有**启用 ServerCN，也没有因本项目重启。项目文件是本地工作副本。

## 2. 不可违反的规则

1. **未经明确批准，不得访问服务器、不得修改服务器配置、不得修改 `MyZombie.ini`、不得重启任何服务。**
2. **未经明确批准，不得删除、移动或覆盖 `sources/`、`mods/`、`build/`、`glossary/`、`reports/` 中任何已有文件。**
3. **不得把 `.txt`、Lua、贴图、地图、模型等其他资产混入文本合并流程**，除非任务明确批准。
4. **只修改翻译值（value），不修改翻译键（key）**。键是游戏查找翻译的标识，改了就会丢翻译。
5. **只应用 `approved` 或 `locked` 状态的术语。** `draft` 术语不得进入构建。
6. **不得伪造计数、Mod ID、Workshop ID、体积、通过状态或服务器状态。** 没有记录就写“未记录”。
7. **不得把“概念统一”退化成无边界全局字符串替换。** 中文没有词边界，必须使用概念表、作用域、key 级覆盖和锁定表共同约束。
8. **不得在构建或校验脚本中引入网络请求、Steam 查询、服务器连接或运行时依赖。**
9. **遇到无法判定的术语冲突时停止并报告，不要猜。** 保持 `draft`，写入待确认清单。
10. **Git 已初始化；`mods/`、`sources/` 等大型资产不进入 Git。** 任何写操作前先确认工作区干净并提交基线；不要假设可以回滚未提交内容。

## 3. 目录职责

| 路径 | 职责 | 是否允许普通 Pi 直接写 |
|---|---|---|
| `sources/` | 5 个冻结来源包的原始文本与字体，构建的唯一输入 | 否 |
| `mods/` | 已安装的运行时 MOD 副本，以及 `mods/ServerCN` 原型输出 | 否 |
| `build/` | 构建与校验脚本 | 否，需批准 |
| `glossary/` | 概念表、变体表、覆盖表、锁定表、术语扫描脚本 | 否，需批准 |
| `registry/` | 域分类、MOD 类别、来源优先级、文件分类脚本 | 否，需批准 |
| `reports/` | 术语扫描、key 冲突、域汇总等生成报告 | 否，脚本运行会覆盖 |
| 根目录 `*.md` | 项目说明、任务、盘点、工作规则、架构参考、来源与测试、大型资产边界 | 是，`AGENTS.md`、`ARCHITECTURE.md`、`SOURCES.md`、`TESTING.md`、`ASSETS.md`、`TASKS.md`、`INVENTORY.md`、`README.md` |

补充说明：

- `sources/` 是冻结点。发现源包问题只记录，不直接修源。
- `mods/` 下的 CatLang、B42Trans、CatModLang、Codex、UnifiedCarts 是已安装副本，不是构建输入。构建只读 `sources/`。
- `mods/ServerCN/README.md` 已更新为“文本 + 字体”说明；以本文件和 `INVENTORY.md` 的盘点为准。
- `GLOSSARY_PLAN.md`、`DESIGN.md` 是历史设计文档。其中旧工作目录 `/home/suntao/projects/ZombieProject/cn-merge` 已不是当前路径；当前根目录是 `/home/suntao/projects/ServerCN`。有冲突时以本文件为准。

## 3.5 架构总览（数据流与模块）

详细域定义、UI/菜单分类、MOD 分类和验收分层见根目录 `ARCHITECTURE.md`；数据表在 `registry/`。

目标架构是**离线构建 + 静态运行时**，不在游戏内做术语替换：

```text
sources/（5 个冻结来源）
        │
        ▼
解析层：/Translate/CN/*.json，B42Trans 容忍尾逗号
        │
        ▼
合并层：按输出文件名 + key 合并；B42Trans 只补缺失
        │
        ▼
术语层：concepts / variants / overrides / locked
        │  保护占位符、标签、颜色码、URL、专名、数字
        ▼
输出层：mods/ServerCN/42/media/lua/shared/Translate/CN/*.json
        │  字体目录保持不变：mods/ServerCN/42/media/fonts/CN/
        ▼
校验层：JSON 结构、key、占位符、CJK、禁用变体、字体引用
        │
        ▼
打包/部署：ServerCN（客户端同一份）+ 服务端 data/mods/ServerCN
```

模块职责：

| 模块 | 路径 | 职责 | 当前状态 |
|---|---|---|---|
| 来源包 | `sources/` | 冻结的 5 个汉化来源，构建唯一输入 | 已就位 |
| 合并/发射 | `build/build_servercn.py` | 解析、按层合并、规范化、写文本 JSON | 已跑通 |
| 术语数据 | `glossary/concepts.csv`、`variants.csv`、`overrides.csv`、`locked.csv` | 概念、变体、key 例外、锁定词 | 表已建立，8 个概念仍 draft |
| 术语扫描 | `glossary/scan_terms.py` | 生成变体命中与来源冲突报告 | 已跑通 |
| 校验 | `build/verify_servercn.py` | 检查结构、元数据、字形、占位符、路径 | 已跑通 |
| 字体 | `mods/ServerCN/42/media/fonts/CN/` | 自带中文位图字体，运行时不依赖外部汉化包 | 已放入 310 个文件；6 个基础字体引用待确认 |
| 设计/任务 | `GLOSSARY_PLAN.md`、`TASKS.md` | 术语方案与分阶段任务 | 已建立 |

### 3.5.1 游戏域分离

| domain_id | 范围 | 严格度 |
|---|---|---|
| `ui_shell` | 前端界面、主菜单、选项按钮 | 高：短标签固定 |
| `ui_hud` | HUD、状态、Moodle、角色面板 | 高：同概念同词 |
| `ui_actions` | 右键菜单、动作、交互提示 | 高：动作动词统一 |
| `ui_tooltip` | Tooltip、帮助、百科、说明 | 中：术语一致，句子可不同 |
| `ui_sandbox` | 沙盒选项、设置项 | 高：标签固定、不改变量 |
| `ui_media` | 电视、广播、录音、印刷、声音 | 中：专名优先 |
| `content_items` | 物品、流体、容器、可移动物 | 中：专名锁定 |
| `content_craft` | 配方、农业、多阶段建造 | 中：材料名与物品表一致 |
| `content_entities` | 实体、身体、属性、妆容 | 中：解剖/属性术语固定 |
| `world_map` | 地图、地点、藏匿点、挑战点 | 高：地名/专名锁定 |
| `system_meta` | 语言名、制作名单、姓名 | 低：默认不改 |

当前 209 个文件、400,396 个 key 已全部分类，0 个未分类；明细在 `reports/file_taxonomy.csv` 和 `reports/domain_summary.csv`。

### 3.5.2 MOD 分类

| class_id | 说明 | 文本处理 |
|---|---|---|
| `base_game` | 原版文本 | 原版 UI/物品/配方/地图；来源优先级 1–2 |
| `translation_only` | 纯翻译包 | 只提供文本，不改变玩法 |
| `mod_ui` | UI/HUD/菜单类 MOD | 短标签精确匹配，按 key 处理 |
| `mod_content` | 物品/武器/载具/农业/流体/建造 | 专名锁定，通用名词走概念表 |
| `mod_world` | 地图/城镇/挑战点 | 地名锁定，正文术语一致 |
| `mod_gameplay` | 机制类 MOD | 说明文字术语一致 |
| `patch` | 定向文本/兼容补丁 | 窄范围覆盖，优先级 4–5 |
| `own` | ServerCN 自有覆盖 | 最高人工权威，必须写 reason |

### 3.5.3 架构不变量

- 只改 value，不改 key；不生成巨型 JSON，按原分类拆分。
- 构建只读 `sources/`，只写 `mods/ServerCN/`；不得触碰服务器。
- 输出必须确定性：同输入同字节（排序、缩进、换行固定）。
- 术语替换必须在构建期完成；运行时只读静态 JSON，无 Lua 逐帧 Hook。
- 五层来源优先级固定：CatLang → B42Trans（只补缺）→ CatModLang → Codex → UnifiedCarts。

当前架构缺口：术语表还没有接入 `build_servercn.py`，因此“概念统一”仍是目标架构而非已实现行为；这对应 `TASKS.md` 的 P3。

## 4. 术语统一的硬规则

### 4.1 数据表

| 文件 | 作用 | 关键字段 |
|---|---|---|
| `glossary/concepts.csv` | 概念 → 唯一首选中文 | `concept_id`, `english`, `preferred_zh`, `pos`, `domain`, `scope`, `status`, `definition` |
| `glossary/variants.csv` | 旧译/异体/禁用译法 | `concept_id`, `variant`, `action`, `scope`, `reason` |
| `glossary/overrides.csv` | 特定文件、特定 key 的最终译法 | `file`, `key`, `value`, `concept_id`, `reason` |
| `glossary/locked.csv` | 人名、地名、品牌、物品专名等不可替换内容 | `term`, `scope`, `reason`（当前文件尚未创建） |

### 4.2 概念 ID 与状态

- `concept_id` 使用稳定的小写英文 ID，例如 `unhappy`、`depression`、`zombie`。**不得重命名已有 ID**；需要拆分时新增 ID，并在 `notes` 说明旧 ID 的迁移关系。
- 一个 `concept_id` 只能有一个 `preferred_zh`。
- `status=draft`：候选，禁止进入构建。
- `status=approved`：人工确认，可以进入构建。
- `status=locked`：人工确认且不允许再被变体、覆盖或自动流程改写。
- 当前 `concepts.csv` 的 8 条全部是 `draft`，因此**当前原型中的术语尚未经过正式定表**。

### 4.3 作用域

`scope` 当前语义是：对**翻译 key** 做 `fnmatch` 匹配，多个模式用 `|` 分隔，`global` 表示所有 key。

示例：

- `Moodles_Unhappy*|Unhappiness*` 只匹配这些前缀的 key。
- `Depression*|PillsAntiDep*|Antidepressant*` 只匹配抑郁/抗抑郁药相关 key。
- 需要按**文件名**限定时，不要硬塞进 `scope`，应使用 `overrides.csv` 的 `file` 字段或新增明确的文件级规则。

### 4.4 变体动作

- `replace`：在 `scope` 内把 `variant` 替换为对应概念的 `preferred_zh`。
- `forbid`：在 `scope` 内不允许出现该 `variant`；构建或校验发现即失败。
- `allow`：已知可接受的特殊译法，不替换；必须写清原因。

实现时必须：

- 先保护占位符、标签、颜色码、URL、专名和数字，再替换。
- 按变体长度从长到短匹配，避免短词先吃掉长词。
- 每次替换记录 `file`、`key`、`concept_id`、`variant`、`before`、`after`，便于人工复核。
- 不得对 key、文件名、Mod ID 做替换。

### 4.5 key 级例外

`overrides.csv` 的优先级高于概念表和变体表：

1. 先按来源优先级合并出初稿。
2. 应用概念/变体替换。
3. 最后用 `overrides.csv` 的 `file + key` 精确覆盖。
4. 覆盖后的值必须再次通过保护字符检查。

每个 override 必须写 `reason`。没有原因的 override 不允许进入构建。

### 4.6 必须保护的字符串

替换前必须把以下片段视为不可改写区间，替换后再原样恢复：

- 占位符：`%1`–`%9`、`%d`、`%s`、`%f`、`%%`、`{0}`、`{{name}}`、`${var}`。
- PZ 文本标签：`<RGB:...>`、`<CENTRE>`、`<LINE>`、`<LEFT>`、`<RIGHT>`、`<SIZE:...>`、`<br>`、`</...>`。
- BBCode/XML 风格标签：`[img]...[/img]`、`[b]...[/b]`、`<...>...</...>`。
- 转义：`\n`、`\t`、`\"`、`\\`。
- URL、文件路径、邮箱、Steam/Workshop 链接。
- 颜色码：`#RRGGBB`、`RGB(r,g,b)`。
- 物品/配方/专有 ID：`Base.*`、`ItemName_*`、带点号的配方 key、模组专名。
- 数字、口径、单位、型号：`.45`、`7.62x51mm`、`5.56`、`12 Gauge`、`2x`。
- `locked.csv` 中的全部词条。

### 4.7 一致性判定

- 同一 `concept_id` 在 `Moodles.json`、`UI.json`、`IG_UI.json`、`ItemName.json`、`Tooltip.json`、`Recipes.json`、`Sandbox.json` 中必须显示同一首选词。
- 例外只能来自 `overrides.csv` 或 `locked.csv`，且必须有 `reason`。
- `Unhappy` 与 `Depression`、`Skill` 与 `Trait`、`Backpack` 与 `Container` 等相近概念必须分开验证，不能只看“看起来像”。

## 5. 五个来源的优先级与合并规则

构建按输出 JSON 的**文件名**合并，不按源目录合并。每个分类保留一个 JSON，例如 `ItemName.json`、`UI.json`、`IG_UI.json`、`Recipes.json`、`Sandbox.json`，不得生成一个巨型 JSON。

同一文件名内，重复 key 的优先级从低到高：

| 优先级 | 来源 | 规则 |
|---|---|---|
| 1（最低） | `sources/CatLangFor42` | 基础游戏主翻译 |
| 2 | `sources/B42Trans_CN` | **只补缺失 key，绝不覆盖已有 key** |
| 3 | `sources/CatModLangFor42` | MOD 翻译，覆盖前两层 |
| 4 | `sources/CodexPatches` | 定向补丁，覆盖前层 |
| 5（最高） | `sources/UnifiedCarts-CN` | 定向补丁，最高优先级 |

必须遵守：

- `B42Trans_CN` 有 18 个文件含尾逗号，解析时必须容错；输出必须是严格合法 JSON。
- 只读取路径中包含 `/Translate/CN/` 的 `.json`。
- 跳过元数据/注释 key：`$schema`、`___note_to_translators`、`_comment`、`_*_comment_N` 等。当前源中这类 key 共 78 个，全部来自 `CatModLangFor42`。
- 输出 UTF-8 无 BOM、2 空格缩进、key 排序、文件末尾换行。
- 不得把来源目录名写进输出路径。输出只允许 `mods/ServerCN/42/media/lua/shared/Translate/CN/*.json`。

## 6. 字体策略

ServerCN 必须自带字体，不依赖其他汉化包：

- 字体目录：`mods/ServerCN/42/media/fonts/CN/`
- 配置：`mods/ServerCN/42/media/fonts/CN/fonts.txt`
- 缩放目录：`1x/`、`2x/`、`3x/`、`4x/`
- 当前字体文件：310 个，220,823,362 字节（约 210.59 MiB）
- 来源：`sources/fonts/`，与 `mods/ServerCN/42/media/fonts/CN/` 内容一致

硬规则：

- 运行时不要求安装 CatLangFor42 或任何外部汉化包。
- 不得为了减小体积删除 `1x`–`4x` 中任一档，除非完成客户端分辨率测试并记录结论。
- `fonts.txt` 当前引用 `mainfont.fnt`、`mainfont_0.png`、`mainfont2.fnt`、`mainfont2_0.png`、`zomboidCode.fnt`、`zomboidCode_0.png`，这些文件在 CN 字体目录中**不存在**。试运行前必须确认它们由基础游戏提供，或补齐并记录来源。
- 字体版权/授权按“自用”处理，不对外分发；如后续发布需单独确认授权。

## 7. 构建、校验、验收命令

工作虚拟环境：

```bash
/home/suntao/.venvs/cn-merge/bin/python
```

### 7.1 已修复的工具链路径

三个脚本的根目录已统一指向项目根，输出统一指向 `mods/ServerCN`：

- `build/build_servercn.py`：读 `sources/`，写 `mods/ServerCN/42/media/lua/shared/Translate/CN/`。
- `build/verify_servercn.py`：检查 `mods/ServerCN`，允许字体目录，严格校验文本 JSON。
- `glossary/scan_terms.py`：读 `mods/ServerCN` 的翻译，写 `reports/`。

当前构建/校验已实际跑通：209 个 JSON、400,396 个 key、30.16 MiB；校验 `RESULT: PASS`。

### 7.2 标准命令

```bash
cd /home/suntao/projects/ServerCN

# 1) 生成术语/冲突报告（会写 reports/，运行前确认允许覆盖）
/home/suntao/.venvs/cn-merge/bin/python glossary/scan_terms.py

# 2) 全量构建（会写 mods/ServerCN/42/media/lua/shared/Translate/CN）
/home/suntao/.venvs/cn-merge/bin/python build/build_servercn.py

# 3) 占位符/LongTick 审计（--strict 有可疑 token 即失败）
/home/suntao/.venvs/cn-merge/bin/python build/check_placeholders.py --strict

# 4) 校验
/home/suntao/.venvs/cn-merge/bin/python build/verify_servercn.py
```

运行前必须确认脚本只读 `sources/`、只写允许的输出路径，且不会碰服务器。

### 7.3 验收标准

构建产物必须同时满足：

- 输出 JSON 文件数 ≥ 209，且每个文件 `json.load` 成功。
- 总 key 数不低于当前原型的 400,396；若下降，必须解释是删除重复、跳过元数据还是来源变化。
- 无重复 key、key 已排序、UTF-8 无 BOM、末尾有换行。
- 不含 `$schema`、`_comment`、`___note_to_translators`、`_*_comment_N`。
- `term_scan.csv` 中 `forbid` 变体在非例外范围内为 0。
- 同一概念在 Moodles/UI/IG_UI/ItemName/Tooltip/Recipes/Sandbox 中一致。
- 占位符数量与源值一致，不出现 `%d`/`%s`/`%1` 丢失。
- 不含传统中文专用字形（`zhconv` 二次转换应幂等）。
- 字体目录与 `fonts.txt` 引用一致，缺失文件有明确结论。
- 输出目录中没有 `CatLangFor42`、`B42Trans`、`CatModLangFor42`、`CodexPatches`、`UnifiedCarts` 等来源名泄漏。

当前原型抽样 key（仅用于定位，**不是**验收译法；术语表应用后可能变化）：

| 文件 | key | 当前值 |
|---|---|---|
| `ItemName.json` | `Base.GlassChampagne` | `香槟杯` |
| `UI.json` | `HighlightStreet` | `高亮街道` |
| `IG_UI.json` | `Amperage_BaseAlwaysOn` | `基础负载 (始终开启)` |
| `Recipes.json` | `.45` | `制作 .45 弹匣` |
| `Sandbox.json` | `AdultAnimationPlayback` | `成人动画播放` |
| `Moodles.json` | `Moodles_Unhappy_lvl1` | `有点不开心` |

最后一条说明问题：`unhappy` 的概念首选词是“忧郁”，但原型输出仍是“有点不开心”，证明**术语表尚未被构建流程应用**。

## 8. 当前状态（2026-11-28 盘点）

- 5 个来源共 344 个 `/Translate/CN/*.json`，448,816 个源 key，35,352,046 字节（约 33.71 MiB）。
- 来源：CatLangFor42 41 文件 / 50,979 key；B42Trans_CN 43 / 48,052；CatModLangFor42 194 / 347,866；CodexPatches 58 / 1,282；UnifiedCarts-CN 8 / 637。
- `mods/ServerCN` 原型：209 个 JSON，400,396 个 key，31,620,701 字节（约 30.16 MiB）；字体 310 个文件、220,823,362 字节；总计 521 个文件、约 243 MiB。
- 术语表：8 个概念全部 `draft`；4 条变体；0 条 override；`locked.csv` 只有表头。
- 报告：`reports/term_scan.csv` 557 行，主要是 `zombie/丧尸` 423 处、`trait/特性` 294 处、`unhappy/抑郁` 1 处；`reports/key_conflicts.csv` 记录 8,940 个 key 冲突，样本保留前 2,000 条。
- 服务器未启用 ServerCN，未重启。
- Git 已初始化（`main`，初始提交 `bda69d1`）；`mods/`、`sources/`、字体等大型资产由 `.gitignore` 排除，见 `ASSETS.md`。已记录 Workshop ID：CatLangFor42 `3386633401`、B42Trans_CN `3556544454`、CatModLangFor42 `3765907717`、Codex patched `3832223928`、UnifiedCarts-CN 包 `3841747571`（原模组 `3841311674`）。

## 9. Pi / 子代理的文件边界

### 9.1 代码必须由 Pi Agent 实施

- 所有代码改动（`build/`、`mods/**/*.lua`、`tests/`、新增 Python/Lua 脚本）必须交给 Pi Agent 生成或修改。
- Hermes 只负责需求、审阅、独立验证、Git 提交和结果报告；**不得用 `patch`/`write_file` 直接改代码文件**。
- 发现 Pi 产出有缺陷时，写修正 prompt 让 Pi 修；不要 Hermes 自己上手改。
- 纯文档、CSV 术语数据、prompt 文件和 Git 元数据可由 Hermes 直接处理；无法判断时按代码处理。
- Pi 完成后必须由 Hermes 重跑验证；Pi 的自述不能作为完成证据。

### 9.2 文件边界

默认允许：

- 读取项目内任何文件。
- 只写根目录 `AGENTS.md`、`TASKS.md`、`INVENTORY.md`、`README.md`。

需要明确批准才允许：

- 修改 `build/`、`glossary/` 中任何脚本或 CSV。
- 修改 `mods/ServerCN` 的 JSON、字体、`mod.info`、`README.md`。
- 运行任何会写磁盘的命令，包括 `build_servercn.py`、`verify_servercn.py`、`scan_terms.py`。
- 删除或移动 `reports/` 中已有报告。
- 触碰 `sources/` 中任何文件。

绝对禁止：

- 访问服务器、修改 `MyZombie.ini`、重启服务。
- 删除 `sources/`、`mods/` 以“清理空间”。
- 用 `git clean`、`rm -rf` 等命令处理项目目录。
- 在未备份的情况下批量改术语表。

每次工作结束必须报告：

1. 读了哪些关键文件。
2. 创建/修改了哪些文件。
3. 执行了哪些命令，是否写盘。
4. 验证结果；没有验证就明确写“未验证”。
5. 剩余风险和下一步。

## 10. 性能约束

- 游戏运行时只读静态 JSON。禁止 Lua 运行时翻译、禁止逐帧扫描、禁止 Hook 每次 UI 绘制。
- 所有术语替换在构建期完成。构建可以慢，游戏不能慢。
- 保持按分类拆分的 JSON，不生成单个超大 JSON。
- 构建时按文件名聚合，key 去重后一次写出；避免反复读写同一文件。
- 输出确定性：同样输入必须得到同样字节结果（排序、缩进、换行固定）。
- 不引入需要联网或额外服务的依赖。

## 11. 完成定义

只有同时满足以下条件，才能说 ServerCN “完成”：

- 所有高影响概念已 `approved`，专名已进入 `locked.csv`。
- 构建脚本读取术语表并在构建期应用。
- 全量构建成功，`verify_servercn.py` 通过。
- 禁用变体在非例外范围内为 0。
- 客户端抽样通过；服务端试运行经批准并记录回滚方案。
- ServerCN 不依赖任何外部汉化包即可显示中文文本和字体。

## 12. 官方文档、Wiki、开发文档与接口来源

详细登记表：`SOURCES.md` + `registry/references.csv`。

### 12.1 来源优先级

1. **官方游戏文件与官方发布说明**：本地 `media/lua`、`media/scripts`、`mod.info`、官方论坛公告。
2. **Steam 平台 / Workshop API**：Workshop ID、manifest、`hcontent_file`、`time_updated`、下载状态。
3. **PZwiki**：机制、MOD 结构、翻译目录、服务器参数；必须标注 build。
4. **社区/反编译/个人笔记**：只能作为线索；接口签名必须回到 Lua/Java 实际实现核对。
5. **本项目实验记录**：命令、版本、时间、日志、回滚点。

### 12.2 核心 URL

| 来源 | URL | 用途 |
|---|---|---|
| 官方网站 | https://projectzomboid.com/ | 版本/公告/官方入口 |
| 官方论坛 | https://theindiestone.com/forums/ | 发布说明/开发者回复 |
| PZwiki | https://pzwiki.net/wiki/Project_Zomboid_Wiki | 机制/物品/地图/服务器 |
| PZwiki Modding | https://pzwiki.net/wiki/Modding | MOD 结构/加载/制作 |
| PZwiki Translation | https://pzwiki.net/wiki/Translation | 翻译键/语言目录/字体 |
| PZwiki Server settings | https://pzwiki.net/wiki/Server_settings | 服务器 ini/sandbox 参数 |
| PZwiki Lua (API) | https://pzwiki.net/wiki/Lua_(API) | Lua API/Kahlua/Java 暴露接口 |
| PZwiki Events | https://pzwiki.net/wiki/Events | Lua 事件 |
| Steam Workshop | https://steamcommunity.com/app/108600/workshop/ | Workshop 入口 |
| Steam Workshop 物品 | https://steamcommunity.com/sharedfiles/filedetails/?id=<workshop_id> | 单 MOD 页面 |
| Steam Web API | https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/ | manifest/hcontent/time_updated |

### 12.3 接口资料规则

- **Lua API**：先看 PZwiki `Lua (API)` / `Events`，再回本地 `media/lua` 核对 `Events.On...`、函数签名和调用点。
- **Java API**：没有完整公开 Javadoc；以本地 `zombie` 类、反编译和实际调用为准，不把社区签名当永久接口。
- **翻译接口**：以实际 `Translate/CN/*.json` 的 key/value 和游戏 `getText` 调用为准。
- **服务器参数**：以 `MyZombie.ini`、`SandboxVars` 和实际 RCON/日志为准；Wiki 参数名可能随 build 变化。
- **Workshop**：必须用 `GetPublishedFileDetails` 与 ACF `manifest` 双向核对，不能只看网页标题。
- **记录**：新增来源必须写入 `registry/references.csv`，包含 `last_verified`、build、用途、可信度；不把 API key 写入文档。
- **构建约束**：构建只读本地文件，不联网抓 URL；URL 只用于人工核对和文档引用。

## 13. 验证与测试

详细测试矩阵：`TESTING.md`。

### 13.1 测试层级

| 层级 | 内容 | 接触服务器 |
|---|---|---|
| T0 | 构建 + JSON/字体结构校验 | 否 |
| T1 | 术语保护/作用域/覆盖/幂等单元测试 | 否 |
| T2 | 209 文件域分类、0 未分类 | 否 |
| T3 | 客户端离线中文/UI/字体测试 | 否 |
| T4 | 客户端联机、版本一致 | 测试服 |
| T5 | 服务端测试实例启动/存档/日志 | 测试实例 |
| T6 | 正式服发布验收（不是测试） | 生产，必须另行审核 |

### 13.2 最低验收

- `build/verify_servercn.py` 通过；JSON 可解析、无重复 key、无元数据泄漏、占位符不丢失。
- 术语扫描中禁用变体在非例外范围为 0；`draft` 不进入构建。
- `registry/classify_files.py` 输出 209 文件、0 未分类。
- 客户端抽样覆盖主菜单、HUD/Moodle、右键菜单、物品栏、制作、沙盒、地图、媒体、MOD UI、字体缩放。
- 服务端测试实例 `SERVER STARTED`，启动后无翻译相关 ERROR/Exception，客户端版本校验通过。
- 有截图、`console.txt`、`server-console.txt` 和回滚点；没有证据不能写“通过”。

### 13.3 正式服门

只有 T0–T5 通过、术语表关键概念 `approved`、锁定表确认、回滚点就绪，并且用户明确批准停服/重启/部署，才允许进入 T6。部署后必须核对启动日志、RCON、客户端进服和存档状态。

## 14. LongTick 与占位符防护（硬规则）

### 14.1 已知坑

MOD/翻译更新后，最容易造成 LongTick 的不是内容多少，而是**运行时每帧/每次 UI 绘制都失败**：

- 翻译占位符写错：游戏要求 `%1`–`%9`，译文里却是 `%d`、`%s`、`%f`，界面会显示符号并每帧写 console 错误。
- MOD 更新后 key/参数数量变化：旧译文的占位符数量与新代码不匹配，`string.format`/`getText` 反复失败。
- Lua 在 `OnTick`/`OnPlayerUpdate`/UI 绘制里反复 `require` 失败、nil 访问、抛异常或重复写日志。
- 每帧遍历大表、重复 `getText`、重复字符串拼接、反复重建 UI。
- 一个错误只发生一次不致命；**每帧重复发生**才会把 tick 拖长。

### 14.2 强制规则

1. **构建期校验占位符**：所有输出 value 必须通过与源值对照的占位符检查；`%d`/`%s`/`%f` 默认视为错误，除非有明确 white-list 和原因。
2. **不允许运行时翻译/格式化兜底**：ServerCN 只输出静态 JSON；不得在 Lua 运行时做全表替换或每帧查词典。
3. **不允许每帧日志**：任何新 Lua/Java 代码不得在 tick/绘制循环里重复打印同一错误；错误必须 fail-fast 或一次性限流。
4. **事件驱动**：新增代码优先用事件/缓存；禁止每帧扫描全部物品、容器、玩家或翻译表。
5. **MOD 更新后重新对表**：任何目标 MOD 更新后，必须重跑 key/占位符差异扫描，不能假设旧译文仍然匹配。
6. **格式化字符串不可动态拼接**：不得用未校验的译文值作为 `string.format` 的格式串；需要格式化时使用固定格式串 + 参数。
7. **构建失败即失败**：占位符不匹配、禁用 token、源/输出 key 不一致时必须让构建失败，不允许静默跳过或把错误降级为 warning。
8. **LongTick 证据**：客户端/服务端验收必须检查 `console.txt`/`server-console.txt` 是否出现重复错误；仅看“能启动”不算通过。

### 14.3 具体防护点

- 译文 token 只允许 PZ 支持的 `%1`–`%9`、`%%`，以及明确登记的其他 token。
- `<RGB:...>`、`<LINE>`、`<br>` 等标签必须原样保留；不得被术语替换破坏。
- 术语替换后再次扫描 `%d`/`%s`，防止变体替换把格式串改坏。
- 术语表/构建脚本中的异常必须立即失败；不得 `try/except: pass` 后继续生成。
- 新增 Lua 代码必须给出 tick 预算：正常帧不产生持续日志、不遍历全表、不重复创建对象。
- 目标 MOD 更新后检查：key 是否存在、参数个数是否变化、占位符类型是否变化、译文是否仍匹配。
- 任何 LongTick 复现必须记录：场景、MOD 版本、日志频率、tick/帧时间、触发 key 或代码路径。

### 14.4 占位符审计

构建/校验必须包含：

```bash
/home/suntao/.venvs/cn-merge/bin/python build/check_placeholders.py --strict
```

- `--strict` 发现 `%d`/`%s`/`%f` 或非法 token 时返回非 0。
- 当前原型里仍存在历史 `%d`/`%s`，在最终构建前必须清零或有明确 white-list；不能把当前 prototype 当成最终通过。
- 测试报告必须贴出审计命令和结果，不能只说“检查过了”。

## 15. 鲁棒性层（公共、抽象、独立）

### 15.1 定位

鲁棒性层不是翻译数据的一部分，也不是某个具体 MOD 的补丁集合。它是 **ServerCN 及后续 MOD 共用的公共运行时基础**，决定本 MOD 的性能、稳定性和实际效果。

- **公共**：对外暴露稳定 API，任何本项目 MOD 都可以使用。
- **抽象**：只处理“如何安全调用、如何只安装一次、如何缓存/限流、如何记录诊断”等通用问题，不包含任何具体 MOD 的业务逻辑。
- **独立**：不 `require` 其他 MOD，不依赖 CatLang/B42Trans/Codex 的全局变量；只依赖 PZ 基础 API，并全部做特性检测。
- **可降级**：任何外部 API 缺失或行为变化时，层本身不报错、不阻断游戏，回退到原版行为并只记录一次诊断。
- **性能优先**：热路径零全表扫描、零逐帧日志、零重复 `require`、零重复 hook；缓存和限流是默认能力。

### 15.2 吸收来源（只吸收模式，不复制代码）

从以下 MOD 中提取可复用的鲁棒性模式，重写为本项目自己的实现：

| 来源 | 吸收的模式 |
|---|---|
| `Codex_XFDynamicRecordGuard` | API 特性检测、安装一次、失败回退原版、一次性迁移、避免每帧判断 |
| `PinyinSafeCompat` | `pcall(require)`、`warnOnce`、弱表缓存、包装函数去重、热路径不重复解析 |
| `InventoryTransferPerformance` | `loaded` 幂等守卫、fail-open、刷新合并、统计计数、避免逐帧重活 |
| `CatLangVersion_Flx` | 动态读取 `mod.info` 版本、`pcall`、日志只用 ASCII |
| `MapStreets_Flx` / `ISUsersList_Flx` | 原始函数保存、`pcall` 包裹、缺失 API 时禁用而非崩溃、一次性日志 |
| `SuQingRecipeInputGuard` | 启动时一次性校验、失败明确报告、不修改原始数据 |

**禁止**直接复制原 MOD 文件、全局名、业务逻辑或版权代码；只重写模式，并使用本项目命名空间。

### 15.3 模块与职责

代码位于：

```text
mods/ServerCN/42/media/lua/shared/ServerCN/Robust/
  Core.lua      命名空间、版本、配置、状态
  Log.lua       一次性/限流日志，ASCII 安全
  Safe.lua      pcall 包装、安全 require、特性检测
  Hooks.lua     hook/函数包装的幂等安装与失败隔离
  Cache.lua     弱表缓存、memo、失效
  Throttle.lua  时间/事件限流，禁止隐式 OnTick 轮询
  Text.lua      占位符/格式串安全处理
  Diag.lua      一次性诊断、统计快照
  init.lua      只装配，不执行重活
```

公开命名空间：`ServerCN.Robust`。模块可以单独 `require`；`init.lua` 只负责加载和装配，不在加载时注册事件或扫描数据。

### 15.4 架构不变量

1. 加载阶段只建表、建缓存；不注册 `OnTick`、不扫描物品/玩家/翻译表。
2. 所有外部 API 调用必须经过特性检测或 `Safe`；缺失时 fail-open。
3. 所有 hook/包装安装必须幂等：同一 `key` 只能安装一次。
4. 热路径不得 `print`；错误日志必须 `warnOnce`/限流，且只用 ASCII。
5. 缓存必须可失效、可观测；不得无限增长。
6. 不修改原函数以外的全局状态；包装必须保留原函数返回值。
7. 任何异常不得穿透到游戏循环；但必须留下一次性诊断，不能 `pcall` 后静默吞掉。
8. 不引入 Lua 5.2+ 语法；适配 PZ 42.22 的 Kahlua/Lua 5.1 环境。
9. 不依赖任何第三方 MOD；不得在层内 `require` 来源包。
10. 新增 API 必须先写入本节，再让 Pi 实现。

### 15.5 验收

- `luac -p` 全部通过。
- `tests/robustness_spec.lua` 用 `lua5.1` 通过，覆盖：safe 失败隔离、warnOnce、hook 去重、wrap 返回值、memo 缓存、throttle、text token 保护。
- 静态检查无 `OnTick`、无加载期 `print`、无来源 MOD 名/全局名。
- `build/verify_servercn.py` 允许这组 Lua 文件，不把框架误报为额外文件。
- 客户端/服务端行为不变；框架未启用具体业务 hook 时，不产生额外日志或 tick 负担。

### 15.6 实施约束

- 代码必须由 Pi Agent 编写；Hermes 只审阅、运行验证、提交。
- 每次改动只扩展一个模块或一个不变量，保持可回滚。
- 任何性能/效果回退都停止后续扩展，先修层本身。

## 16. 初级菜单/字体 MOD（ServerCN_MenuFont）

### 16.1 目标

在完整 ServerCN 之外，先交付一个可单独启用的**初级静态 MOD**，只解决两件事：

1. 主菜单、选项、服务器界面、游戏内 HUD/右键菜单、沙盒设置等菜单文本的简体中文。
2. 字体自包含，菜单与基础 UI 不再依赖 CatLang/B42Trans 的字体目录。

该 MOD 不包含物品、配方、地图、世界文本、MOD 业务逻辑，也不含 Lua 代码。它是 ServerCN 的**前置验证包**，不是最终全量包。

### 16.2 交付物

```text
mods/ServerCN_MenuFont/
  42/
    mod.info
    media/
      fonts/
        CN/
          fonts.txt
          ... 310 个 CatLang CN 字体文件
        zomboidCode.fnt
        zomboidCode_0.png
      lua/shared/Translate/CN/
        UI.json
        IG_UI.json
        ContextMenu.json
        Sandbox.json
        Moodles.json
        Tooltip.json
        TransferMessages.json
  README.md
```

- Mod ID：`ServerCN_MenuFont`
- 版本：`0.1.0`
- 语言：简体中文
- 依赖：无
- 不上传 Workshop，不部署到正式服。

### 16.3 字体补全策略

- 复制完整 `sources/fonts/` 的 310 个 CN 字体文件，确保不再借用 CatLang 的字体目录。
- 复制 `sources/fonts/base/zomboidCode.fnt` 与 `zomboidCode_0.png`。
- 源 `fonts.txt` 中缺失的 `mainfont.fnt`/`mainfont_0.png`/`mainfont2.fnt`/`mainfont2_0.png` 不伪造、不拿别的字体改名冒充。
- `MainMenu1`/`MainMenu2` 改为使用已有的 `zomboidLargeCatLang.fnt`；`Code` 使用自带的 `zomboidCode.fnt`。
- 构建后必须校验：`fonts.txt` 的每个 `fnt`/`img` 引用都在输出目录存在；不得留下 6 个已知缺失引用。
- 如果后续拿到官方 `mainfont` 资源，再单独评估是否恢复原映射，不能在初级包里猜。

### 16.4 菜单文本范围

只选取 ServerCN 输出中的菜单/UI 文件：

- `UI.json`：主菜单、选项、服务器浏览器等外壳
- `IG_UI.json`：游戏内 HUD/界面
- `ContextMenu.json`：右键菜单
- `Sandbox.json`：沙盒设置
- `Moodles.json`：状态图标
- `Tooltip.json`：提示框
- `TransferMessages.json`：物品转移提示

不包含 `ItemName`、`Recipes`、`RadioData`、`Recorded_Media`、地图等大体量内容。

### 16.5 构建与验收

- `build/build_menu_font.py` 从 `sources/fonts/` 和 `mods/ServerCN/.../Translate/CN/` 读取，只写 `mods/ServerCN_MenuFont/`。
- `build/verify_menu_font.py` 校验：文件清单、JSON 合法性、UTF-8、占位符、字体引用、无缺失文件、无来源目录泄漏。
- 构建必须可重复；同一输入两次输出字节级一致。
- 不在正式环境测试；客户端/服务端实机验证属于后续 P9，不在本步自动执行。

## 附录 A：架构设计全文

> 以下内容是 `AGENTS.md` 的正式组成部分，不是外部参考。`ARCHITECTURE.md` 只是同内容的镜像；冲突时以本附录和正文规则中更严格者为准。

> 本文件是 `AGENTS.md` 的详细参考，不是权威设计源。两者冲突时以 `AGENTS.md` 为准；本文件未覆盖的设计点，必须先由用户审核并写入 `AGENTS.md`，不得自行补设计。

本文件把“游戏 UI / 菜单 / 内容 / MOD / 术语”拆成互相独立的维度，避免再把所有汉化包混成一锅。

### 1. 四个正交维度

不要把下面四件事混在一起：

| 维度 | 回答的问题 | 数据位置 |
|---|---|---|
| 来源层 Source | 这条翻译来自哪个汉化包？ | `registry/sources.csv` |
| 游戏域 Domain | 这条文本是 UI、菜单、物品、配方、地图还是系统文本？ | `registry/domains.csv` |
| MOD 作用域 Mod Scope | 这条文本属于原版、哪个 MOD、还是定向补丁？ | `registry/mod_classes.csv` + 后续 `mod_instances.csv` |
| 术语作用域 Term Scope | 哪个概念、哪些变体、哪个 key 例外？ | `glossary/concepts.csv`、`variants.csv`、`overrides.csv`、`locked.csv` |

同一条翻译必须同时有这四个标签：

```text
(file, key) -> value
  source_layer = CatLangFor42 | B42Trans_CN | CatModLangFor42 | CodexPatches | UnifiedCarts-CN
  domain       = ui_shell | ui_hud | ui_actions | ui_tooltip | ui_sandbox | ui_media |
                 content_items | content_craft | content_entities | world_map | system_meta
  mod_scope    = base | mod_id | patch | own
  term_scope   = concept_id | file scope | key override | locked
```

### 2. 游戏域（UI / 菜单 / 内容分开）

当前 209 个输出文件的实际分类，见 `reports/file_taxonomy.csv` 和 `reports/domain_summary.csv`。

| domain_id | 中文 | 典型文件 | 文件数 | key 数 | 处理严格度 |
|---|---|---|---:|---:|---|
| `ui_shell` | 前端界面/主菜单 | `UI.json`、`UI_CMRB.json`、`PZTrainer_UI.json` | 4 | 76,471 | 高：短标签固定 |
| `ui_hud` | 游戏内 HUD/状态 | `IG_UI.json`、`Moodles.json`、`ForgedByCombat.json` | 6 | 102,259 | 高：同概念必须同词 |
| `ui_actions` | 右键菜单/动作 | `ContextMenu.json`、`TransferMessages.json` | 3 | 11,164 | 高：动作动词统一 |
| `ui_tooltip` | 提示/帮助/百科 | `Tooltip.json`、`SurvivalGuide.json`、`Compendium.json` | 5 | 17,729 | 中：术语一致，句子可不同 |
| `ui_sandbox` | 沙盒/设置 | `Sandbox.json` 等 | 3 | 47,955 | 高：选项标签固定 |
| `ui_media` | 媒体/声音/印刷 | `RadioData.json`、`Recorded_Media.json`、`Print_Text.json` | 6 | 24,787 | 中：专名优先 |
| `content_items` | 物品/流体/容器 | `ItemName.json`、`Moveables.json`、`Fluids.json` | 10 | 90,801 | 中：专名锁定，通用名词用概念表 |
| `content_craft` | 配方/制作/农业 | `Recipes.json`、`Farming.json`、`MultiStageBuild.json` | 8 | 21,683 | 中：动作动词统一 |
| `content_entities` | 实体/身体/属性 | `Entity.json`、`BodyParts.json`、`MakeUp.json` | 4 | 534 | 中：解剖/属性术语固定 |
| `world_map` | 地图/地点/藏匿点 | 153 个地图与地点文件 | 153 | 888 | 高：地名/专名锁定 |
| `system_meta` | 系统/元数据 | `language.json`、`Credits.json`、`SurvivorNames.json` | 7 | 6,125 | 低：保持或仅显示名 |

#### 2.1 UI 与菜单的区别

- **`ui_shell`**：主菜单、选项、前端按钮。短、固定、不能有同义词。
- **`ui_hud`**：游戏内 HUD、状态条、Moodle、角色面板。概念必须唯一，例如 Moodle 的 `Unhappy` 和医学 `Depression` 分开。
- **`ui_actions`**：右键动作、交互菜单。动词统一，例如「打开/关闭/使用/装备/拆除/修理」，但不得改动物品名。
- **`ui_tooltip`**：解释性文字。允许完整句子不同，但术语必须一致。
- **`ui_sandbox`**：设置项。标签短、固定、不能把变量/数字替换掉。
- **`ui_media`**：电视、广播、录音、印刷品。专名优先，正文允许叙事风格。

#### 2.2 内容域

- **`content_items`**：物品名、可移动物、流体、容器。`Base.*` 等 ID 和专名锁定。
- **`content_craft`**：配方、配方组、进化配方、农业、多阶段建造。材料名必须与物品表一致。
- **`content_entities`**：实体、身体部位、属性、妆容。解剖和属性术语统一。
- **`world_map`**：地名、地图标签、藏匿点、挑战出生点。地名和 ID 不翻译。
- **`system_meta`**：语言名、制作名单、幸存者姓名。默认不参与普通概念替换。

### 3. MOD 分类

`registry/mod_classes.csv` 定义 MOD 类别；后续 `mod_instances.csv` 把服务器实际 MOD 映射到这些类别。

| 类别 | 说明 | 例子 | 文本处理 |
|---|---|---|---|
| `base_game` | 原版文本 | CatLangFor42、B42Trans_CN | 原版 UI/物品/配方/地图；来源优先级 1–2 |
| `translation_only` | 纯翻译包 | CatLangFor42、CatModLangFor42 | 只提供文本，不改变玩法 |
| `mod_ui` | UI/HUD/菜单类 MOD | ModernStatus、NeatUI、CleanUI | 短标签精确匹配，按 key 级处理 |
| `mod_content` | 物品/武器/载具/农业/流体/建造 | UnifiedCarts、武器/车辆/农业 MOD | 专名锁定，通用名词走概念表 |
| `mod_world` | 地图/城镇/挑战点 | Raven Creek、Chinatown 等 | 地名锁定，正文术语一致 |
| `mod_gameplay` | 机制类 MOD | 技能/医疗/战斗/供水 | 说明文字术语一致，不随意改机制名 |
| `patch` | 定向文本/兼容补丁 | CodexPatches、UnifiedCarts-CN | 窄范围覆盖，来源优先级 4–5 |
| `own` | ServerCN 自有覆盖 | `glossary/overrides.csv` | 最高人工权威，必须写 reason |

#### 3.1 MOD 文本的边界

- 原版 UI 的 key 优先由 `base_game` 层提供；MOD 只能覆盖自己的 key 前缀，不能借同名 key 改原版 UI。
- MOD 物品/配方/载具名进入 `content_*` 或 `mod_content`，专名进入 `locked.csv`。
- MOD 地图名进入 `world_map`，地名不翻译。
- MOD 的 UI 文本进入 `mod_ui` / `ui_*`，与 base UI 共用同一张概念表，但按 key 前缀隔离。
- `patch` 只允许改目标 key；不得扩大成全量覆盖。

### 4. 来源优先级

`registry/sources.csv`：

| 优先级 | 来源 | 类型 | 规则 |
|---|---|---|---|
| 1 | CatLangFor42 | base | 原版主翻译，先写入 |
| 2 | B42Trans_CN | base | 只补缺失 key，不覆盖已有 |
| 3 | CatModLangFor42 | mod | 覆盖前两层 |
| 4 | CodexPatches | patch | 定向覆盖 |
| 5 | UnifiedCarts-CN | patch | 最高来源优先级 |
| 6 | ServerCN own | own | 构建期最后应用；需 approved/locked |

来源优先级解决“同一个 key 谁覆盖谁”；**术语表解决“同一个概念用什么词”**，两者不能混为一谈。

### 5. 构建管线

```text
sources/
  CatLangFor42
  B42Trans_CN
  CatModLangFor42
  CodexPatches
  UnifiedCarts-CN
        │
        ▼
[Ingest] 解析 JSON；容错尾逗号；记录 source/file/key
        │
        ▼
[Classify] file/key -> domain；后续补充 mod_id / key prefix
        │
        ▼
[Merge] 按文件名 + key 合并；来源优先级；B42 只补缺
        │
        ▼
[Glossary] 读取 approved concepts/variants/overrides/locked
          保护占位符、标签、颜色码、URL、ID、专名、数字
          最长匹配替换 + 二次检查
        │
        ▼
[Emit] 209 个分类 JSON
       + mods/ServerCN/42/media/fonts/CN/
        │
        ▼
[Verify] JSON 结构、key、占位符、CJK、禁用变体、字体引用
        │
        ▼
[Package] ServerCN（客户端同一份）/ 服务端 data/mods/ServerCN
```

关键模块：

| 模块 | 现状 |
|---|---|
| `registry/classify_files.py` | 已实现 209 文件域分类，0 未分类 |
| `glossary/scan_terms.py` | 已实现变体扫描和来源冲突报告 |
| `build/build_servercn.py` | 已实现解析/合并/输出；尚未加载术语表 |
| `build/verify_servercn.py` | 已实现结构/路径/字体目录校验 |
| `glossary/*.csv` | 概念、变体、覆盖、锁定表；8 个概念仍 draft |
| `mod_instances.csv` | 尚未建立，需把服务器实际 MOD 映射到类别 |

### 6. 术语应用规则（按域）

1. 先保护不可改写片段：
   - `%1`–`%9`、`%d`、`%s`、`%f`、`%%`
   - `<RGB:...>`、`<LINE>`、`<br>`、`<SIZE:...>` 等标签
   - URL、路径、`Base.*`、物品/配方 ID、数字和型号
   - `locked.csv` 中的专名
2. 按 **domain** 选择严格度：
   - `ui_shell` / `ui_hud` / `ui_actions` / `ui_sandbox`：短标签、高严格度，概念必须唯一。
   - `ui_tooltip` / `ui_media`：术语一致即可，允许完整句子差异。
   - `content_items` / `content_craft` / `content_entities`：专名锁定，通用名词用概念表。
   - `world_map`：地名锁定，正文术语一致。
   - `system_meta`：默认不动。
3. 按 `concept_id` 替换同作用域变体。
4. 最后应用 `overrides.csv` 的 `file + key` 精确覆盖。
5. 再做一次禁用变体扫描；非例外命中即构建失败。

### 7. 验收分层

| 层 | 检查 |
|---|---|
| 结构 | 209 个 JSON、key 数、UTF-8 无 BOM、key 排序、无重复 |
| UI | `ui_shell`/`ui_hud`/`ui_actions`/`ui_sandbox` 禁用变体为 0；短标签没有长句 |
| 内容 | 物品/配方/实体专名锁定；通用概念一致 |
| 地图 | 地名未变；ID 未翻译 |
| 术语 | 同一 `concept_id` 在所有域使用同一首选词；例外都有 override |
| 占位符 | `%d`/`%s`/`%1` 不丢失、不新增 |
| 字体 | `fonts.txt` 引用可解析；缺少的基础字体有明确结论 |
| 部署 | 构建不访问服务器；启用/重启必须另行批准 |

### 8. 当前缺口与下一步

1. **mod_instances.csv 未建立**：需要把服务器 90+ 个 MOD 映射到 `mod_ui` / `mod_content` / `mod_world` / `mod_gameplay`，以及对应 key 前缀。
2. **provenance 索引未落盘**：当前构建能合并，但没有保存每条 key 的 source/mod/domain；术语范围需要它。
3. **术语表未接入构建**：`build_servercn.py` 还没有读取 `concepts/variants/overrides/locked`。
4. **key 级域分类未完成**：当前只按文件分类；同一文件里可能混有 base UI、MOD UI、物品名，需要后续 key prefix 规则。
5. **字体引用待确认**：`fonts.txt` 引用的 `mainfont*`、`zomboidCode*` 不在 CN 目录，需确认基础游戏提供。

## 附录 B：官方文档、Wiki、开发文档与接口来源全文

> 以下内容是 `AGENTS.md` 的正式组成部分。`SOURCES.md` 和 `registry/references.csv` 是登记表镜像；新增来源必须先写入本附录或登记表，再使用。

> `AGENTS.md` 是唯一权威设计源。本文件是详细来源登记表，冲突时以 `AGENTS.md` 为准。

### 1. 来源优先级

1. **官方游戏文件与官方发布说明**：本地 `media/lua`、`media/scripts`、`mod.info`、官方论坛公告。
2. **Steam 平台/Workshop API**：用于校验 Workshop ID、manifest、更新时间和下载状态。
3. **PZwiki**：用于理解机制、MOD 结构、翻译目录、服务器参数；必须标注 build，不能把 Wiki 当成运行时事实。
4. **社区/反编译/个人笔记**：只能作为线索；接口签名必须回到 Lua/Java 实际实现核对。
5. **本项目自己的实验记录**：必须记录命令、版本、时间、日志和回滚点。

### 2. URL 与本地路径登记

| ID | 类型 | 地址 | 用途 | 备注 |
|---|---|---|---|---|
| `pz_official_site` | 官方 | https://projectzomboid.com/ | 版本、公告、官方入口 | 以官方公告为准 |
| `pz_forums` | 官方论坛 | https://theindiestone.com/forums/ | 发布说明、开发者回复 | 帖子可能早于当前 build |
| `pz_wiki` | Wiki | https://pzwiki.net/wiki/Project_Zomboid_Wiki | 机制/物品/地图/服务器 | 社区 Wiki，需标注 build |
| `pz_wiki_modding` | Wiki | https://pzwiki.net/wiki/Modding | MOD 结构、加载、制作 | 社区 Wiki |
| `pz_wiki_translation` | Wiki | https://pzwiki.net/wiki/Translation | 翻译键、语言目录、字体 | 社区 Wiki |
| `pz_wiki_server_settings` | Wiki | https://pzwiki.net/wiki/Server_settings | 服务器 ini/sandbox 参数 | 社区 Wiki |
| `pz_wiki_lua_api` | Wiki/API | https://pzwiki.net/wiki/Lua_(API) | Lua API、Kahlua、Java 暴露接口 | 以本地 Lua 为准 |
| `pz_wiki_events` | Wiki | https://pzwiki.net/wiki/Events | Lua 事件 | 以本地事件注册为准 |
| `steam_workshop` | 平台 | https://steamcommunity.com/app/108600/workshop/ | Workshop 总入口 | 订阅/更新 |
| `steam_workshop_item` | 平台 | https://steamcommunity.com/sharedfiles/filedetails/?id=<workshop_id> | 单个 MOD 页面 | 替换数字 ID |
| `steam_web_api` | API | https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/ | manifest/hcontent/time_updated | 不记录 API key |
| `local_game_lua` | 本地 | `/DATA/AppData/ProjectZomboid/data/media/lua` | 官方 Lua 实现 | 只读 |
| `local_game_scripts` | 本地 | `/DATA/AppData/ProjectZomboid/data/media/scripts` | 物品/配方/实体 | 只读 |
| `local_mod_info` | 本地 | `mods/*/42/mod.info` | MOD ID/版本/依赖 | 以实际文件为准 |
| `local_translation` | 本地 | `mods/*/42/media/lua/shared/Translate/CN/*.json` | 翻译键/值 | 本项目输入 |
| `local_server_logs` | 本地 | `/DATA/AppData/ProjectZomboid/data/server-console.txt` | 加载/错误/启动验收 | 只读 |

### 3. 接口资料使用规则

- **Lua API**：先看 PZwiki `Lua (API)` 和 `Events`，再回到本地 `media/lua` 的 `Events.On...`、函数签名和调用点核对。
- **Java API**：没有完整公开 Javadoc；以本地 `zombie` 类、反编译结果和实际调用为准；不把社区签名当成永久接口。
- **翻译接口**：以实际 `Translate/CN/*.json` 的 key、值和游戏 `getText` 调用为准；PZwiki 只用于解释格式。
- **服务器参数**：以 `MyZombie.ini`、`SandboxVars` 和实际 RCON/日志为准；Wiki 参数名可能随 build 变化。
- **Workshop**：用 `GetPublishedFileDetails` 和 ACF `manifest` 双向核对；不要只凭网页标题判断版本。
- **URL 记录**：任何新来源必须写入 `registry/references.csv`，包含 `last_verified`、build、用途和可信度。
- **内容摘录**：只保存必要摘录和链接，不整页复制；Wiki 内容按 CC 许可使用并保留来源。

### 4. 当前版本

- 目标游戏版本：Project Zomboid Build 42 / `42.22.2`。
- Wiki/论坛内容可能覆盖多个 build；引用时必须写 `build_scope`。
- 当前项目没有联网抓取要求；构建时只读本地来源，不访问 URL。

## 附录 C：验证与测试全文

> 以下内容是 `AGENTS.md` 的正式组成部分。`TESTING.md` 是测试矩阵镜像；所有“通过”结论必须按本附录留下证据。

> `AGENTS.md` 是唯一权威设计源。本文件是详细测试矩阵，冲突时以 `AGENTS.md` 为准。

### 0. 环境隔离

- **正式环境不做测试。** 新构建、术语、字体、MOD、配置、崩溃复现和玩法验证只在测试环境进行。
- 测试必须使用独立测试客户端、独立测试实例/目录、独立配置和测试存档；不得使用生产存档、生产 `MyZombie.ini`、生产 RCON 或生产日志作为测试依据。
- 生产环境只做经明确批准的发布和发布后验收；发布后验收不等于允许在生产上试新东西。
- 测试环境不存在、不可用或状态不明时，停止并报告，不得拿生产顶替。
- 测试报告必须注明环境；没有测试环境证据，不能写“测试通过”。

### 1. 测试层级

| 层级 | 目标 | 是否接触服务器 | 入口 |
|---|---|---|---|
| T0 静态构建 | JSON 结构、key、字体目录 | 否 | `build/build_servercn.py`、`build/verify_servercn.py` |
| T1 术语规则 | 概念/变体/覆盖/锁定/占位符保护 | 否 | `glossary/` + 单元测试 |
| T2 域分类 | 209 文件域分类、0 未分类 | 否 | `registry/classify_files.py` |
| T3 客户端离线 | 中文显示、字体、UI 无错误 | 否 | 本地 PZ 客户端 |
| T4 客户端联机 | 本地 MOD 与服务端版本一致 | 是（测试服） | 客户端 + 测试服 |
| T5 服务端测试 | 加载、存档、MOD 兼容、日志 | 是（测试实例） | 独立测试实例 |
| T6 正式服发布验收（不是测试） | 经明确批准的发布和发布后验收 | 是（生产） | 生产服，必须另行审核 |

### 2. T0 静态构建

```bash
cd /home/suntao/projects/ServerCN
/home/suntao/.venvs/cn-merge/bin/python build/build_servercn.py
/home/suntao/.venvs/cn-merge/bin/python build/verify_servercn.py
```

验收：

- 输出 JSON 文件数 ≥ 209
- key 数不低于上一基线；下降必须解释原因
- 每个文件 `json.load` 成功
- 无重复 key，key 排序，UTF-8 无 BOM，末尾换行
- 不包含 `$schema`、`_comment`、`___note_to_translators`、`_*_comment_N`
- 不出现 `%d`/`%s` 丢失或新增；`%1`–`%9` 数量与源值一致
- 不含传统中文专用字形；`zhconv` 二次转换幂等
- 输出目录不含来源名泄漏
- 字体目录存在，`fonts.txt` 可解析；缺失基础字体有明确结论

### 3. T1 术语规则

至少覆盖以下单元测试：

1. **保护**：`%1`、`%d`、`<LINE>`、`<RGB:...>`、URL、`Base.*`、数字和专名不被替换。
2. **最长匹配**：「抗抑郁药」不能被「抑郁」变体误替换。
3. **scope**：`Moodles_Unhappy*` 的替换不影响 `Depression*`。
4. **override**：`file + key` 覆盖优先于概念/变体替换。
5. **状态门**：`draft` 不进入构建；`approved`/`locked` 才生效。
6. **幂等**：同一输入连续构建两次，输出字节一致。
7. **失败即失败**：未批准的变体、冲突或格式错误必须让构建失败，不能静默跳过。

建议目录：

```text
tests/
  test_protect.py
  test_scope.py
  test_override.py
  test_idempotent.py
```

### 4. T2 域分类

```bash
/home/suntao/.venvs/cn-merge/bin/python registry/classify_files.py
```

验收：

- 209 个输出 JSON 全部有 domain
- `uncategorized` 必须为 0；若非 0，先人工确认再改规则
- `reports/domain_summary.csv` 与 `reports/file_taxonomy.csv` 可复算
- UI/菜单/内容/地图/系统域与 `ARCHITECTURE.md` 一致

### 5. T3 客户端离线测试

#### 5.1 环境

- 使用**干净的测试用 PZ 客户端配置**，不要直接拿正式存档试。
- 暂时禁用 CatLangFor42、B42Trans_CN、CatModLangFor42、Codex、UnifiedCarts-CN，只启用 `ServerCN`。
- 安装：把 `mods/ServerCN` 放到客户端 `Zomboid/mods/ServerCN`。
- 字体：确认 `ServerCN/42/media/fonts/CN/` 存在；测试 1x/2x/3x/4x 缩放。
- 记录客户端 `console.txt` 和截图。

#### 5.2 必测界面

| 区域 | 检查 |
|---|---|
| 主菜单/选项 | 按钮短标签、设置项、无英文残留、无截断 |
| HUD/状态 | 生命/体力/饥饿/口渴/情绪/感染等状态词一致 |
| Moodle | Unhappy 与 Depression 分开；等级描述可读 |
| 右键菜单 | 打开/关闭/使用/装备/拆除/修理等动作动词一致 |
| 物品栏 | 物品名、容器名、流体名、工具提示 |
| 制作/配方 | 配方名、材料名、制作按钮、分类 |
| 沙盒/设置 | 选项标签、tooltip、默认值、变量未被替换 |
| 地图/地点 | 地名、地图标签、藏匿点、挑战点未被误译 |
| 媒体 | 电视/广播/印刷/录音文本；专名保留 |
| MOD UI | 已装 UI MOD 的面板、按钮、菜单、tooltip |
| 字体 | 中文无方块/乱码/重叠；长文本换行正常 |

#### 5.3 验收

- `console.txt` 无翻译相关 ERROR；`%d`/`%s` 不再每帧刷屏。
- 同一概念跨 Moodle/UI/物品/Tooltip 一致。
- 没有按键丢失、界面截断、字体 tofu。
- 与基线相比，启动时间和 FPS 无明显恶化；记录数值。
- 截图至少覆盖主菜单、HUD/Moodle、右键菜单、物品栏、制作、沙盒、地图。

### 6. T4/T5 服务端测试

**禁止直接在生产服试。** 先使用独立测试实例或复制出的测试目录；任何停服/重启/改配置都必须按 `AGENTS.md` 第 0 节审核。

#### 6.1 测试前

- 备份 `MyZombie.ini`、`SandboxVars`、`mods/ServerCN`、必要存档。
- 记录当前 `Mods` / `WorkshopItems`、启动时间、在线人数。
- 测试服只启用 `ServerCN`，不启用外部汉化包。
- 客户端安装同一份 ServerCN。

#### 6.2 启动验收

- 日志出现 `loadMods(...)`，MOD 数符合配置。
- 出现 `SERVER STARTED`。
- `stats version` 为 `42.22.2`（或当前目标版本）。
- 启动后 `ERROR` / `Exception` 为 0；已知 PZO Kahlua 告警单独记录。
- 客户端能连接，版本校验通过；无“MOD 版本不匹配”。

#### 6.3 功能验收

- 进入已有角色和基地；物品栏、容器、载具、建筑不缺失。
- 打开 UI、Moodle、制作、沙盒、地图，中文正常。
- 客户端 `console.txt` 无翻译相关错误。
- 服务端 `server-console.txt` 无 `cannot create item`、翻译 JSON 解析错误、缺失 key 警告。
- 保存并重新进入后状态保持。

### 7. T6 正式服发布验收门（不是测试）

只有同时满足才允许进入生产：

- T0/T1/T2 全部通过。
- T3 客户端截图/日志通过。
- T4/T5 测试服通过。
- 术语表关键概念已 `approved`；`locked.csv` 已确认。
- 有回滚点：配置、MOD 目录、必要存档。
- 用户明确批准停服/重启/部署。
- 部署后按 `AGENTS.md` 要求核对启动日志、RCON、客户端进服。

### 8. 证据与报告

每次测试报告必须写：

1. 测试日期、游戏 build、ServerCN 版本。
2. 使用的客户端/服务端/测试服路径。
3. 执行的命令与结果。
4. 日志截取（错误、启动、加载）。
5. 截图路径或附件。
6. 通过/失败结论；失败项和下一步。
7. 回滚点。

没有证据不能写“通过”。
