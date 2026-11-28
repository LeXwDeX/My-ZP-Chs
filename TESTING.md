# TESTING — 构建、客户端、服务端验证方案

> `AGENTS.md` 是唯一权威设计源。本文件是详细测试矩阵，冲突时以 `AGENTS.md` 为准。

## 0. 环境隔离（先读）

- **正式环境不做测试。** 所有新构建、术语、字体、MOD、配置、崩溃复现和玩法验证只在测试环境进行。
- 使用独立测试客户端、独立测试实例/测试目录、独立配置和测试存档；不得使用生产存档、生产 `MyZombie.ini`、生产 RCON 或生产日志作为测试依据。
- 生产环境只做经明确批准的发布和发布后验收；发布后验收不等于允许在生产上试新东西。
- 测试环境不存在、不可用或状态不明时，停止并报告，不得拿生产顶替。
- 测试报告必须注明环境；没有测试环境证据，不能写“测试通过”。

## 1. 测试层级

| 层级 | 目标 | 是否接触服务器 | 入口 |
|---|---|---|---|
| T0 静态构建 | JSON 结构、key、字体目录 | 否 | `build/build_servercn.py`、`build/verify_servercn.py` |
| T1 术语规则 | 概念/变体/覆盖/锁定/占位符保护 | 否 | `glossary/` + 单元测试 |
| T2 域分类 | 209 文件域分类、0 未分类 | 否 | `registry/classify_files.py` |
| T3 客户端离线 | 中文显示、字体、UI 无错误 | 否 | 本地 PZ 客户端 |
| T4 客户端联机 | 本地 MOD 与服务端版本一致 | 是（测试服） | 客户端 + 测试服 |
| T5 服务端测试 | 加载、存档、MOD 兼容、日志 | 是（测试实例） | 独立测试实例 |
| T6 正式服 | 经明确批准的发布 | 是（生产） | 生产服，必须另行审核 |

## 2. T0 静态构建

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
- `build/check_placeholders.py --strict` 通过；可疑 token 必须清零或有明确 white-list
- 不含传统中文专用字形；`zhconv` 二次转换幂等
- 输出目录不含来源名泄漏
- 字体目录存在，`fonts.txt` 可解析；缺失基础字体有明确结论

## 3. T1 术语规则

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

## 4. T2 域分类

```bash
/home/suntao/.venvs/cn-merge/bin/python registry/classify_files.py
```

验收：

- 209 个输出 JSON 全部有 domain
- `uncategorized` 必须为 0；若非 0，先人工确认再改规则
- `reports/domain_summary.csv` 与 `reports/file_taxonomy.csv` 可复算
- UI/菜单/内容/地图/系统域与 `ARCHITECTURE.md` 一致

## 5. T3 客户端离线测试

### 5.1 环境

- 使用**干净的测试用 PZ 客户端配置**，不要直接拿正式存档试。
- 暂时禁用 CatLangFor42、B42Trans_CN、CatModLangFor42、Codex、UnifiedCarts-CN，只启用 `ServerCN`。
- 安装：把 `mods/ServerCN` 放到客户端 `Zomboid/mods/ServerCN`。
- 字体：确认 `ServerCN/42/media/fonts/CN/` 存在；测试 1x/2x/3x/4x 缩放。
- 记录客户端 `console.txt` 和截图。

### 5.2 必测界面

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

### 5.3 验收

- `console.txt` 无翻译相关 ERROR；`%d`/`%s` 不再每帧刷屏。
- 同一概念跨 Moodle/UI/物品/Tooltip 一致。
- 没有按键丢失、界面截断、字体 tofu。
- 与基线相比，启动时间和 FPS 无明显恶化；记录数值。
- 截图至少覆盖主菜单、HUD/Moodle、右键菜单、物品栏、制作、沙盒、地图。

## 6. T4/T5 服务端测试

**禁止直接在生产服试。** 先使用独立测试实例或复制出的测试目录；任何停服/重启/改配置都必须按 `AGENTS.md` 第 0 节审核。

### 6.1 测试前

- 备份 `MyZombie.ini`、`SandboxVars`、`mods/ServerCN`、必要存档。
- 记录当前 `Mods` / `WorkshopItems`、启动时间、在线人数。
- 测试服只启用 `ServerCN`，不启用外部汉化包。
- 客户端安装同一份 ServerCN。

### 6.2 启动验收

- 日志出现 `loadMods(...)`，MOD 数符合配置。
- 出现 `SERVER STARTED`。
- `stats version` 为 `42.22.2`（或当前目标版本）。
- 启动后 `ERROR` / `Exception` 为 0；已知 PZO Kahlua 告警单独记录。
- 客户端能连接，版本校验通过；无“MOD 版本不匹配”。

### 6.3 功能验收

- 进入已有角色和基地；物品栏、容器、载具、建筑不缺失。
- 打开 UI、Moodle、制作、沙盒、地图，中文正常。
- 客户端 `console.txt` 无翻译相关错误。
- 服务端 `server-console.txt` 无 `cannot create item`、翻译 JSON 解析错误、缺失 key 警告。
- 保存并重新进入后状态保持。

## 7. T6 正式服发布门

只有同时满足才允许进入生产：

- T0/T1/T2 全部通过。
- T3 客户端截图/日志通过。
- T4/T5 测试服通过。
- 术语表关键概念已 `approved`；`locked.csv` 已确认。
- 有回滚点：配置、MOD 目录、必要存档。
- 用户明确批准停服/重启/部署。
- 部署后按 `AGENTS.md` 要求核对启动日志、RCON、客户端进服。

## 8. 证据与报告

每次测试报告必须写：

1. 测试日期、游戏 build、ServerCN 版本。
2. 使用的客户端/服务端/测试服路径。
3. 执行的命令与结果。
4. 日志截取（错误、启动、加载）。
5. 截图路径或附件。
6. 通过/失败结论；失败项和下一步。
7. 回滚点。

没有证据不能写“通过”。
