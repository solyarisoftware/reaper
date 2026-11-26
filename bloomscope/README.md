# BloomScope

*See how your instrument's sound unfolds in relation to MIDI notes.*

> [!WARNING]
> **ALPHA** — experimental audio-envelope analysis with optional MIDI context.
> Parameters, file layout and saved-project compatibility may change without a
> migration path. Try a disposable project first and read the limitations below.
> Maturity levels: [CONTRIBUTING.md](../CONTRIBUTING.md#maturity-levels).

Study how a sample-based instrument's sound develops through attack, sustain and
release. BloomScope plots Peak and RMS level history in dBFS, with optional MIDI
note bars and note-on/off guides on the same timeline.

## Demo

A 38-second oboe example with audio: **Stereo → Overlay → Split → Freeze → Clear**.

https://github.com/user-attachments/assets/0031c808-6012-45c2-b7c6-9e57d8b8f72f

The plot and soundtrack use the same rendered instrument output; the original
MIDI supplies timing references. This recording predates velocity gates and the
configurable MIDI palette.

## One output, not one curve per note

BloomScope measures the **combined audio signal** at its position in the FX chain:
a single note, a chord, overlapping notes or a sampled ensemble. Earlier release
tails can continue beneath later notes; a note-off is not necessarily the end of the sound.

The plot is **not a separate envelope for each note**. Detectors measure the resulting
audio, not a sum of independently extracted note envelopes. MIDI provides timing
context, not voice separation or individual-note amplitude measurements.

**MIDI is optional.** Other instruments, recorded audio, microphone signals, buses
and the master mix can also be inspected, while the transport is playing.

## Install

In REAPER: *Extensions → ReaPack → Import a repository*, paste this URL, then synchronize:

```text
https://github.com/solyarisoftware/reaper/raw/master/index.xml
```

Install **BloomScope** from category `bloomscope`. The package installs the JSFX and
all its includes in `Effects/bloomscope/`, and registers the optional
`bloomscope_loop_companion.lua` action in the Main Action List. Installing does not
start the action. No MCP server, external Python runtime or startup hook is required.

For manual installation, copy `bloomscope.jsfx` and all `bloomscope_*.jsfx-inc`
files into `Effects/bloomscope/` inside your REAPER resource directory. If desired,
copy the Lua companion into `Scripts/bloomscope/` and load it with
*Actions → Show action list → New action → Load ReaScript…* in the Main section.

Use REAPER 7.86 or newer for this alpha. Windows 11 / REAPER 7.86 is the tested
setup; macOS/Linux execution has not been verified.

## Placement and MIDI delivery

Place BloomScope **after the instrument**. Any effects between the instrument and
BloomScope also affect the measured signal. The reading is taken at the analyzer's
FX-chain position, **before the track fader**, not necessarily at the final track output.

The MIDI strip shows only note events actually received by BloomScope. Some
instruments consume MIDI or replace their MIDI output with an empty stream. If
audio arrives but notes do not, check the instrument's MIDI-output setting; in
REAPER, disabling the instrument's MIDI output can allow its input events to pass
to downstream FX. This is instrument-dependent, not a universal requirement.
No notes means the strip disappears and the space returns to the audio plot.

## Controls and readings

| Control | Meaning |
|---|---|
| Window | Visible history in seconds, up to 30 s; changing it preserves capture. |
| Detect | Peak, RMS or both. Peak is the largest absolute sample per 32-sample hop; RMS is the square root of mean sample power. |
| Floor | Bottom of the dBFS scale; 0 dBFS is at the top. Values below the floor are clamped. |
| RMS | Draw-time smoothing: one hop, 30, 100 or 300 ms; Peak is not smoothed. |
| View | Linked Stereo, Stereo Overlay or Stereo Split, using the same stored data. |
| Grid | Full, Levels or Off; axis labels and MIDI guide settings remain independent. |
| Freeze | Hold captured audio/MIDI history; audio and MIDI keep passing. |
| Clear | Discard history, including a frozen window. |

Linked Stereo uses the louder channel for Peak and mean L/R power for RMS. It is
not a waveform sum or mono fold-down. Overlay draws L/R on one axis without fill;
Split draws aligned Left/Right panels. A Peak fill extends to the floor: it is not
a third measurement or a difference band. Equal envelopes do not prove phase identity.

Hidden parameters remain available under REAPER's **Param** menu, including reset
on play and MIDI guides. Right-click the plot/strip for **Off / Plot only / Linked
to MIDI** guides. All MIDI bars, pitch labels, guides and heads use a dedicated
coral-red colour, independent of channel. Note-on heads point up; note-off heads
point down. Note-on guides are continuous and note-off guides are dashed, with
lower opacity than heads.
The bottom legends identify the vertical scales: **dB** on the left (dBFS),
**Vel** on the right when velocity gates are visible. Hover either vertical axis,
a control, a note bar or a visible status field for help after a short dwell.
Status `now` is the newest captured hop's Peak; `rms` is that hop's RMS before
plot smoothing; `hold` is the maximum Peak in the visible window. All levels are
dBFS. Freeze holds these captured readings. `L-R` is the latest L Peak minus R
Peak, not a window-average balance or phase measurement. Narrow windows omit
optional fields rather than overlap them.

Pitch labels use MIDI 60 = C4, independently of REAPER's octave-display preference.
Velocity is received event data, not a dBFS prediction.

## Optional velocity gate

Right-click the plot or MIDI strip and choose **MIDI: Velocity gate**. **MIDI:
Timing** restores the original event guides; Timing is the default for existing
presets. No additional control-bar cell is needed.

With visible MIDI notes, a right-hand **Vel** axis runs from 0 at each audio
panel's baseline to 127 at its top. It is independent of dBFS: equal screen
heights do not imply equivalent values or a predictable instrument response.
The audio scale and detectors are unchanged.

Each note-on rises to its received velocity, followed by a horizontal plateau
until the matching received note-off; the descent is dashed. Open gates extend
to the captured instant without a false note-off. Window-clipped onsets do not
invent a new rise. A note-off without a captured note-on retains its timing guide,
without an invented velocity. Chord velocities are not summed; overlapping gates
can coincide. The audio still represents the combined signal.

**Guides: Linked to MIDI** adds faint connections to each note's strip, including
across Stereo Split. Within each panel, stems below the velocity plateau are
stronger. **Plot only** omits the strip connections; **Off** hides the gate overlay
and right axis. The same gates are repeated on both Split panels. Note-strip
bars, heads, labels and tooltips remain available in either display mode.

The gate describes the MIDI event interval, not which voices remain audible.
Sustain pedal and audio release may continue beyond note-off. Hover the right
axis for a reminder. This overlay does not estimate audio pitch, alter velocity,
measure individual voice levels or convert MIDI velocity to dBFS.

## MIDI colour configuration

MIDI bars, pitch labels, heads, timing guides, velocity gates and **Vel** ticks/labels
share one colour, initially coral red (`#FF6B6B`). The vertical axis line retains
the neutral plot-border colour; 0 and 127 have labels without outward ticks.
Audio and grid colours are unchanged; general diagnostics retain their
warning/readout colours. On/off
shapes, dashed note-off lines and guide opacity still distinguish their roles.

To customize it:

1. Open REAPER's resource directory from the **Options** menu.
2. Create the `Data/bloomscope/` folder if it does not exist.
3. Create or edit `colors.txt` there as a plain UTF-8 text file:

```ini
# BloomScope user colors
midi = #FF6B6B
```

The full location is `<resource>/Data/bloomscope/colors.txt`. For example, change
`#FF6B6B` to `#80C8FF` to try light blue instead.

Use exactly six hexadecimal digits after `#`; spaces, tabs and CRLF are accepted.
Blank lines, full-line comments and unknown keys are ignored; inline comments
after a colour value are not supported. Missing files or
invalid MIDI values use the default. If repeated, the last MIDI binding wins.
Parsing is bounded to 64 lines, with lines longer than 512 bytes ignored.

This is shared user configuration, outside the installed effect sources. It is
not shipped or overwritten by ReaPack, and it is not saved in a project/preset.
Each instance reads it on its first GUI frame. After editing, right-click the
plot/strip and choose **Reload colors** on each open instance to refresh it.
Reload changes only the palette: no recompile, history reset or MIDI/audio edit.
File I/O runs on the GUI path only, never per audio block or sample.

## Optional Repeat sync helper

Standalone capture has a known limitation: a note-on arriving at an intra-block
loop wrap can be assigned to the preceding iteration, leaving an unmatched note-off.
The optional **Repeat sync helper** supplies boundary context, not musical loops,
MIDI routing or audio processing. Its installed filename remains
`bloomscope_loop_companion.lua` for compatibility. For corrected Repeat timing:

1. Select exactly one normal track containing exactly one BloomScope instance.
2. Run the included `bloomscope_loop_companion.lua` Main action once.
3. Enable Repeat and set a loop range longer than one audio block.

The status bar shows `live` or `FROZEN`, not routine helper connectivity.
During playback, `Repeat range too short` warns that the helper cannot correct a
range no longer than one audio block. `Capture incomplete` warns that the bounded
Repeat-event queue overflowed; it remains visible, including in Freeze, until
Clear resets it. Neither warning interrupts audio/MIDI passthrough. Hover the
warning for its meaning and remedy.

Without the helper, JSFX cannot reliably read the host's Repeat-enabled state,
so absence of a warning does not guarantee corrected Repeat timing. Standalone
capture retains the boundary limitation described above. Re-running the same
action stops it. Restart it after recompiling the JSFX; recompilation clears history.

The standalone limitation is tracked at https://github.com/solyarisoftware/reaper/issues/34.

The action binds to one project, track and FX instance. It supports normal tracks'
top-level FX, not master/input/container FX. Project switches, bypass/offline,
invalid audio-device sample rate and non-unit playrate suspend correction. It never
changes audio-device settings. It does not repair previously captured history.
Technical contract: [docs/loop-companion.md](docs/loop-companion.md).

## Requirements and limits

- **Playback-only acquisition:** no capture while stopped, paused or recording,
  even when input is passing. This is not a stopped-transport live-input monitor.
- **Project playrate 1** is required for timing interpretation. Other rates have
  not been validated; the companion explicitly disables correction for them.
- Audio channels 1/2 are analyzed. MIDI note references are captured on bus 0;
  other MIDI is not visualized. MIDI routing remains instrument-dependent.
- No per-note envelope separation, automated attack/release or latency measurement,
  negative-delay recommendation, CC lanes or Bars window. This is not a waveform,
  LUFS or true-peak meter, nor an envelope generator.
- Storage is bounded: 4096 note records, 256 segments, a 4096-event loop queue and
  a 2048-column plot. Capped histories are flagged. At 192 kHz the audio storage
  fits the default memory budget; higher rates may disable capture explicitly.
- Capture is transient: Clear, reset-on-play, rate changes or recompilation can
  discard history. It is not a saved measurement archive.
- Standalone loop wrapping retains the defect above. Broad multi-instance stress,
  live loop/rate edits, sample-rate reinitialization, SysEx/nonzero-bus host checks,
  CPU targets and the complete dense/small-window layout matrix remain unverified.
  Passing offline models is not evidence of those host behaviors.

## Feedback and development

- Bugs: https://github.com/solyarisoftware/reaper/issues
- Ideas and design questions: https://github.com/solyarisoftware/reaper/discussions/categories/ideas

Start titles with **BloomScope -** and include version, REAPER/OS, routing and
reproduction steps. Issues and Discussions are the roadmap, not promises of delivery.
See [CHANGELOG.md](CHANGELOG.md) for releases, and
[../tests/bloomscope/README.md](../tests/bloomscope/README.md) for test scope.

Follow-up topics:
- Host-validation matrix: https://github.com/solyarisoftware/reaper/issues/35
- Response landmarks and negative-delay guidance: https://github.com/solyarisoftware/reaper/discussions/31
- Tempo-map-aware Bars windows: https://github.com/solyarisoftware/reaper/discussions/32
- Velocity/CC dynamics context: https://github.com/solyarisoftware/reaper/discussions/33

MIT licensed; see [../LICENSE](../LICENSE).
