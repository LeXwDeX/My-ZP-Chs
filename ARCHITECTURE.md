# ServerCN 架构设计

> 本文件是 `AGENTS.md` 的详细参考，不是权威设计源。两者冲突时以 `AGENTS.md` 为准；本文件未覆盖的设计点，必须先由用户审核并写入 `AGENTS.md`，不得自行补设计。

本文件把“游戏 UI / 菜单 / 内容 / MOD / 术语”拆成互相独立的维度，避免再把所有汉化包混成一锅。

## 1. 四个正交维度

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

## 2. 游戏域（UI / 菜单 / 内容分开）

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

### 2.1 UI 与菜单的区别

- **`ui_shell`**：主菜单、选项、前端按钮。短、固定、不能有同义词。
- **`ui_hud`**：游戏内 HUD、状态条、Moodle、角色面板。概念必须唯一，例如 Moodle 的 `Unhappy` 和医学 `Depression` 分开。
- **`ui_actions`**：右键动作、交互菜单。动词统一，例如「打开/关闭/使用/装备/拆除/修理」，但不得改动物品名。
- **`ui_tooltip`**：解释性文字。允许完整句子不同，但术语必须一致。
- **`ui_sandbox`**：设置项。标签短、固定、不能把变量/数字替换掉。
- **`ui_media`**：电视、广播、录音、印刷品。专名优先，正文允许叙事风格。

### 2.2 内容域

- **`content_items`**：物品名、可移动物、流体、容器。`Base.*` 等 ID 和专名锁定。
- **`content_craft`**：配方、配方组、进化配方、农业、多阶段建造。材料名必须与物品表一致。
- **`content_entities`**：实体、身体部位、属性、妆容。解剖和属性术语统一。
- **`world_map`**：地名、地图标签、藏匿点、挑战出生点。地名和 ID 不翻译。
- **`system_meta`**：语言名、制作名单、幸存者姓名。默认不参与普通概念替换。

## 3. MOD 分类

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

### 3.1 MOD 文本的边界

- 原版 UI 的 key 优先由 `base_game` 层提供；MOD 只能覆盖自己的 key 前缀，不能借同名 key 改原版 UI。
- MOD 物品/配方/载具名进入 `content_*` 或 `mod_content`，专名进入 `locked.csv`。
- MOD 地图名进入 `world_map`，地名不翻译。
- MOD 的 UI 文本进入 `mod_ui` / `ui_*`，与 base UI 共用同一张概念表，但按 key 前缀隔离。
- `patch` 只允许改目标 key；不得扩大成全量覆盖。

## 4. 来源优先级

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

## 5. 构建管线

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

## 6. 术语应用规则（按域）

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

## 7. 验收分层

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

## 8. 当前缺口与下一步

1. **mod_instances.csv 未建立**：需要把服务器 90+ 个 MOD 映射到 `mod_ui` / `mod_content` / `mod_world` / `mod_gameplay`，以及对应 key 前缀。
2. **provenance 索引未落盘**：当前构建能合并，但没有保存每条 key 的 source/mod/domain；术语范围需要它。
3. **术语表未接入构建**：`build_servercn.py` 还没有读取 `concepts/variants/overrides/locked`。
4. **key 级域分类未完成**：当前只按文件分类；同一文件里可能混有 base UI、MOD UI、物品名，需要后续 key prefix 规则。
5. **字体引用待确认**：`fonts.txt` 引用的 `mainfont*`、`zomboidCode*` 不在 CN 目录，需确认基础游戏提供。
