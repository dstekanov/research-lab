# RP-15 · Scout dataset discovery contract

2026-12-27 UTC · Engineering regression against the published [BR-001 record](../../research/adaptive-learning/experiments/br-001/ARTIFACTS.md). The known mirror, failure history and file pins are public. Adapter development includes preliminary API probes. This is a software check with known answers.

A blocked provider must leave an evidence trail and must not stop searches of authorized public alternatives. Compare dataset identifiers and provider-specific version labels separately from file identity. Require the local SHA-256, exact filename, size and repository digest to agree for the BR-001 check. Keep authentication failures and inconclusive responses visible. Never fetch archive contents over the network, accept a substitute, or select a source automatically.

Test offline with synthetic metadata, including no hash, weak hash, changed file, inconsistent versions, duplication, login, malformed responses and transport limits. Check the real public Zenodo catalog against the existing ZIP separately. Disclose the difference between finding an unseeded record and checking an explicit record ID. Keep all caches, raw responses and input bytes private.
