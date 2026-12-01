# Curation Policy

Boutique mode means **one capability = one installable skill**.

## Authority

- `catalog/default-skills.json` is the active skill registry.
- `profiles/capabilities.json` is the authoritative capability map. Each stable capability id has exactly one mode: `skill`, `native`, or `reference`.
- `catalog/skills.json` is a generated compatibility view of the 22 `skill` mappings; it is not an authority and must not be edited by hand.
- `catalog/skills.enriched.json` is the generated machine view derived from the active registry and capability map.

## Rules

1. No overlapping skills for the same capability in `profiles/capabilities.json`.
2. Every installable skill must include:
   - explicit capability id
   - risk tier (`low|medium|high`)
   - dependency/env requirements
   - reason for selection
3. `native` capabilities stay in the agent runtime and install no skill. `reference` capabilities remain documented but do not auto-install unreviewed payloads.
4. Prefer stable, actively maintained skills over novelty.
5. Additive changes must pass:
   - capability/profile resolution check (`python3 scripts/catalog.py --validate`)
   - audit script (`scripts/audit_skills.py`)
6. Removal is allowed if:
   - upstream abandoned,
   - repeated audit risk,
   - clearly superseded by a stronger single option.
7. Repository removal archives the payload under `archive/skills/` and registers it in `catalog/retired-skills.json`; it never hard-deletes the payload.
8. Automatic import requires a recognized permissive license, an active upstream, at least 20 stars, a valid `SKILL.md`, and no capability overlap.

## Why this policy exists

- Prevent token waste from redundant tools.
- Reduce tool-selection ambiguity in multi-skill agents.
- Keep version management deterministic.
- Keep incident response simple during breakages.
- Keep legacy consumers working without allowing stale catalogs to drive installation.
