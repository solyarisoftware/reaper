# Changelog

## 2026-12-20 — Mode Explorer (alpha) and documentation

- [Mode Explorer](tools/README.md): unified root, preset and transposition controls, interactive symmetrical groups, matching presets, circle overlays and separate tables for equivalent settings and all transpositions.
- [README](README.md): added a practical lookup for all 33 transpositions and [individual mode guides](README.md#the-seven-modes). REAPER scale files are unchanged from 0.6.0.

## 2026-12-19 — Version 0.6.0

**Update if you installed Version 0.5 or earlier** ([instructions](#updating-your-reaper-files)): Mode 6.4 had the wrong pitches and the Mode 7.2 degree label was wrong.

### Fixed

- **Mode 6.4, both formats:** the previous `.reascale` and `ix_scales` `.txt` files agreed with each other but encoded a different seven-note scale instead of the expected eight-note rotation. Corrected offsets are `0 1 3 5 6 7 9 11` (C, C♯, D♯, F, F♯, G, A, B with root C); the `.reascale` pattern changed from `102034405060` to `110204450607`, and the `ix_scales` `.txt` file was updated to match.
- **Mode 7.2, `.reascale` only:** corrected the degree label at offset 2 from `1` to `2` (`111034455067` → `112034455067`), aligning it with the collection’s sharp-based convention. The allowed pitches and the `ix_scales` `.txt` file are unchanged.
- **README:** corrected the first left rotation of Mode 2 to **2.2**, and replaced the outdated 6.4 chord screenshot with examples based on the corrected pitches.

### Updating your REAPER files

Back up local files, then replace only the formats you use:

1. **MIDI Editor / ReaControlMIDI:** [Olivier-Messiaen-Modes.reascale](reascales/Olivier-Messiaen-Modes.reascale), then reload it in the scale menu.
2. **JS: MIDI Snap To Key:** [6.4 text file](ix_scales/6.4%20-%201%20%202%20%202%20%201%20%201%20%202%20%202%20%201.txt) in `Data/ix_scales`, then reload the effect.

Recorded MIDI notes are not rewritten. Folder locations: [Install](README.md#install).

### Added and improved

- README: [Install](README.md#install) section, concept recap and glossary, guided first listen, preset lookup tables.
- Reorganised: guides under `guides/`, scale file under `reascales/`.
- New [companion guide](docs/README.md), [transpose experiments](guides/transpose_experiments.md), [test files](examples/transpose-modes-7-3.reascale) and [validator](tools/validate_scales.py).
- New offline [Mode Explorer](tools/mode_explorer.html) and [guide](tools/README.md): two-way lookup by REAPER setting or Messiaen transposition, keyboard, chromatic circle and explanatory tooltips.
- Expanded guides: recording, scale format, harp glissandi, chords, intervals, listening.

## 2026-10-25

- Added the [MIT license](../../LICENSE.md).

## 2024-10-04

- Updated the recording and editing guide to explain playing and recording with **VST: ReaControlMIDI (Cockos)** and Snap to scale. Made a minor README correction.

## 2024-09-16

- Added the IX scale files for JS: MIDI Snap To Key.

## 2024-09-15 — Version 0.5

- Updated scale names and added all distinct rotations of the seven modes.

## 2024-09-06 — Version 0.1

- First version, with the original position of each mode and no additional rotations.
