# Contributing

## Add a new curated skill

1. Add the payload under `skills/default/<skill-id>/` with a valid `SKILL.md` and source/license provenance.
2. Register the skill in `catalog/default-skills.json`; do not edit generated catalogs such as `catalog/skills.json` or `catalog/skills.enriched.json`.
3. If the skill introduces a new capability, add it to `profiles/capabilities.json` with mode `skill`, the active skill id, and a reason. Use `native` or `reference` when no skill should be installed.
4. Do not duplicate existing capabilities.
5. Add required env vars if needed.
6. Regenerate and validate:

```bash
python3 scripts/generate_enriched_catalog.py
python3 scripts/catalog.py --validate
python3 scripts/audit_skills.py
```

7. If profile changes are needed, edit `profiles/*.json`.

## Validation checklist

- [ ] one capability -> one installable skill
- [ ] recognized permissive license for automatic import
- [ ] no high-risk audit findings
- [ ] generated catalogs and payload inventory are current
- [ ] docs updated (README + profile notes)
