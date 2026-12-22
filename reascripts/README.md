# ReaScripts for REAPER

Standalone scripts for project editing, MIDI workflows, routing and other REAPER actions.
Unlike JSFX plugins, ReaScripts run as scripts in REAPER rather than as effects in a track's FX chain.
They can be written in Lua (`.lua`), EEL2 (`.eel`) or Python (`.py`).

> [!NOTE]
> This directory currently contains no scripts or installable ReaPack packages.

## Organization

Give each tool its own subdirectory containing its script, required companion files and a README.
Explain the Action List section, how to run it, what it changes and any project or selection requirements.

- **Standalone ReaScript actions** belong here.
- **Scripts accompanying a plugin** stay with that plugin, such as BloomScope’s optional actions.
- **Developer validators, generators and test probes** stay in [`tools/`](../tools/README.md) or `tests/`.
- **Reusable data and schemas** belong in [`resources/`](../resources/README.md).

## Installation and ReaPack

This directory is not excluded from package scanning. A published script needs valid ReaPack metadata,
including `@version`; required companion files must be declared in `@provides`.
Specify the appropriate Action List section explicitly when the default is not suitable.
A helper that must not be indexed as a standalone package needs `@noindex` or an indexer exclusion.

Each tool’s README must explain installation through ReaPack or manual loading in the appropriate
Action List section. Merely adding a file here does not make it an installable release.

## Safety

Document any changes to tracks, items, MIDI, routing or project settings before asking the user to run
an action. Where applicable, provide undo support and explain whether the action requires playback,
recording or a particular selection. Do not silently overwrite user files or configuration.

[Contribution guidelines](../CONTRIBUTING.md) · [REAPER tools](../README.md)
