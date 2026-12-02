# BloomScope

*See how your instrument's sound unfolds in relation to MIDI notes.*

> [!WARNING]
> **ALPHA** — test in a disposable project before relying on measurements.
> Parameters and saved-project compatibility can change. The measurement profile
> is an explicit engineering convention, not a model of perceived timing.
> Windows 11 / REAPER 7.86 is the tested host; cross-platform and performance
> acceptance remain incomplete.
> Maturity levels: [CONTRIBUTING.md](../CONTRIBUTING.md#maturity-levels).

BloomScope shows an audio **amplitude envelope**, not individual waveform
oscillations. Stereo Peak/RMS contours and received MIDI notes share a capture-time
axis. Use it after an instrument to inspect **Onset latency** and **Release time**,
compare isolated notes or gestures with batch medians, and understand missing or
incomplete observations. Without MIDI, it remains an audio-only envelope viewer.
It neither changes the sound nor applies an automatic timing correction.

## Install and place it

Import this repository in REAPER's ReaPack and install **BloomScope**:

https://github.com/solyarisoftware/reaper/raw/master/index.xml

For manual installation, copy `bloomscope.jsfx` and all `bloomscope_*.jsfx-inc`
files into one folder under the REAPER resource `Effects/` directory. Never mix
includes from different versions. Manual and repository-qualified ReaPack paths
can coexist: a project must reference the intended installation.

Place BloomScope **after the instrument and any FX whose output you want to
measure**, before the track fader. Gain, room samples and upstream effects affect
threshold crossings and release observations. REAPER 7.86 or newer is the ALPHA
host target. Only audio channels 1/2 and received MIDI bus-0 note events are
analyzed; audio and MIDI pass through unchanged.

### MIDI and stereo audio are parallel streams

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

The diagram shows routing, **not** a requirement that MIDI processing finishes
before audio processing. Both streams continue; note references and audio
observations are timestamped on the same clock. The measured interval between a
received `on` and detected audio `Onset` is precisely what Onset latency describes.

The MIDI strip shows what reaches BloomScope, not necessarily everything sent to
the instrument. Some instruments consume or replace MIDI. If audio is visible but
notes are absent, check MIDI pass-through/output routing; do not infer zero latency.

## Three views of the same capture

These full-size **0.1.9** screenshots show one deterministic stereo/MIDI demonstration
processed by the actual detector and capture engine, with a custom coral landmark
accent. They retain 0.1.9's landmark-colored selection fill; the 0.1.10 patch uses
MIDI blue for selection independently of that accent. The timing-strip layout and click-hold interaction in
these screenshots predate 0.1.11's permanent AUDIO/MIDI timeline and live selection. They are not
measurements of a particular sample library. The middle gesture
is selected; note labels include velocity, and First/Max symbols follow the visible
Peak contours. Only REAPER's window/preset chrome was cropped; the full JSFX canvas
is preserved.

### Stereo — one linked envelope

![BloomScope 0.1.9 Stereo: linked Peak/RMS, shared landmark legend, selected gesture and MIDI velocities](images/bloomscope-019-stereo.png)

The linked envelope makes the overall rise/hold/release easy to read. The blue MIDI
gate and audio timing segments use the same x axis; the lower strip retains the
individual notes and their velocities.

### Overlay — both channels on one scale

![BloomScope 0.1.9 Overlay: green Left and amber Right contours with a selected-response accent](images/bloomscope-019-overlay.png)

Left and Right Peak/RMS remain separate. The selected-response fill is behind the
contours; landmark keys share the existing series legend rather than taking a new
row of permanent layout space.

### Split — aligned Left and Right panels

![BloomScope 0.1.9 Split: vertically aligned Left and Right Peak/RMS panels on a shared timeline](images/bloomscope-019-split.png)

The channels share time and dBFS axes but retain their own contour heights. Peak
symbols follow each channel's visible contour at the same linked measurement time.
The MIDI/timing strips and batch footer remain shared.

## What is measured — one output, not one curve per note

BloomScope observes the **combined audio at its FX-chain position**. Chords,
overlapping notes, release samples, room sound and upstream effects can all
contribute. MIDI provides references; it does not separate voices.

A detector cannot reliably extract every internal legato transition from that
combined output. Measurements do not report sampler ADSR settings, host PDC,
speaker latency or perceived rhythmic alignment. Use **Note** for isolated gates
and **Gesture** for a group. Do not compare different articulations, velocities,
CC states, mic mixes or detector settings as if they were one experiment.

## Reading the window

| Area | Meaning |
|---|---|
| **Control bar** | Window, Detect, Floor, graphical RMS smoothing, View, Grid, manual Freeze and Clear. |
| **Audio plot** | Peak/RMS envelopes; dBFS vertically and capture time horizontally. MIDI guides and compact landmark shapes supply context. |
| **Shared plot legend** | Visible Peak/RMS series followed by Onset, First peak, Max peak and Quiet keys. No additional band or crossing label leaders. |
| **Time axis** | One capture-time axis for audio, timing segments and MIDI gates. |
| **Timing timeline** | Every visible group's linked AUDIO phases above its blue MIDI gate, on black with continuous temporal grid. Whole-ms labels stay inside bars. |
| **MIDI pitch strip** | Received gates labeled with pitch and note-on velocity, e.g. `E4 (69)`. Absent when no notes are visible. |
| **Status bar** | Capture context plus selected-group identity/state/durations, or general batch medians and audio readouts when nothing is selected. |
| **Measurement settings** | Configuration-only popup from the context menu; there is no response-details popup. |

The timing strip is enabled through **MIDI→audio timing**. Its AUDIO bar has three
contiguous blocks: **red Latency** (`on → Onset`, waiting rather than
sound), **green Body** (`Onset → off`) and **amber Release** (eligible `off → Quiet`).
These colors identify phases, not channels or landmarks; the measurements stay
**stereo-linked in every View**. Body is a display interval, not detected ADSR: an
earlier eligible Quiet caps it, rather than painting sound through to a later off.
A late Onset after off has no eligible Body or Release. Onset-to-Quiet sound
duration includes release and any internal gesture gaps.

Below AUDIO, each group has a blue MIDI bar from its first `on` to final matched
`off`, immediately above the individual-note strip. Bars are visible without
hovering or selecting. Only the group's first-on/final-off guides extend through
this timeline; individual-note guides remain in the plot and pitch strip. **Duration** is that gate's
elapsed time, not sound duration. An open gate says `off pending`; an unmatched off
does not acquire an invented attack or velocity.

Durations are rounded to **integer milliseconds for display only**; detector
arithmetic and batch statistics retain their precision. Text is black inside its
phase when it fits. Short latency/release sections move their values into a whole
summary inside green, for example **`L25 S557 R98 ms`**. `L` is Latency, `S` is total
**Audio Span**, and `R` is Release; the trailing `ms` applies to all three. Span
includes release and excludes latency: it is not the green section's duration.
These values are not a sum. For Body 459 ms and Release 98 ms, Span is 557 ms.

If even the summary cannot fit, the bar remains true-scale without text; hover
provides full values and click selects for status details. Labels never move after
the bar, wrap, shrink to an unreadable font or stretch its temporal geometry.
`—` means unavailable, not zero; `*` means provisional, not a confirmed endpoint.
Interrupted tails have no invented final duration. In overlapping observations,
the later group owns the overlap; no timestamp is displaced to make room.

Blocks use their actual timestamps. A 24 ms latency in a 20-second window can
occupy only a few pixels: it is never stretched to fit text. Continuation
chevrons identify clipped/open ends. A missing endpoint is not drawn as a real tick.

### Recognized does not mean isolated

A MIDI group can be a valid **Gesture** while its audio measurements are excluded.
The timing strip keeps its identity, note count and MIDI duration visible as
**Non-isolated**, rather than showing only empty audio values. Hover the group or
its AUDIO row for the exclusion reason; no unreliable timing is substituted.
MIDI-integrity failures remain **Excluded**, not mislabeled as non-isolated audio.
**Context missing** instead means a running time jump discarded the lead-in:
unknown evidence is not proof of a noisy input. Its audio metrics remain unavailable
and excluded from the batch; hover explains how to supply Repeat context.

Gesture separation uses a 50 ms rest with all MIDI gates closed. Audio admission
separately requires 50 ms continuously below the **Onset threshold** on **both raw
channels** before the first on. This fixed lead-in is not the configurable final
**Quiet confirmation**. Reaching the plotted Floor, or seeing one channel/RMS
below threshold, does not establish that lead-in: a short excursion in the other
channel restarts the counter. Changing Quiet confirmation cannot repair it.

### Audio views and units

- **Stereo:** linked Peak takes the louder channel's hop peak. Graphical linked
  RMS takes the mean of L/R power before the root; it is not a mono fold-down.
- **Overlay:** Left and Right Peak/RMS contours share one panel and scale.
- **Split:** Left above Right, with the same dBFS scale and time axis. Each panel
  has its own series keys and matching landmark keys.

Peak/RMS keys use the actual contour colors and line weights. Landmark keys join
the same legend row and wrap only when necessary; they reserve no extra plot
height. If a very small window cannot hold readable audio and MIDI panels, an
explicit resize hint appears instead of silently changing View.

The vertical axis is **dBFS amplitude**: `20 × log10(amplitude)`, with digital
full-scale amplitude 1 as 0 dBFS. The top border is 0 dBFS; **Floor** is the bottom
of the display, not a detector threshold. Values outside the display range are
clamped graphically; this is not true-peak metering.

The horizontal axis is **capture time**, advancing across Repeat wraps so history
fills and rolls. Pauses do not insert wall-clock silence; seeks and continuity
gaps break the trace. The beat grid uses historical project-time anchors. A
capture timestamp is therefore not necessarily the current project cursor time.

## Events, landmarks and interval names

**MIDI event names are lowercase `on` / `off`. Audio landmark names are Onset,
First peak, Max peak and Quiet.** They are different observations, not interchangeable
labels for attack, sustain or release settings.

| Name | Observation | Symbol |
|---|---|---|
| **on** | Received note-on; first group on in Gesture. | Blue up triangle, continuous guide. |
| **off** | Matched received note-off; final event leaving all group gates released in Gesture. Not pedal-up. | Blue down triangle, dashed guide. |
| **Onset** | First raw linked sample reaching the independent Onset threshold after on. | Filled audio-accent circle. |
| **First peak** | First qualifying crest/plateau of the dedicated 20 ms linked RMS measurement envelope. Not necessarily the largest peak. | Outline diamond. |
| **Max peak** | Largest raw linked absolute sample over the response observation; earliest equal maximum. | Filled diamond. |
| **Quiet** | Beginning of a continuously below-threshold interval that is subsequently confirmed. Not digital zero. | Square. |

Let `t_on`, `t_off`, `t_onset`, `t_first` and `t_quiet` be timestamps in seconds:

| Quantity | Formula, milliseconds | Interpretation |
|---|---|---|
| **MIDI Duration** | `1000 × (t_off − t_on)` | Gate duration; does not include audio release. |
| **Onset latency** | `1000 × (t_onset − t_on)` | Received on to the first audio threshold crossing. Primary readout. |
| **Release time** | `1000 × (t_quiet − t_off)` | Final matched off to eligible confirmed Quiet. Primary readout. |
| **Body** | `1000 × (t_body_end − t_onset)` | Display-only span ending at off or earlier eligible Quiet. Running endpoints are provisional. Not ADSR or a new batch metric. |
| **Rise time** | `1000 × (t_first − t_onset)` | Onset to the qualified First peak; not a raw-Max interval. |
| **Audio Span (Response span)** | `1000 × (t_quiet − t_onset)` | Whole detected response, including release and internal gesture gaps, excluding latency. `S` in the bars. |

The timing timeline shows Latency, Audio Span and Release together. Rise time and
Response span are secondary observations in First/Quiet landmark help. A running span, when inspected, ends at
captured now and is explicitly **provisional**, not at an invented final Quiet.

### Calculation and validity rules

Times are seconds on the shared capture clock, not necessarily the project cursor
after Repeat. All duration formulas multiply a non-negative eligible difference by
1000. Display uses `floor(value_ms + 0.5)`; only the final readout is rounded.
Thresholds, event timestamps and medians are not rounded before calculation.
Missing endpoints are unavailable before formatting, never coerced to zero.

- **Body end:** eligible `off`, capped at an earlier eligible Quiet. With off
  pending, it ends provisionally at captured now. Body is unavailable if Onset
  follows off. An interrupted unfinished body is observed, not a final duration.
- **Audio Span:** Onset to eligible confirmed Quiet. While the active response
  runs, `1000 × (captured_now − t_onset)` is provisional (`*`). An interruption
  without confirmed Quiet cannot turn its observed end into a final Span.
- **Release:** requires matched off, an observed eligible sound tail and Quiet
  at/after off. Quiet before off or Onset after off is unavailable, not negative
  or zero release. An active observed tail can be shown provisionally; it never
  enters the finalized batch until its endpoint is eligible.
- **MIDI Duration:** first received on to final matched off. Open/truncated gates
  have no invented final duration. In Gesture mode, member gates are not summed.
- **Rise:** Onset to qualified First peak; no qualifying crest means unavailable.

For linear samples `L[i]`, `R[i]`, hop size `H = 32` and sample rate `fs`:

| Quantity | Calculation |
|---|---|
| Left/right hop Peak | `max(abs(channel[i]))` over the 32-sample hop. |
| Left/right hop RMS | `sqrt(sum(channel[i]^2) / H)`. |
| Linked displayed Peak | `max(left_hop_peak, right_hop_peak)`. |
| Linked displayed RMS | `sqrt((left_hop_rms^2 + right_hop_rms^2) / 2)`, not mono fold-down. |
| Graphical RMS smoothing | Arithmetic mean of the last `N` hop RMS amplitudes; `N = max(1, floor(ms × fs / 32000 + 0.5))`. Short startup windows use their actual count; gaps reset it. |
| dBFS amplitude | `20 × log10(amplitude)`; zero uses the finite -180 dBFS readout floor. |
| Raw onset/Quiet detector input | `max(abs(L[i]), abs(R[i]))`, independently of graphical RMS. |
| Threshold amplitude | `10^(threshold_dBFS / 20)`. |
| First-peak detector envelope | `max(sqrt(mean(L^2)), sqrt(mean(R^2)))` over `ceil(0.020 × fs)` trailing samples, evaluated every 32 samples. |
| Response Max peak | Maximum raw linked sample over the observed response; earliest equal maximum. It is final only for a completed eligible response. |
| Window max | Maximum displayed hop Peak in visible owned history, not a maximum since startup or the selected response's Max peak. |
| Peak now / RMS now | The latest accepted hop's linked Peak/RMS; graphical RMS smoothing is not applied to the RMS-now readout. |
| L/R difference | Latest-hop Left Peak dBFS minus Right Peak dBFS; not average balance or phase. |

Quiet is the **start** of a continuous sub-threshold run confirmed after
`max(1, ceil(Quiet_confirmation_ms × fs / 1000))` samples. Confirmation delay is
not added to release. Baseline admission separately requires
`ceil(50 × fs / 1000)` continuously quiet samples below Onset threshold on both raw
channels, and MIDI grouping uses a separate 50 ms all-gates-released rest.
The First-peak rise/drop/plateau qualifications are specified in Detector profile.

For each batch metric independently, sort its `n` finalized eligible values
`v[0] … v[n−1]` at full precision. For odd `n`, median is `v[floor(n/2)]`; for even
`n`, it is `(v[n/2−1] + v[n/2]) / 2`. Round that result only for display. No eligible
values means unavailable. Baseline-unverified, non-isolated, missing-context and
MIDI-integrity observations are excluded; provisional values never enter medians.
A clean interrupted response may retain individually finalized onset/rise metrics,
not an unconfirmed release or growing span.

### Worked timing example

Suppose the received/detected timestamps are:

```text
Capture time →      1.000   1.024    1.100       1.300    1.500       1.900   1.950 s
MIDI                on ───────────────────────────────── off
Audio                       Onset ─ First peak ─ Max peak ───────── Quiet
Confirmation                                                           +50 ms →
```

Then MIDI Duration is **500 ms**, Onset latency **24 ms**, Rise time **76 ms**,
Release time **400 ms**, and Response span **876 ms**. With 50 ms confirmation,
Quiet becomes known at 1.950 s, but its timestamp stays **1.900 s**. The confirmation
delay is not added to Release time.

This is one possible ordering, not a universal ADSR diagram. off can occur before
either peak; a later note can produce Max peak after First peak. If Quiet occurs
before off, or Onset begins only after off, there is **no eligible Release time**.
It is unavailable, not a zero-duration or negative release. Do not interpret
`Max peak → off` as a separate Decay time: it can include sustain or other notes.

### Marker height is not measured peak amplitude

**First/Max diamonds identify the measured time on the visible Peak contour.**
Their height is projected onto the rendered contour; it is not substituted back
into the detector's stored amplitude.

- First remains a **20 ms RMS-envelope** measurement. Its measured amplitude can
  be lower than the raw Peak contour at that instant.
- Max remains a **raw linked sample** measurement. In Split, both panels share its
  linked timestamp, but each diamond follows that channel's drawn Peak contour.
  The weaker channel's instantaneous sample need not be its hop peak.
- The contour aggregates 32-sample hops into display columns and connects visible
  columns. Projection follows that actual displayed line, not a claim of
  sample-resolution rendering.
- In RMS-only view, Peak diamonds are hidden; an invisible Peak curve is not
  invented. A broken/missing contour segment does not get a fabricated marker.

Onset's circle retains the raw threshold-crossing sample amplitude; Quiet's square
uses the Quiet threshold. They are references, not raw-Peak maxima. Optional landmark
tooltips distinguish measured amplitude/time from graphical projection. Truly coincident First/Max timestamps share a combined legend key;
merely falling in the same pixel column does not merge their meaning.

## Detector profile and settings

```mermaid
flowchart LR
    MIDI["MIDI on/off"] --> GATES["Note/Gesture gate references"]
    GATES --> RESULTS["Closed metrics + batch medians"]
    LR["Stereo samples L/R"] --> RAW["Raw linked amplitude"]
    LR --> RMS["Dedicated 20 ms linked RMS"]
    RAW --> OQ["Onset + confirmed Quiet"]
    RAW --> MAX["Raw Max peak"]
    RMS --> FIRST["First crest/plateau"]
    OQ --> RESULTS
    MAX --> RESULTS
    FIRST --> RESULTS
    LR --> DISPLAY["32-sample Peak/RMS history"]
    RESULTS --> VIEW["Plot + timing strip + status"]
    DISPLAY --> VIEW
```

MIDI and stereo audio are observed concurrently. Display history and measurement
branches have different roles; changing graphical RMS smoothing does not change
the dedicated First detector. The diagram is a conceptual signal-flow description,
not a promise about host callback scheduling or PDC accuracy.

| Setting | Default | Definition |
|---|---|---|
| **Onset threshold** | −60 dBFS | Raw `max(abs(L), abs(R))` must reach this level. |
| **Quiet threshold** | −60 dBFS | Raw linked audio must remain strictly below this level. −72 dBFS is an additional menu option. |
| **Quiet confirmation** | 50 ms | Required continuous below-threshold time. Quiet is dated at its beginning. |
| **First peak search window** | 500 ms after Onset | Bounds qualification of First peak, not the full-response Max search. |

At −60 dBFS the linear amplitude threshold is 0.001; at −72 dBFS it is approximately
0.000251. These are amplitude thresholds, not noise-floor measurements. A lower
Quiet threshold can lengthen an observation or prevent confirmation in residual
noise; it is not automatically a more accurate perceptual silence criterion.

**Baseline isolation** requires no held MIDI gates and a fixed 50 ms continuously
below Onset threshold. It is independent of Quiet threshold/confirmation. At startup
there may be insufficient observed lead-in: the trial remains inspectable but is
labeled **Baseline unverified** and excluded from batch statistics.

**First peak** uses `sqrt(max(mean(L²), mean(R²)))` over a trailing 20 ms window,
evaluated every 32 samples. A qualifying crest rises at least 3 dB from its
onset-envelope reference, then falls 3 dB for 10 ms. Alternatively a plateau within
0.5 dB for 100 ms qualifies. The candidate timestamp is stored, not its later
confirmation time; smoothing delay is not silently compensated. No qualifying
First means unavailable, never a substituted raw Max.

**Max peak** uses raw linked samples over `[Onset, Quiet)` for a completed response,
including later notes and post-off sound. While running it is provisional; on
interruption it is observed/incomplete. Samples used to confirm candidate Quiet
cannot extend the finalized maximum beyond Quiet.

If audio crosses Onset threshold but never leaves the quiet classification, no
Quiet, span or release endpoint is invented. Quiet below Display Floor appears in
the legend as **below Floor**, not as a false Floor-level landmark.

## Note, Gesture and batch statistics

**Note** requires an isolated gate and baseline. Overlapping gates or lost MIDI
analysis events make per-note attribution unsafe and exclude affected observations.

**Gesture** uses first on and final matched off leaving all group gates released.
It can include overlapping notes and internal audio gaps. A subsequent on after a
fixed **50 ms with no keys held** starts a new group even if the previous audio tail
continues. This MIDI-rest boundary is independent of Quiet confirmation; cutting a
response there does not invent a final Quiet or Max peak.

Onset/latest-note waits are bounded to 5 seconds, and post-off observation to
30 seconds. Stop, manual Freeze, seeks or broken continuity interrupt unfinished
responses. These bounds produce partial observations, not fabricated endpoints.

**Batch median** means the middle eligible value, or the mean of the two middle
values for an even count. It is not the arithmetic mean of all trials. Each metric
has its own eligibility and count `n`: valid onset does not imply valid release.

Only finalized valid metrics from closed responses enter the batch. A clean
interruption may retain confirmed onset/rise, but not a growing span or unconfirmed
release. Baseline-unverified and contaminated responses are excluded. No eligible
values means `—`, not zero. Running observations do not enter medians. The bounded
batch holds 512 trials; further skipped/lost events have explicit diagnostics.

Changing measurement thresholds, search/confirmation settings or Note/Gesture
starts a new batch without clearing audio/MIDI plot history. Never mix different
measurement settings or units in a comparison. This replaces 0.1.8's bounded Early
peak/live-duration batch behavior: First and Max now have distinct meanings.

**Existing presets need a settings review.** Parameter slots are preserved, but
semantics changed: the former peak-window slot now bounds First qualification,
while Max follows the whole response. Quiet threshold no longer controls Onset or
baseline isolation. The appended independent Onset threshold defaults to −60 dBFS;
check it explicitly if an older preset used a custom shared threshold.

### Status and audio readouts

The single footer prioritizes diagnostics/context, then batch medians, then optional
audio fields. Narrow windows omit whole lower-priority fields, never partial numbers
or unreadably small fonts. Interval help retains the median and eligible count.

| Readout/state | Meaning |
|---|---|
| **Peak now** | Linked raw Peak of the latest accepted 32-sample capture hop. |
| **RMS now** | Linked RMS of that hop, not the dedicated 20 ms First envelope. |
| **Window max** | Maximum displayed Peak in the visible window, not the selected response's Max peak. |
| **Waiting** | A required endpoint has not yet been observed. |
| **Unavailable / —** | No eligible value; never an implicit zero. |
| **Interrupted / Partial** | Observation ended before all endpoints were finalized. |
| **Excluded** | Unsafe attribution or integrity; does not contribute batch values. |
| **Context missing** | A time jump discarded the pre-on lead-in. Not proof of non-isolated audio; no eligible audio metrics. |
| **No MIDI captured** | No received note records in this capture. Audio-only is not inherently a fault. |
| **No MIDI in view** | Note records exist but lie outside the displayed window. |
| **Updating** | A joint snapshot was rejected; stale timing values are not drawn. |
| **Capture incomplete / Repeat range too short** | Current acquisition-risk warning, also while a group is selected. |

Zero amplitude uses a finite log floor of −180 dBFS in audio readouts. That number
is not a measured noise floor or the Quiet threshold.

## Hover, stable selection, manual Freeze and settings

**All group bars are permanent.** Hover temporarily highlights a group or MIDI
member; optional tooltips expand its values, validity and batch medians. Hovering
another group does not change a persistent selection or its status details.

**Click selects; it no longer holds the snapshot.** The selected group keeps its
blue fill and supplies identity, state and full duration readouts to the status
bar. Those replace optional Peak now/RMS now/Window max fields; capture context
remains visible. Narrow status bars keep identity/state and retain full values in
the tooltip. Click empty plot/timeline/pitch background or press **Esc** to clear
selection and restore general batch/readouts. No response-details popup is opened.

Capture, measurements and frame publication continue during selection; running
values can become finalized normally. **Freeze** is the explicit control that
stops acquisition, while passthrough continues. Selection/deselection never changes
manual Freeze or transport. Non-isolated and context-missing groups can be selected
and highlighted without granting them eligible audio metrics.

Clear, rate/map changes or measurement resets clear selection. A group leaving
visible/retained history clears it rather than silently selecting a different group.
Recompilation discards capture; do not reload an observation you intend to keep.
Right-click **Measurement settings** works without notes or with timing disabled.
Closing settings preserves selection; changing measurement settings starts a new
batch and invalidates it. Hover tooltips remain optional and off by default.

## Display controls and MIDI appearance

| Control | Meaning |
|---|---|
| **Window** | 1, 2, 5, 10, 20, 30 or 60 seconds of visible history; changing it preserves capture. |
| **Detect** | Peak, RMS or both; affects drawing, not the measurement profile. |
| **Floor** | Lower visible dBFS bound, independent of Onset/Quiet thresholds. |
| **RMS** | Graphical hop/30/100/300 ms smoothing, independent of the 20 ms First envelope. |
| **View** | Stereo, Overlay or Split. |
| **Grid** | Full, Levels or Off; labels and MIDI guides remain independent. |
| **Freeze** | Stop acquiring new capture points, without changing passthrough. |
| **Clear** | Discard audio/MIDI history, even when frozen. |

Graphical Peak stores the largest absolute sample in each 32-sample hop. Hop RMS
is the root of mean sample power. Graphical smoothing averages retained hop RMS
amplitudes; it is not the dedicated First detector. Opposite-polarity L/R samples
do not cancel to silence in the linked readings. Equal envelopes do not prove
phase identity. Fills extend under the contour toward Floor, not between channels.

MIDI display offers **Timing**, **Velocity gate**, and **Velocity strip preview**.
Velocity has an independent 0..127 scale: it is not dBFS or predicted instrument
loudness. Plateaus retain received note-on velocity until matched off; chords do
not sum velocities. Inside the audio plot they use only lines and triangle heads,
without pitch/velocity text. The lower MIDI strip labels notes as `E4 (69)`;
unmatched offs have unknown attack velocity, shown as `E4 (—)`. Dense/colliding
labels may be omitted rather than overlap, with hover still available.

Pitch names use MIDI 60 = C4 independently of REAPER's octave-display preference.
Guides can be Off, Plot only or Linked to MIDI. When velocity is visible, 0 and 127
have labels without outward ticks. Open/clipped events do not acquire false heads.

## Colors

User colors live outside installed sources at
`<resource>/Data/bloomscope/colors.txt`:

```ini
midi = #80C8FF
left = #8CD9B2
right = #F2C261
landmarks = #C4A7FF
```

The shipped audio-landmark accent is violet; a custom accent, including coral,
changes its symbols, timing segments and values without changing L/R or MIDI colors.
Each audio side's RMS/fill tones derive from its contour color. Selected-response
fill instead uses the MIDI accent (`#80C8FF` by default), keeping the same opacity
and fade toward Floor. Changing `landmarks` no longer changes selection fill.

| Tone | Derived as | Use |
|---|---|---|
| peak | the value you write | Audio contour |
| rms, filled views | 50% toward white | Stereo/Split RMS |
| rms, Overlay | × 0.70 | Overlay RMS |
| fill | × 0.42 | Audio area toward Floor |

This shared file is **not shipped or overwritten by ReaPack**, and is **not saved in
a project/preset**. Use UTF-8 text and six-digit hex colors. Spaces, tabs and CRLF
are accepted; unknown keys and whole-line comments are ignored. **inline comments**
after a value are not accepted. Invalid values restore only that binding's default.

Right-click **Reload colors** to apply changes: **no recompile, history reset** or
MIDI/audio edit is needed. File I/O is GUI-only. Missing keys retain defaults.

## Optional actions and limitations

`bloomscope_track_context.lua` supplies only the selected track's name, not patch
or articulation metadata. `bloomscope_loop_companion.lua` supplies Repeat-boundary
context for one normal track with one top-level BloomScope. Start these actions
explicitly and restart them after recompilation; they are not startup hooks and
do not change audio-device settings. Contract: [docs/loop-companion.md](docs/loop-companion.md).

**For reliable measurements across Repeat, run the Repeat sync helper.** Select
exactly one normal track containing one BloomScope, then run
`bloomscope_loop_companion.lua` from the Main Action List. Re-running that action
stops it; restart it explicitly after a recompile. No startup hook is installed.

A loop wrap keeps note pairing, but standalone JSFX cannot recover MIDI never
received or establish the boundary of an unknown wrap. A host time jump can
interrupt an already-started trial or discard a genuinely quiet lead-in. Without
valid context, **Context missing** distinguishes that lost evidence from a proven
non-isolated response. The helper supplies the boundary and reconciles the next
host anchor, preserving the measurement and its lead-in. It does not repair earlier
history: capture the passage again after starting it. A backward seek alone is
never treated as a verified Repeat, and no eligibility is inferred from a missing
baseline. Helper warnings identify known capture risks; their absence does not
certify timing accuracy.

Capture runs while **playing**, not stopped, paused or recording; use project
playrate 1. BloomScope is not a stopped-transport live-input meter, LUFS/true-peak
meter, waveform oscilloscope, voice separator or persistent measurement archive.
If memory cannot hold the full selected window, shorter retained history is stated.
Rate changes, recompilation and explicit resets can discard history.

A patch's attack is not necessarily host-declared latency. If you choose a track
offset independently, repeat isolated measurements with the same articulation,
velocity, CC and mic conditions and measure the residual again. Threshold crossing
is not automatically perceived beat alignment. BloomScope neither recommends nor
applies an automatic correction.

See [tests](../tests/bloomscope/README.md) for actual-source native probes versus
source/model checks. Native synthetic tests do not certify concurrent host callback
ordering, PDC/perceptual accuracy, broad performance, dense/narrow visual acceptance,
all instruments or cross-platform operation.

## Feedback and support

- Bugs: https://github.com/solyarisoftware/reaper/issues
- Ideas: https://github.com/solyarisoftware/reaper/discussions/categories/ideas
- Repository: https://github.com/solyarisoftware/reaper
- Donations: https://www.paypal.com/donate/?hosted_button_id=AEV3EVJEUFM32

Start reports with **BloomScope -** and include version, REAPER/OS, routing,
reproduction and expected/actual behavior. Issues and Discussions are the roadmap.
Stars/donations are voluntary and buy no priority or support. MIT licensed;
see [../LICENSE](../LICENSE).
