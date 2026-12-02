# Findings

## 2026-12-02（退役需第三方注册密钥的技能；金融组合 key 政策改硬过滤）

- **裁定**（用户 2026-12-02：“需要注册密钥的归档，不再进行展示”）：canslim-screener、vcp-screener、finviz-screener、theme-detector、value-dividend-screener（FMP / FINVIZ），alphagbm-options-strategy、alphagbm-bps-backtest（ALPHAGBM）出库。`TUSHARE_TOKEN` 类技能（position-sizer、alphaear-reporter、data-quality-checker）用户持有密钥且可用，不在范围内。
- **阻塞与顺序**：`remove_skill` 对 7 个全部抛 `refusing to prune profile-referenced skill ... profile:finance:suite:finance-investment-standard`，写盘前即拒绝，仓库零改动。原因是 `profiles/finance.json` 用 `skill_suites` 引用整份金融组合，组合成员都被算作 profile 引用；而组合由 `generate_finance_suite.py` 从目录生成，候选要求本地目录存在。正确顺序：改生成器候选表 → 重生成组合 → 再 `remove_skill`。没有给 `remove_skill` 加人工绕过开关。
- **政策变更**：`pick_best` 原先只给第三方密钥候选扣 12 分，现在直接跳过（LLM key、GitHub token、`TUSHARE_TOKEN` 豁免）。只删 7 个不够：期权位会顶上来同样要 FMP 的 options-strategy-advisor。4 个筛选位删掉（没有无钥匙候选），theme-research 与 backtest-engine 的 alphagbm 候选删掉，组合 28→22。
- **未动的**：`catalog/suites/alphagbm.json` 是 `installable: false` 的上游参考清单，保持原样。`docs/generated/finance-skills-mapping.md` 与 `catalog/tushare-finance-routing.json` 是 8 月一次性产物，当前无脚本重生成，按“生成物不手改”未动，里面仍有这 7 个的旧条目——README 仍链接前者，需要决定是补生成脚本还是撤链接。
- **目录里其余同类**（同日第二轮，用户裁定“归档”）：39 个出库，退役表 145→184，目录 325→286。FMP 15、ALPHAGBM 13、AGENTMAIL 3、PAPERLESS 2，其余为单个（tavily-search、lark-calendar、media-downloader、finance-sentiment、openclaw-stock-data-skill 等）。目录里带 api-key 的技能从 73 降到 35（声明 key 的共 38 个）：35 个只声明大模型 key 或 GitHub token，10 个只用 `TUSHARE_TOKEN`，余下就是未动的 3 个。
- **保留未动的 3 个**：`baoyu-image-gen` 声明 10 个 key、全部是大模型或模型托管类（GOOGLE_API_KEY、AZURE_OPENAI_API_KEY、ARK_API_KEY、ZAI_API_KEY、REPLICATE_API_TOKEN 等），键名不在豁免表才被算作第三方 key；`ima` 被权威能力位 `ima_notes_knowledge` 引用，`baoyu-post-to-wechat` 在 profile `creator_cn` 的 extra_skills 里，`remove_skill` 对两者都会拒绝，且退役等于改能力位 / profile 裁定，留待用户决定。
- **README 撤链**（用户裁定）：`docs/generated/finance-skills-mapping.md` 的 3 处链接从 `generate_enriched_catalog.py` 删除并重生成，文件保留为无链接的历史产物。`catalog/tushare-finance-routing.json` 仍被生成器读作 Tushare 路由注解，未动。
- **软提及**：3 个在库技能的 SKILL.md 提到已归档技能（见 handoff），属说明文字，不是运行依赖，未改上游正文。
- **门禁**：audit 325/319 各类问题 0，category drift 0，syntax 1303 py + 404 js 错误 0，risk 16=16 new 0（基线剪掉 vcp-screener 已归档测试文件的 `rm -rf /` 一条），inventory 462 目录，12 个测试文件 86 用例全过。
## 2026-12-02（uzi-skill 本地补丁：股东户数错数据 + 冷启动 10 分钟）

- **问题**：uzi-skill v3.9.2 的 `skills/default/uzi-skill/skills/deep-analysis/scripts/fetch_capital_flow.py` 调 `ak.stock_zh_a_gdhs(symbol=ti.code)`，而该参数只接受季度日期。实测它逐页拉全市场 903 页（约 5.5 分钟，每只股票重拉、不缓存），返回的是别的股票：600519.SH 报告里的股东户数是 301611、301501 的数据。同文件 `_holders_trend` 读的是不存在的键 `股东户数`，所以永远输出"基本持平"。再叠加 `detect_quant_signal` 串行查最多 80 只基金的前十大重仓（首次约 4 分钟，按季度缓存），lite 档冷启动要 10 分钟以上，并非其标注的 1-2 分钟。不是死锁。
- **裁定**：本地补丁入库（用户 2026-12-02 决定）。这与 2026-11 对 huashu-design "不本地改、向上游提" 的口径不同，理由是这里产出的是错数据，而不只是一条风险提示。
- **改动**：新增 `_holder_history`，按 `SECURITY_CODE` 直查东财 `RPT_HOLDERNUM_DET`（单次请求 0.2 秒）；`_holders_trend` 改读 `股东户数-本次`。下游 `dim_viz.py` 只用这一个键，格式不变。
- **验证**：采集阶段约 400 秒降到 60 秒；000858.SZ 无缓存冷启动 79 秒出报告（带 `UZI_QUANT_WORKERS=4`，该股与已缓存基金有重叠，提速不能全算在并行上）；修复后三只股票的 `holder_count_history` 只含本股记录。只测了 lite 档，medium/deep 未重测。
- **后果与守卫**：已提交的补丁不在 `git_local_changes()` 里，上游一旦改动该文件，`check_upstream_updates.py --apply` 会直接覆盖、不报冲突。新增 `tests/test_vendored_patch_guard.py`，只断言那句错误调用不存在：上游原样回来时第 9 步阻断，上游自行修复则通过。根治应向上游 `wbh604/UZI-Skill` 提交。
- **门禁**：audit 四类计数全 0，syntax 1437 py + 404 js 错误 0，risk 17=17 new 0，12 个测试文件 86 用例全过。

## 2026-12-01（治理硬化：归档 prune、事务同步、权威 capability 与 payload 账目）

本轮把仓库结构评审的 P0/P1/P2 建议全部落地，验证只使用隔离测试与离线门禁；没有执行真实 live prune，也没有联网应用上游同步。

- **P0｜prune 改为归档式退役。** `remove_skill` 先把 payload 移到被忽略的 `archive/skills/<date>/<skill-id>/`，再写 `catalog/retired-skills.json` 并清理活跃注册表与 origin override。catalog、override、退役表或目录移动任一步失败都会恢复原状。capability/profile 反向引用保护使被安装契约使用的技能无法自动出库，报告记录 blocked 原因。
- **P0｜上游 `--apply` 事务化。** 新增 `catalog/upstream-sync-baseline.json` 与被忽略的 `.upstream-sync-staging/`。所有来源先规划，再 staging 下载并校验 Git blob hash，最后逐目录原子替换；任一 error/conflict 整体不提交。覆盖或删除前检查 Git dirty/untracked 路径与 baseline 哈希；上游删除只清理 baseline 跟踪且本地未修改的文件，本地独有文件保留。提交失败回滚目录、SOURCE.txt、origin override 与 baseline。
- **P1｜catalog 权威源统一。** 新增 `profiles/capabilities.json`，42 个稳定 capability 裁定为 22 skill / 4 native / 16 reference。profile 解析不再回退到陈旧 legacy 技能，只安装活跃注册表且本地有 SKILL.md 的目标；native/reference 不安装。`catalog/skills.json` 重成为 22 个 skill 目标的生成兼容视图，enriched catalog 携带同一份权威映射，audit 增加 profile/compatibility 契约检查。
- **P1｜payload 账目补齐。** 新增 `catalog/payload-inventory.json` 与 `scripts/inventory_skill_payloads.py`，469 个本地目录分类为 332 installable、129 quarantine、6 suite、2 reference。周度第 6 步重生成，第 9 步 `--check` 阻断过期账目。
- **P1｜套件可安装性显式化。** `alphagbm`、`anthropic-financial-services`、`dasheng-media-workflow`、`llmquant` 设为参考套件；`day1global-skills`、`finance-investment-standard`、`gsap-skills`、`uzi-skill` 设为可安装。安装器拒绝 target=source，参考套件不落盘，可安装套件在创建目标目录前预检全部成员。
- **P2｜license 硬门槛与报告降噪。** 自动入库 license 白名单为 MIT、Apache-2.0、BSD-3-Clause、BSD-2-Clause、ISC、MPL-2.0；未知或 NOASSERTION 不可自动导入。上游与审计 latest 报告除时间戳外内容不变时保留旧时间戳，避免纯噪音 diff。
- **兼容工具收口。** `build_skills_directory.py` 改读权威 capability map；README 已由主生成器接管，旧标记不存在时不再失败。`sync-upstream.sh` 只同步 22 个 capability skill 目标，发布白名单补入 `profiles/`。

验证：audit 332/326，missing / duplicate / missing_native_origins / standard_bundle_issues / profile_issues / compatibility_issues 全 0；syntax 1437 py + 404 js，0 错误；risk 17=17、new 0；inventory 覆盖 469 目录；category drift 0；11 个测试文件 85 个用例全部通过；`git diff --check` 干净。四个金融评测保护文件未改动、未暂存；本轮只创建本地提交，不推送。

## 2026-12-01（上游更新、仓库结构评审与契约修复）

结构结论：顶层目录划分合理，治理链路也已具备来源审计、分类漂移、语法与风险门禁；真正需要优先处理的是“多权威来源 + 不安全失败模式 + 生成物漂移”，不是再增加目录层。

本轮发现报告评估 30 个候选：4 个 import、23 个 review、3 个 skip，按报告-only 模式未自动入库。OmniRoute 的 5 个技能已在库；nuwa-skill 连续两轮 0 落盘，需人工复核抓取分支；hyperframes 与 daily_stock_analysis 先做能力重叠评审，避免把整仓工具重复装进标准包。

上游同步第一轮应用 38 个技能更新，唯一 error 是 OpenClaw 整仓递归树被 GitHub 截断。路径级 Contents API 回退修复后，第二轮检查 316 个来源、0 error、0 迁移；最终报告为 current 287 / wrapper_origin 27 / metadata_only_root_too_large 1 / updated 1。该 updated 是 `frontend-dev` 的行尾空格规范化后被上游重新覆盖，已再次清理。

实证问题与建议：

- **P0｜prune 的 403 误判已修，硬删除仍需改。** `weekly_curation.py` 与 `check_upstream_updates.py` 原先把 403 和 404 都返回 `None`，prune 会把限流/鉴权失败误判成 `upstream_gone`。本轮已改为 403 明确报错、404 才返回缺失，并补回归测试。剩余风险是 `remove_skill` 仍直接 `rm -rf`，违反“出库走归档”硬规则；应改为先归档并登记 `catalog/retired-skills.json`。
- **P0｜上游同步不是事务。** `check_upstream_updates.py --apply` 直接覆盖本地文件，没有本地修改保护、staging、原子替换或上游删除 reconciliation；本轮已让 GitHub `truncated` 树明确报错，避免半份树被当成完整上游。建议 dry-run 出补丁清单、冲突即停、临时目录写入后原子替换，并显式处理上游删除。
- **P1｜注册表双权威。** `catalog/skills.enriched.json` 有 332 条，profile 仍读 42 条的 `catalog/skills.json`；26 个技能只在 legacy，316 个只在 enriched。应先 reconcile 26 个 legacy-only（仍在 `skills/default` 且被 profile 使用），再让 profile 直接解析 enriched，或把 legacy 变成生成视图。
- **P1｜本地payload 与注册表不一致。** `skills/default` 有 469 个目录，332 个已注册，137 个未注册；这些目录仍会发布和进入风险扫描。应明确候选/套件成员/待注册状态，或移出主 payload。
- **P1｜套件没有区分可安装与参考。** `llmquant` 18/18、`anthropic-financial-services` 62/66、`alphagbm` 15/30、`dasheng-media-workflow` 4/31 成员没有本地目录，`install-suite.sh` 会失败。参考套件可加 `installable: false`；可安装套件必须过本地覆盖门禁。
- **P2｜生成物与测试仍有噪音。** `reports/*-latest.*` 的时间戳会制造纯噪音 diff；建议 latest 只保存指针、历史按日期存档。发现阶段的 license 目前只是加分项，自动入库应改为硬门槛。

本轮已修复并加回归测试：

- 上游 URL 解析与 API ref 编码：`release/v3.8.55` 不再被拆成 ref=`release`，5 个 OmniRoute 技能不再误报 `source_path_missing`。
- GitHub 读取 fail-closed：403 不再被当成 404，`truncated` / 无效树不再被当成完整上游；上游报告出现 `error` 时同步脚本非零退出，周度流程会中止。`weekly_curation.py` 与 `check_upstream_updates.py` 都有回归测试。
- 下载链路适配本机网络：文件下载改为 GitHub Contents API 优先，raw 主机失败时再回退 raw + curl；递归 tree 的 API 超时从 12 秒调到 30 秒，避免自引用仓库约 1.4 万项的正常响应被误判失败。两种下载路径都有回归测试。
- 大仓库树截断处置：OpenClaw 的递归 tree 返回 `truncated=true`，路径级来源现在回退到 Contents API 只列目标技能目录；其他树错误仍 fail-closed。这样既不把半份树当完整上游，也不会因无关目录过多而阻断单个技能更新。
- `profiles/software_saas.json` 把能力名 `subagent` 改为 `multi_agent_dispatch`；`software_saas` 现在可正常解析。新增测试遍历所有 profiles，防止再次引用未知能力。
- `scripts/generate_enriched_catalog.py` 生成 `docs/SKILL_MANUALS.md` 时补 `../`；原 332 个手册链接全部指向不存在的 `docs/skills/default/...`。新增测试检查所有本地手册链接真实存在。
- `persist_relocation` 原来只更新 `SOURCE.txt` 的 `Upstream skill:` 行，但本库实际使用 `Source:`，导致 origin 已迁移、来源记录却没变；现在两种格式都更新，并补回归测试。
- 分类漂移裁定：`json-canvas`、`knap` 接受为 `data-analysis`，`obsidian-bases` 接受为 `coding-devtools`（三者首次获得真实 SKILL.md，旧的 writing-content 只是占位描述）；`ponytail-audit` 上游新描述扩大为全仓质量审计，显式固定回 `security-audit`，与既有家族裁定一致。`gpt-image` 上游描述扩展到 GPT Image 2.5/2.6 后由 `search-research` 变为 `design-ui`，核对 SKILL.md 后接受并显式固定为 `design-ui`；覆盖表 110→111 条，最终漂移门禁 0。
- 最终门禁：audit 332/326，missing / duplicate / missing_native_origins / standard_bundle_issues 全 0；syntax 1437 个 Python + 404 个 JavaScript，0 错误；risk 17=17、new 0；8 个测试文件 57 个用例全部通过；`git diff --check` 干净。

## 2026-11-25（来源补精准路径：82 个仓库根 origin 落到技能子目录）

已解决：

- **背景**：上周上游检查里有 84 个技能 `metadata_only_root_no_skill_md`——origin 只指向仓库根，根目录没有 SKILL.md，周更只能验证仓库存在，拿不到内容更新。另有 1 个 `metadata_only_root_too_large`。
- **新增 `scripts/resolve_metadata_only_origins.py`**（默认 dry-run，`--apply` 才写）：复用 `check_upstream_updates` 的树缓存与 blob 哈希，逐个仓库取一次递归树，把含 SKILL.md 的目录作为候选。接受条件从严：SKILL.md 的 git blob sha 与本地完全一致，或目录名与技能 id 唯一匹配；两者都不满足就跳过，不猜。
- **镜像副本的处理**：多个仓库把同一技能镜像到 `.claude/skills/`、`.openclaw/skills/`、`docs/<语言>/skills/` 或插件捆绑目录。候选同权重时按“顶层 `skills/<id>` 优先、点目录与 docs 扣分、路径越浅越优先”排序；排序后仍并列就放弃。结果 33 个 content、8 个 content_canonical、31 个 skill_id、10 个 skill_id_canonical，共 82 个落位。例：ECC 同时有 docs/ja-JP、docs/zh-CN、pi/core 与 skills 四份副本，取 `skills/<id>`；kepano 取 `plugins/obsidian/skills/<id>`；freestylefly 取 `agents/skills/<id>`。
- **两个技能上游根本没有 SKILL.md**：`news-radar` 的来源仓库 sansan0/TrendRadar 是 MCP 服务端，`agentmail-cli` 仓库只有 `.agents/skills/custom-commands`，本地 SKILL.md 是为它们写的包装。两者登记进 `catalog/wrapper-origins.json`，上游检查从此报 `wrapper_origin` 而不是 metadata-only。wrapper 技能在解析脚本里被显式排除。
- **`gstack` 保持整仓快照**：garrytan/gstack 根目录有 SKILL.md（路由器），但对根同步会超过 200 文件/2MB 上限。仓库把它当快照维护，不为它放宽全局上限，列为已知限制。
- **配额教训**：本机没有 GitHub 凭据，未认证核心配额 60 次/小时。82 个技能分布在 23 个仓库，一次全量解析刚好够用；中途重跑就 403。脚本对 403 的表现是 `tree_unavailable` 跳过而不是错配，可安全重试。已在 QODER_HANDOFF 记录“启用周度任务前先 `gh auth login` 或导出 token”。
- **验证**：16 个新 origin 用 raw.githubusercontent 抽查全部 200；`catalog/native-origin-overrides.json` 82 条改写（总 316 条）；audit 332/326 四类计数仍全 0、risky 17 全部在基线；syntax 1372 py + 397 js 0 错误；risk 17=17 new 0；8 个测试文件全 PASS（新增 `tests/test_origin_resolver.py` 6 用例，已接入周度第 9 步）。分类、星级、分层与两个组合均未变化。

## 2026-11-25（新机落地：风险门禁修复为确定性、分类漂移加门禁、导入静默补日志）

已解决：

- **背景**：仓库整体迁到新 Mac，工作区干净、HEAD=origin=gitee=`1ea7ea9`。按 docs/MIGRATION.md 跑离线验收，前四类计数全 0，但 `check_new_risks.py` 失败。查下来不是内容问题，是门禁的两个缺陷叠加。
- **缺陷 1：审计报告带绝对路径，换机即失真。** 已提交的 `reports/audit-latest.json` 是旧机生成的，`risky[].file` 全是 `/Volumes/PSSD/...`。`check_new_risks.py` 用 `ROOT` 前缀做相对化，新机前缀不匹配，于是 15 条基线全部判为 gone、所有命中判为 new。修复：`audit_skills.py` 的 `risky[].file` 与 `resolved[].path` 改为仓库相对路径，报告从此跨机可比。旧机遗留的报告已重生成。
- **缺陷 2：风险扫描有 120 文件上限且按文件系统顺序遍历。** `scan_text_files(root, max_files=120)` 数到 120 个文本文件就 break，而 `rglob` 顺序随文件系统而变。uzi-skill 有 199 个可扫文件、design-taste-frontend 136 个，超出部分从未被扫过；两台机器因此可能得出不同的命中集合。修复：改为 `sorted(root.rglob("*"))` 且默认不设上限。全量扫描 1925 个文件耗时 0.6 秒，没有性能理由保留上限。
- **修复后逐条复核新增命中，最终基线 17 条**（完整清单见本节末）：
  - `uzi-skill/skills/deep-analysis/scripts/tests/test_v3_9_2_flow_bugfixes.py` `\bsudo\b`：命中的是测试 docstring 里的 "should not ... call sudo"，误报。
  - `douyin-upload-skill/scripts/douyin.js` `\bsudo\b`：`installHints` 数组里给用户看的 apt 安装提示字符串，只随 JSON 返回、不执行（文件内无 execSync/exec，spawn 只用于 xdg-open 与 which）。
  - `xiaohongshutools/scripts/request/web/encrypt/config.py` `eval(`：`eval(configparser.get(...))` 读本地 `web_encrypt_config.ini`，配置是仓库内可信文件，不是远端输入。该技能未注册、不在任何组合里。
- **审计范围补漏 1**：风险扫描此前只覆盖 332 个已注册技能，`skills/default/` 下 137 个未注册目录从不扫描。它们随仓库发布、可被手工安装，故把未注册目录也纳入风险扫描（仅风险项，不影响 missing/duplicate 判据）。上面两条未注册命中就是这样浮出来的。
- **审计范围补漏 2：`.mjs` 从未被扫。** 语法门禁扫 `.mjs`，风险门禁的后缀集合却只有 `.sh/.py/.js/.ts`。补上 `.mjs` 后浮出 7 条：design-taste-frontend 5 条、guizang-ppt-skill 1 条、eigenflux 1 条。同时发现旧 eval 正则 `(?<![A-Za-z0-9_])eval\s*\(` 会命中成员调用——alphaear 三兄弟 6 条 PyTorch `self.model.eval()` 一直躺在基线里。把正则收紧为 `(?<![.\w])eval\s*\(`，只认裸调用：设计技能剩 3 条（两处 `async eval(` 方法定义 + 一行注释）、guizang 剩 1 条（`page.$$eval`），alphaear 6 条退出基线。真正新增并接受的是 `eigenflux/plugin/src/mcp-server.mjs` 的 `curl ... | sh`：它是给用户看的 CLI 安装提示字符串，spawn/execFile 只执行固定 BIN 与固定参数。
- **新增分类漂移门禁（补上前一轮记录的盲区）**：`scripts/check_category_drift.py`。`weekly_cycle.sh` 在同步前把 `catalog/skills.enriched.json` 拷到临时快照；第 5 步重建目录后，用当前分类器分别计算"旧描述"与"新描述"的分类。只比较描述差异，所以本地改关键词表不会误报；发现变化打 `[DRIFT] old -> new` 并非零退出，`set -e` 阻断发布。新入库技能没有旧描述，只打 `[NEW] skill :: category` 供人工核对，不作为失败条件。`tests/test_category_drift.py`（4 用例）覆盖稳定、漂移、新技能、删除四种情形，已接入第 9 步（测试文件 6→7）。
- **导入静默 0 落盘补日志**：`register_candidate` 在 `collect_skill_files` 返回空、或文件数/字节超限、或部分文件下载失败时都静默 `continue`。现在分别打 `[WARN]`/`[SKIP]` 到 stderr。`alchaincyf/nuwa-skill` 连续两轮 0 落盘无日志的问题由此可诊断。
- **新机工具链补齐**：PyYAML 6.0.4、Pillow 13.0.0 已装（Homebrew Python 3.15 受 PEP 668 管控，用 `python3 -m pip install --user --break-system-packages`）。`build_skills_directory.py` 与 `generate_assets.py` 现在可运行。
- **EGM 家族归位（用户裁定）**：`egm-bootstrap/brainstorm/draft/drift-report/resolve` 原先只因描述里的 "design" 关键词全落 design-ui，但实际是 Elephant/Goldfish 多 Agent 设计文档工作流——brainstorm→draft→drift-report→resolve 的本质是多 Agent 并发评审与协商，bootstrap 只是铺 README 契约。docs-office 只解释文档产物，解释不了 resolve 的协商；按用户决定整体归 **agent-orchestration**。影响面精确为 5 个：design-ui 36→31、agent-orchestration 15→20；score 92→85、L2→L3（评分模型既有联动）；5★ 101→96、4★ 159→164；L2 127→122 / L3 193→198。标准包 21、金融组合 28、安装分层 52/67/332 均未变，drift 门禁对这次分类器改动报 0 变化（符合“本地改关键词不误报”的设计）。该库已作为第四个单岗家族写入 `test_reviewed_families_stay_in_one_category`。

新机状态（不属于代码缺陷，但要记录）：

- **没有启用任何周度任务**：新机任务 `d51a3f6e` 已按迁移参数重建（cwd 本机仓库、周六 09:00 Asia/Shanghai、Full Access、独立会话），但保持 `enabled=false`（pauseReason=manual）。旧机 `436c5b6e` 未随盘，启用新机前需确认旧机不会再跑。
- **本机已装标准包并按可用性精简**：2026-11-25 先装入 21 个，随后归档 10 个缺少本机运行时或与 Qoder 内置能力重复的技能（MiniMax/MCP 类 3 个、TrendRadar 1 个、tasker 1 个、codexbar 1 个、OpenClaw 1 个、browser CLI 1 个、bun/本地编辑器 2 个、GPT-Image 风格库 1 个），`~/.qoder/skills` 留 11 个；归档在 `~/.qoder/skills-archive/`，可移回。`agent-reach` 的 CLI 尚未安装，其余留用技能的前置依赖见 QODER_HANDOFF。
- **安装脚本在 macOS 自带 bash 3.2 下不可用**：`install-standard-bundle.sh`、`install-suite.sh`、`install-profile.sh`、`sync-upstream.sh` 用了 bash 4 的 `mapfile`，新机执行安装直接 `mapfile: command not found`（旧机当时有 Homebrew bash）。四个脚本统一改成 while-read 循环填数组，标准包安装实测通过。
- **离线验收结果**：audit 332/326（missing 0 / duplicate 0 / missing_native_origins 0 / bundle 0，risky 17 已入基线）；syntax 1372 py + 397 js，errors 0；risk 17=17 new 0；7 个测试文件全 PASS。最终风险基线 17 条：skill-vetter sudo、uzi 4 条 sudo + 1 条 curl|sh、minimax sudo×2、huashu eval、vcp rm -rf、douyin sudo（安装提示字符串）、xhs eval（本地 ini）、design-taste eval×3（方法定义/注释）、guizang $$eval、eigenflux curl|sh（安装提示字符串）。

## 2026-11-21（周度治理：11 步跑通并发布，新入库 5 个技能全部静默错分已归位）

已解决（全流程完成，双远端已同步）：

- **背景**：11-14 定时运行停在第 9 步兜底桶门禁，本地修复并复验后第 10-11 步未执行，378 项改动（含 11 个新入库技能）悬挂一周，远端仍在 `c8ad942`。本轮完整跑完 11 步，把 11-14 与 11-21 两周成果一并发布。
- **发现**：评估 29 个候选，3 个 import 判定，实际入库 5 个技能，全部来自首次入库的 `Jeffallan/claude-skills`（12471★，MIT）：angular-architect、api-designer、architecture-designer、atlassian-mcp、chaos-engineer。`alchaincyf/nuwa-skill` 连续两轮 0 落盘（导入函数静默缺口，本轮未修）；`cheaper-inference/omniroute` 的 5 个 CLI 技能早已在库。
- **主动介入 1：5 个新技能全部静默错分**。没有一个落进兜底桶，所以门禁不会拦，但分类全错。逐个取证触发词后加 5 条 `CATEGORY_OVERRIDES`，未动关键词表：
  - `angular-architect`：`writing Angular tests` 命中 writing → writing-content。本职是 Angular 17+ 框架实现，按 frontend-dev / react-native-dev / flutter-dev 惯例归 **coding-devtools**。
  - `api-designer`：`planning API architecture` 命中 planning → agent-orchestration。本职是 REST/GraphQL/OpenAPI 规范，归 **coding-devtools**。
  - `architecture-designer`：`technology trade-offs` 里的 trade 子串命中 → finance-trading。**连字符复合词 `\btrade\b` 照样命中，加词边界救不了**，只能显式覆盖。本职是系统架构/ADR，归 **coding-devtools**。
  - `atlassian-mcp`：`searching Confluence pages` 命中 search → search-research。本职是 Jira/Confluence MCP 集成与服务器鉴权，按 agentmail-mcp 惯例归 **coding-devtools**。
  - `chaos-engineer`：`Designs chaos experiments` 命中 design+s（合法屈折）→ design-ui。本职是分布式系统韧性/SRE 运维，归 **devops-cloud**。
  - 该库 5 个岗位各不相同，**不是单一分类家族**，不适用 `test_reviewed_families_stay_in_one_category` 那种断言。
- **主动介入 2：上游描述漂移会静默改分类**。本周同步 `virgiliojr94/book-to-skill`（9 改 + 2 增）后，上游新增 "remote MCP book search" 功能，描述里的 search 抢在 mcp/skill-creator 之前命中，把 `book-to-skill` 从 coding-devtools 挤成 search-research。本职仍是把书/文档转成 agent skill（与 skill-creator、writing-skills 同岗），检索只是找书的附带入口，已加覆盖归位。**这是现有门禁的盲区：分类器测试只断言"目录与分类器实时一致"，不断言"同步前后分类稳定"，上游改一句描述就能静默改掉分类与评分。**
- **影响面**：覆盖表 96→102 条。在库 327 个技能分类零变化（介入 1 前模拟验证），介入 2 精确 1 个（book-to-skill，score 81 不变）。最终 coding-devtools 24→28、devops-cloud 3→4、search-research 27→26、design-ui 36 不变；兜底桶仍 0。
- **上游同步**：检查 311 个来源，**0 error**（11-14 的 market-breadth-analyzer 瞬时超时未复现）；28 个技能更新，133 改 + 94 增 = 227 个文件变更，主力是 tradermonty/claude-trading-skills 19 个、DeepTutor +28 文件、huashu-design 13 改 +10 增。**origin 迁移 0、路径失效 0、仓库 404 0**，上游本周无重组。
- **出库**：0 项（311 个上游全部存活，无路径删除、无低分、无被支配重复）。
- **门禁全绿**：audit 332/326，missing_skills 0、duplicate_capabilities 0、missing_native_origins 0、standard_bundle_issues 0；syntax 1372 py + 397 js，errors 0；risk 15=15、new 0、resolved 0；6 个测试文件 27 用例 OK。
- **组合**：标准包 21 位（frontend 仍 `design-taste-frontend` 96，跳过位仍 email-agent / ima-notes-knowledge / media-download）、金融组合 28 位，均 ≤40。
- **发布**：`e4d946a`，750 个文件，HEAD / origin/main / gitee/main 三方 SHA 一致，两个远端都走 HTTPS 直连、未触发 SSH 回退；4 个受保护文件未入提交，发布后工作区干净。分类归位的补充提交见下方 SHA。

待观察：

- **卸载建议从 0 跳到 97，根因是 Qoder 侧又一次批量还原**（不是新判据、不是评分变化）。取证：11-07 报告 installed 237（qoder 132 / codex 100 / agents 3 / lingma 2），本轮 370，qoder 活目录 132→267（+135）。97 项 = 96 个唯一技能（brand-guidelines 双运行时）+ 96 qoder / 1 codex；其中 95 个从未收录于仓库、91 个零调用记录，只有 `nano-pdf` 属已退役。这批目录 mtime 仍是 2026-09-16(32) / 08-06(19) / 02-03(16) 等旧日期，与本地 `~/.qoder/skills-archive`（183 个目录）只有 1 个重合，**说明不是从本地归档移回，而是客户端侧还原/重装**，与待办 2 记录的现象同类。含义不变：归档式卸载对客户端重装不具持久性，**卸载确认应当轮执行，不要跨周悬挂**。全部 97 项 status=pending，未执行任何卸载。
- **discover 1 项**：`computer-use`（qoder，历史 73 次调用、近 30 天 0 次、未收录），建议纳入发现流程复核；注意它可能由 Qoder 插件提供，收录前要先确认 canonical 上游。
- **84 个来源无法内容同步**：`metadata_only_root_no_skill_md` 84（11-14 是 74）+ `metadata_only_root_too_large` 1，origin 指向仓库根目录且无 SKILL.md，只能核验存在性。这是长期覆盖缺口，要逐个补 origin 路径才能真正纳入周更。
- **导入函数静默 0 落盘**：`collect_skill_files` 抓取为空或超限时静默 `continue`，nuwa-skill 连续两轮因此 0 落盘却无日志。补一条 warn 即可，本轮未改。
- **Jeffallan/claude-skills 只入库 5 个**：该库有上百个工程专家技能，本轮只落 5 个。是否继续收录、按什么岗位筛选，需人工裁定；继续收录时注意每个都要单独核对分类，不能按单一家族处理。
- **EGM 家族分类语义**（11-14 遗留，未裁定）：egm-brainstorm/draft/drift-report/resolve/bootstrap 现全在 design-ui，但内容是软件设计文档/README 契约工作流，语义上更接近 docs-office 或 agent-orchestration。

## 2026-11-14（周度治理：兜底桶门禁拦下两个新入库技能）

已解决（本地修复并复验，第 10-11 步未执行）：

- **触发**：`weekly_cycle.sh` 第 9 步 `tests/test_category_classifier.py::test_no_silent_commerce_ops_fallback` 失败，`commerce-ops` 出现 `accessible-authentication`、`egm-bootstrap`。脚本按 `set -e` 中止，第 10 步（调整建议）与第 11 步（双远端发布）未运行，origin/gitee 仍在 `c8ad942`。
- **根因**：本周发现阶段自动入库 11 个技能（5 个 import 仓库中 3 个产出目录），其中 Front-End-Checklist 的 `accessible-authentication` 与 EGM 的 `egm-bootstrap` 描述不含任何分类关键词，落到兜底桶；门禁按设计拦截未经人工复核的兜底分类。另两个 import 仓库 `alchaincyf/nuwa-skill`、`cheaper-inference/omniroute` 没有产出新目录：omniroute 的 5 个 CLI 技能早已在库；nuwa-skill 未抓到可入库文件（静默 0 落盘，导入函数缺少提示）。
- **修复**：读两份 SKILL.md 后新增两条 `CATEGORY_OVERRIDES`，未改关键词表：`egm-bootstrap` → `design-ui`（同库 egm-brainstorm/draft/drift-report/resolve 全在此类）；`accessible-authentication` → `design-ui`（审登录/注册/MFA/恢复流程的 WCAG 可访问性，是前端 UX 审查而非安全审计）。
- **影响面**：分类变化精确 2 个，其余 325 个零变化；`commerce-ops` 2→0、`design-ui` 34→36、L2 121→123 / L3 194→192；5★ 91→93、4★ 164→162（离开 L3 加分，属评分模型既有设计）；标准包 21、金融组合 28 未变。
- **复验**：`audit_skills.py` 327/321，missing / duplicate / missing_native_origins / standard_bundle_issues 全 0；syntax 1293 py + 397 js，errors 0；risk 15=15、new 0；7 个测试文件 27 用例全 OK。
- **当前状态**：修复与门禁只在本地，尚未提交/发布；等待用户确认后补跑第 10-11 步。

待观察：

- EGM 家族按关键词 "design" 落在 `design-ui`，但内容是软件设计文档 / README 契约工作流（bootstrap/draft/drift-report/resolve），语义上更接近 `docs-office` 或 `agent-orchestration`。本轮只按“同家族惯例”把 bootstrap 归位，是否整体重分类需人工裁定。
- 上游同步 `market-breadth-analyzer` 记 1 次 error（read timeout，瞬时网络；不是 404），其余 300 个来源完成；origin 迁移 0，prune 未受影响。
- 导入函数的可观测性缺口：`collect_skill_files` 抓取为空或超限时静默 `continue`，本轮 nuwa-skill 因此 0 落盘却无日志，后续可补一条 warn。

## 2026-11-12（逐个核对宽匹配：三个家族归位，词边界扩到 9 个）

已解决：

- **触发**：上一轮留了待办——`search` 命中 "research"、`market` 命中 "marketing"、`dev` 命中 "development"、`compress` 命中 "compressed" 这类宽匹配没动。用户要求逐个核对，不许一刀切改匹配器。
- **核对方法**：写探针枚举目录里所有"关键词只以嵌词形式命中"的技能（24 个），逐个读 SKILL.md 描述判断；再用 faithful 模拟器（复刻全部 early-return 与覆盖表，先验证能 0 误差重算现有 317 个分类）测量每种改法的影响面，最后只采纳有实证的那部分。
- **判定为正确、不动的**：`stocks`/`images`/`tasks`/`agents`/`dangerous`/`trader` 等合法屈折（dividend-growth-pullback-screener、earnings-calendar、finviz-screener、institutional-flow-tracker、pead-screener、baoyu-article-illustrator、baoyu-post-to-weibo/x、seedance2-skill、capability-evolver、analyzing-active-directory-acl-abuse、ibd-distribution-day-monitor、market-breadth-analyzer、trader-memory-core）；`notebooklm-py` 归 search-research 站得住（描述里 research 是整词，且 notebooklm 本身就是该分类关键词）。
- **判定为错分、已归位的 14 个**（全部走 `CATEGORY_OVERRIDES`，按家族分组写明理由）：
  - `tradermonty/claude-trading-skills` 交易 edge 流水线 6 个 → **finance-trading**：edge-strategy-designer / strategy-pivot-designer（"designer" 是策略设计不是 UI 设计，原判 design-ui）、edge-concept-synthesizer（同前）、edge-pipeline-orchestrator（"research" 原判 search-research）、edge-signal-aggregator / edge-strategy-reviewer（原判 data-analysis）。同库 edge-candidate-agent、edge-hint-extractor 本来就是 finance-trading，全库 41 个技能现在同岗。
  - `elementalsouls/Claude-BugHunter` 漏洞赏金 5 个 → **security-audit**：bb-methodology / apk-redteam-pipeline（"developer psychology"、"Play Store developer page" 里的 dev 原判 coding-devtools）、bb-local-toolkit / bug-bounty / bugcrowd-reporting（"tech stack research" 原判 search-research）。
  - `affaan-m/ECC` Agent 工程 3 个 → **agent-orchestration**：agent-harness-construction（"Design and optimize" 指动作空间与工具定义，原判 design-ui）、agent-eval（评测用例的 tasks 原判 productivity-pkm）、agent-architecture-audit（审 Agent 栈可靠性不是安全，原判 coding-devtools）。与同库 agent-introspection-debugging 一致。
- **词边界扩到 9 个**：`BOUNDARY_KEYWORDS` = ui/ios/media/vision + **dev/market/compress/design/valuation**，每个都有具名实证：dev→developer（bb-methodology 等 3 个）、market→marketing（marketingskills、content-strategy 原本会被判 finance-trading，只靠覆盖表挡住）、compress→compression（cli-compression、caveman-compress 原本会被判 media-generation）、design→designer（两个策略 designer）、valuation→evaluation（dbskill 原本会被判 finance-trading）。
- **`search` 经实测不收**：research 本身就是 search-research 的关键词，给 search 加边界只会把 notebooklm-py 的命中词从 search 换成 research，分类不变——没有实证危害就不进集合，避免集合虚胖。`task`/`mcp` 同理排除（task 只有合法复数 tasks；mcp 的嵌词是 webmcp，本来就是 MCP 相关）。
- **屈折白名单**：新增 `BOUNDARY_INFLECTION = r"(?:s|es|ed|ous)?"`，保住 stocks/images/tasks/dangerous/compressed/designed/markets；**故意不放过 -ing 和 -er**，否则 marketing 又命中 market、策略 designer 又命中 design。实测两种屈折集合对 317 个技能的影响面差别只在两个 designer 上，取更小的那个。
- **影响面（精确 14 个，其余 303 个零变化）**：finance-trading 73→79、security-audit 5→10、agent-orchestration 12→15、design-ui 34→30、coding-devtools 27→24、search-research 29→25、data-analysis 7→5、productivity-pkm 2→1；L2 128→115 / L3 177→190；5★ 100→91、4★ 152→157、3★ 59→63。**安装档 low/medium/high 未变（53/68/317），标准包仍 21 位、金融组合仍 28 位，逐字节相同。** 兜底桶仍为 0。
- **门禁**：audit 317/311、missing_skills 0、duplicate_capabilities 0、standard_bundle_issues 0；syntax 1266 py + 394 js，errors 0；risk 15/15 new 0；6 个测试文件 27 个用例全 OK（分类器测试 6→7 用例）。

待观察：

- **归位会掉星，这是评分模型既有设计**：9 个技能 5★→4★（两个 designer、edge 家族 4 个、agent-harness-construction、bb-methodology、bugcrowd-reporting），4 个 4★→3★（agent-architecture-audit、apk-redteam-pipeline、bb-local-toolkit、bug-bounty）。原因是离开 L2 分类（-7 分）以及 finance-trading 风险档 low→medium（-6 分）。它们原先的高分是错分抬出来的，不是本轮压分；若认为"分类不该影响分数"，要单独改评分器。
- **新增家族门禁**：`test_reviewed_families_stay_in_one_category` 断言上面三个库在目录里各自单一分类（41 / 5 / 4 个成员），关键词表日后再变也不会把它们拆散。新家族核对完可以照此加一条。

## 2026-11-11（分类器完善：消灭兜底桶与跨词误命中）

已解决：

- **触发**：上一轮把 taste 提为标准默认后，发现分类器还有两类静默错分，用户要求完善。
- **兜底桶清空**：`commerce-ops` 没有任何关键词，是“全不命中”的兜底桶，16 个技能 silently 落在这里（ablation-planner、auto-paper-improvement-loop、blueprint-figure、check-understanding、cli-chat、cli-batches、gstack、gws-chat-send、inference-skills、ponytail-debt/help/review、story-deslop/import/long-analyze、after-hours-editorial-template）。逐个读 SKILL.md 并按同家族惯例归类后，兜底桶为 0。
- **跨词误命中**：`BOUNDARY_KEYWORDS` 从 `{"ui"}` 扩到 `{"ui","ios","media","vision"}`。实证：`ios` 命中 "ratios"（baoyu-image-gen 被判 coding-devtools）、"scenarios"；`media` 命中 "immediate"（analytical-method-validation）、"medians"（ponytail-gain）；`vision` 命中 "revision"（reflection 被判 media-generation）。加边界后 reflection→agent-orchestration、baoyu-image-gen→media-generation 自动归位。
- **另外 11 个核对过的误判**：cli-a2a（"tasks" 判成 productivity-pkm）、cli-backup-sync（判成 data-analysis）、cli-compression / caveman-compress / caveman-commit（压缩的是提示词与提交信息，不是图片，却判成 media-generation）、cavecrew（子代理委派，判成 media-generation）、seo-agentic / seo-cluster（SEO 家族应在 marketing-growth）、agentmail（"drafts" 判成 writing-content，应与 agentmail-cli/toolkit 一致归 communication）、build-project（课程导师，判成 search-research）、analytical-method-validation（ICH/USP/ISO 合规验证，应归 legal-compliance）。
- **结构调整**：`classify_category` 里的局部 `explicit` 字典提升为模块级 `CATEGORY_OVERRIDES`（52 → 80 条，新增条目按家族分组并写明理由），便于测试与维护。
- **新门禁**：`tests/test_category_classifier.py`（6 个用例）断言①兜底桶只能由显式覆盖产生②目录分类与分类器实时计算一致（防手改/忘记重生成）③覆盖表分类名合法④跨词误命中回归⑤真实术语仍命中⑥`>-`/`|-`/`|2` 等块标量头解析出正文。已接入 `weekly_cycle.sh` 第 9 步，周度测试从 5 个变 6 个。
- **影响面**：30 个技能分类变化，coding-devtools 17→27、agent-orchestration 8→12、media-generation 43→38、writing-content 15→17、communication 2→4、marketing-growth 21→23、commerce-ops 16→0；5★ 89→100、4★ 164→152、3★ 58→59；L2 118→128、L3 187→177。**安装档 low/medium/high 未变（53/68/317），标准包仍 21 位且 frontend 仍是 design-taste-frontend，金融组合仍 28 位。**
- **门禁**：audit 317/311、missing_skills 0、duplicate_capabilities 0、standard_bundle_issues 0；syntax 1266 py + 394 js，errors 0；risk 15/15 new 0；6 个测试全 OK。

待观察：

- 分类联动评分与纵向分层，所以归位会改分数：seo-agentic 81→74、baoyu-image-gen 78→71、cli-backup-sync 92→79（都因离开 L2 分类）。这是评分模型既有设计，不是本轮引入；若认为“分类不该影响分数”，要单独改评分器。
- ~~关键词表还有已知的宽匹配没动：`search` 命中 "research"、`market` 命中 "marketing"、`dev` 命中 "development"、`compress` 命中 "compressed"。~~ **2026-11-12 已逐个核对处理**：market/compress/dev/design/valuation 收进词边界集合，search 实测无危害不收，14 个错分技能按家族归位，见上一节。

## 2026-11-11（设计去重：taste 设为标准默认，其余按“优于或互补”筛）

已解决：

- **规则**：用户裁定 taste-skill 为标准默认设计库；未定位来源的要重定位；其他设计技能优于 taste 或与 taste 互补则留，否则按重复出库。
- **重定位**：`frontend-design` 定位成功 = `anthropics/skills@00756142`（2025-12-04，上游只有 SKILL.md + LICENSE.txt；SKILL.md 逐字比对 94.67% 相同，本地 4133B / 上游 4440B）。`web-animation-design` 定位失败：无 SOURCE.txt、未注册 origin，GitHub 代码搜索只命中聚合与镜像（LeoYeAI/agent-master-skills、gabrielmoreira/agent-skills-mirror、clonetimer/Clonetimer-Skills、caffeinepub/it-ugi 及若干 vendored 副本），无 license 无署名；内容是 Emil Kowalski animations.dev 课程指南，与在库且来源已核验的 `review-animations`（98，含 STANDARDS.md）同源重复。
- **出库 4 个**：`animation`（bytesagain，677 行 shell 包 CSS keyframes，模型原生已覆盖）、`impeccable`（pbakaus，另一套 24 命令设计流派，taste 96 > 92 且自带 lint.mjs 禁令扫描 + inspect.mjs 真实浏览器验收）、`frontend-design`、`web-animation-design`。前两个走 `remove_skill`（同步清 default-skills.json 与 native-origin-overrides.json），后两个未注册走 `git rm`。仓库 319 → 317。
- **本机归档 4 份**：`frontend-design`、`web-animation-design` 各 Qoder + Codex 一份。dry-run 全部 `refused_active`（近期有调用），按人工裁定用 `--include-active --confirm`，回执 `archived: 4`。`animation`、`impeccable` 本机未安装，只在仓库出库。
- **保留（互补，不重复）**：`review-animations` 98（动画审查，taste 无此岗）、`pick-ui-library` 92（组件库选型）、`scroll-world` 93（滚动叙事视频，seedance/kling 链路，不是前端页面）、`generative-ui` 92（对话内联 widget/图表）、`huashu-design` 81（原型/演示/信息图/视频，SKILL.md 明确排除生产级 Web App 与 SEO 站点）、`gsap` ×8（各 92，GSAP 官方 API 知识，不是设计流派）、taste 家族 13 个。
- **taste 成为默认**：`CAPABILITY_RULES` 的 frontend 候选加 `design-taste-frontend`，标准包 frontend 槽位由 `generative-ui`(92) 换成 `design-taste-frontend`(96，direct，无 key)。`generative-ui` 仍在库，承担内联 widget 岗位。标准包仍 21 位、金融组合仍 28 位。
- **防回流**：`retired-skills.json` 138 个 id（+4）、9 个整库屏蔽（+`bytesagain/ai-skills`、`pbakaus/impeccable`）；`design_school_decision` 补 `standard_default`/`dedupe_rule`/`kept_complementary`/`retired_duplicates`，`pending_user_decision` 清空。
- **顺带修两个目录生成器 bug**（都是把 taste 提上默认后才暴露）：
  1. `parse_frontmatter` 只认 `|`/`>`，不认 `>-`/`|-` 这类带 chomping 的块标量头，4 个技能的 description 变成字面 `">-"`（design-taste-frontend、baoyu-translate、achieving-cmmc-level-2-compliance、westockdata），标准包 note 也显示 `">-"`。改为正则 `[|>][+-]?\d*`。
  2. 分类器 `ui` 用裸子串匹配，`quick`/`build`/`guide` 都命中 design-ui。description 修好后 `baoyu-translate` 因 “quick mode” 被误判成 design-ui 并抬到 92 分。给这类关键词加词边界（`BOUNDARY_KEYWORDS = {"ui"}`），11 个技能回到正确分类：baoyu-article-illustrator→media-generation、baoyu-translate→writing-content、memu→agent-orchestration、ponytail-audit→security-audit、agentmail-toolkit→communication 等。design-ui 45→34，5★ 98→89，L2 129→118 / L3 176→187；安装档 low/medium/high 未变（53/68/317）。
- **impeccable 独有能力备忘**（日后要补 taste 可从这几处取）：`live`/`generate` 浏览器变体循环、PRODUCT.md/DESIGN.md 项目上下文、`reference/ios.md` 与 `android.md` 原生平台参考。
- **门禁**：audit 317/311，missing_skills 0、duplicate_capabilities 0、standard_bundle_issues 0；syntax python 1266 / js 394（-108 全是 impeccable 的 .mjs/.js）errors 0；risk 15/15 new 0；5 个测试全 OK。

待观察：

- `frontend-design` 是高频技能（833 次调用、近 30 天 363 次，最后 2026-11-04），归档会改变日常行为；同岗位由 `design-taste-frontend` 承担。`web-animation-design` 33 次 / 近期 32 次，只在 Codex。要回退：`mv ~/.{qoder,codex}/skills-archive/<name> ~/.{qoder,codex}/skills/`。
- 分类器还有兜底桶问题：`check-understanding`、`gstack`、`ponytail-help` 落到 commerce-ops（无关键词命中），`analytical-method-validation` 落到 media-generation。已不是 design-ui 误判，但分类仍不准，待单独处理。（已于本日第三轮完善，见上一节）
- `web-animation-design` 若日后定位到 canonical 上游且证明优于 taste 体系，删登记表条目即可重新导入。

## 2026-11-11（设计流派收敛：只留 taste 一家）

已解决：

- **触发**：用户给的小红书帖子指向 `elayadesign/ai-design-skills`（15242 星，MIT，2026-11-01 有推送），问是否值得入库。核查结论：不入库。
- **理由一（规则互斥）**：elaya 与已在库的 taste-skill 同属反 AI 味设计流派（都黑名单 Inter/Roboto、推 Geist、禁渐变、同心圆角），但规则冲突且都自称优先——taste 允许 shader/WebGL/表现性瞬间，elaya 锁死封闭 token 集并全面禁渐变。两套同时装载会互相打架。用户裁定：**设计流派只留 taste 一家**。
- **理由二（跑不起来）**：同库 `figma-designer` 依赖 Figma MCP，本机 Figma 工具数为 0，装了也无法执行。
- **理由三（门槛）**：用仓库自己的评分器跑该库得 70 分进 review，且 `skill_subdirs=2 < MONOREPO_MIN_SUBDIRS=3`，自动入库分被抬到 101（不可达），本来就不会自动进库。
- **本机执行**：`landing-page-design` 两份旧副本（Qoder + Codex，18.8KB，落后上游 22.1KB）经 `pending-cleanup.json` → `uninstall_skills.py --include-active --confirm` 归档，回执 `archived: 2`。`redesign-existing-projects` 本机原为 elaya 版（哈希 `6558d92fdeb2`，与上游逐字一致），先备份到 `~/.{qoder,codex}/skills-archive/redesign-existing-projects-elaya-20261111/`，再替换为仓库 taste 版（`0713bbfa0337`）。两个运行时现存 8 个设计技能完全一致。
- **防回流**：`catalog/retired-skills.json` 新增 `design-school` 分组（`landing-page-design`、`figma-designer`）与 2 个整库屏蔽（`elayadesign/ai-design-skills`、`elayadesign/redesign-skill`），并记录 `design_school_decision`。仓库里的 `redesign-existing-projects` origin 指向 `Leonxlnx/taste-skill`，屏蔽 elaya 不影响它。
- **新测试抓到一个旧错**：`tests/test_retired_guard.py` 加了 `test_blocked_repos_do_not_cover_live_origins`（整库屏蔽不得覆盖在库技能的 origin），一跑就报 `frontend-dev -> anthropics/skills/tree/main/skills/canvas-design`。2026-11-02 因为退役 `skill-creator` 把 `anthropics/skills` 整库屏蔽了，但该库还养着在库的 `frontend-dev`（71 分）。按登记表自己的规则（与存活技能共用的仓库只作 id 级跳过），已把它从 `blocked_repos` 移到 `shared_repos_not_blocked`。现状：134 个 id、7 个整库屏蔽、10 个共用不屏蔽。影响面：屏蔽只作用于发现阶段，`frontend-dev` 的上游同步一直正常，属潜在治理漏洞而非线上故障。
- **2026-11-07 那次取消的运行留下了未发布内容**：工作区有 1564 个未跟踪文件（38MB，全是 `design-taste-frontend` 的 taste-skill v2 素材：958 svg / 122 js / 110 html / 66 webp 等，最大单文件 868KB，无 node_modules、无密钥）加 8 个已跟踪文件改动（taste 的 library/references、`memu`、`baoyu-format-markdown`）。ctime 显示素材在 11-07 10:24 落位、memu/baoyu 在 10:28 写入，都晚于 10:00 的发布提交 `9aa8571`，Quest 在 10:29 被取消，所以这批上游同步结果从未入库。本轮先单独提交这批遗留，再提交流派裁定。
- **顺带校正**：`docs/WEEKLY_CURATION.md` 组合表还写着标准包 30 / 金融组合 34，实际已是 21 / 28；金融组合带 key 位 13/34 → 10/28；标准包跳过位去掉已不跳过的 finance-data；补写 `--include-active` 只用于人工裁定。`QODER_HANDOFF.md` 的技能数还停在 11-02 的 304，实际 11-07 重生成后是 319，已按 `catalog/skills.enriched.json` 的 summary 全量刷新。

待用户裁决（已于本日第二轮裁定，见上一节）：

- “只留 taste 一家”是否延伸到其余非 taste 设计流派（分数已核对 `catalog/skills.enriched.json`）：`emilkowalski/skills` 的 review-animations 98 / pick-ui-library 92、`pbakaus/impeccable` 92、`oso95/scroll-world` 93、`bytesagain/ai-skills` 的 animation 92、`himself65/finance-skills` 的 generative-ui 92（占标准包 frontend 槽位）、`alchaincyf/huashu-design` 81，以及 `greensock/gsap-skills` ×8（各 92，属库 API 知识，是否算流派待定）。这些评分高、有脚本或私有知识，不属“被模型覆盖”，等明确指令再处理。
- 另有 `frontend-design`、`web-animation-design` 两份：在 `skills/default/` 磁盘上、两个运行时也装着，但既不在 `default-skills.json` 也没有 SOURCE.txt（未注册、来源不明）。要不要补来源登记或一并归档，同样待裁决。

## 2026-11-07（周度治理：大响应截断导致发现阶段中断）

已解决：

- **症状**：`weekly_cycle.sh` 第 1 步在导入 `openclaw/openclaw` 时崩溃，`api_get` 的 `response.read()` 抛 `http.client.IncompleteRead: IncompleteRead(7838061 bytes read, 9372983 more expected)`。该仓库 recursive tree 响应约 17MB，urllib 读到约 7.8MB 后被截断。
- **根因**：`api_get` 只对 `HTTPError`/`URLError`/`OSError` 做回退，`IncompleteRead` 属于 `http.client.HTTPException`，不在这三类里，因此 curl 回退从未触发，异常直接冒泡终止流水线。`check_upstream_updates.py` 的 `api_get`、以及两个脚本的 `raw_file_bytes` 有同样缺口。
- **修复**：两个脚本均 `import http.client`，`api_get` 与 `raw_file_bytes` 的传输异常捕获扩展为 `(OSError, http.client.HTTPException)`，截断读同样走 curl 回退。实测修复后同一 tree 请求经回退 8.8 秒取回 67401 条、`truncated=false`。
- **重跑**：修复后从头重跑完整 11 步（见本轮后续记录）。

## 2026-11-02（过时退役：新模型 / harness 覆盖的技能）

已解决：

- **判定标准**：只看 skill 里有没有模型不知道、harness 也没提供的东西（私有 CLI、真实端点与限流、凭证约定、用户自有流程、可跑脚本）。没有的归为第一层（流程/元技能 47、人设 4、纯知识 23、薄封装 6、anthropic-fs 纯 prompt 60、llmquant 路由壳 18），同能力多份的归为第二层（PPT/Excel/PDF/网页读取/生图/公众号/视频/个股/财报/alphaear 各留带脚本的一份）。分析全文 `reports/usage/obsolescence-analysis-2026-11-02.md`。
- **本机**：193 个技能、300 份副本归档（`uninstall_skills.py --include-active --confirm`，新增 `--include-active` 以绕过“近期有调用”安全网，因为这是人工决策）。Qoder 292→132，Codex 241→100。回执在 `reports/usage/cleanup-receipts.jsonl`。
- **仓库**：132 个在库技能出库（`remove_skill` 同步清 default-skills.json 与 native-origin-overrides.json），目录 436→304，标准包 30→21，金融组合 34→28，L1 21→12。顺带清掉 wrapper-origins 8 条、risky-baseline 1 条（minimax-xlsx）、standard-bundle-overrides 3 条过时排除、skillopt 候选里的 skill-creator。
- **防回流**：新增 `catalog/retired-skills.json`（132 id、6 个整库屏蔽：obra/superpowers 等；9 个与存活技能共用的仓库不屏蔽，靠 id 级跳过）。`weekly_curation.py` 的 discover 把屏蔽库并入 known、`register_candidate` 跳过退役 id；`tests/test_retired_guard.py` 覆盖并断言退役 id 不在目录与磁盘上。
- **语法门禁环境坑**：本会话 `python3` 解析到 anaconda 3.11，`uzi-skill` 里 PEP 701 f-string 被误报为语法错误（3.12+ 正常）。`check_skill_syntax.py` 现在在 <3.12 时自动 re-exec 到 python3.14/3.13/3.12 或 `/opt/homebrew/bin/python3`，避免周六 Quest 因解释器版本误阻断发布。

待观察：

- codex ecc 一族（tdd-workflow 991 次、e2e-testing 972、security-review 667、frontend-patterns 534、search-first 485）内容通用但被频繁加载，本次按用户决定一并归档。一周内若 Codex 行为明显退化，从 `~/.codex/skills-archive/` 搬回即可。
- 第三层保留的量化脚本（7 个 screener、13 个 market-regime 探测器、11 个 edge-pipeline）几乎零调用，但有脚本和 key 约定，不属于“被模型覆盖”，未动。

## 2026-11-02（本机 skills 清理）

已解决：

- 刷新遥测后全机 576 个已安装技能，推荐引擎给出 29 个零调用/未收录的卸载候选；另补 9 个长期零调用或仓库已出库的旧副本（openclaw-stock 系 3 个、doc、wechat-topic-outline-planner、anthropic-fs-wealth-management 3 个、funda-data），共 38 个执行归档式卸载。
- 归档分布：Qoder 19 个、Codex 19 个；`~/.qoder/skills` 312 → 292，`~/.codex/skills` 263 → 241，`~/.lingma/skills` 3 → 2。归档目录：`~/.qoder/skills-archive/`（2.7MB）、`~/.codex/skills-archive/`（89MB），回执在 `reports/usage/cleanup-receipts.jsonl`。恢复方式：`mv <archive>/<skill> <原路径>`。
- 顺手清掉 3 个断链（`using-coze-cli` ×2、`dasheng-video-omni-browser` ×1）、2 个空目录（`codex-primary-runtime`、`lichengyin-dev-habits`），旧备份 `ima-skill.bak.20260926` 移入 Codex 归档。
- `pending-cleanup.json` 状态已写为 executed；下次周更会重新生成。

待观察：

- 仍有 187 个“零调用 + 仓库内旧版本”安装副本（Qoder 154 / Codex 126，含重叠），以及 74 个“在用但内容旧”的副本。它们不是确定的垃圾，未动；若要瘦身，优先按运行时归档零调用副本；若要保留能力，应从仓库同步更新而不是删除。

## 2026-10-31（周度治理修复：上游同步、发布门禁与目录改名）

已解决：

- **治理停摆一个月**：Quest 自 2026-09-30 起 `enabled=false`，10 月无任何提交。旧任务的执行域是 `chatOnly`，即使启用也拿不到仓库目录。已新建 directory 域任务 `436c5b6e-10c6-487b-b73a-1504e4cc89c0`（cwd 绑定仓库、周六 09:00 Asia/Shanghai、Full Access、独立会话），旧 chatOnly 任务与上一版 workspace 域任务均已删除。
- **周度流程从 10 步扩到 11 步**：新增第 3 步上游同步（`check_upstream_updates.py --apply`，该命令同时产出 `reports/upstream-check-latest.*`，不必再单独跑只读遍），第 9 步扩为审计 + 语法门禁 + 风险门禁 + 单元测试。
- **新增 `scripts/check_skill_syntax.py`**：全量内存编译 `skills/default` 下的 Python（1379 个）与 `node --check` 校验 JS（355 个），不落 `__pycache__`，实测 0 错误。上游自动同步会直接写入第三方代码，没有这道门禁时语法错误会静默入库。
- **新增 `scripts/check_new_risks.py` 与 `catalog/risky-baseline.json`**：把审计的 `(skill, file, pattern)` 风险命中固化为基线，出现基线外的新组合即阻断发布，避免上游更新静默带入 `curl | sh`、`eval(` 之类内容。首跑即生效。
- **首次自动上游同步**：436 个来源 → 118 个技能更新（468 个修改 + 227 个新增文件，全部位于 `skills/default`；无删除、无二进制、无缓存）。`current` 171、`source_path_missing` 52、`metadata_only_root_no_skill_md` 59、`metadata_only_root_too_large` 1、`wrapper_origin` 35。
- **门禁实际拦下一条**：`huashu-design/scripts/verify-video.sh:48` 把 ffprobe 的 `avg_frame_rate`（`num/den`）经字符串插值送进 Python `eval`。取值受限于 ffprobe 的数值比，判为低风险；已连同理由写入基线。不本地改的原因：周度上游同步会把补丁覆盖回去，反而让流水线每周阻断——要改应向上游提。
- 重建结果：458 技能（high 458 / medium 85 / low 67）、标准包 30、金融组合 34、`needs_origin_review=0`；审计 `missing_skills`/`duplicate_capabilities`/`missing_native_origins`/`standard_bundle_issues` 全 0，`missing_env` 149→151，`risky_hits` 15→16（即上述那条）。三个测试文件全通过。
- **本地目录改名**：`/Volumes/PSSD/Projects/boutique-openclaw-skills` → `/Volumes/PSSD/Projects/boutique-skills`，与 GitHub 仓库名一致。原同名陈旧检出（`e16c7a0`，2026-08-16，含 4 个受保护 tushare-eval 文件的未提交改动）已归档为 `boutique-skills.stale-2026-08-16`，未删除。

未决：

- `source_path_missing` 52 个当日已修复（30 迁移 + 22 出库），详见下一节。
- `~/.qoder/skills` 没有 `agent-reach` 副本（`~/.claude/skills`、`~/.agents/skills` 有，CLI 在 `~/.local/bin`）。它已在仓库与标准包 `social-research` 槽位，周更会自动同步其上游。

## 2026-10-31（续：上游路径级治理）

已解决：

- **origin 自动迁移**：`check_upstream_updates.py` 遇到 `source_path_missing` 时按证据强度找新位置——SKILL.md 内容哈希（git blob）最优先，其次唯一同名目录，最后在版本/稳定分支里找原路径；同名目录有歧义、或只存在于未合并功能分支时不猜。命中后写回 `catalog/native-origin-overrides.json` 与 `SOURCE.txt`，并从新路径同步。52 个失效路径中 30 个迁移成功：
  - 15 个 `alphagbm-*` → `skills/{category}/<name>`（main）；
  - 12 个 taste 系技能 → `Leonxlnx/taste-skill` 的 `taste-skill-v1.9` / `taste-skill-v2` 分支（v1.9 与本地 SKILL.md 逐字节一致；v2 的部分子技能内容已改写，故按内容哈希分别选取，避免误升到 v2）；
  - 3 个 `anthropic-fs-wealth-management-*` → `plugins/agent-plugins/meeting-prep-agent/skills/`（main）。
- **路径级出库**：`weekly_curation.py prune --upstream-report reports/upstream-check-latest.json` 把仍是 `source_path_missing` 的行转为 `upstream_path_missing` 出库建议；报告 URL 与当前 override 不一致时跳过，避免旧报告误删刚迁移的技能。周度顺序改为先同步后出库。
- **22 个孤儿确认删除**：AlphaGBM 15（alert、buffett-analysis、company-profile、compare、duan-analysis、fear-score、health-check、investment-thesis、macro-view、marks-cycle、take-profit、tepper-signal、theme-research、vix-status、watchlist），anthropics 3（portfolio-rebalance、financial-plan、tax-loss-harvesting），dasheng 2（stage-brief-ai、stage-draft），`dasheng-video-omni-browser`（仅剩 docs/archive 快照），`funda-data`（上游已移除该插件）。
- **测试**：新增 `tests/test_upstream_relocation.py`，覆盖内容哈希优先、唯一同名才用、歧义不猜、版本分支原路径四种判定，已接入周度第 9 步；四个测试文件全通过。
- **验证与发布**：重建后 436 技能、标准包 30、金融组合 34；审计 `missing_skills`/`duplicate_capabilities`/`missing_native_origins`/`standard_bundle_issues` 全 0，`missing_env` 135，`risky_hits` 16 与基线一致；语法门禁 1384 Python + 354 JS，0 错误。已推送 `462c20e`，GitHub 与 Gitee SHA 一致。

待观察：

- 迁移到版本分支的 12 个 taste 技能不会跟随 main 的 v2 演进；这是有意选择（保持与已审内容一致），后续若要升 v2 需逐个复核并按新内容重新评分。
- `AlphaGBM/skills` 迁移后的 SKILL.md 与本地快照存在差异（上游已更新），本轮按上游覆盖，属正常同步；新增的 scripts/ 一并入库。

同日清理：

- 旧克隆 `~/Desktop/Projects/boutique-skills`（`613ce5d`，2026-08-09）唯一的本地增量是 `wechat-multi-publisher` 的 `package.json` / `package-lock.json`（另有两个 `node_modules/`，共 220MB）。依赖清单对复现有帮助，已并入主仓库；`node_modules/` 加入 `.gitignore`。其余无跟踪改动，克隆整体归档到 `/Volumes/PSSD/Projects/boutique-skills.stale-desktop-2026-10-31`。
- `~/.qoder/skills/agent-reach` 建立指向仓库 `skills/default/agent-reach` 的软链，Qoder 侧可直接发现并随周更更新；CLI 在 `~/.local/bin/agent-reach`。
- 仓库只有 `main` 一个分支（本地、origin、gitee 均无其他分支）。

## 2026-09-30（补漏周度治理 + curl 传输加固：token 泄露与上游检查卡死）

已解决：

- 2026-09-12 记录的残留项：curl 回退把 GitHub token 放在子进程命令行（`ps aux` 可见）。已改为 `curl --config -` 从 stdin 传 header，token 不再进入 argv；`_curl_config_escape` 负责 config 值转义。新增 `tests/test_curl_token_hygiene.py`（token 不入 argv、转义、无 header 时不加 `--config`），已接入 `scripts/weekly_cycle.sh` 第 8 步。验证：authenticated `rate_limit` 返回 limit=5000、raw 文件下载 200、404 仍返回 None、上游改名仓库 301 仍跟随。
- 补漏周度治理（09-19、09-26 因 Quest 暂停未触发）：发现阶段评估 41 个候选，自动入库 5 个仓库 21 个 Skill（claude-seo 5 个 SEO、auto-claude-code-research-in-sleep 6 个科研、oh-story-claudecode 4 个写作、claude-bughunter 5 个漏洞赏金、memu 1 个记忆）；prune 检查 415 个上游，0 项移除。目录 458 个技能（high 458 / medium 85 / low 67），标准包 30，金融组合 34，needs_origin_review = 0。审计 `missing_skills=0`、`duplicate_capabilities=0`、`missing_native_origins=0`、`standard_bundle_issues=0`，`risky_hits=15` 与上轮持平且无一命中新入库技能，`missing_env` 由 116 升至 149（新技能带 env 依赖，预期）。三个测试文件全部通过。
- 入库质检：21 个新目录 SKILL.md 与 SOURCE.txt 齐备，无 `__pycache__`/媒体/大文件（合计 1.6 MB），15 个附带脚本 `py_compile` 与 `node --check` 全通过，注册表分层单调性成立，21 条 origin 已登记。
- `memu` 许可证核验：GitHub licensee 报 NOASSERTION，实际 `LICENSE.txt` 是逐字 Apache-2.0 正文（仅因缩进与附加版权段识别失败），已在 `skills/default/memu/SOURCE.txt` 记录核验结论与日期。
- **月度上游检查卡死并修复**：补跑 `check_upstream_updates.py` 时 2 小时只处理 60/436 个技能，且 GitHub core 配额整点重置后仍为 5000 —— 说明一次成功调用都没发出。根因是 2026-09-12 那类 TLS 指纹切断当晚复发：Python urllib 访问 `api.github.com` 在 0.5–1.7 秒内抛 `SSL: UNEXPECTED_EOF_WHILE_READING`，同一时刻 curl 访问同端点 200/0.5 秒。该脚本当时没有回退，`api_get` 三次重试全部失败后抛错，每个技能被记为 error。已把 `weekly_curation.py` 的加固版回退（`_curl_fetch` / `_api_get_curl` / `_curl_config_escape`，token 走 `curl --config -` stdin）移植进 `check_upstream_updates.py`，并给只在 `--apply` 路径使用的 `raw_file_bytes` 补上同样的回退；`tests/test_curl_token_hygiene.py` 改为对两个脚本同时断言。修复后吞吐从约 30 技能/小时升到约 39 技能/分钟，436 个来源约 11 分钟跑完。实测：repo 元数据 1.2 秒、1122 条 tree 2.1 秒、404 仍返回 None。

- **git 自身的 HTTPS 传输也被切断，publish 步骤当场失败并已加固**：提交 `d5462b8` 后 `git push origin main` 报 `LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to github.com:443`，`git ls-remote` 与 `-c http.version=HTTP/1.1` 同样失败；同一时刻 `curl https://github.com/` 返回 200/1.8 秒、`curl` 访问 `info/refs?service=git-receive-pack` 返回 401/0.64 秒（未带凭证的预期响应），本地代理 127.0.0.1:7890 对 GitHub 仍不通。即被切的是 git 的 TLS 握手，不是主机可达性。`publish_weekly.sh` 因 `set -e` 在 push 处退出，Gitee 已推成功而 GitHub 落后一个提交，两远端一度分叉。已用 SSH 显式 URL 补推（`git push git@github.com:leecyno1/boutique-skills.git main`，不改 remote 配置），并用 `git fetch <ssh-url> main:refs/remotes/origin/main` 修正陈旧的跟踪引用，三方 SHA 重新一致。
- **`publish_weekly.sh` 增加 SSH 回退**：新增 `ssh_url_for`（仅把 `https://github.com/*` 改写为 `git@github.com:*`，Gitee 与已是 SSH 的 URL 返回空）、`push_remote`（HTTPS 失败→SSH 重推→回写跟踪引用）、`resolve_remote_head`（校验改用 `git ls-remote`，HTTPS 取不到再走 SSH，不再依赖 `git fetch` + `git rev-parse origin/main`，避免跟踪引用陈旧误判分叉）。验证：`bash -n` 通过；URL 改写三例正确；两个远端的 `resolve_remote_head` 实测均返回 `d5462b8`。含义：周度 Quest 在同类网络条件下不会再卡在发布步骤。

待观察：

- GitHub 传输层切断的层次在扩大：当晚 20:45 Python urllib 正常，23:30 Python 被切而 curl 与 git 正常，23:55 起 git 的 HTTPS 握手也被切、curl 仍正常，SSH 全程可用。三者是独立通道，判断连通性必须分别测，不能由 curl 通推断 git 通。
- 两份 curl 回退代码目前重复存在于 `weekly_curation.py` 与 `check_upstream_updates.py`。token 处理属安全敏感逻辑，重复副本容易只加固一处（本次正是如此）。后续可抽 `scripts/github_transport.py` 共用，但需同时改测试的按路径加载方式（`sys.path` 不含 `scripts/`），不在本轮动。
- Python OpenSSL 指纹切断是间歇性的：当晚 20:45 与 21:07 两次实测 Python 直连正常（发现/出库阶段全程走 urllib），23:30 后转为全断。因此不能以单次连通性测试判断本轮流水线是否会走回退路径。

未决：

- 周度治理 Quest（id `70f2e60c-b189-445f-ab92-6e4e642f9975`，`0 9 * * 6` Asia/Shanghai）当前 `enabled=false`、`pauseReason=manual`，因此 2026-09-19 与 2026-09-26 两次未触发，本轮为手动补漏。是否重新启用待用户裁决，不代为开启。
- **归档式卸载对 Qoder 客户端重装不具持久性**：`~/.qoder/skills-archive` 已不存在，`~/.qoder/skills` 中 260/311 个目录 mtime 为 2026-09-16，说明当天发生过一次批量恢复/重装，2026-08-22 归档卸载的 31 个 Qoder 技能被还原且归档副本丢失 —— `reports/usage/cleanup-receipts.jsonl` 中对应 `to` 路径已失效，无法 `mv` 回滚，只能重新从上游获取。Codex 侧未受影响（`~/.codex/skills-archive` 22 项完好，2026-09-12 归档的 `grill-with-docs`、`mcp-server-patterns`、`recursive-decision-ledger` 仍未复活）。后果已经显现：本轮 7 项卸载建议里 `doc` 与 `wechat-topic-outline-planner` 是 08-22 已卸载过的技能，属被还原后重新命中。处理原则：卸载建议应当轮确认执行，不跨周悬挂。
- `/Volumes/PSSD/Projects/boutique-skills` 是同一 GitHub 仓库（origin 同为 `leecyno1/boutique-skills`）的陈旧本地检出，停在 `e16c7a0`（2026-08-16），未 fetch 过本轮提交。其工作区含 4 个受保护 tushare-eval 文件的未提交改动，生成时间 `2026-06-18T15:20:38`，比本仓库已提交版本的 `2026-06-14T07:38:30` 新，从未入库。本轮不触碰该目录；保留/同步/归档待用户裁决。
- 月度上游检查已补跑（436 个来源，约 11 分钟），漂移待修复：`current` 187、`would_update` 114（275 改 / 291 新增文件，`tradermonty/claude-trading-skills` 占 50 个技能、`leecyno1/dasheng-media-workflow-skills` 18 个、`himself65/finance-skills` 13 个）、`source_path_missing` 40、`metadata_only_root_no_skill_md` 58、`wrapper_origin` 35、`error` 1。已核实两处不是误报：`AlphaGBM/skills` 把 `skills/<name>` 重组为 `skills/<category>/<name>`（上游现存 27 个 SKILL.md，`alphagbm-alert` 等已删），本仓库 30 个 `alphagbm-*` origin 全失效；`anthropics/financial-services` 删除整个 `plugins/vertical-plugins/wealth-management`，6 个 `anthropic-fs-wealth-management-*` 里只有 `client-review` 迁到 `plugins/agent-plugins/meeting-prep-agent/skills/client-review`，其余 5 个上游已无对应。
- **治理盲区：prune 检测不到路径级删除**。`weekly_curation.py` 的出库第 1 条只请求 `/repos/{owner}/{repo}`，仓库存活即视为上游健康，因此上述 5 个孤儿技能与 3 个已被上游删除的 `alphagbm-*` 永远不会被自动出库。只有月度 `check_upstream_updates.py` 能发现，而它的结论目前没有任何流程消费（不进 prune、不进出库建议）。修法建议：让 prune 复用月度检查的 `source_path_missing` 结果，或把 origin 路径存在性纳入出库规则。
- 本轮 7 项卸载建议待用户确认（`reports/usage/pending-cleanup.json`，status=pending，绝不自动执行）。

## 2026-09-12（周度治理·网络故障与修复批次）

已解决：

- 周度流水线第 1 步连续两次失败（`RemoteDisconnected` / `SSLEOFError`），重试无效。根因：网络中间设备切断 Python OpenSSL 的 TLS 指纹（api.github.com 与 raw.githubusercontent.com 均中招）；curl（LibreSSL）与 gh（Go）指纹放行；本地代理 127.0.0.1:7890 对 GitHub 出口反而失效（分流节点问题）。已修复：`scripts/weekly_curation.py` 新增 curl 子进程回退（`_curl_fetch` / `_api_get_curl`，`raw_file_bytes` 同步回退），urllib 遇 SSL 切断/连接重置时自动降级，向后兼容，CI 等正常环境零影响。修复后全流程跑通。
- curl 回退首版漏了 `-L`：prune 检查上游时 `leecyno1/dasheng-media-workflow-skills` 返回 301（上游已改名）被误判为失败。已加 `-L` 跟随重定向，与 urllib 自动重定向行为对齐。
- 上游改名事实：`leecyno1/dasheng-media-workflow-skills` → `leecyno1/newma-media-studio`（301 重定向，上游存活，prune 未误判 404）。SOURCE.txt 与 origin 覆盖仍指旧名，GitHub 会重定向，暂不需改动；若后续 404 再更新。
- 已知残留：curl 子进程命令行携带 token（`ps aux` 可见），本机单用户环境风险可控；后续可改用 `--config -` 从 stdin 传 header 消除。

待观察：

- Python OpenSSL TLS 指纹切断是否为长期网络策略：若恢复，curl 回退自动闲置无害；若持续，后续脚本（如 `check_upstream_updates.py`）如遇同类失败可复用 `_curl_fetch` 模式。

## 2026-09-11（记忆恢复批次）

已解决（commit `2cdfd9f`，已推送 origin 与 gitee）：

- 远端 README 三张图裂：`assets/hero-v2.png`、`assets/weekly-pipeline.png`、`assets/bundles-duo.png` 被 README 引用但从未提交，GitHub/Gitee 上 404。根因是 `026c424`（2026-08-19）提交时 `scripts/publish_weekly.sh` 的白名单不含 `assets/`。三张图已入库，被取代的 `assets/hero.png` 已删除。
- 白名单已补 `assets/` 与 `.gitignore`（2026-09-08 修改，2026-09-11 随本次提交入库）。
- 记忆文件陈旧：本文件曾记录 318 个技能目录，`QODER_HANDOFF.md` 曾记录 403 个技能；实际为 `skills/default/` 560 个目录、注册表 424 个技能。两者已校正。
- 会话上下文丢失后，新会话未必挂载 `SearchMemory`/`UpdateMemory` 与 `schedule` MCP，记忆必须落在仓库文件里才可恢复（恢复顺序见 `QODER_HANDOFF.md`）。
- GitHub 仓库已改名为 `leecyno1/boutique-skills`：推送时远端返回 "This repository moved"。旧 URL 仍重定向，`git ls-remote` 新旧地址同指同一提交，推送不受影响。仓库大部分位置（`scripts/generate_assets.py`、`scripts/import_installer_default_skills.py`、`docs/generated/*`、`docs/tiers/*`、`docs/SKILL_MANUALS.md`）早已用新名，只有三处遗留已修正：`scripts/generate_finance_suite.py` 的硬编码 source/native_origin、`catalog/suites/finance-investment-standard.json`、`README.md` 套件表对应行。`origin` 远端地址已指向新名；Gitee 未改名，`GITEE_URL` 保持原值。本地目录名仍为 boutique-openclaw-skills，属目录名不是仓库名，不改。
- `scripts/publish_weekly.sh` 白名单原本不含 `findings.md` 与 `task_plan.md`，这两个记忆文件的改动永远不会被周度流程提交；已补入白名单。

未决：

- 周度治理 Quest 在 2026-08-29、2026-09-05 两次未触发，`reports/weekly-curation/` 与 `reports/usage/` 最新日期停在 2026-08-22。下次预期触发 2026-09-12（周六）09:00 Asia/Shanghai。
- `reports/usage/pending-cleanup.json` 的 `items` 为空，无待确认卸载项。

## 2026-08-09（已解决）

- `skills/default` 当时含 318 个技能目录。
- `catalog/default-skills.json` 当时有 320 条分层条目，但仅 179 个唯一技能 ID，因为 low/medium/high 是累积分层。
- 当时所有默认目录条目的 `source` 都指向 `leecyno1/auto-install-Openclaw`，是镜像/拷贝路径而非原生上游。
- `README.md` 声称包含原始仓库链接，但当时的默认目录并未提供。
- 当时工作流按周运行，需求是月度评审。

以上五项已在 enriched catalog 升级中解决：原生来源覆盖后 `needs_origin_review = 0`（418 个已核验或引用，6 个预设能力豁免），分层与索引由 `scripts/generate_enriched_catalog.py` 生成，周度治理保留并另加月度深度评审建议。
