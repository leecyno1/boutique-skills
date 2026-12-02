# Boutique Skills Audit

- Time: 2026-12-02 14:40:28
- Status: **WARN**
- Catalog skills: 286
- Audited skills: 280
- Legacy catalog skills: 22
- Profile capabilities: 42
- Profile issues: 0
- Compatibility issues: 0
- Installed/Resolved: 280
- Missing: 0
- Missing env vars: 56
- Duplicate capabilities: 0
- Risk hits: 16
- Missing native origins: 0
- Standard bundle issues: 0

## Missing Skills
- None

## Missing Environment Variables
- claude-mem-plugin: `ANTHROPIC_API_KEY`
- claude-mem-plugin: `GEMINI_API_KEY`
- claude-mem-plugin: `OPENROUTER_API_KEY`
- github: `GH_TOKEN`
- github: `GITHUB_TOKEN`
- book-to-skill: `GH_TOKEN`
- book-to-skill: `GITHUB_TOKEN`
- minimax-web-search: `MINIMAX_API_KEY`
- alphaxiv: `OPENAI_API_KEY`
- claude-certification: `GH_TOKEN`
- claude-certification: `GITHUB_TOKEN`
- cli-batches: `OPENAI_API_KEY`
- gpt-image: `OPENAI_API_KEY`
- ima: `IMA_API_KEY`
- ima: `IMA_CLIENT_ID`
- notebooklm-py: `GEMINI_API_KEY`
- data-quality-checker: `TUSHARE_TOKEN`
- baoyu-image-gen: `ARK_API_KEY`
- baoyu-image-gen: `AZURE_OPENAI_API_KEY`
- baoyu-image-gen: `BIGMODEL_API_KEY`
- baoyu-image-gen: `DASHSCOPE_API_KEY`
- baoyu-image-gen: `GOOGLE_API_KEY`
- baoyu-image-gen: `MINIMAX_API_KEY`
- baoyu-image-gen: `OPENAI_API_KEY`
- baoyu-image-gen: `OPENROUTER_API_KEY`
- baoyu-image-gen: `REPLICATE_API_TOKEN`
- baoyu-image-gen: `ZAI_API_KEY`
- baoyu-post-to-wechat: `ACCESS_TOKEN`
- baoyu-post-to-wechat: `WECHAT_AI_TOOLS_APP_SECRET`
- baoyu-post-to-wechat: `WECHAT_APP_SECRET`
- baoyu-post-to-wechat: `WECHAT_BAOYU_APP_SECRET`
- agent-architecture-audit: `OPENAI_API_KEY`
- alphaear-reporter: `TUSHARE_TOKEN`
- bb-local-toolkit: `OPENAI_API_KEY`
- breakout-trade-planner: `TUSHARE_TOKEN`
- bug-bounty: `OPENAI_API_KEY`
- caveman-discover: `OPENAI_API_KEY`
- caveman-evidence-review: `OPENAI_API_KEY`
- edge-candidate-agent: `TUSHARE_TOKEN`
- edge-hint-extractor: `OPENAI_API_KEY`
- gemini-image-service: `GEMINI_API_KEY`
- inference-skills: `OPENAI_API_KEY`
- minimax-image-understanding: `MINIMAX_API_KEY`
- options-payoff: `TUSHARE_TOKEN`
- oracle: `OPENAI_API_KEY`
- position-sizer: `TUSHARE_TOKEN`
- prompt-master: `OPENAI_API_KEY`
- pybroker-backtest-skill: `TUSHARE_TOKEN`
- stock-analysis: `TUSHARE_TOKEN`
- stock-correlation: `TUSHARE_TOKEN`
- stock-daily-analysis-skill: `OPENAI_API_KEY`
- stock-monitor-skill: `TUSHARE_TOKEN`
- vision-analysis: `MINIMAX_API_KEY`
- minimax-multimodal-toolkit: `MINIMAX_API_KEY`
- notebooklm-skill: `GEMINI_API_KEY`
- gif-sticker-maker: `MINIMAX_API_KEY`

## Duplicate Capabilities
- None

## Profile Capability Issues
- None

## Compatibility Catalog Issues
- None

## Missing Native Origins
- None

## Standard Bundle Issues
- None

## Risk Findings
- skill-vetter: `\bsudo\b` in `skills/default/skill-vetter/scripts/install.sh`
- design-taste-frontend: `(?<![.\w])eval\s*\(` in `skills/default/design-taste-frontend/scripts/consistency.mjs`
- design-taste-frontend: `(?<![.\w])eval\s*\(` in `skills/default/design-taste-frontend/scripts/lib/cdp.mjs`
- design-taste-frontend: `(?<![.\w])eval\s*\(` in `skills/default/design-taste-frontend/scripts/shoot.mjs`
- uzi-skill: `\bsudo\b` in `skills/default/uzi-skill/install-hermes.sh`
- uzi-skill: `curl\s+[^\n|]+\|\s*(sh|bash)` in `skills/default/uzi-skill/install-hermes.sh`
- uzi-skill: `\bsudo\b` in `skills/default/uzi-skill/run.py`
- uzi-skill: `\bsudo\b` in `skills/default/uzi-skill/skills/deep-analysis/run.py`
- uzi-skill: `\bsudo\b` in `skills/default/uzi-skill/skills/deep-analysis/scripts/tests/test_v3_9_2_flow_bugfixes.py`
- minimax-docx: `\bsudo\b` in `skills/default/minimax-docx/scripts/env_check.sh`
- minimax-docx: `\bsudo\b` in `skills/default/minimax-docx/scripts/setup.sh`
- guizang-ppt-skill: `(?<![.\w])eval\s*\(` in `skills/default/guizang-ppt-skill/scripts/validate-swiss-deck.mjs`
- huashu-design: `(?<![.\w])eval\s*\(` in `skills/default/huashu-design/scripts/verify-video.sh`
- eigenflux: `curl\s+[^\n|]+\|\s*(sh|bash)` in `skills/default/eigenflux/plugin/src/mcp-server.mjs`
- douyin-upload-skill: `\bsudo\b` in `skills/default/douyin-upload-skill/scripts/douyin.js`
- xiaohongshutools: `(?<![.\w])eval\s*\(` in `skills/default/xiaohongshutools/scripts/request/web/encrypt/config.py`
