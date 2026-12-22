# Shared resources

Reusable data for the tools and scale collections in this repository. This directory is for
machine-readable inputs such as YAML catalogs, JSON datasets, layout definitions and their schemas.
General reading material belongs in [`docs/`](../docs/README.md).

## What belongs here

- Data whose meaning is independent of a particular plugin and can be reused by other tools.
- Schemas defining required fields, units, coordinate conventions and validation rules.
- A README alongside each dataset explaining its sources, assumptions, limitations and consumers.

Organize resources by subject, such as `placement/`, rather than by file format. Create subdirectories
when their first resource is added; this directory currently contains no datasets.

## Placement data and StagePan

Placement catalogs are a candidate for this directory. Before moving YAML here, separate reusable
layout information from StagePan-specific Center/Width settings. A shared layout may be input to a
generator; the resulting StagePan preset libraries belong in `jsfx/stagepan/presets/`.

Moving a catalog must preserve its meaning and update its validators, generators, tests and links.
Generated review files belong outside the source tree unless explicitly required for distribution.

## ReaPack

> [!IMPORTANT]
> This directory is excluded from automatic package scanning. Its contents are not installed merely
> because they are present here. If a package needs a resource at runtime, declare it explicitly in
> `@provides` and give its installed destination a single owning package.

[Shared references](../docs/README.md) · [REAPER tools](../README.md)
