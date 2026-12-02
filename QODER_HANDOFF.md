# Boutique Skills 交接给 Qoder

更新时间：2026-12-01

接手先读 [AGENTS.md](AGENTS.md)（Agent 入口与硬规则）。换新机器读 [docs/MIGRATION.md](docs/MIGRATION.md)。

## 仓库信息

- 路径：/Users/a1/Desktop/项目/boutique-skills/boutique-skills（2026-11-25 迁入新 Mac；旧机 /Volumes/PSSD/Projects/boutique-skills 保留不动）
- 默认分支：main
- GitHub：https://github.com/leecyno1/boutique-skills（远端 origin；2026-09-11 由 boutique-openclaw-skills 改名，origin URL 已同步更新）
- Gitee：https://gitee.com/leecyno1/boutique-openclaw-skills（远端 gitee；未改名）
- 注意：字符串 `boutique-openclaw-skills` 现在只应出现在 Gitee 仓库地址与历史记录里（旧会话转录目录、RepoWiki 目录、早期报告中的绝对路径）。仓库名、本地目录名、GitHub 地址都已统一为 `boutique-skills`。
- 当前技能数：286（catalog/skills.enriched.json，生成于 2026-12-02；11-02 退役 132 个、11-07 周度发现补回 15 个到 319，11-11 设计去重出库 2 个到 317，11-14 发现入库 11 个到 327，11-21 发现入库 5 个到 332，12-02 人工退役 46 个需第三方注册密钥的技能到 286）；skills/default/ 目录 423 个（含未注册候选与套件成员）
- 横向分层：high 286 / medium 59 / low 46（累积分层，非互斥）；纵向 L1 12 / L2 118 / L3 156
- 星级分布：5★ 99 / 4★ 141 / 3★ 40 / 1★ 6
- 来源核验：280 已核验或引用，6 个预设能力豁免，needs_origin_review = 0
- 标准包：21 个 Skill（上限 40，零第三方 key；packs 为参考推荐不随包安装）。frontend 槽位 = `design-taste-frontend`（96，taste 为标准默认设计库）
- 金融投资标准组合：22 个 Skill（能力位去重，上限 40；需第三方注册密钥的技能不入选，`TUSHARE_TOKEN` 除外）
- 退役登记：`catalog/retired-skills.json`（184 个 id + 9 个整库屏蔽 + 10 个共用不屏蔽），发现/导入阶段自动跳过；过时退役分析见 `reports/usage/obsolescence-analysis-2026-11-02.md`，设计流派裁定见同文件 `design_school_decision`。整库屏蔽只适用于“该库已无在库技能”的情况，`tests/test_retired_guard.py` 会断言屏蔽库不覆盖任何在库 origin。12-02 退役的 46 个全在 `archive/skills/2026-12-02/`
- 组合 API Key 政策：大模型 key 与 GitHub 工具 token 豁免；第三方注册 key 在标准组合与金融组合都是硬过滤，金融组合额外放行 `TUSHARE_TOKEN`（详见 docs/WEEKLY_CURATION.md）

本仓库收录经过搜索、去重、来源审计和评分的 Agent Skills。维护重点是来源可追溯、能力不重复、依赖透明、评分可复核、安装可用。

## 移交新机器（2026-11-25）

本仓库要整体搬到新 Mac 继续开发。迁移包已备好：`/Volumes/PSSD/123/boutique-skills-新机迁移/`，仓库副本在其下 `boutique-skills/`，含完整 `.git` 与双远端配置，工作区干净。**原目录 `/Volumes/PSSD/Projects/boutique-skills` 保留不动**，两边都是完整可用的仓库。

落地步骤、离线验收命令、硬编码路径清单、定时任务重建参数与禁止事项全部写在 [docs/MIGRATION.md](docs/MIGRATION.md)。三条最要紧的：

1. **同一时间只允许一台机器启用周度任务**，两台同时跑会重复发现、重复发布并互相覆盖。切换顺序：先停旧机 → 新机离线验收 → 再建新机任务。
2. 副本带着可用的远端配置，`git push` 是真会生效的。验收前不要自动推送或发布。
3. 未随盘的是机器状态与无关项目：本机技能安装目录与归档、钥匙串与 gh/git 凭据、`.qoder/repowiki` 缓存、遥测扫描缓存，以及 `boutique-skills.stale-*` 两个旧克隆、`OpenClawInstaller`、`公众号文章` 等同级项目。

## 当前待办（2026-12-01 更新）

本轮按用户要求只做本地提交，不推送。本轮基线为 `8615e1a5`；本轮只新增本地提交，继续领先 `origin` / `gitee`，具体提交号以 `git log --oneline -1` 为准。持久结论：`publish_weekly.sh` 白名单已含 `assets/`、`.gitignore`、`findings.md`、`task_plan.md`、`profiles/`，`.gitignore` 排除遥测缓存、归档与上游同步 staging；发布脚本内置 HTTPS→SSH 回退；周度流程共 11 步，第 2 步为事务化上游同步，第 3 步为归档式出库，第 9 步为审计 + 语法门禁 + 风险门禁 + payload inventory 检查 + 11 个测试文件。

## 仓库结构评审与治理硬化（2026-12-01）

结论：`skills/default`、`catalog`、`scripts`、`tests`、`reports` 的顶层布局合理；本轮已把评审中发现的“多权威来源、不安全失败模式、生成物与运行时契约漂移”按 P0/P1/P2 全部落地。

1. **P0：prune 改为归档式退役。** `remove_skill` 不再硬删除，payload 移到 `archive/skills/<date>/<skill-id>/`，登记 `catalog/retired-skills.json`，同步清理活跃注册表与 origin override；写入失败完整回滚。被 capability/profile 引用的技能拒绝自动出库并记为 blocked。
2. **P0：上游 `--apply` 改为事务。** 新增持久 baseline 与被忽略的 staging；先规划全部来源，再下载校验，最后原子替换。本地修改会阻断覆盖或删除；只清理 baseline 跟踪且本地未修改的上游删除文件，本地独有文件保留；任一来源 error/conflict 或提交失败都会中止并回滚。
3. **P1：统一 catalog 权威源。** `profiles/capabilities.json` 成为 42 个稳定 capability 的唯一权威映射：22 个 `skill`、4 个 `native`、16 个 `reference`。profile 解析只安装活跃且本地存在的技能；`catalog/skills.json` 改为 22 个 skill 目标的生成兼容视图，不再驱动安装。
4. **P1：137 个未注册 payload 有账目。** 新增 `catalog/payload-inventory.json` 与 `scripts/inventory_skill_payloads.py`：469 个目录中 332 installable、129 quarantine、6 suite、2 reference；周度流程生成并 `--check`。
5. **P1：套件显式区分可安装与参考。** 4 个参考套件设 `installable: false`，4 个本地覆盖完整的套件设 `true`；安装器拒绝 target=source，并在创建目标目录前预检全部成员。
6. **P2：license 硬门槛与报告降噪。** 自动入库只接受 MIT/Apache-2.0/BSD-3-Clause/BSD-2-Clause/ISC/MPL-2.0；未知与 NOASSERTION 留 review。上游与审计 latest 报告除时间戳外内容不变时保留旧时间戳。

验证只使用隔离测试，没有执行真实 live prune，也没有联网应用上游同步。

新机专属（迁移未完，优先处理）：

- **周度任务已重建但保持禁用（2026-11-25）**：新机任务 `d51a3f6e-82ad-4183-99af-71c7b2fcb928`，cwd 为本机仓库路径，周六 09:00 Asia/Shanghai，Full Access，独立会话，`enabled=false`（pauseReason=manual）。启用前必须确认旧机 `436c5b6e` 不会再跑；两台同时启用会重复发布并互相覆盖。启用只需 `qoder_cron enable`，参数无需再改。
- **Qoder 标准包精简为 11 个（2026-11-25）**：标准包 21 个装入后，按"本机缺少运行时或与内置能力重复"归档 10 个（gpt-image-2-style-library、minimax-web-search、minimax-docx、news-radar、task、model-usage、openclaw-cron-setup、agent-browser、html-anything、url-to-markdown），全部移到 `~/.qoder/skills-archive/`，可原样移回。留 11 个：design-taste-frontend、github、skill-security-auditor、global-stock-data、agent-reach、find-skills、ian-xiaohei-illustrations、baoyu-format-markdown、content-strategy、data-analyst、fullstack-dev。`~/.claude/skills`、`~/.agents/skills` 仍不存在，`~/.codex/skills` 只有自带 `.system`。**不要从旧机拷安装目录。**
- **本机技能现状（2026-12-02）**：上一条的"精简为 11 个"已过期。现在 `~/.qoder/skills` 28 个、`~/.codex/skills` 25 个（不含 `.system`），其中 `tushare-data` 是官方离线包（无 LICENSE 文件，未入库），其余均与仓库逐文件一致，唯一例外是 uzi-skill 的本地补丁（见 findings 2026-12-02，仓库已同步收录）。归档在 `~/.qoder/skills-archive/`（11 个，含 12-02 归档的 skill-security-auditor）与 `~/.codex/skills-archive/`。运行前置：requests、pandas、tushare、akshare、baostock 等已用 `pip --user --break-system-packages` 装好；Tushare token 存在 Tushare 官方本地存储，shell 里没有导出 `TUSHARE_TOKEN`（只读键名）；playwright 只装了 Python 包，没下载 Chromium。未解决：`agent-reach` 的 CLI 本机缺失（不在 PATH，`~/.local/bin/agent-reach` 不存在）；yfinance 在本机被 Yahoo 限流，`etf-premium` 跑不通。**不要从旧机拷安装目录。**
- **留用技能的运行前置（2026-12-02 更正）**：`agent-reach` 的 CLI 本机未安装；`global-stock-data` 的 `requests` 已装；`data-analyst` 需 pandas（已装）；`github` 需 `gh auth login`（本机已完成）；`baoyu-format-markdown`/`find-skills` 走 `npx`（本机已可用）。卸载建议仍不自动执行。
- **GitHub 凭据已就绪（2026-12-01 复核）**：`gh auth status` 已登录为 `leecyno1`，环境里没有 `GITHUB_TOKEN`/`GH_TOKEN`，脚本通过 `gh auth token` 取 token。启用周度任务前仍需确认旧机不会再跑；密钥只写键名，不写值。
- **仓库根 origin 已全部落位（2026-11-25）**：82 个技能改指技能子目录，镜像副本统一取顶层 `skills/<id>`；`news-radar`、`agentmail-cli` 登记为 wrapper；`gstack` 整仓快照保留。脚本 `scripts/resolve_metadata_only_origins.py`（dry-run 默认）+ `tests/test_origin_resolver.py` 已接入周度第 9 步。

下面 1-15 是迁移前遗留的治理待办，编号保持不变。

未决（按处理紧迫度）：

1. **`pending-cleanup.json` 仍是旧机数据，不得执行**：97 项 status=pending，路径全是旧机 `/Users/lichengyin/.qoder/...`。新机 Qoder 技能现为 28 个（2026-12-02），这些旧路径在磁盘上根本不存在。安装技能并重跑遥测后再重建建议；届时的 remove 仍需用户当轮确认，不要跨周悬挂（理由见待办 2）。
2. **归档式卸载对客户端重装不具持久性（2026-11-21 复核）**：`~/.qoder/skills-archive` 现有 183 个目录、`~/.codex/skills-archive` 186 个（11-12 记录 qoder 归档目录不存在，现已重新出现）。11-02 归档的技能被客户端还原过至少两次（2026-09-16 批量、11-07 之后再一次）。含义：卸载确认应当轮执行并复核活目录数，跨周悬挂会被还原抹掉。
3. **上游描述漂移静默改分类（2026-11-25 已加门禁）**：`scripts/check_category_drift.py` 用当前分类器分别计算同步前快照描述与新描述的类别，变化即 `[DRIFT]` 并阻断发布，已接入 weekly_cycle 第 5 步。本地改关键词表两侧同变、不会误报。剩余人工部分是 `[NEW]`：新入库技能没有旧描述，仍需逐个读 SKILL.md 核对。
4. **新入库技能必须逐个核对分类（2026-11-21 实证）**：本轮 5 个新技能（Jeffallan/claude-skills）全部静默错分，且没有一个落进兜底桶，门禁不会拦。触发词分别是 writing / planning / trade（trade-offs 连字符复合词，词边界救不了）/ search / design+s。**入库后先跑分类探针，别等门禁。** 该库 5 个岗位不同，不是单一分类家族。
5. **仓库根 origin 已全部落位（2026-12-01 补完）**：2026-11-25 第一批把 82 个 `metadata_only_root_no_skill_md` 定位到技能子目录（33 content / 8 content_canonical / 31 skill_id / 10 skill_id_canonical），写回 `catalog/native-origin-overrides.json` 并由周更接管内容更新。本轮把剩余 5 个 Jeffallan/claude-skills 技能定位到 `plugin/skills/<id>`；`news-radar`、`agentmail-cli` 是 wrapper，`gstack` 是整仓根技能、同步超 200 文件/2MB 上限，按快照保留。不可同步项只剩 gstack 这 1 个 `metadata_only_root_too_large`。
6. **导入函数静默 0 落盘（2026-11-25 已修）**：`register_candidate` 现在对空抓取打 `[WARN] ... missing SKILL.md or empty tree`、超限打 `[SKIP] ... exceeds limits`、部分文件下载失败打 `[WARN]`。下一轮 nuwa-skill 若仍 0 落盘，日志会说明落在哪个分支。
7. **治理链路已恢复，自动运行仍需盯**：旧机 Quest `436c5b6e-10c6-487b-b73a-1504e4cc89c0`（2026-11-21 最后一跑 succeeded），新机任务 `d51a3f6e-82ad-4183-99af-71c7b2fcb928` 已建但 **enabled=false**。启用前确认旧机不会再跑。2026-11-07 那次 `lastRunStatus=canceled`（发现阶段被 17MB 大响应截断，已修 `IncompleteRead` 回退）；2026-11-14 那次跑到第 9 步被兜底桶门禁拦下、本地修复后第 10-11 步未执行，改动悬挂到 11-21 才随本轮发布。旧的 chatOnly 任务（`70f2e60c`）与上一版 workspace 域任务（`d86c21e2`）已删除。**下次自动运行重点核对：第 5 步分类漂移门禁是否报 [DRIFT]/[NEW]、第 9 步门禁是否拦下新技能分类、第 10-11 步是否真的跑完（看远端 SHA 是否前进）、上游同步 20–25 分钟是否跑完、发布是否走了 SSH 回退。**
8. **路径级失效已纳入周更治理（2026-10-31）**：`check_upstream_updates.py` 在 `source_path_missing` 时会自动迁移 origin——先按 SKILL.md 内容哈希，再按唯一同名目录，最后在版本/稳定分支（如 `taste-skill-v1.9`）里找原路径；迁移写回 `catalog/native-origin-overrides.json` 与 `SOURCE.txt`，并从新路径同步。`weekly_curation.py prune --upstream-report` 消费同一份报告，只对迁移失败、确认已删除的孤儿出库，并用 origin 是否已变动防止旧报告误删。10-31 那轮 52 个失效路径：30 个迁移成功、22 个确认删除并出库。**11-14 与 11-21 两轮迁移数均为 0，上游无重组。**
9. **过时退役已执行（2026-11-02）**：按“模型/harness 是否已覆盖”标准，本机归档 193 个技能（300 份副本），仓库出库 132 个（436→304），全部登记进 `catalog/retired-skills.json` 防再导入。其中 codex 侧 ecc 一族（tdd-workflow、e2e-testing、security-review 等 24 个）近 30 天引用量高，属归档观察：若 Codex 输出质量下降，`mv ~/.codex/skills-archive/<name> ~/.codex/skills/` 即可恢复。
10. **人工复核队列**：`alibaba/open-code-review`（54786 星，Apache-2.0）被 monorepo 门槛（`skill_subdirs=2 < 3`）挡下而非聚合商店规则，评估与入库条件见 `reports/source-discovery/open-code-review-review-2026-09-30.md`；同批 `pascalorg/editor` 建议维持不收。`Jeffallan/claude-skills` 有上百个工程专家技能，本轮只入库 5 个，是否继续收录需人工裁定。`computer-use`（qoder 历史 73 次调用、未收录）是本轮 discover 建议，收录前先确认 canonical 上游（可能由 Qoder 插件提供）。
11. **`agent-reach` 已随标准包装入 Qoder（2026-11-25）**：`~/.qoder/skills/agent-reach` 已存在，CLI 在 `~/.local/bin/agent-reach`。仓库与标准包 `social-research` 槽位均已收录，周更会自动同步上游。
12. **设计流派已收敛完毕（2026-11-11 第二轮）**：taste-skill 是标准默认设计库，标准包 frontend 槽位已换成 `design-taste-frontend`(96)。其余设计技能按“优于 taste 或互补则留，否则按重复出库”筛完：出库 animation、impeccable、frontend-design、web-animation-design 4 个；保留 review-animations 98、pick-ui-library 92、scroll-world 93、generative-ui 92、huashu-design 81、gsap ×8 与 taste 家族 13 个（互补岗位，不重复）。裁定与保留理由记在 `catalog/retired-skills.json` 的 `design_school_decision`。**后续发现新的设计流派，先按这条规则判断，不要默认收录。**
13. **分类器兜底桶已清空（2026-11-11 第三轮）**：`commerce-ops` 是“关键词全不命中”的兜底桶，原有 16 个技能静默错分，现已逐个核对 SKILL.md 归位。`tests/test_category_classifier.py`（已接入周度第 9 步）断言兜底桶只能由显式覆盖产生、目录分类与分类器实时一致。**新技能落进兜底桶时，读它的 SKILL.md 后写进 `CATEGORY_OVERRIDES`，不要留着错分；加短关键词前先判断会不会嵌在别的英文单词里。**
14. **宽匹配已逐个核对完毕（2026-11-12 第四轮）**：`BOUNDARY_KEYWORDS` 现为 9 个 `ui/ios/media/vision/dev/market/compress/design/valuation`，每个都有具名实证误命中；`BOUNDARY_INFLECTION = (?:s|es|ed|ous)?` 保住 stocks/images/tasks/dangerous 这类合法屈折，**故意不放过 -ing 与 -er**。`search` 实测无危害不收。覆盖表 80→94 条（11-14 +2、11-21 +6、11-25 EGM +4、12-01 分类漂移 +5，现 111 条），新增三个家族：tradermonty 交易 edge 流水线→finance-trading、Claude-BugHunter 漏洞赏金→security-audit、ECC Agent 工程→agent-orchestration。**改关键词表前先跑影响面模拟，改完必须重生成目录并跑 7 个分类器用例；同库同岗的家族核对完就加进 `test_reviewed_families_stay_in_one_category`。** 归位会联动掉星，那是评分模型既有设计，不是 bug。
15. **EGM 家族已裁定（2026-11-25 用户决定：全部 agent-orchestration）**：egm-brainstorm/draft/drift-report/resolve/bootstrap 原先按 "design" 关键词全落 design-ui，但核心是 Elephant/Goldfish 多 Agent 协商与并发评审编排（docs-office 只覆盖文档岗位，解释不了 resolve 协商）。已从 design-ui 92 L2 移到 agent-orchestration 85 L3（评分模型既有联动，不是 bug），并作为第四个家族加入 `test_reviewed_families_stay_in_one_category`。

## 最近完成（2026-12-02 uzi 补丁入库 + 退役需注册密钥的技能）

- **uzi-skill 本地补丁入库**（`a8f91539`）：股东户数改为按代码直查东财，冷启动 10 分钟以上降到 79 秒；新增 `tests/test_vendored_patch_guard.py` 防上游同步静默覆盖。详见 findings 2026-12-02。
- **7 个需第三方注册密钥的技能退役**（用户裁定“归档，不再展示”）：canslim-screener、vcp-screener、finviz-screener、theme-detector、value-dividend-screener（FMP / FINVIZ），alphagbm-options-strategy、alphagbm-bps-backtest（ALPHAGBM）。payload 在 `archive/skills/2026-12-02/`，已登记 `catalog/retired-skills.json`（138→145）。本机本来就没装，无需本机操作。
- **先改生成器再退役**：`remove_skill` 拒绝出库被 profile 引用的技能，而金融组合成员全算 profile 引用，组合又从目录生成。顺序是改 `scripts/generate_finance_suite.py` 的候选表 → 重生成组合 → 再调 `remove_skill`。没有给 `remove_skill` 加绕过开关。
- **金融组合的 key 政策由软惩罚改为硬过滤**：`pick_best` 直接跳过需要第三方注册密钥的候选（LLM key、GitHub token、`TUSHARE_TOKEN` 豁免）。删掉 4 个无钥匙候选的筛选位（成长 / VCP / 股息价值 / 美股全市场），组合 28→22，只剩 `TUSHARE_TOKEN`。否则期权位会顶上来同样要 FMP 的 options-strategy-advisor。
- **同日第二轮：目录里其余需第三方注册密钥的技能也归档**（用户裁定）：39 个出库，payload 在 `archive/skills/2026-12-02/`，退役表 145→184。FMP 15 个（美股财报日历、PEAD、机构流向、期权建议等）、ALPHAGBM 13 个、AGENTMAIL 3 个、PAPERLESS 2 个，以及 ima 之外的单个（tavily-search、lark-calendar、media-downloader、finance-sentiment、openclaw-stock-data-skill 等）。目录 325→286，skills/default 462→423。剩留 3 个没动：`baoyu-image-gen`（要的全是大模型 key，只是 GOOGLE_API_KEY / AZURE_OPENAI_API_KEY 等键名不在豁免表里，按政策不算注册密钥）、`ima`（被能力位 `ima_notes_knowledge` 引用）、`baoyu-post-to-wechat`（在 profile `creator_cn` 的 extra_skills 里，需微信 app secret）。后两个要退役得先改能力位 / profile 裁定。
- **README 撤掉对 `docs/generated/finance-skills-mapping.md` 的 3 处链接**（生成器里删）。该文档与 `catalog/tushare-finance-routing.json` 是 8 月一次性产物，无脚本重生成，文件保留但不再被链接；后者仍被生成器读作 Tushare 路由注解，其中已退役技能的条目不会被用到。
- **软提及未处理**：dasheng-video-director / dasheng-video-explainer-html 的 SKILL.md 提到 `media-downloader`，edge-signal-aggregator 提到 `institutional-flow-tracker`，trader-memory-core 的来源清单提到 `pead-screener`、`earnings-trade-analyzer`（还有早已退役的 `vcp-screener`、`canslim-screener`）。都是“可选来源”一类的说明文字，不是运行依赖，未改上游正文。
- **未动的**：`catalog/suites/alphagbm.json` 是不可安装的上游参考清单（列 30 个、本地从未收齐），现在本地已无任何 alphagbm payload，清单仍在。README 能力映射的“选股 / 机会发现”一行已由生成器改为 sector-analyst / edge-signal-aggregator / us-value-investing。
- **门禁**（第二轮后重跑）：audit 286/280 各类问题 0，category drift 0，syntax 958 py + 375 js 错误 0，risk 16=16 new 0（基线剪掉 vcp-screener 已归档的 1 条），inventory 覆盖 423 目录，12 个测试文件 86 用例全过，`install-suite.sh finance-investment-standard --dry-run` 正常。

## 最近完成（2026-12-01 治理硬化与权威源统一）

- 完成 P0/P1/P2 六项改造：归档式 prune、事务化上游同步、capability 权威映射、payload inventory、套件可安装性、license 硬门槛与 latest 报告降噪。
- 新增 `profiles/capabilities.json`、`scripts/catalog.py` 解析契约、`catalog/payload-inventory.json`、`scripts/inventory_skill_payloads.py`；`catalog/skills.json` 已重生成 22 个活跃 skill 兼容项，并保留 4 个 native 与 16 个 reference 列表。
- 新增 catalog authority、payload inventory、suite install 测试；扩展上游事务与退役测试。最终 11 个测试文件 85 个用例全部通过。
- 重生成 enriched catalog、标准包、金融套件、分类文档与审计报告：332 skills / 469 payload directories / 21 standard / 28 finance / 8 suites。
- 最终门禁：audit 332/326，missing / duplicate / missing_native_origins / standard_bundle_issues / profile_issues / compatibility_issues 全 0；syntax 1437 py + 404 js，0 错误；risk 17=17、new 0；inventory `--check` 通过；category drift 0；`git diff --check` 干净。
- 四个金融评测保护文件未改动、未暂存；本轮只创建本地提交，不推送。

## 最近完成（2026-12-01 仓库结构评审与契约修复）

- 完成结构评审：顶层布局合理，但注册表双权威、137 个未注册目录、套件本地覆盖不足、prune 不安全失败模式与上游同步非事务是主要风险。分优先级建议已写入本节“仓库结构评审”与 `findings.md`。
- 修复 `software_saas` profile 的能力名 `subagent` → `multi_agent_dispatch`，新增测试遍历所有 profiles。
- 修复 `docs/SKILL_MANUALS.md` 生成链接缺少 `../` 的问题，新增测试检查本地手册目标存在。
- 修复上游 URL 解析：`release/v3.8.55` 不再被拆成 ref=`release`；GitHub tree API 的 ref 再做 URL 编码。5 个 OmniRoute 技能已实测可正常同步，不再误报 `source_path_missing`。
- 上游同步与 prune 的 GitHub 读取改为 fail-closed：403 不再被当成 404，`truncated` / 无效树不再被当成完整结果；上游报告出现 `error` 时同步脚本非零退出，周度流程会中止。两处都有回归测试。prune 的 `rm -rf` 归档问题仍留在 P0 待办。
- 文件下载改为 GitHub Contents API 优先、raw + curl 回退，递归 tree 的 API 超时从 12 秒调到 30 秒；解决本机 raw 主机持续超时与自引用大仓库正常树响应被误判失败的问题。路径级来源遇到 OpenClaw 这类 `truncated` 树时回退 Contents API 只列目标目录，其他错误仍中止。
- 补完剩余 5 个 Jeffallan/claude-skills 的 origin，指向 `plugin/skills/<id>`；仓库根 origin 的 metadata-only 缺口清零，只剩 `gstack` 的整仓快照限制。同步/迁移写回现在同时识别 `SOURCE.txt` 的 `Source:` 与 `Upstream skill:` 两种来源行，5 个技能的来源记录已同步修正。
- 本轮发现评估 30 个候选：4 个 import、23 个 review、3 个 skip；按报告-only 模式未自动入库。OmniRoute 的 5 个技能已在库；nuwa-skill 连续两轮 0 落盘需人工复核；hyperframes 与 daily_stock_analysis 先做能力重叠评审。
- 上游同步两轮完成：第一轮应用 38 个技能更新，唯一 error 是 OpenClaw 整仓递归树被截断；修复路径级 Contents API 回退后，第二轮检查 316 个来源、0 error、0 迁移。最终报告为 current 287 / wrapper_origin 27 / metadata_only_root_too_large 1 / updated 1；该 updated 是 `frontend-dev` 的行尾空格规范化后被上游重新覆盖，已再次清理。
- 分类漂移最终归零：`gpt-image` 上游描述扩展到 GPT Image 2.5/2.6 后由 `search-research` 变为 `design-ui`，核对 SKILL.md 后接受并显式固定为 `design-ui`；`CATEGORY_OVERRIDES` 110→111 条。
- 最终门禁全绿：audit 332/326（missing / duplicate / missing_native_origins / standard_bundle_issues 全 0）；syntax 1437 个 Python + 404 个 JavaScript，0 错误；risk 17=17、new 0；8 个测试文件 57 个用例全部通过；`git diff --check` 干净。

## 最近完成（2026-11-25 新机落地：门禁修复 + 分类漂移门禁）

- 新机离线验收时 `check_new_risks.py` 失败。根因两个：已提交的 `reports/audit-latest.json` 带旧机绝对路径，换机后基线全部对不上；`scan_text_files` 有 120 文件上限且按 `rglob` 文件系统顺序遍历，uzi-skill（199 个可扫文件）与 design-taste-frontend（136 个）从未被完整扫描，两台机器可能得出不同命中集合。
- 修复：审计报告 `risky[].file` 与 `resolved[].path` 改为仓库相对路径；扫描改为 `sorted(rglob)` 且默认无上限（1925 个文件 0.6 秒）；风险扫描扩展到 137 个未注册目录（仍只影响风险项）。同时补上 `.mjs` 后缀并把 eval 正则收紧为只认裸调用（成员调用 `model.eval()` / `tab.eval()` 不再误报），基线 15→17，新增命中逐条复核后接受，理由见 findings.md 2026-11-25。
- 新增 `scripts/check_category_drift.py`：同步前快照 `skills.enriched.json`，重建后用当前分类器对比旧描述分类 vs 新描述分类，变化即 `[DRIFT]` 并非零退出；`[NEW]` 列出新入库技能供人工核对。`tests/test_category_drift.py` 4 用例已接入第 9 步（测试文件 6→7）。本地改关键词表不会误报。
- `weekly_curation.py` 的导入静默失败补日志：空抓取 `[WARN]`、超限 `[SKIP]`、部分下载失败 `[WARN]`。
- 新机补装 PyYAML 6.0.4 / Pillow 13.0.0（PEP 668 下用 `--user --break-system-packages`）。
- EGM 家族 5 个技能按用户裁定从 design-ui 归入 agent-orchestration：design-ui 36→31、agent-orchestration 15→20，L2 127→122 / L3 193→198，5★ 101→96 / 4★ 159→164；覆盖表 102→106；标准包 21、金融组合 28 与安装分层 low 52 / medium 67 / high 332 不变。家族断言同步加入分类器测试。
- 新机重建周度任务（已建、已禁用）并把标准包 21 个技能装入 `~/.qoder/skills`。
- 修掉 macOS 自带 bash 3.2 不支持的 `mapfile`：`install-standard-bundle.sh`、`install-suite.sh`、`install-profile.sh`、`sync-upstream.sh` 改用 while-read 循环。新机没有 Homebrew bash，安装脚本此前直接报 `mapfile: command not found`。
- 验收：audit 332/326 四类计数全 0、risky 17 全部在基线；syntax 1372 py + 397 js errors 0；risk 17=17 new 0；7 个测试文件全 PASS。

## 最近完成（2026-11-25 整理项目 + 备好新机迁移包）

- 新建仓库根 `AGENTS.md`：Agent 入口、权威文档顺序、7 条硬规则（目录只能脚本生成、兜底桶必须为空、设计只认 taste 默认、出库走归档、4 个保护文件、发布只用 publish_weekly.sh、密钥只读键名）、验收命令、工具链。已加进 `publish_weekly.sh` 白名单。
- 新建 `docs/MIGRATION.md`：随盘/未随盘清单、新机 6 步落地、离线验收、硬编码与陈旧引用清单、周度任务重建参数、禁止事项。
- 迁移包 `/Volumes/PSSD/123/boutique-skills-新机迁移/`：完整仓库副本（含 `.git`、双远端配置）+ 根 AGENTS.md/README.md + `config/boutique-skills-cron.json` 与 instruction 原文（周度任务定义，新机照抄只改 cwd）+ `config/inventory.json` + `config/TRACKED-FILES.txt`。排除 `__pycache__`、`.DS_Store`、`.qoder/`、遥测扫描缓存，以及两个 stale 旧克隆、OpenClawInstaller、公众号文章等无关项目。原目录保留。
- 副本内实跑验收（不是只比文件数）：`git ls-files -s` 与原目录逐行一致（12490 个已跟踪文件）、工作区干净、audit/syntax/risk 退出码全 0 且各计数为 0、6 个测试文件全 PASS。注意 `audit_skills.py` 会把仓库绝对路径写进 `reports/audit-latest.*`，在新路径跑审计必然产生差异，属正常。**2026-11-25 已改为仓库相对路径，此差异不再出现，风险门禁换机后可直接复现。**
- 顺手查出一个门禁盲区：`scripts/build_skills_directory.py` 需要 PyYAML，**旧机没装，该脚本一直跑不起来**；它不在周度流程里所以门禁全绿也掩盖了。已写进 AGENTS.md 与 MIGRATION.md，新机补装。
- 基线核对：HEAD `50bff92`，工作区干净，HEAD=origin=gitee；332 技能 / 469 目录，L1 12 / L2 127 / L3 193，安装档 52/67/332，标准包 21、金融组合 28。audit/syntax/risk 全 0，6 个测试文件全过。

## 最近完成（2026-11-21 周度治理 11 步跑通）

- 完整执行 `weekly_cycle.sh`，把 11-14 悬挂的 378 项改动与本轮成果一并发布。发现 29 候选 / 3 import / 5 入库（Jeffallan/claude-skills 首次入库）；出库 0。
- 上游同步 311 个来源、0 error、28 个技能更新、227 个文件变更（133 改 + 94 增）；origin 迁移 0、路径失效 0、404 0。
- 两处分类归位（详见 findings.md 2026-11-21）：5 个新技能静默错分逐个取证后加覆盖；`book-to-skill` 因上游描述漂移被挤成 search-research，已归位。覆盖表 96→102，未动关键词表。
- 门禁全绿：audit 332/326（missing / duplicate / missing_native_origins / standard_bundle_issues 全 0）、syntax 1372 py + 397 js errors 0、risk 15=15 new 0、6 个测试文件 27 用例 OK。标准包 21 位、金融组合 28 位未变。
- 发布 `e4d946a`（750 文件），三方 SHA 一致，HTTPS 直连未回退 SSH，4 个受保护文件未提交。
- 调整建议 remove 97 / consider 184 / keep 88 / discover 1，全部 pending 未执行；remove 跳升根因取证为客户端还原（见待办 1）。

## 最近完成（2026-11-12 逐个核对宽匹配）

- 探针枚举 24 个"关键词只以嵌词形式命中"的技能，逐个读 SKILL.md 判定：合法屈折与站得住的分类不动，14 个错分按家族归位（tradermonty edge 流水线 6 个→finance-trading、Claude-BugHunter 5 个→security-audit、ECC 3 个→agent-orchestration）。
- 词边界集合 4→9（新增 dev/market/compress/design/valuation），屈折白名单 `(?:s|es|ed|ous)?`；`search`/`task`/`mcp` 经实测无危害，不收，避免集合虚胖。
- 分类器测试 6→7 用例：新增 6 条跨词回归、7 条屈折回归，以及 `test_reviewed_families_stay_in_one_category`（断言三个库各自单一分类，成员 41/5/4）。
- 影响面精确 14 个技能，其余 303 个零变化：finance-trading 73→79、security-audit 5→10、agent-orchestration 12→15、design-ui 34→30、coding-devtools 27→24、search-research 29→25；L2 128→115 / L3 177→190；5★ 100→91。安装档 53/68/317、标准包 21 位、金融组合 28 位逐字节未变，兜底桶仍 0。
- 门禁全绿：audit 317/311（missing 0、duplicate 0、bundle issues 0）、syntax 1266 py + 394 js errors 0、risk 15=15 new 0、6 个测试文件 27 用例 OK。

## 最近完成（2026-11-11 分类器完善）

- 兜底桶 `commerce-ops` 从 16 个技能清到 0：逐个读 SKILL.md，按同家族惯例归类（课程家族→coding-devtools、OmniRoute CLI→coding-devtools、ponytail→coding-devtools、story 网文→writing-content、SEO→marketing-growth、论文套件→search-research、套件路由→agent-orchestration）。
- 跨词误命中：`BOUNDARY_KEYWORDS` 扩到 `ui/ios/media/vision`，reflection、baoyu-image-gen 自动归位；另修正 cli-a2a/cli-backup-sync/cli-compression、cavecrew/caveman-commit/caveman-compress、seo-agentic/seo-cluster、agentmail、build-project、analytical-method-validation 共 11 个核对过的误判。
- `classify_category` 的局部 `explicit` 字典提升为模块级 `CATEGORY_OVERRIDES`（52→80 条，按家族分组写理由）。
- 新增 `tests/test_category_classifier.py`（6 用例：兜底桶必须显式覆盖、目录与分类器一致、覆盖表分类名合法、跨词回归、真实术语仍命中、块标量头解析），接入 `weekly_cycle.sh` 第 9 步，周度测试 5→6 个。
- 影响面：30 个技能分类变化，5★ 89→100、L2 118→128 / L3 187→177；安装档 53/68/317 未变，标准包 21 位（frontend 仍 design-taste-frontend）、金融组合 28 位未变。门禁全绿（audit 0/0/0、syntax 0 errors、risk 15=15 new 0、6 测试 OK）。

## 最近完成（2026-11-11 设计去重 + taste 设为标准默认）

- 重定位：`frontend-design` 来源已定位 = `anthropics/skills@00756142`（2025-12-04，SKILL.md 逐字 94.67% 相同）；`web-animation-design` canonical 上游查不到（只有聚合/镜像，无 license 无署名），内容与在库 `review-animations`(98) 同源重复。
- 出库 4 个：animation（bytesagain，shell 包 CSS keyframes，模型原生已覆盖）、impeccable（pbakaus，竞争流派，taste 96 > 92）、frontend-design、web-animation-design。仓库 319 → 317，目录 458 → 454。
- 本机归档 4 份副本（frontend-design、web-animation-design 各 Qoder + Codex）。两者近期都有调用，dry-run 全被安全网拒绝，按人工裁定用 `--include-active --confirm`。**frontend-design 是高频技能（833 次 / 近 30 天 363 次），归档会改变日常行为**，同岗位由 design-taste-frontend 承担；回退 `mv ~/.{qoder,codex}/skills-archive/<name> ~/.{qoder,codex}/skills/`。
- taste 成为默认：`CAPABILITY_RULES` 的 frontend 候选加 `design-taste-frontend`，标准包 frontend 槽位由 generative-ui(92) 换成 design-taste-frontend(96)。generative-ui 留在库里做对话内联 widget。
- 修两个生成器 bug：`parse_frontmatter` 不认 `>-` 块标量头（4 个技能 description 变成字面 ">-"）；分类器 `ui` 裸子串匹配把 "quick" 判成 design-ui（加词边界后 11 个技能回到正确分类，design-ui 45→34）。
- 门禁全绿：audit 317/311、missing_skills 0、standard_bundle_issues 0；syntax errors 0；risk 15/15 new 0；5 个测试 OK。

## 最近完成（2026-11-11 设计流派只留 taste 一家）

- 用户给的小红书帖子指向 `elayadesign/ai-design-skills`（15242 星，MIT）。核查后不入库：与在库 taste-skill 规则互斥（elaya 禁渐变+封闭 token 集，taste 允许 shader/WebGL），同库 `figma-designer` 依赖 Figma MCP 而本机 0 个 Figma 工具，且仓库评分器给 70 分进 review、`skill_subdirs=2 < 3` 自动入库分被抬到 101。
- 本机：`landing-page-design` 两份旧副本归档（`uninstall_skills.py --include-active --confirm`，回执 archived=2）；`redesign-existing-projects` 原为 elaya 版（`6558d92fdeb2`），备份到 `~/.{qoder,codex}/skills-archive/redesign-existing-projects-elaya-20261111/` 后替换为仓库 taste 版（`0713bbfa0337`）。两个运行时现存 8 个设计技能一致。
- 仓库：`catalog/retired-skills.json` 加 `design-school` 分组 2 个 id + 2 个整库屏蔽（`elayadesign/ai-design-skills`、`elayadesign/redesign-skill`）+ `design_school_decision` 裁定记录。在库 `redesign-existing-projects` 的 origin 是 `Leonxlnx/taste-skill`，不受屏蔽影响。
- 文档校正：`docs/WEEKLY_CURATION.md` 的组合数（30/34 → 21/28）、金融组合带 key 位数（13/34 → 10/28）、标准包跳过位（去掉已不跳过的 finance-data），并补写 `--include-active` 只用于人工裁定、周度自动化不得带。

## 最近完成（2026-10-31 修复周度治理 + 首次自动上游同步 + 路径级治理）

- 周度流程扩为 11 步：第 2 步上游同步、第 3 步出库（消费同步报告）、第 9 步审计 + 两道发布门禁（`scripts/check_skill_syntax.py`、`scripts/check_new_risks.py` + `catalog/risky-baseline.json`）。
- 首次同步：436 个来源 → 118 个技能更新（468 改 + 227 新增文件），`current` 171、`source_path_missing` 52、`metadata_only_root_no_skill_md` 59、`wrapper_origin` 35。门禁拦下 `huashu-design` 的 `eval` 用法，复核后带理由放行。
- 路径级治理首次运行：30 个 origin 自动迁移（AlphaGBM 15、taste-skill 12、anthropics 3），22 个确认删除的孤儿出库；剩余 `source_path_missing` 清零。新增 `tests/test_upstream_relocation.py`。
- 本地目录改名为 `boutique-skills`，同名陈旧检出归档为 `boutique-skills.stale-2026-08-16`。桌面旧克隆 `~/Desktop/Projects/boutique-skills` 的依赖清单（wechat-multi-publisher）已并入主仓库后，整体归档为 `/Volumes/PSSD/Projects/boutique-skills.stale-desktop-2026-10-31`。
- `~/.qoder/skills/agent-reach` 软链到本仓库 `skills/default/agent-reach`，Qoder 侧可直接调用并随周更同步。


## 最近完成（2026-09-30 补漏周度治理）

发现阶段评估 41 个候选仓库，自动入库 5 个仓库共 21 个 Skill；出库检查 415 个上游，0 项移除。

| 上游仓库 | 星数 | 评分 | 入库 Skill |
|---|---:|---:|---|
| agricidaniel/claude-seo | 18000 | 80 | seo-agentic、seo-audit、seo-backlinks、seo-cluster、seo-competitor-pages |
| wanshuiyin/auto-claude-code-research-in-sleep | 16852 | 80 | ablation-planner、alphaxiv、analyze-results、arxiv、auto-paper-improvement-loop、browser-cdp |
| zenstory-ai/oh-story-claudecode | 7186 | 80 | story-cover、story-deslop、story-import、story-long-analyze |
| elementalsouls/claude-bughunter | 4731 | 80 | apk-redteam-pipeline、bb-local-toolkit、bb-methodology、bug-bounty、bugcrowd-reporting |
| nevamind-ai/memu | 14495 | 75 | memu（NOASSERTION 已核验为逐字 Apache-2.0，见其 SOURCE.txt） |

本轮另修复 `scripts/weekly_curation.py` 的 curl 回退把 token 暴露在 `ps aux` 的问题（改为 `curl --config -` 走 stdin），新增 `tests/test_curl_token_hygiene.py` 并接入 `weekly_cycle.sh` 第 8 步。

上一轮（2026-08-16）入库：

| Skill | 评分 | 定位 |
|---|---:|---|
| dasheng-vox-skills | 90/100，5 星 | VOX 视频统一编排、Manifest、Provider 路由、Shotcraft、Gemini、Remotion、QC |
| dasheng-video-omni-browser | 82/100，4 星 | 使用已登录 Chrome Gemini Omni 逐镜生成约 10 秒视频 |

## 关键目录

- AGENTS.md：Agent 接手入口与硬规则（任何机器都先读这份）。
- docs/MIGRATION.md：换新机器的落地、验收与复核清单。
- skills/default/<name>/：Skill 主文件、配置、Agent 展示信息和来源说明。
- catalog/default-skills.json：基础注册表。
- profiles/capabilities.json：42 个稳定 capability 的权威映射（skill/native/reference）。
- catalog/skills.json：由权威映射生成的 22 个 skill 兼容视图，不是安装权威源。
- catalog/payload-inventory.json：469 个本地 payload 目录的分类账目。
- scripts/catalog.py：能力映射校验、profile 解析与套件引用校验。
- scripts/inventory_skill_payloads.py：payload inventory 生成与 `--check` 门禁。
- catalog/native-origin-overrides.json：来源核验覆盖。
- catalog/suites/：组合套件（含金融投资标准组合）。
- scripts/generate_enriched_catalog.py：生成评分、依赖和文档索引。
- scripts/generate_finance_suite.py：生成金融组合（能力位去重，<= 40）。
- scripts/weekly_curation.py：周度发现/评分/入库/出库。
- scripts/telemetry_collect.py：本地使用频率遥测（扫描 Qoder/Claude Code/Codex/Kimi Code 会话日志，输出 reports/usage/ 周报与 usage-scores.json，评分联动 +0~8 分；仅本地聚合不读取消息内容）。
- scripts/usage_recommendations.py：skills 调整建议（keep/remove/consider/discover 四级，remove 写入 pending-cleanup.json 待确认）。
- scripts/uninstall_skills.py：确认后的归档式卸载（默认 dry-run，--confirm 执行，移入 *-archive/ 可恢复，活跃技能强制拒绝）。
- scripts/weekly_cycle.sh：周度全流程编排（11 步：发现→上游同步（含路径迁移）→出库→遥测→目录→组合→README→报告→审计测试→建议→发布）。
- tests/test_upstream_relocation.py：origin 迁移的单元测试（内容哈希优先、同名目录唯一才用、歧义不猜、版本分支原路径）。
- scripts/publish_weekly.sh：白名单提交并推送 GitHub+Gitee。
- scripts/audit_skills.py：全库审计。
- scripts/install-suite.sh：套件安装和 dry-run。
- reports/source-discovery/：评审报告。
- reports/weekly-curation/：周度发现/出库报告。

## 新 Skill 更新流程

1. 先在本地搜索同名和同能力 Skill，避免重复。
2. 再检查来源仓库、SKILL.md、脚本、依赖、许可证和最近提交。
3. 评估功能覆盖、可执行性、质量控制、移植性、安全、来源和维护价值。
4. 评分建议：90 分以上 5 星；75–89 分 4 星；60–74 分 3 星；低于 60 分不入库。
5. 每个候选添加 reports/source-discovery/<name>-review-YYYY-MM-DD.md。
6. 将文件放入 skills/default/<name>/，删除 __pycache__、临时文件、运行媒体和凭证。
7. 添加 SOURCE.txt，记录来源、许可证、快照提交和移植修正。
8. 更新基础目录、来源覆盖、评分覆盖和相关套件。
9. 重新生成目录：

   python3 scripts/generate_enriched_catalog.py

10. 检查安装预览：

   ./scripts/install-suite.sh <suite-id> --dry-run

## 验证命令

    python3 -m json.tool catalog/default-skills.json >/dev/null
    python3 -m json.tool catalog/native-origin-overrides.json >/dev/null
    python3 scripts/catalog.py --validate
    python3 scripts/inventory_skill_payloads.py --check
    python3 -m py_compile skills/default/<name>/scripts/*.py
    python3 scripts/audit_skills.py --report /tmp/boutique-audit.md --json /tmp/boutique-audit.json
    git diff --check

有对应测试时运行对应 pytest。若 pytest 未安装，应明确记录为测试环境缺失，不要误报成代码失败。

## Git 规则

- 禁止使用 git reset --hard、git clean、git checkout -- 覆盖工作区。
- 提交前使用白名单 git add（scripts/publish_weekly.sh 已内置）。
- 当前以下四个文件已有用户改动，不能回滚、覆盖或代提交：

    reports/finance-skill-eval/tushare-eval/standard-finance-skills-recommendation.json
    reports/finance-skill-eval/tushare-eval/tushare-finance-skill-evaluation.html
    reports/finance-skill-eval/tushare-eval/tushare-finance-skill-evaluation.json
    reports/finance-skill-eval/tushare-eval/tushare-finance-skill-evaluation.md

- 提交前确认 git diff --cached --name-only 不含以上文件。
- 提交后同步两个远端（publish_weekly.sh 自动完成）：

    git push origin main
    git push gitee main
    git fetch origin main --quiet
    git fetch gitee main --quiet
    git rev-parse HEAD origin/main gitee/main

## 周度自动治理（2026-08-19 新增）

每周定时任务（Qoder 会话 schedule，周六 09:00 Asia/Shanghai）执行：

    ./scripts/weekly_cycle.sh

流程：发现（GitHub 搜索+评分+高分入库）→ 出库（上游失效/低分/被支配）→ 重建目录 → 刷新金融组合 → 审计 → 测试 → 双远端发布。

- 入库门槛：候选 >= 75 分且含 SKILL.md 且 >= 20 星且一年内活跃且无能力重叠，且 license 属于自动入库白名单；未知/NOASSERTION 只进 review。
- 出库规则：上游 404 / 内部评分 < 60 / 同冲突组内被高出 >= 15 分的同类支配且自身 <= 70 分。出库归档到 `archive/skills/` 并登记退役，不硬删除；profile 引用技能拒绝自动出库。
- 标准组合 <= 40 base skills（一能力一技能）；金融组合 <= 40（能力位取最高分）。
- 详见 docs/WEEKLY_CURATION.md。

## 定时维护建议（月度深度评审，可与周度自动流程互补）

每周或每两周：

1. 扫描新候选和上游更新。
2. 检查已入库 Skill 的来源仓库是否有新提交。
3. 对最近更新或高使用频率 Skill 重跑评分。
4. 清理重复能力和失效来源。
5. 运行目录生成、安装 dry-run 和全库审计。
6. 只提交本轮变更，并同步 GitHub/Gitee。

记录位置：新增候选和评分报告放在 reports/source-discovery/；问题放在 findings.md；来源和版本变化写入 SOURCE.txt 与提交记录。

## 已知限制

- dasheng-video-omni-browser 依赖用户已有 Chrome 登录态和 Gemini 网页 UI，不是稳定 API。
- dasheng-vox-skills 的完整导演 CLI、Remotion 工程和实际媒体产物仍在 /Volumes/PSSD/Projects/公众号文章；本仓库收录的是可复用编排核心和必要参考文件。
- 全库审计可能报告其他 Skill 的环境变量或风险扫描提示，先确认是否属于本轮改动。
- 真实 Gemini 在线生成、Chrome 下载和平台登录不在静态验证范围内。

## 接手完成标准

Qoder 接手后应能根据来源链接或本地 Skill 目录完成搜索、评分、去重、入库、目录生成、安装 dry-run、全库审计，并在保留用户改动的前提下同步 GitHub 和 Gitee。

## 记忆位置与上下文恢复（2026-09-11 补记）

会话上下文可能整体丢失，且新会话不一定挂载 `SearchMemory`/`UpdateMemory` 或 `schedule` MCP 工具。此时按下列顺序从磁盘恢复，不要凭印象作答：

1. 本文件（仓库根 `QODER_HANDOFF.md`）：流程、规则、待办，是唯一的权威长期记忆。
2. `task_plan.md` / `progress.md`：历史阶段与验证结论（origin/index/scoring 升级已于 2026-08 完成，needs_origin_review = 0）。
3. `findings.md`：问题清单，按日期分批记录。
4. 会话转录：`~/.qoder/projects/-Volumes-PSSD-Projects-boutique-openclaw-skills/transcript/*.jsonl`，可解析出历次用户指令、工具调用与结论。
5. 结构化仓库知识（RepoWiki）：`~/.qoder/knowledges/boutique-openclaw-skills/main__zh-CN/` 与仓库内 `.qoder/repowiki/`（2026-09-09 生成，完好）。
6. 客观事实以 `git log` / `git status` / `catalog/skills.enriched.json` 的 `summary` 为准，记忆文件与它们冲突时以仓库为准并回写记忆。

Quest（定时任务）由 `schedule` MCP 服务管理，不在本仓库内，也不等于本地 cron。该工具未挂载时无法查询或重建 Quest，只能从 `reports/weekly-curation/` 的最新日期推断是否真的触发过，并在本文件登记预期触发时间。
