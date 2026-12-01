# Repository instructions — PySparky AI

Read [README.md](README.md), `docs/migration.md`, `PROVENANCE.md`, and the
release workflow before changing public APIs, optional extras, or model
integration behavior.

## Repository purpose and boundaries

This package owns explicit adapters for model inference from Spark. Keep heavy
backends optional and isolate their imports. Do not load models, download
weights, create a Spark session, or make network calls on import.

## Project tracking and recovery

Use the single private organization-level GitHub Project for strategic work
across all PySparky repositories. Keep issues in their owning repositories and
add active strategic work when you have maintainer access. Contributors without
Project access should use issues in the owning repository; board access is not
required to contribute. Do not create another organization, repository, team,
or local Kanban board. Follow the [organization project-tracking policy](https://github.com/PySparky/.github/blob/main/CONTRIBUTING.md#project-tracking-and-recovery).
For substantial work, use a private workspace `TASK.md` checklist; do not
create remote issues for temporary steps.

## Model and Spark boundaries

- Keep worker setup, broadcasts, model loading, and cleanup explicit in the
  documented API; do not add a hidden process-global model cache.
- Test with synthetic model objects and no downloaded weights. Record exact
  Python, Spark, and Java tuples when running Spark tests.
- Preserve the base import without PySpark and keep backend dependencies in
  their existing optional extras.
- Document worker memory, partitioning, serialization, and retry implications
  for changes to distributed inference behavior.
- Follow the locked `uv` and pinned `mise` workflow and preserve the existing
  license/provenance boundaries.
