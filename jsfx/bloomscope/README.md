# BloomScope

*See how your instrument's sound unfolds in relation to MIDI notes.*

> [!WARNING]
> **ALPHA** — an early version, still being tested.
> Try it in a test project before using it in important work.

## Why BloomScope exists

**The MIDI note starts. When does the sound arrive? The note ends. How long does
the sound remain?** BloomScope is an occasional measurement tool for exploring
those questions on a single instrument track: insert it, play a controlled example,
inspect a few responses, then return to composing. It need not become another
permanent processor in every track of an orchestral template.

The starting point was simpler than a latency meter: **a better view of how a sound
blooms**. A waveform in a REAPER audio item shows individual oscillations. Here the
interest is the larger amplitude envelope: how an attack develops, how a held phrase
changes, and how its tail fades. Peak and RMS traces make that shape visible over
time, with Left and Right available separately instead of hiding their differences.
That unfolding sound gives **BloomScope** its name.

The next step was to put received MIDI Note On and Note Off events on the same
timeline. Once the events and the resulting envelope are visible together, the
gap between an instruction and the sound becomes something to inspect and measure.

### A tool for understanding sampled instruments

A typical use is an orchestral instrument running in a sample engine such as
**Kontakt** from Native Instruments, **SINEplayer** from Orchestral Tools, or another
sample-based player. BloomScope needs no special engine integration: it observes
the audio and MIDI that reach its position in REAPER's FX chain.

Two questions are especially useful:

- **Attack latency:** how much time passes from the first received Note On to the
  detected beginning of its audio response? This helps investigate why one patch
  or articulation appears later on the timeline than another, before choosing a
  musical playback offset.
- **Release time:** how long does the measured sound continue after the final
  received Note Off? This helps inspect how a phrase ends, how much tail overlaps
  the next phrase, and what a chosen microphone mix contributes to the result.

A recorded orchestral sound can carry the room with it. When a library includes
hall ambience in its samples, a Tree/Decca Tree, Outrigger or other ambient mic mix
can contribute to the tail even without an added reverb plugin. Release samples,
the player's settings and upstream processing may contribute too. BloomScope
measures **the combined result**, not those components separately; its Release
value is not a room RT60 or a sampler's release-knob setting.

Likewise, attack latency is an **observed MIDI-to-audio interval**, not a diagnosis
of disk/RAM streaming, buffering, scripting or polyphony. It does not tell you how
many milliseconds each internal process took. The sample's recorded attack and
patch behavior matter, and a threshold crossing is not necessarily the instant a
listener perceives the note.

Start with **one articulation per comparison track**, a fixed mic mix and consistent
velocity/controller settings. That makes repeated results easier to interpret.
Mixed-articulation tracks are valid experiments too, but do not assume one batch
median describes every articulation they contain.

![BloomScope 0.1.12: a real phrase in Overlay, with paired AUDIO/MIDI timing bars and horizontal velocity steps](images/bloomscope-0112-overview.png)

BloomScope passes audio and MIDI through unchanged. It does not separate voices,
measure loudness in LUFS or apply automatic timing correction. Without MIDI, it
remains an audio-only envelope viewer.

## Make a first measurement

> [!IMPORTANT]
> The `jsfx/bloomscope` package has a new ReaPack identity; the code version is unchanged.
> If BloomScope is already installed, use the [recommended clean reinstall](../../docs/jsfx-package-migration.md#recommended-clean-reinstall)
> and then check existing instances and actions.

1. Import this ReaPack repository and install **BloomScope**:

   https://github.com/solyarisoftware/reaper/raw/master/index.xml

2. Put it **after the instrument and upstream FX you want to measure**, before the
   track fader. Included FX, mic mixes and release samples affect the observation.
3. Prepare a short example: one isolated note, a chord or a connected phrase.
   Leave a quiet lead-in and enough space afterward to observe its full tail.
4. From the plot's right-click menu, enable **Gesture timing → Show lane**
   and use **Calibration unit → Gesture**, the default for new instances. Choose
   **Isolated notes** for controlled single-note trials. Existing saved choices
   keep the same behavior. Enable **Tooltips → On** for definitions and complete
   values; tooltips are off by default.
5. Start playback with **Freeze off**. Wait for the response and its tail, then use
   **Freeze** to hold the acquired history for inspection. Click the group for
   details; selection itself does not stop acquisition.
6. Repeat like-for-like examples to inspect eligible batch medians. When comparing
   a different articulation or changing the test conditions, use **Reset calibration**
   to start a deliberate new measurement batch.

> [!IMPORTANT]
> Capture runs while **playing**, not while stopped, paused or recording. Use project
> playrate 1. Only audio channels 1/2 and received MIDI bus-0 note references are
> analyzed. Some instruments consume MIDI: an empty MIDI strip does not mean zero
> latency. Check the instrument's MIDI pass-through/output settings.

A detected transport jump starts a new capture segment without clearing history,
engaging Freeze, or changing the transport. Standalone detection compares successive
callback start positions with a tolerance of half the preceding block plus 0.5 ms;
it cannot locate a jump at an exact sample inside that block. If the preceding
callback supplied an unverified association or confirmation, the affected metrics
become unavailable and leave the batch. Earlier confirmed results are kept. A new
isolated response after the jump needs a fresh verified quiet lead-in.

For supported continuity across Repeat, select exactly one track containing one
BloomScope and explicitly run **`bloomscope_loop_companion.lua`** from the Main
Action List. The helper is optional for safe standalone capture. Restart it after
FX recompilation; it cannot repair earlier history.

## Start with the Gesture

A note-by-note view is not always the right unit for listening. A legato melody,
a chord or a fast run can develop as one connected audio response. BloomScope calls
the acquired group a **Gesture** and measures its combined output.

| Musical example | What to look for |
|---|---|
| **Legato melody** | Connected/overlapping note gates can form one Gesture. Measure its first attack and final tail, not an independently extracted attack for each internal transition. |
| **Chord** | Simultaneous or near-simultaneous notes contribute to one combined envelope; velocities and individual gates remain MIDI references. |
| **Run or glissando** | Closely spaced notes can belong to one Gesture even if individual notes use a short articulation. Sufficient gaps can split it into several groups. |

This is **MIDI grouping, not articulation recognition**. A new on after at least
**50 ms with all MIDI gates released** starts a new group, even if the previous
audio tail is still sounding. A completed response can also finish before the next
on. A musical phrase with wider gaps may therefore produce several Gestures.
Sustain pedal and audio release do not turn released MIDI gates into held keys.

The group's MIDI references are:

- **First on:** its first received Note On.
- **Final off:** the matched Note Off that leaves all member gates released.
- **MIDI Duration:** elapsed time between those references, not the sum of note lengths.

Gesture membership and audio isolation are different questions. A recognized group
can be **Non-isolated** because an earlier tail was already sounding at its start.
Neither an empty MIDI gap nor non-overlapping note bars prove a clean audio baseline.

**Isolated notes** is the narrower alternative for isolated gates. Neither mode
recovers separate voice envelopes from a chord or measures every internal legato
transition.

## Measure how the sound unfolds

### Four audio landmarks

Received MIDI on/off events are references. The audio contributes its own landmarks:

| Badge | Landmark | Meaning |
|---|---|---|
| **O** | **Onset** | First raw stereo-linked crossing of the Onset threshold after the group's first on. |
| **F** | **First peak** | First qualified crest or plateau of a dedicated 20 ms RMS envelope, within the configured search. |
| **P** | **Max peak** | Largest raw linked sample over the observed response; final only when the response completes. |
| **Q** | **Quiet** | Beginning of a below-Quiet-threshold interval, confirmed by its required duration. Not necessarily digital silence. |

Onset and Quiet use independent thresholds, both **−60 dBFS by default**. Quiet
confirmation defaults to **50 ms**. The confirmed Q timestamp is the **start** of
that interval: the confirmation wait does not lengthen the measured release.

First and Max answer different questions. A slow swell can peak well after the first
crest, or even after MIDI off. Neither peak is automatically a sampler ADSR boundary.

### The time intervals

Let `t_on`, `t_off`, `t_onset`, `t_first` and `t_quiet` denote those timestamps in
seconds. Multiply an eligible time difference by 1000 to obtain milliseconds.

| Quantity | References | Why it is useful |
|---|---|---|
| **Attack latency** — **Onset latency** / **Latency** in the interface | `t_onset − t_on` | The wait from the first received on to detected audio Onset. Not physical-key latency or host PDC. |
| **MIDI Duration** | `t_off − t_on` | How long the group occupies the received MIDI timeline. |
| **Body** | Onset → final off, capped at an earlier eligible Quiet | The pre-release display interval; not a detected sustain stage or a batch metric. |
| **Release time** | `t_quiet − t_off` | Eligible post-off audio tail, not pedal-up or a sampler release parameter. |
| **Rise time** | `t_first − t_onset` | Time to the qualified First peak, not to the raw Max peak. |
| **Audio Span / Response span** | `t_quiet − t_onset` | The whole observed response through Quiet, including Release and internal Gesture gaps, excluding Latency. |

For example, consider one eligible response:

```text
MIDI on     Onset       First peak       MIDI off        Quiet
1.000 s     1.024 s     1.100 s          1.500 s         1.900 s
```

Its **MIDI Duration is 500 ms**, **Latency 24 ms**, **Rise 76 ms**, **Body 476 ms**,
**Release 400 ms** and **Audio Span 876 ms**. Quiet is confirmed at 1.950 s with a
50 ms hold, but Q remains 1.900 s.

In this ordinary completed case, `Audio Span = Body + Release` and
`MIDI Duration = Latency + Body`, before rounding. Do not add Latency, Span and
Release as if they were consecutive independent intervals: Span already includes
Release. Quiet before off or Onset after off makes Release unavailable, not zero.

### Know when a number is meaningful

For an isolated response, BloomScope needs no held gates and an observed **50 ms
quiet lead-in below the Onset threshold on both channels**. This baseline is
independent of final Quiet confirmation. Display Floor and graphical RMS smoothing
do not change either detector threshold.

| State/readout | Interpretation |
|---|---|
| **Complete** | The required response endpoints were observed; inspect each metric's eligibility. |
| **Running**, **Waiting** or **`*`** | An observation is still provisional, not a finalized batch value. |
| **Non-isolated** | The group is recognized, but clean audio attribution is unsafe. |
| **Baseline unverified** | Capture began without enough observed lead-in; inspectable values stay out of statistics. |
| **Context missing** | A time jump discarded lead-in evidence; it does not prove that the input was noisy. |
| **Interrupted** | Observation ended before completion; no final Quiet or growing tail is invented. |
| **`—`** | Unavailable, never a substitute for zero. |

Batch statistics use **finalized eligible values per metric**, not every recognized
Gesture. Each median has its own valid count; hover for its count and min/max range.
A clean interruption may retain finalized latency/rise without a final Span or
Release. Changing measurement settings or the Calibration unit starts a new batch.

Durations display integer milliseconds; calculations and medians retain full
precision. Exact formulas, detector rules and edge cases are in the
[measurement reference](docs/measurement-reference.md).

## Find your way around the interface

Read the current layout from top to bottom. The screenshot above is **0.1.12**;
menu/control changes in open CRs are not yet the installed interface.

```text
Control panel
Audio plot area: linked Stereo, Overlay, or Split
Shared time axis
Timing panel: Gesture timing lane, when timing is enabled
MIDI strip: received pitches and gates, when available
Status bar
```

### 1. Control panel

The control bar sets the visible scale/presentation and provides acquisition actions:

| Current control | Role |
|---|---|
| **WINDOW** | Visible history in seconds, up to 60 s; changing it does not Clear. |
| **CURVES** | Choose which curves are drawn: Peak, RMS or Peak + RMS. This does not select the Onset/Quiet measurement detector. |
| **VIEW** | Choose channel presentation: linked Stereo, two-channel Overlay or aligned Split. |
| **FREEZE / CLEAR** | Hold acquisition / discard captured graph history, including frozen history. |

Right-click the plot for these display settings:

- **Floor:** lower display limit, not a gate or an Onset/Quiet threshold. Quick choices are −96, −72, −60, −48, −36 and −24 dBFS. Other valid host values are retained and leave the quick choices unchecked.
- **RMS smoothing:** one 32-sample hop (no extra smoothing), 30 ms, 100 ms or 300 ms. Longer windows steady the RMS trace but blur visual timing; they do not smooth Peak, rewrite history or change measurements. The choice is retained in Peak-only mode.
- **Audio grid:** Full shows level and time lines; Levels shows only horizontal level lines; Off hides both. Axis labels, panel borders, MIDI guides and measurement references are independent. New instances default to Off. Explicit saved grid values keep their meaning; a legacy state that omits the grid has no explicit choice, so when loaded into a fresh instance without a host override it uses Off.

The menu groups audio display, MIDI display, timing/measurement, and appearance
in that order. A checkmark shows the current value; **(default)** marks the value
for a fresh instance, not a reset action. Commands such as Reset calibration and
Reload colors have no default. Measurement settings remain available without notes
or with timing disabled. Older screenshots may still show the previous control bar.

### 2. Audio plot area

Time runs horizontally; amplitude runs vertically in **dBFS**, from 0 at the top to
the selected Floor. Peak shows the largest absolute sample in each 32-sample hop;
RMS shows its average-power amplitude. Graphical RMS smoothing makes the trace
steadier but can blur visual timing detail; measurements use their own detector path.

- **Stereo:** one linked envelope. Peak is the stronger channel; RMS combines mean
  L/R power. This is not a mono fold-down, so opposite-phase channels do not cancel.
- **Overlay:** separate Left/Right curves on one scale, green/amber by default.
- **Split:** Left above Right, with identical dBFS scales and aligned time.

Audio timing remains **stereo-linked in every View**, not two independent latency
measurements. **Marker height is not measured peak amplitude:** First/Max badges
follow the visible Peak contour at their measured time. Their stored RMS/raw values
remain in the tooltip; RMS-only view does not invent Peak-contour anchors.

In **Velocity gate** mode, each note's horizontal MIDI velocity step uses an
independent right-hand **0–127** axis. Its height is received velocity, not dBFS or
predicted loudness; chord velocities are not summed. The plateau extends to its
received matched off, not to the end of audible sound. Open gates have no invented
off. Choose **Plot MIDI labels** in the plot's right-click menu:

| Format | Example | Presentation |
|---|---|---|
| **Velocity** | `v81` | Compact text beside the step, without a leader. |
| **Pitch + velocity (default)** | `D4 v81` | Compact text beside the step, without a leader. |
| **Full callout** | `g2 n5 · D4 v81` | Complete acquisition identity in a box connected to the step. |

The choice affects only plot labels. MIDI-strip labels and tooltips keep the
complete identity in every mode. It does not change the step height, audio/MIDI
history or measurements. Old states without an explicit label-format value use
Pitch + velocity in a fresh instance. The alternative **Velocity strip** is a
preview display.

### 3. Timing panel

The **Gesture timing** lane shares the plot's time scale and shows every supported
visible group, not only the selected one:

- **Red Latency (`L`):** first on → attributable Onset.
- **Light-blue Body (`B`):** Onset → final off, capped at an earlier confirmed Quiet.
- **Gray Release (`R`):** final off → Quiet, or a qualified observed post-off interval.
- **Blue MIDI triangles:** ▲ received Note On, ▼ received Note Off. In velocity views they sit at the ends of the plot plateaus and use the same size as the MIDI strip. Otherwise, the gesture endpoints are shown above the timing bars.

An amber border and `*` mark a provisional interval; a coral border and `!` mark
an interrupted interval. A post-off observation stops at the last observed boundary
without inventing Quiet. A mixed response with confirmed off and Quiet can show
their elapsed time without claiming isolated Release or entering the batch. If
attributable Onset is missing, Latency, Body and Audio Span remain unavailable.
If the first Note On comes too soon after Play to observe a full quiet lead-in,
and the available lead-in samples are quiet, timings can still be displayed as
observations. They are marked **Lead-in not observed** and excluded from the
isolated batch, even when the previous playback remains visible.

Labels show their own durations in whole milliseconds. When Latency is too narrow,
its separate dark-red `L` label can sit inside Body if both labels fit; otherwise
it stays in the tooltip. Geometry never stretches to fit text. **MIDI Duration**
(first on → final off) and **Audio Span** (Onset → confirmed Quiet) are tooltip
values, not in-bar summaries.

### 4. MIDI strip

The pitch-oriented strip below the Timing panel shows received note gates, pitch
labels and up/down on/off heads. Pitch uses **MIDI 60 = C4**. Timing guides can be
Off, Plot only or Linked to MIDI; continuous/dashed guides distinguish on/off.
The MIDI strip and the plot's Full callout option label notes as
`g2 n5 · D4 v81`: the fifth received Note On in the second MIDI gesture, with
pitch and velocity. Simultaneous and repeated notes get
separate IDs in reception order. A gap of at least 50 ms with all MIDI gates
released, or a capture boundary that closes pending gates, starts a new MIDI
gesture. IDs survive scrolling, note-off and ring eviction of earlier notes;
clearing acquisition resets the numbering. Unmatched note-offs have pitch only.
Dense labels may be omitted. With **Tooltips** enabled, hover a strip note,
plot step or callout to see the full identity. **Shift-scroll over stacked steps**
to inspect the notes individually, even if they share the exact same pixels.

The strip is separate from the Gesture timing lane. Use **Show MIDI strip** in the
plot's right-click menu to show it. It is hidden by default, including in older
saved states that do not contain a visibility value. Hiding it leaves history,
measurements and MIDI display mode unchanged; Velocity gate and Velocity strip
preview still draw their steps and labels in the plot. MIDI gesture IDs do not
depend on the Gesture timing lane, its calibration unit, or audio Quiet, so
calibration trial numbers can differ. Compact plot labels stay centered on the
step, above it or below if needed, without a leader. Full callouts can move away
from the step to prefer space clear of audio traces, MIDI steps, legends and other
labels. All formats keep the same font size and omit labels rather than obscure
the plot when space runs out ([#38]).

### 5. Status bar

The final bar provides capture context and batch information. Click a group to
replace general readouts with its identity, state and available duration details;
selection does **not** stop capture or grant measurement eligibility. Tooltips keep
batch context accessible. Optional Peak now/RMS now describe the latest accepted
hop, while Window max describes the visible owned history.

The plot currently follows the newest acquired data. WINDOW changes how much is
visible, not where the viewport is positioned. The ring can retain older data,
subject to memory and separate MIDI/gesture limits, but historical pan is requested
in [#44], not currently available.

## Inspect without confusing selection and acquisition

**Hover** temporarily highlights a group and can show a tooltip; it does not replace
persistent selection. **Click** selects for details. Click empty background or
press **Esc** to clear selection and restore general readouts. Reset/rate/batch
changes or a group leaving visible history clear selection rather than retarget it.
Closing the settings popup preserves selection.

The current acquisition controls behave as follows:

| Action | Result |
|---|---|
| **Freeze ON** | Holds history and stops acquisition; audio/MIDI passthrough continues. An active measurement is interrupted. |
| **Freeze OFF** | Discards the held acquisition and batch. Starts fresh immediately during Play, or waits with an empty panel while stopped. |
| **Clear** | Discards audio/MIDI history, gestures, selection and batch statistics without changing settings, Freeze or transport. |
| **Stop** | Retains the graph and completed batch results. Interrupts active observations without inferring a note-off or Quiet. Does not toggle manual Freeze. |
| **Play after Stop, away from zero** | With Freeze off, appends a new segment without bridging the gap. |
| **Play after Stop, from zero** | Keeps the history available while stopped, then performs a full Clear at Play if Freeze is off, even if Stop already returned the cursor to zero. |

A seek or Repeat wrap while playing does not trigger Clear.

Older projects and presets retain the hidden `Reset on play start` parameter in its
original slot. Both saved values now use the same Stop → Play preservation policy;
the legacy value no longer controls capture.

Plots, batches and selection are **transient**, not a persistent measurement archive.
Freeze saves a setting, not graph history in the project. Recompilation discards
transient capture; rate/reset changes can discard it too. Preserve test conditions
and results outside the plugin when you need a lasting record; export is in [#37].

## Six real examples

These **0.1.12** images come from a real instrument/MIDI project in REAPER. They are
not generated curves, reconstructed envelopes or sample-library benchmarks. The
examples were acquired in a temporary project copy, then frozen for comparison.
Only the plugin canvas is shown. The overlapping-gate detail is a crop enlarged
2× for readability; the other images retain the full canvas. No curve, timestamp
or numeric label was repainted.

### 1. A phrase: keep audio and MIDI in view

The opening Overlay image shows three completed groups and a clipped, still-partial
next response at the right edge. Green/amber separate Left and Right; blue horizontal
steps show velocity. This 0.1.12 screenshot shows the former paired AUDIO/MIDI bars.
Click one for details without stopping acquisition.

### 2. An isolated attack: one gate, one response

![BloomScope 0.1.12 Stereo: an isolated D4 gate after the preceding phrase, with onset latency and a post-off tail](images/bloomscope-0112-isolated.png)

The right-hand D4 is an isolated MIDI gate in this capture. Its Onset is measured
from the received on, not physical key movement or an inferred sampler-internal
delay. Compare like-for-like articulations, velocities, CC states and mic mixes.

### 3. Overlapping gates: a Gesture is not a per-note envelope

![Real overlapping MIDI gates grouped as one Gesture, with white Body, gray Release and blue MIDI duration](images/bloomscope-0112-overlap.png)

The three overlapping gates belong to one Gesture. MIDI Duration spans first on to
final matched off; the curve is their combined output, not three recovered voices.
Internal legato transitions are not independently measured.

### 4. Release: MIDI off is not the end of sound

![RMS-only 2-second view of the same isolated response, with gray Release beyond the blue MIDI gate](images/bloomscope-0112-release.png)

The gray section begins at matched off and ends at eligible Quiet; the MIDI gate
ends earlier. This is the same isolated capture at **2 s Window, RMS-only**.
Only presentation changed: Latency, Span and Release retain the same detector profile.

### 5. Left and Right: same time, different contours

![The same real phrase in Split, with Left above Right, matching landmark keys and shared AUDIO/MIDI timing](images/bloomscope-0112-split.png)

These are the same frozen samples as the opening Overlay image. Split separates
contours without changing the linked timing measurements. First/Max symbols follow
each side's visible Peak contour at the linked timestamp.

### 6. Repeat: preserve the first response of the new pass

![The same real capture in Stereo, including the two-note Gesture at the start of the next Repeat pass](images/bloomscope-0112-repeat.png)

This capture crosses an approximately 50-second Repeat boundary with the explicit
helper active. The first group of the new pass keeps both MIDI notes and eligible
AUDIO intervals. The horizontal axis is **capture time**, continuing across the
wrap, not the reset project cursor. Without valid context, a jump can interrupt a
trial or discard its lead-in. Use the helper and recapture; never treat missing
context as zero latency.

## Turning a median into a negative delay

An eligible median can inform a **musical playback-offset choice for the measured
conditions**, not a universal correction for that library. Keep three quantities
separate: host-reported processing latency/PDC, the observed MIDI-to-audio response,
and the musical landmark you want to align.

If you choose to advance playback, REAPER's stock **Time Adjustment Delay** supports
negative delay. Apply any correction deliberately outside BloomScope and verify it
against the intended musical reference. Moving both the received MIDI reference
and its audio together does not remove their relative interval. A threshold-based
Onset is not necessarily the right alignment for a slow attack or legato transition;
the plugin never changes track timing automatically. Do not pool unrelated
articulations into one offset.

## Setup details and customization

### Manual installation and routing

Copy `bloomscope.jsfx` and all `bloomscope_*.jsfx-inc` into one folder under REAPER's
resource `Effects/` directory. Never mix versions. ReaPack-qualified and manual
paths can coexist: the project must reference the intended installation. ReaPack
also installs the helper actions; manual users must register the supplied Lua scripts
as Main actions if they need them.

```mermaid
flowchart LR
    SRC["MIDI source"] --> INST["Instrument + upstream FX"]
    INST -->|"If passed through"| MIDI["MIDI bus 0 input"]
    INST -->|"Stereo L/R"| AUDIO["Audio L/R input"]
    MIDI --> MOUT["MIDI out: unchanged"]
    AUDIO --> AOUT["Stereo out: unchanged"]
    MIDI -.-> OBS["Shared capture clock"]
    AUDIO -.-> OBS
    OBS --> VIEW["Audio/MIDI plot + measurements"]
```

Audio and MIDI are parallel observed streams; the diagram does not require MIDI
processing to finish before audio processing. Plugins, libraries, licenses and
audio-device configuration are separate from BloomScope.

### MIDI colour configuration

User colors live at `<resource>/Data/bloomscope/colors.txt`:

```ini
midi = #80C8FF
left = #8CD9B2
right = #F2C261
```

Use **Colors → Reload colors** without recompiling or clearing history. This file
is not shipped or overwritten by ReaPack and is not saved in a project/preset.
The MIDI color also colors selection. Landmarks remain white on black, independent
of the fixed red/white/gray timing phases. Left/Right RMS and fills derive from
their contour colors. Syntax and derivation details are in the
[measurement reference](docs/measurement-reference.md#color-file-details).

## Limits, release scope and feedback

BloomScope measures the **combined audio at its FX-chain position**: chords,
overlapping notes, release samples, room sound and upstream FX contribute. No
waveform, LUFS, audio-pitch transcription, per-voice extraction, perceived-onset
model, PDC measurement or sampler ADSR detection is implied.

The explicit Repeat helper binds one normal track with one top-level BloomScope.
Re-running it stops it; restart after recompilation. No startup hook is installed.
The optional `bloomscope_track_context.lua` supplies only a track name, not patch or
articulation metadata. Neither action changes audio-device settings. Helper scope:
[docs/loop-companion.md](docs/loop-companion.md).

This README describes the current source, not the target state of every open CR.
The lifecycle changes ([#41]) are in 0.1.15, Gesture timing ([#40]) is in 0.1.16,
the control bar and plot menu changes ([#42]) are in 0.1.17, and the optional MIDI
strip, note IDs and plot labels ([#38]) are in 0.1.18. CC overlays ([#43]),
retained-history navigation ([#44]) and Bars windows ([#45]) are requests, not
released features. The issue tracker holds their scope and acceptance criteria;
this page is not a second roadmap.

Windows 11 / REAPER 7.86 is the tested host; complete rate/buffer, dense/long-history,
multi-instance, SysEx/nonzero-bus and CPU acceptance remain incomplete. See the
[measurement reference](docs/measurement-reference.md) for formulas and limits,
and [tests/bloomscope/README.md](../../tests/bloomscope/README.md) for source/model versus
native evidence. Warning absence is not accuracy certification.

- Bugs and defined change requests: https://github.com/solyarisoftware/reaper/issues
- Ideas: https://github.com/solyarisoftware/reaper/discussions/categories/ideas
- Repository: https://github.com/solyarisoftware/reaper
- Donations: https://www.paypal.com/donate/?hosted_button_id=AEV3EVJEUFM32

Start reports with **BloomScope -** and include version, REAPER/OS, routing, settings,
expected/actual behavior and reproduction. Stars and donations are voluntary and
buy no priority or support. MIT licensed; see [LICENSE.md](../../LICENSE.md).

[#37]: https://github.com/solyarisoftware/reaper/issues/37
[#38]: https://github.com/solyarisoftware/reaper/issues/38
[#39]: https://github.com/solyarisoftware/reaper/issues/39
[#40]: https://github.com/solyarisoftware/reaper/issues/40
[#41]: https://github.com/solyarisoftware/reaper/issues/41
[#42]: https://github.com/solyarisoftware/reaper/issues/42
[#43]: https://github.com/solyarisoftware/reaper/issues/43
[#44]: https://github.com/solyarisoftware/reaper/issues/44
[#45]: https://github.com/solyarisoftware/reaper/issues/45
