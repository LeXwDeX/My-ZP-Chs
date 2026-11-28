# SOURCES — 官方文档、Wiki、开发文档与接口来源

> `AGENTS.md` 是唯一权威设计源。本文件是详细来源登记表，冲突时以 `AGENTS.md` 为准。

## 1. 来源优先级

1. **官方游戏文件与官方发布说明**：本地 `media/lua`、`media/scripts`、`mod.info`、官方论坛公告。
2. **Steam 平台/Workshop API**：用于校验 Workshop ID、manifest、更新时间和下载状态。
3. **PZwiki**：用于理解机制、MOD 结构、翻译目录、服务器参数；必须标注 build，不能把 Wiki 当成运行时事实。
4. **社区/反编译/个人笔记**：只能作为线索；接口签名必须回到 Lua/Java 实际实现核对。
5. **本项目自己的实验记录**：必须记录命令、版本、时间、日志和回滚点。

## 2. URL 与本地路径登记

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

## 3. 接口资料使用规则

- **Lua API**：先看 PZwiki `Lua (API)` 和 `Events`，再回到本地 `media/lua` 的 `Events.On...`、函数签名和调用点核对。
- **Java API**：没有完整公开 Javadoc；以本地 `zombie` 类、反编译结果和实际调用为准；不把社区签名当成永久接口。
- **翻译接口**：以实际 `Translate/CN/*.json` 的 key、值和游戏 `getText` 调用为准；PZwiki 只用于解释格式。
- **服务器参数**：以 `MyZombie.ini`、`SandboxVars` 和实际 RCON/日志为准；Wiki 参数名可能随 build 变化。
- **Workshop**：用 `GetPublishedFileDetails` 和 ACF `manifest` 双向核对；不要只凭网页标题判断版本。
- **URL 记录**：任何新来源必须写入 `registry/references.csv`，包含 `last_verified`、build、用途和可信度。
- **内容摘录**：只保存必要摘录和链接，不整页复制；Wiki 内容按 CC 许可使用并保留来源。

## 4. 当前版本

- 目标游戏版本：Project Zomboid Build 42 / `42.22.2`。
- Wiki/论坛内容可能覆盖多个 build；引用时必须写 `build_scope`。
- 当前项目没有联网抓取要求；构建时只读本地来源，不访问 URL。
