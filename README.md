<div align="center">

<img src="assets/logo.png" alt="Boutique Skills" width="76%" />

# Boutique Skills

**Curated, source-audited skills for AI agents and coding assistants.**

**面向智能体的精品技能仓库：原生来源可审计、能力不重复、安装可控、持续月评。**

[![Project](https://img.shields.io/badge/Project-Page-2b6cb0)](#boutique-skills)
[![Skills](https://img.shields.io/badge/Skills-332-2ea44f)](#all-skills)
[![Native Origins](https://img.shields.io/badge/Native%20Origins-0%20missing-brightgreen)](docs/UPDATE_AND_AUDIT.md)
[![Standard Bundle](https://img.shields.io/badge/Standard%20Bundle-21%20skills%20%2B%201%20pack-7c3aed)](catalog/standard-bundle.json)
[![Technique](https://img.shields.io/badge/Technique-Source%20Audited-f97316)](docs/generated/scoring-model.md)
[![License](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,fastapi,pydantic,postgres,redis,docker,githubactions&theme=dark" alt="Core technology stack" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/OpenAI-Model%20Support-111827?logo=openai&logoColor=white" alt="OpenAI" />
  <img src="https://img.shields.io/badge/Anthropic-Claude%20Ready-111827" alt="Anthropic" />
  <img src="https://img.shields.io/badge/ModelScope-Model%20Ecosystem-111827" alt="ModelScope" />
  <img src="https://img.shields.io/badge/UV-Python%20Packaging-111827" alt="UV" />
  <img src="https://img.shields.io/badge/SQLAlchemy-ORM-111827" alt="SQLAlchemy" />
</p>

<img src="assets/hero-v2.png" alt="Boutique Skills curation principles" width="86%" />

</div>

## 中文说明

Boutique Skills 是一个面向 AI Agent 的精品技能注册表与编排中台。仓库把默认技能、标准组合、行业套件、横向分级、纵向分类、API Key/工具依赖、风险等级、冲突组和原生上游来源统一整理成可审计的注册表，目标是让用户安装后即获得一套少重复、低噪声、生产可用的能力组合。

本仓库强调四件事：一是每个活跃 skill 都必须能追溯到 GitHub、ClawHub/CL.Up、skills.h 或官方项目站点；二是同一能力只推荐一个最佳 skill，避免 Web Search、PDF、Email、Finance Data 等能力重复安装；三是两个组合尽量避免需要复杂注册的第三方服务 API key（大模型 key 与 GitHub 工具 token 豁免），标准组合零第三方 key 开箱即用；四是每周自动搜索 GitHub 新技能、评分入库、失效出库并同步 GitHub/Gitee 双远端，月度深度审计兜底。

<p align="center"><img src="assets/weekly-pipeline.png" alt="Weekly curation pipeline" width="92%" /></p>

## Overview

Boutique Skills is a platform-neutral, source-audited registry for AI agents and coding assistants. It keeps a full machine-readable catalog, a keyless-friendly no-duplicate standard bundle, an advanced finance investment suite, generated indexes, weekly GitHub discovery/curation automation, and monthly deep audits in one place.

## Quick Start

Install the recommended no-duplicate bundle:

```bash
./scripts/install-standard-bundle.sh --dry-run
./scripts/install-standard-bundle.sh
```

Or install a tier:

```bash
./scripts/install-tier.sh low
./scripts/install-tier.sh medium
./scripts/install-tier.sh high
```

Or install a grouped suite:

```bash
./scripts/install-suite.sh finance-investment-standard --dry-run
./scripts/install-suite.sh finance-investment-standard
```

## At A Glance

| Metric | Value |
|---|---:|
| Curated skills | 332 |
| Skill suites | 8 |
| Native sources verified or referenced | 326 |
| Agent preset exclusions | 6 |
| Missing native origins | 0 |
| Standard bundle size | 21 skills + 1 pack |

## Standard Bundle

The standard bundle targets daily users: one best skill per capability, no skills already supplied by the target agent runtime, and zero third-party registration keys (LLM keys and GitHub tokens are exempt) so it installs out of the box. Capabilities without a keyless candidate are skipped and listed in the bundle's `api_key_policy` field. For investment workflows use the finance suite instead.

<p align="center"><img src="assets/bundles-duo.png" alt="Standard bundle vs finance suite" width="92%" /></p>

| Type | Capability | Skill / Pack | Stars | Use |
|---|---|---|---:|---|
| `skill` | `skill-discovery` | `find-skills` | 5★ | `direct` |
| `skill` | `web-search` | `minimax-web-search` | 4★ | `api-key+mcp-required` |
| `skill` | `url-extraction` | `url-to-markdown` | 4★ | `browser-required` |
| `skill` | `browser-automation` | `agent-browser` | 5★ | `browser-required` |
| `skill` | `code-hosting` | `github` | 4★ | `api-key` |
| `skill` | `task-tracking` | `task` | 5★ | `direct` |
| `skill` | `security-review` | `skill-security-auditor` | 5★ | `direct` |
| `skill` | `data-analysis` | `data-analyst` | 5★ | `direct` |
| `skill` | `docs` | `minimax-docx` | 4★ | `direct` |
| `skill` | `frontend` | `design-taste-frontend` | 5★ | `direct` |
| `skill` | `fullstack` | `fullstack-dev` | 3★ | `browser-required` |
| `skill` | `image-generation` | `gpt-image-2-style-library` | 4★ | `direct` |
| `skill` | `research-news` | `news-radar` | 4★ | `mcp-required` |
| `skill` | `article-illustration` | `ian-xiaohei-illustrations` | 5★ | `direct` |
| `skill` | `social-research` | `agent-reach` | 4★ | `browser-required` |
| `skill` | `html-publishing` | `html-anything` | 5★ | `browser-required` |
| `skill` | `finance-global-data` | `global-stock-data` | 5★ | `direct` |
| `skill` | `content-strategy` | `content-strategy` | 4★ | `direct` |
| `skill` | `writing` | `baoyu-format-markdown` | 4★ | `direct` |
| `skill` | `automation-followup` | `openclaw-cron-setup` | 4★ | `browser-required` |
| `skill` | `cost-observability` | `model-usage` | 5★ | `direct` |
| `pack` | `design-animation-pack` | [Emil Kowalski Design & Animation Skills](https://github.com/emilkowalski/skills) | 5★ | `direct` |

## Finance / Investment Workflows

Finance skills now have a dedicated **Finance Investment Standard Suite**. It is separate from the general no-duplicate bundle, but it is the recommended standard combination for investment research, screening, trading plans, portfolio risk, monitoring, backtesting, reporting, and institutional finance workflows.

| Metric | Value |
|---|---:|
| Finance-related skills | 89 |
| Finance investment standard suite | 28 skills |
| Finance data skills | 4 |
| Finance trading/research skills | 79 |
| Institutional finance services | 4 |
| Finance monitor/risk skills | 1 |

### Finance Investment Standard Suite

This standard suite lists merged upstream source packs and representative standalone skills together, so the install surface is easy to scan without hiding the single-skill standards.

| 类型 | 能力位 / 作用 | 标准组合项 | Score | 来源 |
|---|---|---|---:|---|
| 组合包 | SEC/13F/宏观、组合/风险、期权、机构研究 | LLMQuant | 81 | [Source](https://github.com/LLMQuant/skills) |
| 组合包 | 交易筛选、技术形态、执行计划、监控 | Claude Trading Skills | 84 | [Source](https://github.com/tradermonty/claude-trading-skills) |
| 组合包 | A 股行情、题材、资金流、公告、新闻 | A-stock-data | 78 | [Source](https://github.com/simonlin1212/a-stock-data) |
| 组合包 | 美股港股行情、K线、基本面、SEC、期权 | Global-stock-data | 86 | [Source](https://github.com/simonlin1212/global-stock-data) |
| 组合包 | 机构研究、建模、PE/IB/财富管理 | Anthropic Financial Services | 74 | [Source](https://github.com/anthropics/financial-services) |
| 组合包 | 期权波动率、对冲、市场信号、投资框架与研究档案（可选源） | AlphaGBM | 82 | [Source](https://github.com/AlphaGBM/skills) |
| 组合包 | A/港/美股综合研究、模拟评审团、龙虎榜、风险信号与 HTML 报告（可选源） | UZI Skill | 86 | [Source](https://github.com/wbh604/UZI-Skill) |
| 单品 | A股数据底座 | `a-stock-data` | 92 | [Source](https://github.com/simonlin1212/a-stock-data) |
| 单品 | 美股/港股全栈数据 | `global-stock-data` | 92 | [Source](https://github.com/simonlin1212/global-stock-data) |
| 单品 | 宏观研究 | `market-environment-analysis` | 81 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/market-environment-analysis) |
| 单品 | 宏观/政策跟踪 | `policy-monitor` | 85 | [Source](https://github.com/leecyno1/boutique-skills/tree/main/skills/default/policy-monitor) |
| 单品 | 宏观流动性 | `macro-liquidity` | 82 | [Source](https://github.com/star23/Day1Global-Skills/tree/main/macro-liquidity) |
| 单品 | 综合个股研究 | `uzi-skill` | 86 | [Source](https://github.com/wbh604/UZI-Skill) |
| 单品 | 科技股财报深研 | `tech-earnings-deepdive` | 85 | [Source](https://github.com/star23/Day1Global-Skills/tree/main/tech-earnings-deepdive) |
| 单品 | 成长股筛选 | `canslim-screener` | 71 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/canslim-screener) |
| 单品 | 技术形态筛选 | `vcp-screener` | 71 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/vcp-screener) |
| 单品 | 股息/价值筛选 | `value-dividend-screener` | 71 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/value-dividend-screener) |
| 单品 | 美股全市场筛选 | `finviz-screener` | 71 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/finviz-screener) |
| 单品 | 主题研究 | `theme-detector` | 71 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/theme-detector) |
| 单品 | 估值建模 | `bayesian-intrinsic-growth-valuation` | 79 | [Source](https://github.com/haskaomni/serenity-skill/tree/main/skills/bayesian-intrinsic-growth-valuation) |
| 单品 | 买方研究备忘录 | `buy-side-equity-research-memo` | 79 | [Source](https://github.com/haskaomni/serenity-skill/tree/main/skills/buy-side-equity-research-memo) |
| 单品 | 市场宽度/趋势 | `market-breadth-analyzer` | 80 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/market-breadth-analyzer) |
| 单品 | 美股市场情绪 | `us-market-sentiment` | 76 | [Source](https://github.com/star23/Day1Global-Skills/tree/main/us-market-sentiment) |
| 单品 | 交易计划 | `trade-hypothesis-ideator` | 79 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/trade-hypothesis-ideator) |
| 单品 | 仓位管理 | `position-sizer` | 71 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/position-sizer) |
| 单品 | 期权策略 | `alphagbm-options-strategy` | 82 | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-options-strategy) |
| 单品 | 自选股监控 | `alphaear-signal-tracker` | 79 | [Source](https://github.com/RKiding/Awesome-finance-skills/tree/main/skills/alphaear-signal-tracker) |
| 单品 | 持仓 Thesis 记忆 | `trader-memory-core` | 79 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/trader-memory-core) |
| 单品 | 回测引擎 | `alphagbm-bps-backtest` | 82 | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-bps-backtest) |
| 单品 | 交易后验复盘 | `alphaear-predictor` | 79 | [Source](https://github.com/RKiding/Awesome-finance-skills/tree/main/skills/alphaear-predictor) |
| 单品 | 量化策略 | `serenity-alpha` | 79 | [Source](https://github.com/haskaomni/serenity-skill/tree/main/skills/serenity-alpha) |
| 单品 | ETF 研究 | `etf-premium` | 79 | [Source](https://github.com/tradermonty/claude-trading-skills) |
| 单品 | 投研报告生成 | `alphaear-reporter` | 71 | [Source](https://github.com/RKiding/Awesome-finance-skills/tree/main/skills/alphaear-reporter) |
| 单品 | 金融知识库 | `openclaw-stock-kb` | 92 | [Source](https://github.com/freestylefly/openclaw-stock-kb) |
| 单品 | 数据质量 | `data-quality-checker` | 77 | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/data-quality-checker) |

```bash
./scripts/install-suite.sh finance-investment-standard --dry-run
./scripts/install-suite.sh finance-investment-standard
```

Full manifest: [catalog/suites/finance-investment-standard.json](catalog/suites/finance-investment-standard.json). Scorecard: [finance investment skills scorecard](reports/finance-skill-eval/finance-investment-skills-scorecard-2026-06-14.md).

### Recommended Entry Points

| Need | Start Here |
|---|---|
| 金融投资标准组合 | `./scripts/install-suite.sh finance-investment-standard --dry-run` |
| 普通投资者 / A股研究 | `tushare-openclaw-skill` + `a-stock-data` + `openclaw-stock-kb` + `stock-monitor-skill` |
| 美股与全球资产 | `yfinance-data` + `stock-analysis` + `llmquant-equities` |
| 机构研究 / 多资产 | LLMQuant 参考套件（本地未完整收录） |
| 投行 / PE / 财富管理 / 基金运营 | Anthropic Financial Services 参考套件（本地未完整收录） |
| 选型参考 | [Finance scenario mapping](docs/generated/finance-skills-mapping.md) |
| Tushare 数据接口评测 | [HTML report](reports/finance-skill-eval/tushare-eval/tushare-finance-skill-evaluation.html) |
| Tushare 接入路由清单 | [Routing summary](reports/finance-skill-eval/tushare-eval/tushare-routing-summary.md) |

### Investment Scenario Mapping

| Scenario | Matching Skills | What It Covers |
|---|---|---|
| A股数据 / 行情 / 财报 | `a-stock-data`, `akshare-stock`, `tushare-openclaw-skill` | A 股行情、财务、研报、题材、资金流、公告与自选股数据底座。 |
| 美股 / 全球股票研究 | `yfinance-data`, `stock-analysis`, `us-stock-analysis`, `llmquant-equities` | 轻量行情与基本面、个股评分、研究 memo、同业比较。 |
| 每日复盘 / 宏观政策 | `alphaear-news`, `stock-daily-analysis-skill`, `llmquant-macro`, `policy-monitor` | 收盘复盘、政策跟踪、宏观冲击、事件日历。 |
| 选股 / 机会发现 | `finviz-screener`, `canslim-screener`, `vcp-screener`, `theme-detector` | 成长、价值、股息、主题、VCP/CANSLIM 等候选池构建。 |
| 技术面 / 交易计划 | `technical-analyst`, `sepa-strategy`, `breakout-trade-planner`, `position-sizer` | 趋势模板、突破计划、止损、仓位与市场健康度。 |
| 财报 / 事件驱动 | `earnings-preview`, `earnings-recap`, `llmquant-events`, `anthropic-fs-equity-research-earnings-preview` | 财报前预案、财报后复盘、PEAD、催化剂跟踪。 |
| 组合 / 风控 / 监控 | `stock-monitor-skill`, `trader-memory-core`, `llmquant-portfolio`, `llmquant-risk` | 持仓 thesis、预警、暴露、情景模拟、风险健康度。 |
| 量化 / 回测 / 策略迭代 | `backtest-expert`, `pybroker-backtest-skill`, `trade-hypothesis-ideator`, `signal-postmortem` | 策略假设、回测、配对/相关性、交易后验复盘。 |
| 机构金融 / 投行 / PE | `anthropic-fs-*`, `funda-data`, `llmquant-*` | 投行、PE、固收、KYC、基金运营、机构研究报告与材料。 |

### Install Examples

```bash
# Preview the finance profile
./scripts/install-profile.sh finance --dry-run

# Preview the finance investment standard suite
./scripts/install-suite.sh finance-investment-standard --dry-run

# Install institutional finance suites only when needed
./scripts/install-suite.sh llmquant --dry-run
./scripts/install-suite.sh anthropic-financial-services --dry-run
```

Detailed list and scenario notes: [docs/generated/finance-skills-mapping.md](docs/generated/finance-skills-mapping.md).

## Skill Suites

Skill suites are domain packs kept outside the standard no-duplicate bundle. Use them when a specific workflow needs a deeper vertical stack.

| Suite | Skills | Tier | Category | Requirements | Install |
|---|---:|---|---|---|---|
| [AlphaGBM Options & Investment Research Suite](https://github.com/AlphaGBM/skills) | 30 | `high` | `finance-trading` | API: `ALPHAGBM_API_KEY`<br>Tools: `curl` | Reference only |
| [Anthropic Financial Services Suite](https://github.com/anthropics/financial-services) | 66 | `high` | `finance-services` | Tools: `mcp` | Reference only |
| [大圣自媒体工作流](https://github.com/leecyno1/dasheng-media-workflow-skills) | 31 | `high` | `marketing-growth` | Tools: `browser`, `ffmpeg`, `node`, `python` | Reference only |
| [Day1Global Investment Research Suite](https://github.com/star23/Day1Global-Skills) | 5 | `high` | `finance-trading` | Tools: `browser` | `./scripts/install-suite.sh day1global-skills` |
| [Finance Investment Standard Suite](https://github.com/leecyno1/boutique-skills) | 28 | `high` | `finance-investment-standard` | API: `ALPHAGBM_API_KEY`, `FINVIZ_API_KEY`, `FMP_API_KEY`, `TUSHARE_TOKEN`<br>Tools: `browser`, `curl`, `python` | `./scripts/install-suite.sh finance-investment-standard` |
| [Official GSAP AI Skills Suite](https://github.com/greensock/gsap-skills) | 8 | `high` | `design-ui` | Tools: `node` | `./scripts/install-suite.sh gsap-skills` |
| [LLMQuant Institutional Finance Suite](https://github.com/LLMQuant/skills) | 18 | `high` | `finance-trading` | API: `LLMQUANT_API_KEY`<br>Tools: `mcp`, `node` | Reference only |
| [UZI Stock Research Suite](https://github.com/wbh604/UZI-Skill) | 1 | `high` | `finance-trading` | Tools: `python`, `browser` | `./scripts/install-suite.sh uzi-skill` |

## All Skills

| Skill | Tier | Type | Stars | Use | Origin |
|---|---|---|---:|---|---|
| `agent-architecture-audit` | `L3 Specialist` | `agent-orchestration` | 3★ | `api-key` | [Source](https://github.com/affaan-m/ECC/tree/main/skills/agent-architecture-audit) |
| `agent-eval` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/affaan-m/ECC/tree/main/skills/agent-eval) |
| `agent-harness-construction` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/affaan-m/ECC/tree/main/skills/agent-harness-construction) |
| `agent-introspection-debugging` | `L3 Specialist` | `agent-orchestration` | 5★ | `direct` | [Source](https://github.com/affaan-m/ECC/tree/main/skills/agent-introspection-debugging) |
| `capability-evolver` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://mcp.directory/skills/details/1368/capability-evolver) |
| `cavecrew` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/JuliusBrussee/caveman/tree/main/skills/cavecrew) |
| `colleague-skill` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/titanwings/colleague-skill) |
| `distilly` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/titanwings/distilly) |
| `egm-bootstrap` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/google/elephant-goldfish-model/tree/main/skills/egm-bootstrap) |
| `egm-brainstorm` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/google/elephant-goldfish-model/tree/main/skills/egm-brainstorm) |
| `egm-draft` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/google/elephant-goldfish-model/tree/main/skills/egm-draft) |
| `egm-drift-report` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/google/elephant-goldfish-model/tree/main/skills/egm-drift-report) |
| `egm-resolve` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/google/elephant-goldfish-model/tree/main/skills/egm-resolve) |
| `eigenflux` | `L3 Specialist` | `agent-orchestration` | 4★ | `mcp-required` | [Source](https://github.com/phronesis-io/codex-eigenflux) |
| `gstack` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/garrytan/gstack) |
| `inference-skills` | `L3 Specialist` | `agent-orchestration` | 3★ | `api-key` | [Source](https://github.com/inference-sh/skills) |
| `memu` | `L3 Specialist` | `agent-orchestration` | 4★ | `direct` | [Source](https://github.com/NevaMind-AI/memU) |
| `openclaw-cron-setup` | `L2 Professional` | `agent-orchestration` | 4★ | `browser-required` | [Source](https://clawhub.ai/skills/openclaw-cron-setup) |
| `reflection` | `L2 Professional` | `agent-orchestration` | 5★ | `direct` | [Source](https://playbooks.com/skills/openclaw/skills/reflection) |
| `self-improving-agent-cn` | `L2 Professional` | `agent-orchestration` | 5★ | `direct` | [Source](https://clawhub.ai/zhengxinjipai/self-improving-agent-cn) |
| `404-page` | `L3 Specialist` | `browser-automation` | 3★ | `browser-required` | [Source](https://github.com/thedaviddias/Front-End-Checklist/tree/main/skills/404-page) |
| `abusing-dpapi-for-credential-access` | `L3 Specialist` | `browser-automation` | 3★ | `browser-required` | [Source](https://github.com/mukul975/Anthropic-Cybersecurity-Skills/tree/main/skills/abusing-dpapi-for-credential-access) |
| `accessible-notifications` | `L3 Specialist` | `browser-automation` | 3★ | `browser-required` | [Source](https://github.com/thedaviddias/Front-End-Checklist/tree/main/skills/accessible-notifications) |
| `browser-cdp` | `L3 Specialist` | `browser-automation` | 3★ | `browser-required` | [Source](https://github.com/zenstory-ai/oh-story-claudecode/tree/main/skills/browser-cdp) |
| `notebooklm-skill` | `L2 Professional` | `browser-automation` | 3★ | `api-key` | [Source](https://github.com/PleasePrompto/notebooklm-skill) |
| `oracle` | `L3 Specialist` | `browser-automation` | 3★ | `api-key` | [Source](https://github.com/steipete/oracle) |
| `agentmail-mcp` | `L2 Professional` | `coding-devtools` | 4★ | `api-key+mcp-required` | [Source](https://github.com/agentmail-to/agentmail-mcp) |
| `android-native-dev` | `L2 Professional` | `coding-devtools` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/android-native-dev) |
| `angular-architect` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/Jeffallan/claude-skills/tree/main/plugin/skills/angular-architect) |
| `api-designer` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/Jeffallan/claude-skills/tree/main/plugin/skills/api-designer) |
| `architecture-designer` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/Jeffallan/claude-skills/tree/main/plugin/skills/architecture-designer) |
| `atlassian-mcp` | `L2 Professional` | `coding-devtools` | 4★ | `mcp-required` | [Source](https://github.com/Jeffallan/claude-skills/tree/main/plugin/skills/atlassian-mcp) |
| `behavior-validator` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/openclaw/agent-skills/tree/main/skills/behavior-validator) |
| `book-to-skill` | `L2 Professional` | `coding-devtools` | 4★ | `api-key+mcp-required` | [Source](https://github.com/virgiliojr94/book-to-skill) |
| `build-project` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/rohitg00/ai-engineering-from-scratch/tree/main/skills/build-project) |
| `caveman-commit` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/JuliusBrussee/caveman/tree/main/skills/caveman-commit) |
| `caveman-compress` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/JuliusBrussee/caveman/tree/main/skills/caveman-compress) |
| `check-understanding` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/rohitg00/ai-engineering-from-scratch/tree/main/skills/check-understanding) |
| `claude-certification` | `L2 Professional` | `coding-devtools` | 4★ | `api-key` | [Source](https://github.com/rohitg00/ai-engineering-from-scratch/tree/main/skills/claude-certification) |
| `cli-a2a` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/diegosouzapw/OmniRoute/tree/release/v3.8.55/skills/cli-a2a) |
| `cli-batches` | `L2 Professional` | `coding-devtools` | 4★ | `api-key` | [Source](https://github.com/diegosouzapw/OmniRoute/tree/release/v3.8.55/skills/cli-batches) |
| `cli-chat` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/diegosouzapw/OmniRoute/tree/release/v3.8.55/skills/cli-chat) |
| `cli-compression` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/diegosouzapw/OmniRoute/tree/release/v3.8.55/skills/cli-compression) |
| `course-guide` | `L2 Professional` | `coding-devtools` | 4★ | `mcp-required` | [Source](https://github.com/rohitg00/ai-engineering-from-scratch/tree/main/skills/course-guide) |
| `flutter-dev` | `L2 Professional` | `coding-devtools` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/flutter-dev) |
| `frontend-dev` | `L2 Professional` | `coding-devtools` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/frontend-dev) |
| `fullstack-dev` | `L2 Professional` | `coding-devtools` | 3★ | `browser-required` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/fullstack-dev) |
| `ios-application-dev` | `L2 Professional` | `coding-devtools` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/ios-application-dev) |
| `obsidian-bases` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/kepano/obsidian-skills/tree/main/plugins/obsidian/skills/obsidian-bases) |
| `ponytail-debt` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-debt) |
| `ponytail-gain` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-gain) |
| `ponytail-help` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-help) |
| `ponytail-review` | `L2 Professional` | `coding-devtools` | 5★ | `direct` | [Source](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-review) |
| `react-native-dev` | `L2 Professional` | `coding-devtools` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/react-native-dev) |
| `shader-dev` | `L2 Professional` | `coding-devtools` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/shader-dev) |
| `agentmail-cli` | `L3 Specialist` | `communication` | 3★ | `api-key` | [Source](https://github.com/agentmail-to/agentmail-cli) |
| `agentmail-toolkit` | `L3 Specialist` | `communication` | 3★ | `api-key` | [Source](https://github.com/agentmail-to/agentmail-toolkit) |
| `gws-chat-send` | `L3 Specialist` | `communication` | 4★ | `direct` | [Source](https://github.com/googleworkspace/cli/tree/main/skills/gws-chat-send) |
| `agent-browser` | `L1 Foundation` | `core-agent` | 5★ | `browser-required` | [Source](https://openclawdoc.com/docs/skills/clawhub/) |
| `chrome-devtools-mcp` | `L1 Foundation` | `core-agent` | 4★ | `mcp-required` | [Source](https://github.com/ChromeDevTools/chrome-devtools-mcp) |
| `find-skills` | `L1 Foundation` | `core-agent` | 5★ | `direct` | [Source](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) |
| `github` | `L1 Foundation` | `core-agent` | 4★ | `api-key` | [Source](https://github.com/github/github-mcp-server) |
| `model-usage` | `L1 Foundation` | `core-agent` | 5★ | `direct` | [Source](https://clawhub.ai/steipete/model-usage) |
| `shell` | `L1 Foundation` | `core-agent` | 1★ | `direct` | Preset |
| `skill-security-auditor` | `L1 Foundation` | `core-agent` | 5★ | `direct` | [Source](https://clawhub.ai/akhmittra/skill-security-auditor) |
| `task` | `L1 Foundation` | `core-agent` | 5★ | `direct` | [Source](https://github.com/leecyno1/boutique-skills/tree/main/skills/default/task) |
| `todo` | `L1 Foundation` | `core-agent` | 5★ | `direct` | [Source](https://github.com/sachaos/todoist) |
| `url-to-markdown` | `L1 Foundation` | `core-agent` | 4★ | `browser-required` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-url-to-markdown) |
| `web-search` | `L1 Foundation` | `core-agent` | 1★ | `browser-required` | Preset |
| `about-page` | `L2 Professional` | `data-analysis` | 5★ | `direct` | [Source](https://github.com/thedaviddias/Front-End-Checklist/tree/main/skills/about-page) |
| `analyze-results` | `L2 Professional` | `data-analysis` | 5★ | `direct` | [Source](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/main/skills/analyze-results) |
| `anndata` | `L2 Professional` | `data-analysis` | 5★ | `direct` | [Source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/anndata) |
| `baoyu-youtube-transcript` | `L2 Professional` | `data-analysis` | 5★ | `direct` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-youtube-transcript) |
| `data-analyst` | `L2 Professional` | `data-analysis` | 5★ | `direct` | [Source](https://github.com/leecyno1/boutique-skills/tree/main/skills/default/data-analyst) |
| `json-canvas` | `L2 Professional` | `data-analysis` | 5★ | `direct` | [Source](https://github.com/kepano/obsidian-skills/tree/main/plugins/obsidian/skills/json-canvas) |
| `knap` | `L2 Professional` | `data-analysis` | 5★ | `direct` | [Source](https://github.com/kepano/obsidian-skills/tree/main/plugins/obsidian/skills/knap) |
| `xlsx` | `L2 Professional` | `data-analysis` | 1★ | `direct` | Preset |
| `8-bit-orbit-video-template` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/nexu-io/open-design/tree/main/skills/8-bit-orbit-video-template) |
| `accessible-authentication` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/thedaviddias/Front-End-Checklist/tree/main/skills/accessible-authentication) |
| `adaptyv` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/adaptyv) |
| `after-hours-editorial-template` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/nexu-io/open-design/tree/main/skills/after-hours-editorial-template) |
| `ai-music-album` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/nexu-io/open-design/tree/main/skills/ai-music-album) |
| `brandkit` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v1.9/skills/brandkit) |
| `design-taste-frontend` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/main/skills/taste-skill) |
| `design-taste-frontend-v1` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v1.9/skills/taste-skill-v1) |
| `full-output-enforcement` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v2/skills/output-skill) |
| `generative-ui` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/ui-tools/skills/generative-ui) |
| `gpt-image` | `L2 Professional` | `design-ui` | 4★ | `api-key` | [Source](https://github.com/wuyoscar/GPT-Image2-Skill/tree/main/skills/gpt-image) |
| `gpt-taste` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v1.9/skills/gpt-tasteskill) |
| `gsap-core` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-core) |
| `gsap-frameworks` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-frameworks) |
| `gsap-performance` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-performance) |
| `gsap-plugins` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-plugins) |
| `gsap-react` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-react) |
| `gsap-scrolltrigger` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-scrolltrigger) |
| `gsap-timeline` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-timeline) |
| `gsap-utils` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-utils) |
| `high-end-visual-design` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v2/skills/soft-skill) |
| `huashu-design` | `L2 Professional` | `design-ui` | 4★ | `browser-required` | [Source](https://github.com/alchaincyf/huashu-design) |
| `image-to-code` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v2/skills/image-to-code-skill) |
| `imagegen-frontend-mobile` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v2/skills/imagegen-frontend-mobile) |
| `imagegen-frontend-web` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v2/skills/imagegen-frontend-web) |
| `industrial-brutalist-ui` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v2/skills/brutalist-skill) |
| `minimalist-ui` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v1.9/skills/minimalist-skill) |
| `pick-ui-library` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/emilkowalski/skills/tree/main/skills/pick-ui-library) |
| `redesign-existing-projects` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v1.9/skills/redesign-skill) |
| `review-animations` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/emilkowalski/skills/tree/main/skills/review-animations) |
| `scroll-world` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/oso95/scroll-world/tree/main/skills/scroll-world) |
| `stitch-design-taste` | `L2 Professional` | `design-ui` | 5★ | `direct` | [Source](https://github.com/Leonxlnx/taste-skill/tree/taste-skill-v2/skills/stitch-skill) |
| `caveman-discover` | `L3 Specialist` | `devops-cloud` | 3★ | `api-key` | [Source](https://github.com/JuliusBrussee/caveman/tree/main/skills/caveman-discover) |
| `caveman-evidence-review` | `L3 Specialist` | `devops-cloud` | 3★ | `api-key` | [Source](https://github.com/JuliusBrussee/caveman/tree/main/skills/caveman-evidence-review) |
| `chaos-engineer` | `L3 Specialist` | `devops-cloud` | 4★ | `direct` | [Source](https://github.com/Jeffallan/claude-skills/tree/main/plugin/skills/chaos-engineer) |
| `cli-backup-sync` | `L3 Specialist` | `devops-cloud` | 4★ | `direct` | [Source](https://github.com/diegosouzapw/OmniRoute/tree/release/v3.8.55/skills/cli-backup-sync) |
| `docx` | `L2 Professional` | `docs-office` | 1★ | `direct` | Preset |
| `feishu-doc-creator` | `L2 Professional` | `docs-office` | 5★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/feishu-doc-creator) |
| `gws-calendar` | `L2 Professional` | `docs-office` | 5★ | `direct` | [Source](https://github.com/googleworkspace/cli/tree/main/skills/gws-calendar) |
| `gws-calendar-agenda` | `L2 Professional` | `docs-office` | 5★ | `direct` | [Source](https://github.com/googleworkspace/cli/tree/main/skills/gws-calendar-agenda) |
| `gws-calendar-insert` | `L2 Professional` | `docs-office` | 5★ | `direct` | [Source](https://github.com/googleworkspace/cli/tree/main/skills/gws-calendar-insert) |
| `lark-calendar` | `L2 Professional` | `docs-office` | 4★ | `api-key` | [Source](https://github.com/larksuite/oapi-sdk-nodejs) |
| `minimax-docx` | `L2 Professional` | `docs-office` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/minimax-docx) |
| `pdf` | `L2 Professional` | `docs-office` | 1★ | `direct` | Preset |
| `pptx` | `L2 Professional` | `docs-office` | 1★ | `direct` | Preset |
| `social-content` | `L2 Professional` | `docs-office` | 5★ | `direct` | [Source](https://github.com/leecyno1/boutique-skills/tree/main/skills/default/social-content) |
| `a-stock-data` | `L2 Professional` | `finance-data` | 5★ | `direct` | [Source](https://github.com/simonlin1212/a-stock-data) |
| `global-stock-data` | `L2 Professional` | `finance-data` | 5★ | `direct` | [Source](https://github.com/simonlin1212/global-stock-data) |
| `openclaw-stock-data-skill` | `L2 Professional` | `finance-data` | 4★ | `api-key` | [Source](https://github.com/1018466411/openclaw-stock-data-skill) |
| `westockdata` | `L2 Professional` | `finance-data` | 4★ | `direct` | [Source](https://www.npmjs.com/package/westock-data-clawhub/v/1.0.4) |
| `openclaw-stock-kb` | `L2 Professional` | `finance-knowledge` | 5★ | `direct` | [Source](https://github.com/freestylefly/openclaw-stock-kb) |
| `stock-monitor-skill` | `L3 Specialist` | `finance-monitor` | 3★ | `api-key` | [Source](https://github.com/chjm-ai/stock-monitor-skill) |
| `anthropic-fs-equity-research-catalyst-calendar` | `L3 Specialist` | `finance-services` | 4★ | `mcp-required` | [Source](https://github.com/anthropics/financial-services/tree/main/plugins/vertical-plugins/equity-research/skills/catalyst-calendar) |
| `anthropic-fs-equity-research-sector-overview` | `L3 Specialist` | `finance-services` | 4★ | `mcp-required` | [Source](https://github.com/anthropics/financial-services/tree/main/plugins/vertical-plugins/equity-research/skills/sector-overview) |
| `anthropic-fs-financial-analysis-dcf-model` | `L3 Specialist` | `finance-services` | 4★ | `mcp-required` | [Source](https://github.com/anthropics/financial-services/tree/main/plugins/vertical-plugins/financial-analysis/skills/dcf-model) |
| `anthropic-fs-financial-analysis-ib-check-deck` | `L3 Specialist` | `finance-services` | 4★ | `mcp-required` | [Source](https://github.com/anthropics/financial-services/tree/main/plugins/vertical-plugins/financial-analysis/skills/ib-check-deck) |
| `alphaear-predictor` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/RKiding/Awesome-finance-skills/tree/main/skills/alphaear-predictor) |
| `alphaear-reporter` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/RKiding/Awesome-finance-skills/tree/main/skills/alphaear-reporter) |
| `alphaear-signal-tracker` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/RKiding/Awesome-finance-skills/tree/main/skills/alphaear-signal-tracker) |
| `alphagbm-bps-backtest` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-bps-backtest) |
| `alphagbm-chokepoint` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/commodities/alphagbm-chokepoint) |
| `alphagbm-earnings-crush` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-earnings-crush) |
| `alphagbm-greeks` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-greeks) |
| `alphagbm-hedge-advisor` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-hedge-advisor) |
| `alphagbm-iv-rank` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-iv-rank) |
| `alphagbm-market-sentiment` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/stocks/alphagbm-market-sentiment) |
| `alphagbm-options-score` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-options-score) |
| `alphagbm-options-strategy` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-options-strategy) |
| `alphagbm-pnl-simulator` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-pnl-simulator) |
| `alphagbm-polymarket` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/digital-assets/alphagbm-polymarket) |
| `alphagbm-stock-analysis` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/stocks/alphagbm-stock-analysis) |
| `alphagbm-unusual-activity` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-unusual-activity) |
| `alphagbm-vol-smile` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-vol-smile) |
| `alphagbm-vol-surface` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/AlphaGBM/skills/tree/main/skills/options/alphagbm-vol-surface) |
| `bayesian-intrinsic-growth-valuation` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/haskaomni/serenity-skill/tree/main/skills/bayesian-intrinsic-growth-valuation) |
| `breadth-chart-analyst` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/breadth-chart-analyst) |
| `breakout-trade-planner` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/breakout-trade-planner) |
| `btc-bottom-model` | `L3 Specialist` | `finance-trading` | 4★ | `browser-required` | [Source](https://github.com/star23/Day1Global-Skills/tree/main/btc-bottom-model) |
| `buy-side-equity-research-memo` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/haskaomni/serenity-skill/tree/main/skills/buy-side-equity-research-memo) |
| `canslim-screener` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/canslim-screener) |
| `data-quality-checker` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/data-quality-checker) |
| `dividend-growth-pullback-screener` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/dividend-growth-pullback-screener) |
| `downtrend-duration-analyzer` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/downtrend-duration-analyzer) |
| `earnings-calendar` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/earnings-calendar) |
| `earnings-trade-analyzer` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/earnings-trade-analyzer) |
| `economic-calendar-fetcher` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/economic-calendar-fetcher) |
| `edge-candidate-agent` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/edge-candidate-agent) |
| `edge-concept-synthesizer` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/edge-concept-synthesizer) |
| `edge-hint-extractor` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/edge-hint-extractor) |
| `edge-pipeline-orchestrator` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/edge-pipeline-orchestrator) |
| `edge-signal-aggregator` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/edge-signal-aggregator) |
| `edge-strategy-designer` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/edge-strategy-designer) |
| `edge-strategy-reviewer` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/edge-strategy-reviewer) |
| `etf-premium` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills) |
| `exposure-coach` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/exposure-coach) |
| `finance-sentiment` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/data-providers/skills/finance-sentiment) |
| `finviz-screener` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/finviz-screener) |
| `ftd-detector` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/ftd-detector) |
| `gf-dma-health-index` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/haskaomni/serenity-skill/tree/main/skills/gf-dma-health-index) |
| `hormuz-strait` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/himself65/finance-skills) |
| `ibd-distribution-day-monitor` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/ibd-distribution-day-monitor) |
| `institutional-flow-tracker` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/institutional-flow-tracker) |
| `macro-liquidity` | `L3 Specialist` | `finance-trading` | 4★ | `browser-required` | [Source](https://github.com/star23/Day1Global-Skills/tree/main/macro-liquidity) |
| `macro-regime-detector` | `L3 Specialist` | `finance-trading` | 4★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/macro-regime-detector) |
| `market-breadth-analyzer` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/market-breadth-analyzer) |
| `market-environment-analysis` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/market-environment-analysis) |
| `market-top-detector` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/market-top-detector) |
| `options-payoff` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/himself65/finance-skills) |
| `options-strategy-advisor` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/options-strategy-advisor) |
| `pair-trade-screener` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/pair-trade-screener) |
| `parabolic-short-trade-planner` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/parabolic-short-trade-planner) |
| `pead-screener` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/pead-screener) |
| `portfolio-manager` | `L3 Specialist` | `finance-trading` | 4★ | `mcp-required` | [Source](https://mcp.directory/skills/portfolio-manager) |
| `position-sizer` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/position-sizer) |
| `pybroker-backtest-skill` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/gaaiyun/pybroker-backtest-skill) |
| `sector-analyst` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/sector-analyst) |
| `serenity-alpha` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/haskaomni/serenity-skill/tree/main/skills/serenity-alpha) |
| `signal-postmortem` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/signal-postmortem) |
| `stock-analysis` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/moinsen-dev/stock-analysis) |
| `stock-correlation` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/market-analysis/skills/stock-correlation) |
| `stock-daily-analysis-skill` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/chjm-ai/stock-daily-analysis-skill) |
| `stock-liquidity` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/market-analysis/skills/stock-liquidity) |
| `strategy-pivot-designer` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/strategy-pivot-designer) |
| `tam-adj-peg` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/haskaomni/serenity-skill/tree/main/skills/tam-adj-peg) |
| `tech-earnings-deepdive` | `L3 Specialist` | `finance-trading` | 4★ | `browser-required` | [Source](https://github.com/star23/Day1Global-Skills/tree/main/tech-earnings-deepdive) |
| `theme-detector` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/theme-detector) |
| `trade-hypothesis-ideator` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/trade-hypothesis-ideator) |
| `trader-memory-core` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/trader-memory-core) |
| `uptrend-analyzer` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/uptrend-analyzer) |
| `us-market-bubble-detector` | `L3 Specialist` | `finance-trading` | 4★ | `direct` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/us-market-bubble-detector) |
| `us-market-sentiment` | `L3 Specialist` | `finance-trading` | 4★ | `browser-required` | [Source](https://github.com/star23/Day1Global-Skills/tree/main/us-market-sentiment) |
| `us-value-investing` | `L3 Specialist` | `finance-trading` | 3★ | `browser-required` | [Source](https://github.com/star23/Day1Global-Skills/tree/main/us-value-investing) |
| `uzi-skill` | `L3 Specialist` | `finance-trading` | 4★ | `browser-required` | [Source](https://github.com/wbh604/UZI-Skill) |
| `value-dividend-screener` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/value-dividend-screener) |
| `vcp-screener` | `L3 Specialist` | `finance-trading` | 3★ | `api-key` | [Source](https://github.com/tradermonty/claude-trading-skills/tree/main/skills/vcp-screener) |
| `dasheng-html-anything-bridge` | `L3 Specialist` | `html-publishing` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-html-anything-bridge) |
| `guizang-ppt-skill` | `L2 Professional` | `html-publishing` | 4★ | `browser-required` | [Source](https://github.com/op7418/guizang-ppt-skill) |
| `html-anything` | `L2 Professional` | `html-publishing` | 5★ | `browser-required` | [Source](https://github.com/nexu-io/html-anything) |
| `achieving-cmmc-level-2-compliance` | `L3 Specialist` | `legal-compliance` | 4★ | `direct` | [Source](https://github.com/mukul975/Anthropic-Cybersecurity-Skills/tree/main/skills/achieving-cmmc-level-2-compliance) |
| `acquiring-disk-image-with-dd-and-dcfldd` | `L3 Specialist` | `legal-compliance` | 4★ | `direct` | [Source](https://github.com/mukul975/Anthropic-Cybersecurity-Skills/tree/main/skills/acquiring-disk-image-with-dd-and-dcfldd) |
| `analytical-method-validation` | `L3 Specialist` | `legal-compliance` | 4★ | `direct` | [Source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/analytical-method-validation) |
| `channels-account-launch-expert` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/chenjin-cmd/agent-skills-launch-pack_/tree/main/skills/channels-account-launch-expert) |
| `content-strategy` | `L2 Professional` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/coreyhaines31/marketingskills/tree/main/skills/content-strategy) |
| `dasheng-media-sop` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-media-sop) |
| `dasheng-publish-operations-bridge` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-publish-operations-bridge) |
| `dasheng-stage-publish` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-stage-publish) |
| `dasheng-xhs-publish-bridge` | `L3 Specialist` | `marketing-growth` | 3★ | `mcp-required` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-xhs-publish-bridge) |
| `dbskill` | `L2 Professional` | `marketing-growth` | 5★ | `direct` | [Source](https://github.com/dontbesilent2025/dbskill) |
| `douyin-account-launch-expert` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/chenjin-cmd/agent-skills-launch-pack_/tree/main/skills/douyin-account-launch-expert) |
| `marketingskills` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/coreyhaines31/marketingskills) |
| `seo-agentic` | `L3 Specialist` | `marketing-growth` | 3★ | `mcp-required` | [Source](https://github.com/AgriciDaniel/claude-seo/tree/main/skills/seo-agentic) |
| `seo-audit` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/AgriciDaniel/claude-seo/tree/main/skills/seo-audit) |
| `seo-backlinks` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/AgriciDaniel/claude-seo/tree/main/skills/seo-backlinks) |
| `seo-cluster` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/AgriciDaniel/claude-seo/tree/main/skills/seo-cluster) |
| `seo-competitor-pages` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/AgriciDaniel/claude-seo/tree/main/skills/seo-competitor-pages) |
| `wb-xhs-account-profile` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/jackbauerxu/workbuddy-xhs-skills/tree/main/wb-xhs-account-profile) |
| `wb-xhs-humanize-compliance` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/jackbauerxu/workbuddy-xhs-skills/tree/main/wb-xhs-humanize-compliance) |
| `wb-xhs-low-follower-pattern` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/jackbauerxu/workbuddy-xhs-skills/tree/main/wb-xhs-low-follower-pattern) |
| `wb-xhs-monetization-backsolve` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/jackbauerxu/workbuddy-xhs-skills/tree/main/wb-xhs-monetization-backsolve) |
| `wb-xhs-schedule-review` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/jackbauerxu/workbuddy-xhs-skills/tree/main/wb-xhs-schedule-review) |
| `wb-xhs-topic-bank` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/jackbauerxu/workbuddy-xhs-skills/tree/main/wb-xhs-topic-bank) |
| `wechat-account-launch-expert` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/chenjin-cmd/agent-skills-launch-pack_/tree/main/skills/wechat-account-launch-expert) |
| `x-twitter-cold-start-expert` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/chenjin-cmd/agent-skills-launch-pack_/tree/main/skills/x-twitter-cold-start-expert) |
| `xiaohongshu-account-launch-expert` | `L3 Specialist` | `marketing-growth` | 4★ | `direct` | [Source](https://github.com/chenjin-cmd/agent-skills-launch-pack_/tree/main/skills/xiaohongshu-account-launch-expert) |
| `baoyu-article-illustrator` | `L3 Specialist` | `media-generation` | 5★ | `direct` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-article-illustrator) |
| `baoyu-comic` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-comic) |
| `baoyu-compress-image` | `L3 Specialist` | `media-generation` | 3★ | `browser-required` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-compress-image) |
| `baoyu-cover-image` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-cover-image) |
| `baoyu-image-gen` | `L3 Specialist` | `media-generation` | 3★ | `api-key` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-image-gen) |
| `baoyu-post-to-wechat` | `L3 Specialist` | `media-generation` | 3★ | `api-key` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-post-to-wechat) |
| `baoyu-post-to-weibo` | `L3 Specialist` | `media-generation` | 3★ | `browser-required` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-post-to-weibo) |
| `baoyu-post-to-x` | `L3 Specialist` | `media-generation` | 3★ | `browser-required` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-post-to-x) |
| `baoyu-xhs-images` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-xhs-images) |
| `bilibili-upload-bridge` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/bilibili-upload-bridge) |
| `blueprint-figure` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/rohitg00/ai-engineering-from-scratch/tree/main/skills/blueprint-figure) |
| `buddy-sings` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/buddy-sings) |
| `dasheng-html-video-bridge` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-html-video-bridge) |
| `dasheng-stage-transwrite` | `L3 Specialist` | `media-generation` | 5★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-stage-transwrite) |
| `dasheng-video-director` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-video-director) |
| `dasheng-video-explainer-html` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-video-explainer-html) |
| `dasheng-video-roughcut` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-video-roughcut) |
| `dasheng-video-style-trainer` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-video-style-trainer) |
| `dasheng-video-talking-head` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-video-talking-head) |
| `dasheng-vox-skills` | `L3 Specialist` | `media-generation` | 5★ | `browser-required` | [Source](https://github.com/leecyno1/newma-media-studio/tree/main/skills/dasheng-vox-skills) |
| `gemini-image-service` | `L3 Specialist` | `media-generation` | 3★ | `api-key` | [Source](https://ai.google.dev/gemini-api/docs/image-generation) |
| `gif-sticker-maker` | `L3 Specialist` | `media-generation` | 3★ | `api-key` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/gif-sticker-maker) |
| `gpt-image-2-style-library` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/freestylefly/awesome-gpt-image-2/tree/main/agents/skills/gpt-image-2-style-library) |
| `guizang-social-card-skill` | `L2 Professional` | `media-generation` | 5★ | `direct` | [Source](https://github.com/op7418/guizang-social-card-skill) |
| `ian-xiaohei-illustrations` | `L2 Professional` | `media-generation` | 5★ | `direct` | [Source](https://github.com/helloianneo/ian-xiaohei-illustrations/tree/main/ian-xiaohei-illustrations) |
| `media-downloader` | `L2 Professional` | `media-generation` | 3★ | `api-key` | [Source](https://github.com/yizhiyanhua-ai/media-downloader.git) |
| `minimax-image-understanding` | `L3 Specialist` | `media-generation` | 3★ | `api-key` | [Source](https://github.com/leecyno1/boutique-skills/tree/main/skills/default/minimax-image-understanding) |
| `minimax-music-gen` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/minimax-music-gen) |
| `minimax-music-playlist` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/minimax-music-playlist) |
| `paper-framework-figure-studio-pro` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/c-narcissus/paper-framework-figure-studio-pro) |
| `prompt-master` | `L3 Specialist` | `media-generation` | 3★ | `api-key` | [Source](https://github.com/nidhinjs/prompt-master) |
| `scientific-illustrator` | `L3 Specialist` | `media-generation` | 5★ | `mcp-required` | [Source](https://github.com/icebird1998/scientific-illustrator) |
| `seedance2-skill` | `L2 Professional` | `media-generation` | 5★ | `direct` | [Source](https://github.com/dexhunter/seedance2-skill) |
| `social-auto-upload-bridge` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/social-auto-upload-bridge) |
| `story-cover` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/zenstory-ai/oh-story-claudecode/tree/main/skills/story-cover) |
| `video-autopilot-kit` | `L3 Specialist` | `media-generation` | 4★ | `direct` | [Source](https://github.com/Hao0321/video-autopilot-kit) |
| `video-shotcraft` | `L3 Specialist` | `media-generation` | 4★ | `browser-required` | [Source](https://github.com/Vincentwei1021/video-shotcraft) |
| `vision-analysis` | `L2 Professional` | `media-generation` | 3★ | `api-key+mcp-required` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/vision-analysis) |
| `claude-mem-plugin` | `L3 Specialist` | `memory-context` | 5★ | `api-key` | [Source](https://github.com/thedotmack/claude-mem) |
| `policy-monitor` | `L3 Specialist` | `policy-monitoring` | 4★ | `direct` | [Source](https://github.com/leecyno1/boutique-skills/tree/main/skills/default/policy-monitor) |
| `deeptutor` | `L3 Specialist` | `productivity-pkm` | 3★ | `browser-required` | [Source](https://github.com/HKUDS/DeepTutor) |
| `ima` | `L2 Professional` | `productivity-pkm` | 4★ | `api-key` | [Source](https://github.com/leecyno1/boutique-skills/tree/main/skills/default/ima) |
| `ablation-planner` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/main/skills/ablation-planner) |
| `accessibility-testing` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/thedaviddias/Front-End-Checklist/tree/main/skills/accessibility-testing) |
| `ad-creative` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/nexu-io/open-design/tree/main/skills/ad-creative) |
| `aeon` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/aeon) |
| `agent-reach` | `L2 Professional` | `search-research` | 4★ | `browser-required` | [Source](https://github.com/Panniantong/agent-reach/tree/main/agent_reach/skill) |
| `alphaxiv` | `L2 Professional` | `search-research` | 4★ | `api-key` | [Source](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/main/skills/alphaxiv) |
| `arbor` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/arbor) |
| `arxiv` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/main/skills/arxiv) |
| `auto-paper-improvement-loop` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/main/skills/auto-paper-improvement-loop) |
| `baoyu-url-to-markdown` | `L2 Professional` | `search-research` | 4★ | `browser-required` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-url-to-markdown) |
| `bear-notes` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/openclaw/openclaw/tree/main/skills/bear-notes) |
| `dasheng-hotspot-radar` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-hotspot-radar) |
| `discord-reader` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/social-readers/skills/discord-reader) |
| `linkedin-reader` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/social-readers/skills/linkedin-reader) |
| `minimax-multimodal-toolkit` | `L2 Professional` | `search-research` | 3★ | `api-key` | [Source](https://github.com/MiniMax-AI/skills/tree/main/skills/minimax-multimodal-toolkit) |
| `minimax-web-search` | `L2 Professional` | `search-research` | 4★ | `api-key+mcp-required` | [Source](https://github.com/leecyno1/boutique-skills/tree/main/skills/default/minimax-web-search) |
| `news-radar` | `L2 Professional` | `search-research` | 4★ | `mcp-required` | [Source](https://github.com/sansan0/TrendRadar) |
| `notebooklm-py` | `L2 Professional` | `search-research` | 4★ | `api-key` | [Source](https://github.com/teng-lin/notebooklm-py) |
| `obsidian-cli` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/kepano/obsidian-skills/tree/main/plugins/obsidian/skills/obsidian-cli) |
| `opencli-reader` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/social-readers/skills/opencli-reader) |
| `paperless-docs` | `L2 Professional` | `search-research` | 4★ | `api-key` | [Source](https://github.com/paperless-ngx/paperless-ngx) |
| `paperless-ngx-tools` | `L2 Professional` | `search-research` | 4★ | `api-key` | [Source](https://github.com/paperless-ngx/paperless-ngx) |
| `tavily-search` | `L2 Professional` | `search-research` | 4★ | `api-key` | [Source](https://github.com/tavily-ai/tavily-python) |
| `telegram-reader` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/social-readers/skills/telegram-reader) |
| `twitter-reader` | `L2 Professional` | `search-research` | 5★ | `direct` | [Source](https://github.com/himself65/finance-skills/tree/main/plugins/social-readers/skills/twitter-reader) |
| `analyzing-active-directory-acl-abuse` | `L3 Specialist` | `security-audit` | 4★ | `direct` | [Source](https://github.com/mukul975/Anthropic-Cybersecurity-Skills/tree/main/skills/analyzing-active-directory-acl-abuse) |
| `apk-redteam-pipeline` | `L3 Specialist` | `security-audit` | 3★ | `browser-required` | [Source](https://github.com/elementalsouls/Claude-BugHunter/tree/main/skills/apk-redteam-pipeline) |
| `bb-local-toolkit` | `L3 Specialist` | `security-audit` | 3★ | `api-key` | [Source](https://github.com/elementalsouls/Claude-BugHunter/tree/main/skills/bb-local-toolkit) |
| `bb-methodology` | `L3 Specialist` | `security-audit` | 4★ | `direct` | [Source](https://github.com/elementalsouls/Claude-BugHunter/tree/main/skills/bb-methodology) |
| `bug-bounty` | `L3 Specialist` | `security-audit` | 3★ | `api-key` | [Source](https://github.com/elementalsouls/Claude-BugHunter/tree/main/skills/bug-bounty) |
| `bugcrowd-reporting` | `L3 Specialist` | `security-audit` | 4★ | `direct` | [Source](https://github.com/elementalsouls/Claude-BugHunter/tree/main/skills/bugcrowd-reporting) |
| `code-review` | `L3 Specialist` | `security-audit` | 4★ | `direct` | [Source](https://github.com/shareAI-lab/learn-claude-code/tree/main/skills/code-review) |
| `gws-admin-reports` | `L3 Specialist` | `security-audit` | 4★ | `direct` | [Source](https://github.com/googleworkspace/cli/tree/main/skills/gws-admin-reports) |
| `ponytail-audit` | `L3 Specialist` | `security-audit` | 4★ | `direct` | [Source](https://github.com/DietrichGebert/ponytail/tree/main/skills/ponytail-audit) |
| `skill-vetter` | `L1 Foundation` | `security-audit` | 5★ | `direct` | [Source](https://github.com/app-incubator-xyz/skill-vetter) |
| `abusing-shadow-credentials-for-privesc` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/mukul975/Anthropic-Cybersecurity-Skills/tree/main/skills/abusing-shadow-credentials-for-privesc) |
| `baoyu-format-markdown` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-format-markdown) |
| `baoyu-markdown-to-html` | `L3 Specialist` | `writing-content` | 4★ | `browser-required` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-markdown-to-html) |
| `baoyu-skills` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/JimLiu/baoyu-skills) |
| `baoyu-translate` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-translate) |
| `dasheng-paradigm-profiler` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-paradigm-profiler) |
| `dasheng-stage-rewrite-v3` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-stage-rewrite-v3) |
| `dasheng-style-profiler` | `L3 Specialist` | `writing-content` | 5★ | `direct` | [Source](https://github.com/leecyno1/dasheng-media-workflow-skills/tree/main/skills/dasheng-style-profiler) |
| `defuddle` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/kepano/obsidian-skills/tree/main/plugins/obsidian/skills/defuddle) |
| `humanizer-zh` | `L2 Professional` | `writing-content` | 5★ | `direct` | [Source](https://github.com/idao-cube/humanizer-zh) |
| `khazix-skills` | `L2 Professional` | `writing-content` | 5★ | `direct` | [Source](https://github.com/KKKKhazix/khazix-skills) |
| `story-deslop` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/zenstory-ai/oh-story-claudecode/tree/main/skills/story-deslop) |
| `story-import` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/zenstory-ai/oh-story-claudecode/tree/main/skills/story-import) |
| `story-long-analyze` | `L3 Specialist` | `writing-content` | 4★ | `direct` | [Source](https://github.com/zenstory-ai/oh-story-claudecode/tree/main/skills/story-long-analyze) |

## Indexes

| Document | What it shows |
|---|---|
| [Horizontal index](docs/generated/horizontal-index.md) | L1 Foundation, L2 Professional, L3 Specialist |
| [Type index](docs/generated/type-index.md) | Coding, design, finance, writing, research, media, docs, and more |
| [Dependency index](docs/generated/dependency-index.md) | API keys, tools, runtime mode, and risk |
| [Finance scenario mapping](docs/generated/finance-skills-mapping.md) | Investment workflows mapped to matching finance skills |
| [Scoring model](docs/generated/scoring-model.md) | How star ratings are calculated |
| [Upstream status](docs/generated/upstream-status.md) | Latest GitHub-backed update check and manual-review items |
| [Content creator intake](docs/generated/content-creator-skills-intake.md) | Verification notes for the creator skill intake batch |
| [Update and audit SOP](docs/UPDATE_AND_AUDIT.md) | Monthly review process and risk gates |

## Curation Rules

- Every active skill must have a native upstream source; mirrors and copied installer paths are not treated as origins.
- The standard bundle avoids duplicate capabilities by using conflict groups such as `web-search`, `html-publishing`, `document-pdf`, `email-agent`, and `finance-data`.
- Bundles avoid third-party registration keys: the standard bundle hard-filters them, the finance suite penalizes them per capability slot; LLM keys and GitHub tokens are exempt.
- Aggregator stores that re-package other repos' skills never auto-import.
- Automatic imports require an allowlisted SPDX license; unknown or NOASSERTION licenses stay in review.
- Repository retirements archive payloads under `archive/skills/` and register them in `catalog/retired-skills.json`; profile-referenced skills cannot be auto-pruned.
- Unregistered payloads are inventoried as suite, reference, or quarantine entries and are not silently promoted into install sets.
- Suites marked `installable: false` are reference-only; installable suites must pass a full local-coverage preflight.
- Open and Hermes preset skills are excluded from bundle installs because the target agent already provides them.
- Weekly automation discovers, scores, imports, prunes, refreshes both bundles, and pushes to GitHub and Gitee; monthly audits remain the deep-review gate.

## Repository Map

| Path | Purpose |
|---|---|
| `skills/default/` | Local skill sources |
| `profiles/capabilities.json` | Authoritative profile capability map |
| `catalog/skills.enriched.json` | Full machine-readable registry |
| `catalog/skills.json` | Generated compatibility view of active capability targets |
| `catalog/standard-bundle.json` | Recommended no-duplicate install set |
| `catalog/suites/finance-investment-standard.json` | Finance investment suite (capability-slot dedupe) |
| `catalog/payload-inventory.json` | Classified inventory of every local payload directory |
| `catalog/native-origin-overrides.json` | Verified native upstream source map |
| `catalog/presets/` | Open and Hermes preset exclusions |
| `docs/generated/` | Generated human-readable indexes |
| `scripts/weekly_cycle.sh` | Weekly discover/score/import/prune/publish pipeline |
| `scripts/` | Install, sync, enrich, audit, and bundle tools |

## Maintenance

```bash
./scripts/weekly_cycle.sh                    # weekly: discover, score, prune, refresh bundles, publish
python3 scripts/generate_enriched_catalog.py  # rebuild catalog, indexes, and README
python3 scripts/generate_finance_suite.py     # rebuild the finance suite
python3 scripts/audit_skills.py               # full-registry audit
./scripts/build-bundle.sh
```

A weekly curation cycle runs every Saturday 09:00 (Asia/Shanghai) from the maintainer session — see [docs/WEEKLY_CURATION.md](docs/WEEKLY_CURATION.md). The scheduled workflow runs monthly from `.github/workflows/sync-audit.yml` as the deep-review gate.

## License

[MIT](LICENSE)
