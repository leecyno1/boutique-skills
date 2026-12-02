# Weekly Skills Curation

每周自动化治理流程：搜索 GitHub 优质 skills、评估打分、高分入库、低分/失效/被支配技能出库、从各上游同步已收录技能的内容、刷新标准组合与金融组合，并同步 GitHub 与 Gitee。

## 一键执行

```bash
./scripts/weekly_cycle.sh
```

完整流程（11 步）：发现入库 → 上游同步（含 origin 路径迁移）→ 出库 → 遥测 → 重建目录 + 分类漂移门禁 → 刷新金融组合 → 重生成 README → 刷新遥测报告 → 审计 + 语法门禁 + 风险门禁 + 测试 → 调整建议 → 双远端发布。

先同步后出库：同步阶段会把上游搬家后的技能目录自动迁移到新路径（`source_path_missing`），出库阶段只处理迁移失败、确认已删除的孤儿技能。

## 分步命令

```bash
# 1. 搜索 + 评估（只产报告，不入库）
python3 scripts/weekly_curation.py discover

# 2. 搜索 + 评估 + 自动入库高分候选（>=75 分）
python3 scripts/weekly_curation.py discover --import-approved

# 2b. 同步前拍分类快照；后续重建目录时用它检测上游描述漂移
cp catalog/skills.enriched.json /tmp/categories-before.json

# 3. 从上游同步已收录技能（--apply 同时产出 reports/upstream-check-latest.*）
#    路径失效时按内容哈希/目录名自动迁移 origin；迁移结果写回 overrides 与 SOURCE.txt
#    文件下载优先用 GitHub Contents API，raw 主机失败时再回退 raw + curl
#    大仓库递归 tree 的 API 超时为 30 秒；当前 ref 返回 404 时才尝试版本/稳定分支
#    路径级来源遇到 truncated 树时回退 Contents API 只列目标目录；其他 error 仍中止
#    403 限流/鉴权、无效响应与无法回退的 truncated 树会明确报错；任一 error 让脚本非零退出
python3 scripts/check_upstream_updates.py --apply

# 3b. 报告里若出现 metadata_only_root_no_skill_md（origin 只指仓库根），
#     用内容哈希/唯一目录名定位到技能子目录；先 dry-run 再 --apply
python3 scripts/resolve_metadata_only_origins.py
python3 scripts/resolve_metadata_only_origins.py --apply

# 4. 出库检查（只产建议报告；带上游报告时包含路径级删除）
python3 scripts/weekly_curation.py prune --upstream-report reports/upstream-check-latest.json

# 5. 执行出库
python3 scripts/weekly_curation.py prune --apply --upstream-report reports/upstream-check-latest.json

# 6. 重建目录与标准组合，然后核对上游描述有没有改动分类
#    （使用第 2b 步在同步前拍的快照）
python3 scripts/generate_enriched_catalog.py
python3 scripts/check_category_drift.py --before /tmp/categories-before.json

# 7. 重建金融组合（能力位去重，<= 40）
python3 scripts/generate_finance_suite.py

# 8. 审计 + 语法门禁 + 风险门禁 + 测试
python3 scripts/audit_skills.py
python3 scripts/check_skill_syntax.py     # 全量编译 skills/default 下的 Python/JS
python3 scripts/check_new_risks.py        # 对比 catalog/risky-baseline.json
python3 scripts/inventory_skill_payloads.py --check
for t in tests/test_*.py; do python3 "$t"; done

# 9. 发布到 GitHub 和 Gitee（HTTPS 失败自动回退 SSH）
./scripts/publish_weekly.sh "Weekly skills curation $(date +%F)"
```

## 发布门禁

- `check_skill_syntax.py`：上游同步会把第三方代码直接写进 `skills/default`，语法错误若无人拦截会静默入库并随包发布。
- `check_new_risks.py`：把审计的 `(skill, file, pattern)` 风险命中与 `catalog/risky-baseline.json` 比对，出现基线外组合即阻断。放行一条必须先把 `(skill, file, pattern)` 加进基线，并在 `findings.md` 记录判定依据。
- `check_category_drift.py`：同步前给 `catalog/skills.enriched.json` 拍快照，重建目录后逐技能对比"旧描述分类"与"新描述分类"。不一致即阻断，`[NEW]` 行列出新入库技能供逐个人工核对。见下面分类器一节的盲区说明。
- 三道门禁与审计任一非零退出，`weekly_cycle.sh` 因 `set -e` 中止，不会发布。

## 分类器与兜底桶（2026-11-11 完善，2026-11-12 逐个核对宽匹配）

`classify_category` 是启发式：先按家族/预设集合早返回，再查 `CATEGORY_OVERRIDES`（人工核对过的覆盖表，111 条），最后按 `CATEGORY_KEYWORDS` 顺序做关键词匹配，全不命中就落到兜底桶 `commerce-ops`。分类会联动评分与纵向分层（coding-devtools / design-ui / data-analysis / docs-office / search-research / finance-data / finance-knowledge 属 L2），所以错分不只是标签难看，还会抬分或压分。

三条硬规则：

- **跨词误命中必须挡掉**。`BOUNDARY_KEYWORDS` 现为 9 个：`ui`（"quick"/"build"/"guide"）、`ios`（"ratios"/"scenarios"）、`media`（"immediate"/"medians"）、`vision`（"revision"/"provision"）、`dev`（"developer"/"development"）、`market`（"marketing"）、`compress`（"compression"/"compressed"）、`design`（"designer"）、`valuation`（"evaluation"）。每个词都有具名实证误命中才收进来——`search` 嵌在 "research" 里不算，因为 research 本身就是 search-research 的关键词，加边界只换命中词、分类不变。加新关键词时按同样标准判断。
- **词边界允许有限屈折**。`BOUNDARY_INFLECTION = r"(?:s|es|ed|ous)?"`，保住 stocks / images / tasks / dangerous / compressed / designed / markets 这类合法变形；**故意不放过 -ing 和 -er**，否则 marketing 又会命中 market、交易策略 designer 又会命中 design。
- **兜底桶只能由人工覆盖产生**。`tests/test_category_classifier.py`（7 用例）断言目录里任何 `commerce-ops` 技能都必须在 `CATEGORY_OVERRIDES` 里显式写明，并断言目录分类与分类器实时计算一致（防止手改目录或忘记重生成）。新技能落进兜底桶时，正确做法是读它的 SKILL.md、按同家族惯例给出分类并写进覆盖表，而不是留着错分。

同库同岗的家族核对完要钉住：`test_reviewed_families_stay_in_one_category` 断言 `tradermonty/claude-trading-skills` 全库 finance-trading（41 个）、`elementalsouls/Claude-BugHunter` 全库 security-audit（5 个）、`affaan-m/ECC` 全库 agent-orchestration（4 个），关键词表日后再变也不会把它们拆散。

改关键词表或覆盖表之前先跑影响面模拟（复刻全部早返回与覆盖表，先验证能 0 误差重算现有分类），改完必须 `python3 scripts/generate_enriched_catalog.py` 重生成并跑全部门禁。

**分类稳定性已加门禁（2026-11-25）。** 分类器测试只保证"目录与分类器实时一致"，不保证"上游同步前后分类不变"——2026-11-21 `book-to-skill` 因上游新增 "remote MCP book search" 被 search 关键词从 coding-devtools 挤成 search-research，门禁全绿。现在 `scripts/check_category_drift.py` 用当前分类器分别计算旧描述与新描述的分类，只用描述差异判定漂移，因此本地改关键词表不会误报；发现变化即 `[DRIFT]` 并以非零退出阻断发布。它不替人做判断：确认新分类合理就更新 findings，属于误挤就补 `CATEGORY_OVERRIDES`。

新入库技能仍要人工逐个核对：它们没有旧描述可比，脚本只打 `[NEW] skill :: category` 行。Jeffallan/claude-skills 的 5 个技能曾全部错分却一个都不落进兜底桶，自动门禁拦不住语义错分。连字符复合词（`trade-offs` 里的 trade）加词边界也挡不住，只能显式覆盖。

frontmatter 解析同样有回归测试：`description: >-` / `|-` 这类带 chomping 的块标量头必须解析出正文，不能把 `">-"` 当描述（曾影响 4 个技能，并让标准包 note 显示 `">-"`）。

## 发现与评分模型（候选仓库，0-100）

| 因子 | 分值 | 规则 |
|---|---:|---|
| GitHub stars | 0-30 | >=2000★:30; >=500★:26; >=200★:22; >=100★:18; >=50★:14; >=20★:10 |
| 活跃度 | -8~20 | 最近推送 <=30天:20; <=90天:15; <=180天:10; <=365天:5; >365天:-8 |
| 结构 | 0-30 | 根 SKILL.md +15; skills/ 子目录各 +5（封顶 +10）; 明确 license +5 |
| 质量 | 0-15 | 描述 >=60 字符 +5; 相关 topics +5; >=100★ +5 |
| 能力重叠 | -15 | 与现有冲突组能力重复 |

**入库门槛（自动）**：score >= 75 且含 SKILL.md 且 stars >= 20 且一年内有推送且无能力重叠，并且 license 必须是 `MIT`、`Apache-2.0`、`BSD-3-Clause`、`BSD-2-Clause`、`ISC`、`MPL-2.0` 之一。未知或 `NOASSERTION` 不自动入库，只保留在 review。
60-74 分进入 `review` 清单，由月评人工处理；低于 60 忽略。

## 出库规则（自动）

1. **upstream_gone**：原生来源 GitHub 仓库明确返回 404；403 限流/鉴权与网络错误会报错中止，不再按删除处理。
2. **low_score**：内部评分 < 60。
3. **dominated_duplicate**：同一冲突组内存在高出 >= 15 分的同类技能，且自身 <= 70 分。
4. **upstream_path_missing**：仓库存活但 origin 路径已不存在，且同步阶段无法迁移。同步阶段先用 SKILL.md 内容哈希、其次同名目录、再稳定的版本分支（如 `taste-skill-v1.9`）定位新路径；只有仍找不到去向的才出库。报告里的旧 URL 与当前 override 不一致时跳过，防止拿旧报告误删已迁移技能。

自动出库不再硬删除：payload 移到被忽略的 `archive/skills/<date>/<skill-id>/`，写入 `catalog/retired-skills.json`，并同步清理活跃注册表与 origin override；任一步失败都会回滚。被 profile 或能力映射引用的技能拒绝自动出库，并在报告中列为 blocked。

## 出库规则（人工：过时退役 / 流派排除）

被新模型 / harness 原生能力覆盖、或同能力多份合并后淘汰的技能，由人工审查后写入 `catalog/retired-skills.json`（含分组、理由、原 origin）。发现阶段跳过 `blocked_repos`，导入阶段跳过 `skills` 里的 id，保证周度自动化不会把退役技能再装回来。恢复某个技能：删掉对应条目后手动导入。分析依据见 `reports/usage/obsolescence-analysis-2026-11-02.md`。

同一份登记表也承载**流派排除**：规则互斥的两套技能不能同时装载，人工裁定保留哪一家后，把另一家的 id 与整库写进来（分组 `design-school`）。2026-11-11 用户裁定设计流派只留 taste-skill 一家，`elayadesign/ai-design-skills` 与 `elayadesign/redesign-skill` 整库屏蔽，`landing-page-design`、`figma-designer` 登记不收录；裁定与保留清单见该文件的 `design_school_decision` 字段。注意：在库的 `redesign-existing-projects` origin 指向 `Leonxlnx/taste-skill`，不受 elaya 屏蔽影响。

**设计类去重规则（2026-11-11 第二轮裁定）**：`design-taste-frontend`（taste-skill，96 分）是标准默认设计库，占标准包 frontend 槽位。其他设计技能只有在**优于 taste** 或**与 taste 互补**（不同岗位）时才保留，否则按重复出库。据此出库 `animation`、`impeccable`、`frontend-design`、`web-animation-design`，并整库屏蔽 `bytesagain/ai-skills`、`pbakaus/impeccable`；保留 review-animations（动画审查）、pick-ui-library（组件库选型）、scroll-world（滚动叙事视频）、generative-ui（对话内联 widget）、huashu-design（原型/演示/信息图）、gsap ×8（库 API 知识）。来源未定位的技能要先重定位：`frontend-design` 定位到 `anthropics/skills@00756142`，`web-animation-design` 查不到 canonical 上游（只有聚合与镜像），登记表里以 `origin_status: unlocatable` 标注。**周度发现遇到新的设计流派，先按这条规则判断，不要默认收录。**

## 组合控制（用户要求：各 <= 40）

| 组合 | 定位 | 数量 | 生成器 |
|---|---|---:|---|
| Standard Bundle (`catalog/standard-bundle.json`) | 日常用户基础场景，一能力一技能，零第三方 key | 21 base（上限 40） | `scripts/generate_enriched_catalog.py` |
| Finance Suite (`catalog/suites/finance-investment-standard.json`) | 金融投资用户进阶场景，能力位去重取最优，需第三方注册密钥的技能不入选 | 22（上限 40） | `scripts/generate_finance_suite.py` |

### API Key 政策（2026-08-19 新增）

两个组合尽量避免需要复杂注册的第三方服务 API key（大模型 key 与 GitHub 工具 token 豁免）：

- **豁免 key**：主流大模型（OPENAI/ANTHROPIC/GEMINI/DEEPSEEK/MOONSHOT/QWEN/DASHSCOPE/MINIMAX/ZHIPU 等）与开发者工具 token（GITHUB_TOKEN/GH_TOKEN）。
- **标准组合**：硬过滤——任何需要第三方 key 的技能不入组合；能力位无 keyless 候选时直接跳过该位（当前跳过：email-agent、ima-notes-knowledge、media-download）。政策与跳过清单写入 `standard-bundle.json` 的 `api_key_policy` 字段。
- **金融组合**：软惩罚（同位候选评分 -12）——同位存在 direct/browser 候选时必胜出；仅当整位无 keyless 候选才保留 key 类技能（当前 10/28 位，均为机构数据/美股筛选器/期权/组合风险等专业深水区，且 TUSHARE_TOKEN 类为免费注册）。每个能力位的 access 与 api_keys 字段已在 suite JSON 中标注，可自行取舍。
- **误报修复**：key 检测已改为词边界匹配（修复 "ima" 误匹配 "image"），自签 secret（JWT_SECRET 等）不再计入 API key。

- 标准组合安装只装 base skills；`skill_packs` 是参考推荐（Claude Trading Skills 已并入金融组合）。
- 金融组合每个能力位（A股数据/全球数据/宏观/政策/筛选/估值/交易计划/仓位/期权/组合风控/监控/回测/复盘/报告/知识库等 28 位）只保留评分最高的技能。
- 同类重复比较：能力位/冲突组内按评分排序，只保留最高分；被支配技能按出库规则 3 清理。
- 套件 manifest 必须显式声明 `installable`。参考套件只打印来源与说明，不安装；可安装套件在创建目标目录前预检全部成员，缺一个就整体失败。
- `catalog/payload-inventory.json` 为每个本地 payload 目录登记 `installable`、`suite`、`reference` 或 `quarantine`；周度第 6 步重生成，第 9 步用 `--check` 防止账目过期。

## 发布规则

`scripts/publish_weekly.sh`：

- 白名单 `git add`（catalog/ skills/ docs/ reports/ scripts/ tiers/ tests/ README 等）。
- 拒绝提交 4 个用户保护文件（`reports/finance-skill-eval/tushare-eval/` 下）。
- 提交后推送 `origin main`（GitHub）与 `gitee main`（Gitee），并校验三方 SHA 一致。
- 远端 `gitee` 缺失时自动添加（`GITEE_URL` 可覆盖）。

## 报告位置

- 发现周报：`reports/weekly-curation/discovery-YYYY-MM-DD.{md,json}`
- 出库周报：`reports/weekly-curation/prune-YYYY-MM-DD.{md,json}`
- 上游同步：`reports/upstream-check-latest.{md,json}`（含 `## Relocated origins` 迁移清单）
- 入库评审：`reports/source-discovery/<skill>-review-YYYY-MM-DD.md`

## 使用频率遥测（2026-08-21 新增）

`scripts/telemetry_collect.py` 从本机 Agent 会话日志统计每个 skill 的被调用频率，支持三个运行时：

| 运行时 | 日志位置 | 使用信号 |
|---|---|---|
| Qoder | `~/.qoder/projects/**/*.jsonl` | `Skill` tool_use（`input.skill`）与 `/skill` 斜杠命令 |
| Claude Code | `~/.claude/projects/**/*.jsonl` | 同上（同构格式） |
| Codex CLI | `~/.codex/sessions/` 与 `~/.codex/archived_sessions/` 的 rollout JSONL | **工具调用中读取技能的 SKILL.md 路径**（`skills/<name>/SKILL.md`）；`<skills_instructions>` 注入列表不计入 |
| Kimi Code | `~/.kimi-code/sessions/**/wire.jsonl` | `tool.call` 事件且 `name="Skill"`（args.skill） |

已探测但不接入的运行时（无技能使用信号或无会话数据）：Gemini CLI（会话为 tmp 检查点格式，无结构化工具日志）、OpenCode（SQLite 中无实质会话）、GitHub Copilot CLI（ACP 后端，无 Agent Skills 机制）、cagent/Lingma/MarsCode/OpenClaw 生态（无技能机制或无数据）。新装上述以外的 Agent CLI 时，在 `SESSION_ROOTS` 中追加日志根目录并按格式扩展 `extract_uses_worker` 即可。

- 输出：`reports/usage/usage-YYYY-MM-DD.{json,md}`（频率报告，含组合覆盖与未收录高频清单）与 `reports/usage/usage-scores.json`（机器可读加分）。
- 评分联动：使用频率加分 0~8（log₂ 调用次数 × 时间衰减：≤7天 1.0 / ≤30天 0.7 / ≤90天 0.4 / 更久 0.15），在 `generate_enriched_catalog.py` 的 `score_item` 中叠加，无数据时为 0（向后兼容）。
- 性能：首次全量扫描后，增量状态（`.scan-state.json`/`.scan-uses.json`，已 gitignore）记录文件指纹与已提取记录，后续运行只扫新增/变化文件（秒级）；Codex 历史约 68GB，4 进程并行首扫约 1 分钟。`--rescan-all` 强制全量。
- 隐私红线：仅本地聚合技能名/时间戳/会话 ID/工作目录，不读取或存储任何消息内容，不上传。

```bash
python3 scripts/telemetry_collect.py --days 30               # 增量采集
python3 scripts/telemetry_collect.py --days 30 --rescan-all  # 强制全量
```

## 清理建议与确认卸载（2026-08-21 新增）

周度流水线第 10 步运行 `scripts/usage_recommendations.py`，综合已安装技能（Codex/Qoder/agents/lingma 四运行时）、最新使用遥测与仓库注册表，把每个已装技能分为四级：

| 分级 | 判定 | 动作 |
|---|---|---|
| keep | 近 30 天有调用 | 永久保护，绝不进入卸载建议 |
| remove | 未收录且零调用满 60 天，或未收录且 90 天未用 | 写入 pending-cleanup.json 待用户确认 |
| consider | 在册但零调用，或 30-90 天未用 | 仅供参考（组合瘦身边缘信号） |
| discover | 未收录但高频（历史≥20 次或近30天≥5 次） | 反哺周度发现流程的入库候选 |

**用户确认后才卸载**：`python3 scripts/uninstall_skills.py`（默认 dry-run 预览）→ `--confirm` 执行（或 `make cleanup-confirm`）。卸载为归档式（移入各运行时同级 `*-archive/` 目录，与 Codex 自身 skills-archive 惯例一致），不删除任何文件，`mv` 回原路径即可恢复；执行后写入 cleanup-receipts.jsonl 回执。执行器内置双重安全网：近 30 天有调用的技能即使出现在待确认清单中也会被拒绝卸载。

**人工决策可绕过安全网**：`--include-active` 让近期有调用的技能也可归档，仅用于用户明确裁定的场景（如 2026-11-02 过时退役、2026-11-11 设计流派收敛）。周度自动化不得带这个参数。

```bash
make recommendations   # 生成建议（周度流水线内含）
make cleanup-preview   # 预览待卸载项
make cleanup-confirm   # 确认执行归档式卸载
```

## 定时执行

由 Qoder 会话定时任务每周六 09:00（Asia/Shanghai）触发，执行
`./scripts/weekly_cycle.sh` 并监督异常（网络失败、审计 FAIL 时人工介入）。
