# JSFX plugins

Audio processors, MIDI generators and visual tools for REAPER. Each plugin directory contains its
sources, required companion files and documentation.

- [StagePan](stagepan/README.md) — Move and narrow stereo sources.
- [BloomScope](bloomscope/README.md) — Inspect an instrument’s audio response in relation to MIDI.
- [CCScope](ccscope/README.md) — Visualize MIDI CC streams and their delivery timing.
- [PolyTrills](polytrills/README.md) — Turn held notes into trills.

> [!IMPORTANT]
> The `jsfx/` prefix changes the ReaPack package identities. If these tools were installed from
> their previous root-level directories, use the [recommended clean reinstall](../docs/jsfx-package-migration.md#recommended-clean-reinstall).

Plugin-specific Lua actions stay with their plugin. Standalone actions belong in
[`reascripts/`](../reascripts/README.md); shared data belongs in [`resources/`](../resources/README.md).

[Install in REAPER](../README.md#install-jsfx-plugins) · [REAPER tools](../README.md)
