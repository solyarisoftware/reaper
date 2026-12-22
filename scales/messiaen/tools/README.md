# Mode Explorer

> [!NOTE]
> **Mode Explorer is in alpha.** The interface may change. [Report an issue](https://github.com/solyarisoftware/reaper/issues) or read the [original feedback thread](https://github.com/solyarisoftware/Olivier-Messiaen-Modes/discussions/10).

[Download Mode Explorer](../README.md#mode-explorer) or open [`mode_explorer.html`](mode_explorer.html) from the same folder in your local copy. The page works offline, with no external dependencies. It displays settings; it does not play audio, record MIDI or control REAPER.

## Try three changes

Press **Reset** before each experiment to start at `C / 2.1` (Mode 2, transposition I).

| Press | Result | Transposition | What stays the same? |
|---|---|---|---|
| Starting degree **+** | `D♭ / 2.2` | I | The allowed keys |
| Rotate pattern **+** | `C / 2.2` | III | The root |
| Transpose **+1 st** | `D♭ / 2.1` | II | The pattern of steps |

Try **Starting degree +** twice from reset. You reach `E♭ / 2.1`. The pattern has returned, but the starting note has moved three semitones.

## Choose a setting

- **Mode cards** show the seven reference groups and note counts. Changing mode keeps the root and selects the new mode’s `.1` preset.
- **REAPER root** places the selected pattern on the keyboard. It need not be the tonal centre.
- **Preset / Rotation** changes the order of steps while keeping the root. The suffix is not the transposition number.
- **Messiaen transposition** selects a collection, keeping the preset and choosing the nearest matching root (upwards in a tie). The numbers below I, II, … count semitones from the reference collection, not from your last selection.

Select **Guide** for a reminder. Hover, focus or tap an underlined term for help. Press `Esc` to dismiss a tooltip.

## Read the diagrams

**Symmetrical groups.** At `C / 2.1`, the pattern is `1 2` `1 2` `1 2` `1 2`. The first group runs C–D♭–E♭. The next starts on that same E♭. Diamonds mark group boundaries. Numbers above the line show individual steps; the ruler below measures semitones from the root to the octave. Compare [all seven patterns](../README.md#how-the-seven-modes-are-built).

With **Show matching REAPER presets** enabled, select a note or its preset to start there without changing the collection. For example, D♭ needs `2.2` because the next step to E♭ is a whole step. The final note repeats the root and does not add another setting.

**Keyboard.** Teal keys are allowed, dark gray keys are outside the collection and an amber outline marks the root. The display runs from C to the next C, even when the diagram above starts elsewhere.

**Chromatic circle.** The same twelve pitch classes wrap around the octave. **Current group starts** connects the diamonds. **All presets** adds dashed lines for the other possible group starts in this collection. Try Mode 2 for two squares or Mode 3 for three triangles. **Notes only** hides the lines.

## Read the two tables

- **Same notes, different REAPER settings** lists only the current collection. Each group contributes one possible root per preset. In Mode 2, four groups give four roots for `2.1` and four for `2.2`. Choose **one** root, not all four.
- **All REAPER settings** shows the entire mode. Each row is a transposition; each column is a preset. Select a root to use that pair, or a Roman numeral to keep the current preset. For Mode 2, three rows of eight settings give 24 settings in all.

## Use the result in REAPER

Choose the displayed root and preset in the MIDI Editor with **Key Snap**, or set **Root Note** and the matching **Scale File** in **JS: MIDI Snap To Key**. See [Install](../README.md#install) and [Recording and editing](../guides/recording_and_editing.md). Equivalent settings allow the same keys; [MIDI Transpose](../guides/transpose_experiments.md) can behave differently.

## Data and self-check

At load time the page derives the tables from the seven repeating groups and checks 22 presets, 33 collections, 22 choices for every root and all 264 settings. It checks the reverse lookup and stops on failure. See the [mathematical foundations](../docs/theory/mathematical_foundations.md).

## Validate the scale files

Run `python3 scales/messiaen/tools/validate_scales.py` from the repository root (Python 3.8+, no dependencies). The script derives each rotation from its repeating intervals and checks both files against the expected notes, not just against each other. It also checks the menu structure, labels, IX filenames and the current [degree numbering convention](../guides/reascale_format.md). It does not launch REAPER or test its Transpose command.
