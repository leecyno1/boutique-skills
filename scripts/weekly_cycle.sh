#!/usr/bin/env bash
# Weekly skills curation cycle.
#
# Pipeline: discover+import -> sync upstream content -> prune (incl. deleted
# upstream paths) -> telemetry -> rebuild catalogs -> refresh finance suite ->
# audit/syntax/risk/tests -> recommendations -> publish to GitHub and Gitee.
#
# Thresholds (see scripts/weekly_curation.py):
#   import: candidate score >= 75, has SKILL.md, >= 20 stars, active, no overlap
#   prune:  upstream gone / upstream path deleted / internal score < 60 /
#           dominated duplicate (same conflict group, gap >= 15, weaker side <= 70)
# Bundles: standard bundle <= 40 base skills; finance suite <= 40 skills.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

STAMP="$(date +%F)"

# Pre-sync category snapshot: step 5 compares it with the regenerated catalog so
# an upstream description edit cannot silently move a skill between categories.
CATEGORY_SNAPSHOT="$(mktemp "${TMPDIR:-/tmp}/boutique-categories.XXXXXX")"
trap 'rm -f "$CATEGORY_SNAPSHOT"' EXIT
cp catalog/skills.enriched.json "$CATEGORY_SNAPSHOT"

echo "=== [1/11] Discover and import new GitHub skills ==="
python3 scripts/weekly_curation.py discover --import-approved

echo "=== [2/11] Sync curated skills from their upstreams ==="
# --apply also writes reports/upstream-check-latest.{md,json}; running the
# read-only pass first would just double the runtime for the same report.
# Skills whose upstream path moved are relocated before pruning, so only true
# orphans reach step 3.
python3 scripts/check_upstream_updates.py --apply

echo "=== [3/11] Prune dead/path-deleted/low-score/dominated skills ==="
python3 scripts/weekly_curation.py prune --apply --upstream-report reports/upstream-check-latest.json

echo "=== [4/11] Collect local skill usage telemetry ==="
python3 scripts/telemetry_collect.py --days 30

echo "=== [5/11] Rebuild enriched catalog and standard bundle ==="
python3 scripts/generate_enriched_catalog.py
python3 scripts/check_category_drift.py --before "$CATEGORY_SNAPSHOT"

echo "=== [6/11] Refresh finance investment suite (<= 40 skills) ==="
python3 scripts/generate_finance_suite.py
python3 scripts/inventory_skill_payloads.py

echo "=== [7/11] Regenerate README with new suite sizes ==="
python3 scripts/generate_enriched_catalog.py

echo "=== [8/11] Refresh usage report with new bundles ==="
python3 scripts/telemetry_collect.py --days 30

echo "=== [9/11] Audit, syntax gate, risk gate and tests ==="
python3 scripts/audit_skills.py
python3 scripts/check_skill_syntax.py
python3 scripts/check_new_risks.py
python3 scripts/inventory_skill_payloads.py --check
python3 tests/test_governance_files.py
python3 tests/test_catalog_authority.py
python3 tests/test_tier_catalog.py
python3 tests/test_curl_token_hygiene.py
python3 tests/test_upstream_relocation.py
python3 tests/test_retired_guard.py
python3 tests/test_suite_install.py
python3 tests/test_payload_inventory.py
python3 tests/test_category_classifier.py
python3 tests/test_category_drift.py
python3 tests/test_origin_resolver.py

echo "=== [10/11] Generate skill adjustment recommendations ==="
python3 scripts/usage_recommendations.py

echo "=== [11/11] Publish to GitHub and Gitee ==="
./scripts/publish_weekly.sh "Weekly skills curation ${STAMP}: discover, score, prune, sync upstream, refresh bundles"

echo "[DONE] weekly cycle complete for ${STAMP}"
