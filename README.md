# ServerCN — Project Zomboid Build 42 自用简体中文汉化

这是给自建 Project Zomboid Build 42 服务器使用的**单个**简体中文汉化 MOD 工作区。目标不是把几个汉化包简单拼在一起，而是按“概念”统一术语，最终产出可独立安装的 `ServerCN`：文本 + 字体都自带，运行时不依赖 CatLang、B42Trans、CatModLang、CodexPatches 或 UnifiedCarts-CN。

## 当前状态（2026-11-28）

- 5 个来源已盘点：344 个 CN JSON、448,816 个源 key、约 33.71 MiB。
- 已有 ServerCN 原型：209 个 JSON、400,396 个 key、约 30.16 MiB；字体 310 个文件、约 210.59 MiB。
- 术语表有 8 个概念，但**全部是 `draft`**，尚未被构建流程应用。
- `overrides.csv` 为空，`locked.csv` 只有表头。
- 构建/校验/扫描脚本的根路径已修复，`mods/ServerCN` 可由 `build/build_servercn.py` 复现；最近一次校验 `RESULT: PASS`。
- **服务器没有启用 ServerCN，没有重启，也没有修改任何服务器配置。**

## 目录怎么看

```text
ServerCN/
  AGENTS.md       工作规则和不可违反的边界，先读这个
  ARCHITECTURE.md UI/菜单/内容/MOD 分层架构
  SOURCES.md      官方文档、Wiki、开发文档、接口 URL 与来源规则
  TESTING.md      构建、客户端、服务端验证矩阵
  ASSETS.md       大型资产与 Git 边界说明
  ROBUSTNESS.md   公共鲁棒性层的吸收模式、API、性能不变量
  TASKS.md        分阶段任务、输入输出、验收标准、当前状态
  INVENTORY.md    来源包/字体/原型/术语表/报告的详细盘点
  README.md       本文件
  GLOSSARY_PLAN.md  历史术语方案
  DESIGN.md       历史实现说明（旧路径，部分内容已过时）
  sources/        5 个冻结来源包，构建唯一输入，不修改
  mods/           已安装 MOD 副本 + mods/ServerCN 原型 + mods/ServerCN_MenuFont 初级包
  build/          构建与校验脚本
  tests/          鲁棒性层与构建单测
  glossary/       概念表、变体表、覆盖表、扫描脚本
  registry/       域分类、MOD 类别、来源优先级、分类脚本
  reports/        术语扫描、key 冲突、域汇总报告
```

## 建议阅读顺序

1. `AGENTS.md`：知道哪些事绝对不能做。
2. `ARCHITECTURE.md`：理解 UI/菜单/内容/MOD 的分层与数据流。
3. `SOURCES.md`：查官方文档、Wiki、API 和本地文件来源。
4. `TESTING.md`：按 T0–T6 验证，不凭感觉宣布通过。
5. `INVENTORY.md`：知道每个包是什么、多大、优先级如何。
6. `TASKS.md`：知道现在做到哪、下一步做什么。
7. `GLOSSARY_PLAN.md`：理解“按概念统一”的设计初衷。
8. 需要改代码时再看 `build/`、`registry/` 和 `glossary/scan_terms.py`。

## 下一步做什么

当前最关键的顺序：

1. Git 已初始化（`main`，初始提交 `bda69d1`）；`mods/`、`sources/` 为本地大型资产，不入 Git。改脚本和术语表前先提交当前基线。
2. 修复三个脚本的路径：构建写 `mods/ServerCN`，校验读 `mods/ServerCN`，扫描读 `mods/ServerCN` 并写 `reports/`。
3. 让术语扫描从 `concepts.csv` / `variants.csv` 读取规则，重新生成可信报告。
4. 人工批准第一批高影响概念，补 `locked.csv` 和必要的 `overrides.csv`。
5. 把术语表接入构建，先小样本验证，再全量构建和验收。
6. 客户端试运行通过后，再经明确批准做服务端试运行。

## 构建/校验命令（修复路径后）

```bash
cd /home/suntao/projects/ServerCN

/home/suntao/.venvs/cn-merge/bin/python glossary/scan_terms.py
/home/suntao/.venvs/cn-merge/bin/python build/build_servercn.py
/home/suntao/.venvs/cn-merge/bin/python build/verify_servercn.py
/home/suntao/.venvs/cn-merge/bin/python build/build_menu_font.py
/home/suntao/.venvs/cn-merge/bin/python build/verify_menu_font.py
```

注意：这些脚本都会写磁盘，`scan_terms.py` 会覆盖 `reports/`，两个 build 脚本会覆盖各自 MOD 输出。在路径修复和备份完成前不要盲目运行。

## 三条硬规则

- `AGENTS.md` 是**唯一权威设计源**；`ARCHITECTURE.md`、`TASKS.md` 等是详细参考，冲突时以 `AGENTS.md` 为准。
- 只改翻译值，不改 key；占位符、标签、颜色码、URL、数字、专名必须原样保留。
- 只应用 `approved`/`locked` 术语；`draft` 不进入构建。
- 未经批准不碰服务器、不重启、不修改 `MyZombie.ini`、不删除 `sources/`。
- **正式环境不做测试**；所有测试只在独立测试环境进行，生产只做经批准的发布和发布后验收。
- 任何会违反上述设计的操作，必须停止任务、报告影响并等待审核。
