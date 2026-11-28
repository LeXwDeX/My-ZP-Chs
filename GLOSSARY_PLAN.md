# ServerCN 术语统一方案

## 目标

让游戏内**同一个概念**在所有位置显示**同一个中文词**；不是简单地把所有相近词强行替换成同一个字面。

例如：

- `Unhappy` / `Unhappiness`（游戏情绪）统一为一个词
- `Depression`（医学状态）可以保留另一个词，但必须与上面的概念区分
- `Zombie` 统一为「僵尸」，不再混用「丧尸」
- 同一个词在不同 MOD 里的译法，必须服从同一张术语表

最终只产出一个自用 MOD：`ServerCN`，包含文本和字体，不再依赖 CatLang / CatModLang / B42Trans / Codex / UnifiedCarts-CN。

## 为什么不能直接全局替换

1. 中文没有词边界，直接替换会把「抗抑郁药」里的「抑郁」误改成别的词。
2. 同一个英文词可能有多个义项，例如 `Unhappy` 和 `Depression` 不是同一个概念。
3. 专有名词、物品 ID、颜色代码、`%1` 占位符、`<br>`、URL 都不能被替换。
4. 同一个中文词可能在不同上下文里承担不同词性，必须允许按 key/scope 设置例外。

因此采用：

- **概念表（concept）**：英文概念 → 唯一首选中文
- **变体表（variant）**：旧译/异体/禁用译法 → 对应概念
- **覆盖表（override）**：特定文件、特定 key 的例外
- **锁定表（locked）**：人名、地名、物品专名、不可翻译内容

## 数据表设计

### 1. `glossary/concepts.csv`

| 字段 | 说明 |
|---|---|
| `concept_id` | 稳定英文 ID，例如 `unhappy`、`zombie` |
| `english` | 规范英文词/短语 |
| `preferred_zh` | 唯一首选简体中文 |
| `pos` | 词性 |
| `domain` | Moodle / UI / Item / Medical / Vehicle / Water 等 |
| `scope` | `global` 或限定文件/前缀 |
| `definition` | 简短定义，防止把不同概念合并 |
| `status` | draft / approved / locked |
| `notes` | 选择理由、官方译名来源 |

### 2. `glossary/variants.csv`

| 字段 | 说明 |
|---|---|
| `concept_id` | 归属概念 |
| `variant` | 现有译法或错误译法 |
| `action` | replace / forbid / allow |
| `scope` | 全局或限定范围 |
| `reason` | 为什么替换/禁用 |

### 3. `glossary/overrides.csv`

| 字段 | 说明 |
|---|---|
| `file` | 例如 `Moodles.json` |
| `key` | 精确翻译 key |
| `value` | 该 key 的最终中文 |
| `concept_id` | 关联概念，可为空 |
| `reason` | 为什么这个 key 不吃全局替换 |

### 4. `glossary/locked.csv`

| 字段 | 说明 |
|---|---|
| `term` | 不允许替换的词 |
| `scope` | 文件/前缀/全局 |
| `reason` | 人名、地名、品牌、物品专名等 |

## 示例（草案，待确认）

| concept_id | english | preferred_zh | 说明 |
|---|---|---|---|
| `unhappy` | Unhappy / Unhappiness | 忧郁 | 游戏情绪 Moodle；与医学抑郁分开 |
| `depression` | Depression | 抑郁 | 医学/状态概念；`抗抑郁药` 保持 |
| `zombie` | Zombie | 僵尸 | 统一，不再用「丧尸」 |
| `backpack` | Backpack | 背包 | 与「容器」区分 |
| `container` | Container | 容器 | 泛指存储容器 |
| `skill` | Skill | 技能 | 与「特质」区分 |
| `trait` | Trait | 特质 | 角色特质 |
| `infection` | Infection | 感染 | 伤口/疾病语境 |
| `bandage` | Bandage | 绷带 | 医疗物品 |
| `antibiotics` | Antibiotics | 抗生素 | 医疗物品 |

> `unhappy` 和 `depression` 是否要合并成一个中文词，需要你确认；我倾向保留两个概念，避免把游戏情绪和医学状态混为一谈。

## 构建流程

### Phase 0：冻结与盘点

- 冻结当前 5 个来源：CatLangFor42、B42Trans_CN、CatModLangFor42、CodexPatches、UnifiedCarts-CN
- 统计 344 个源文件、约 40 万条最终键
- 记录每条的来源、文件名、key、中文值
- 不做全局替换，不改服务器

### Phase 1：生成术语候选

- 按文件名/前缀分组：`Moodles_`、`Tooltip_`、`ItemName`、`UI_`、`IGUI_`、`Sandbox_` 等
- 从英文 key、MOD 英文名、物品 ID 中提取候选概念
- 对中文值做变体统计，找出：
  - 同一概念多个译法
  - 同一中文对应多个英文概念
  - 高频词、UI 必现词、医疗/情绪/物品关键词
- 输出 `reports/term-candidates.csv` 和 `reports/conflicts.csv`

### Phase 2：人工定表

- 先做高影响词：情绪、医疗、UI、物品、制作、载具、供水
- 每个概念确定一个首选词
- 对多义词拆成多个 concept_id
- 对专名和不可译内容写入 locked 表
- 只有 `approved` 的术语才允许进入构建

### Phase 3：应用到翻译

- 先按原有优先级合并 5 个来源
- 再对每条翻译做：
  1. 保护占位符、HTML、颜色码、URL、ID、专名
  2. 最长匹配替换变体
  3. 应用 key 级覆盖
  4. 二次检查禁用词
- 不使用逐帧 Lua，不引入运行时词典；全部在构建期完成

### Phase 4：验收

- 禁用变体在非例外范围内为 0
- 同一概念在 `Moodles/UI/ItemName/Tooltip` 中一致
- 不出现 `%d`、`%s` 等错误占位符
- 抽样检查中文 UI、物品、情绪、医疗、制作菜单
- 生成构建差异报告，人工抽查后再打包

### Phase 5：打包为一个 MOD

- `ServerCN/42/mod.info`
- `ServerCN/42/media/lua/shared/Translate/CN/*.json`
- `ServerCN/42/media/fonts/CN/*`（字体，保证不依赖其他汉化包）
- 服务端 `data/mods/ServerCN`，客户端安装同一份
- 启用前备份配置；需要重启才生效

## 当前状态

- 已有文本合并原型：209 个 JSON、400,396 条、约 31 MB
- 已准备字体：CatLang 的 `CN` 字体约 212 MB
- **尚未把 ServerCN 加入服务器 Mods，也未重启**
- 当前服务器仍使用 CatLangFor42 + CatModLangFor42 等原有汉化链
- 先完成术语表，再重新生成最终 `ServerCN`，避免把不一致的旧译直接固化

## 需要你确认的两点

1. 是否接受「按概念统一，而不是按字面强行统一」：`Unhappy` 和 `Depression` 可以分别译为「忧郁」「抑郁」。
2. 第一版术语表先覆盖高频/高影响词（情绪、医疗、UI、物品、制作、载具、供水），还是一次性全量扫描 40 万条？
