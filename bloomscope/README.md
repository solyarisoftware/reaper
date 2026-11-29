# BloomScope

*See how your instrument's sound unfolds in relation to MIDI notes.*

> [!WARNING]
> **ALPHA** — a preliminary version, so **expect bugs**: try it on a project you can
> throw away before you trust it on one you cannot. Parameters, file layout and
> saved-project compatibility may change without a migration path. The limitations
> below are part of the description, not small print.
> Maturity levels: [CONTRIBUTING.md](../CONTRIBUTING.md#maturity-levels).

**If it is useful to you**, a ⭐ on the
[repository](https://github.com/solyarisoftware/reaper) is the cheapest way to say so,
and the only signal GitHub shows to whoever is looking for a tool like this one.
[Donations](https://www.paypal.com/donate/?hosted_button_id=AEV3EVJEUFM32) are welcome
as well, and fund the investigation and testing behind the measurements it reports; they
are voluntary, they buy no priority and no support, and they are never required to report
a bug.

**Bug reports and ideas are welcome — and a well-argued one is welcome twice.** An
issue with the whole story (version, REAPER and OS, routing, what you expected, what
happened, how to reproduce it) can be acted on; a sentence cannot. For feature
requests, or to argue about how something *should* work, open or join a
[discussion](https://github.com/solyarisoftware/reaper/discussions).

BloomScope is a JSFX for REAPER that draws the **envelope** of a sound, not its
waveform. A DAW shows the signal swinging positive and negative, cycle after cycle; that
is the right picture for editing audio and the wrong one for asking how a sampled
instrument's level develops. A string section holding a whole note, a legato oboe, a
staccato chord: what you want to see is where the level rises, where it holds, where it
falls. BloomScope plots Peak and RMS in dBFS over capture time, for any audio at its
point in the FX chain — one instrument, a sample library, or a whole ensemble already
summed onto a track.

MIDI note-on and note-off events can sit on that same timeline, and then the picture
becomes a measurement: the distance from a note-on to the instant the audio actually
leaves the instrument is the **attack latency** of that patch — the number that decides
whether a staccato speaks on the beat or just after it. It has to be measured per
instrument and per articulation; BloomScope reports audio onset, early peak, response
span and final tail, with batch medians over the trials it has collected, and
[Turning a median into a negative delay](#turning-a-median-into-a-negative-delay) takes
the last step, back into the project.

First measurements were taken with an oboe patch — **TIDES** (Orchestral Tools), legato
and sustain. MIDI is optional: without it, BloomScope is the envelope view alone. What it
reports is the observed delay at its own point in the chain, not host PDC; it applies no
compensation itself.

## Demo

![Stereo Split, one three-note gesture](images/bloomscope-split.png)

**Stereo Split.** Two panels on one time axis, 10 s window, Full grid. One
three-note gesture with its `O`/`P`/`Q` landmarks in both panels, the selected
response shaded from the curve towards the floor, and the **MIDI→audio** row
carrying the four values with their batch medians.

![Stereo Overlay, both channels on one axis](images/bloomscope-overlay.png)

**Stereo Overlay.** The same capture with both channels on one axis: the fill is
the selected response, behind both contours, never between them.

![Two gestures in Overlay](images/bloomscope-overlay-2.png)

**Two gestures, and the batch readout.** With nothing selected the row is the
statistics readout — `Batch · 3 gestures`, then each median with the number of
measurements behind it — and the medians include any response still sounding.

The stills come from the ALPHA review that also produced the video: since then the
Overlay keys are spelled out and Detect cycles on click, so the top-left corner and
the control bar read differently from the current build. The plot, the landmarks, the
fill and the rows are unchanged.

### Video (obsolete)

> [!NOTE]
> The 44-second oboe example was recorded during the **0.1.7** review: the control
> bar, the Overlay legend and the O/P/Q badges have changed since. It is kept for the
> flow it shows — Stereo → Overlay → Split → Freeze, with the velocity strip — which
> has not changed, and it does not demonstrate the right-click menu or hover.

https://github.com/user-attachments/assets/a1ee4809-6cb5-4ba5-9134-2c92cc615f16

The plot and the soundtrack use the same rendered instrument output; the original
MIDI supplies timing references.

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
`bloomscope_loop_companion.lua` and `bloomscope_track_context.lua` actions in the
Main Action List. Installing does not start either action. No MCP server, external Python runtime or startup hook is required.

For manual installation, copy `bloomscope.jsfx` and all `bloomscope_*.jsfx-inc`
files into `Effects/bloomscope/` inside your REAPER resource directory. If desired,
copy the optional Lua actions into `Scripts/bloomscope/` and load them with
*Actions → Show action list → New action → Load ReaScript…* in the Main section.

Use REAPER 7.86 or newer for this alpha. Windows 11 / REAPER 7.86 is the tested
setup; macOS/Linux execution has not been verified.

## Placement and MIDI delivery

Place BloomScope **after the instrument**. Any effects between the instrument and
BloomScope also affect the measured signal. The reading is taken at the analyzer's
FX-chain position, **before the track fader**, not necessarily at the final track output.

```text
  ┌─────────────┐         ┌─────────────────────────────┐
  │  MIDI item  │ MIDI    │  VSTi · sampled instrument  │
  └─────────────┘         └─────────────────────────────┘
                                         │
                                         │  audio out of the instrument
                                         ▼
                          ┌─────────────────────────────┐
                          │  BloomScope                 │
                          │  envelope + received notes  │
                          └─────────────────────────────┘
                                         │
                                         ▼
                      track fader ─► track output ─► master
```

The source need not be an instrument: a folder or bus that already sums an orchestra, a
recorded take, a microphone through the input FX, the master mix. Whatever reaches that
point in the chain is what gets measured; only the note references require MIDI.

The MIDI strip shows only note events actually received by BloomScope. Some
instruments consume MIDI or replace their MIDI output with an empty stream. If
audio arrives but notes do not, check the instrument's MIDI-output setting; in
REAPER, disabling the instrument's MIDI output can allow its input events to pass
to downstream FX. This is instrument-dependent, not a universal requirement.
No notes means the strip disappears and the space returns to the audio plot.

## Controls and readings

| Control | Meaning |
|---|---|
| Window | Visible history in seconds: 1, 2, 5, 10, 20, 30 or 60. Changing it preserves capture. When the ring holds less than the chosen window, the status line says `holding N s`: nothing was erased, the history is simply shorter than the window. The horizontal axis is **capture time**, which starts at the project position and then only moves forward: with Repeat it keeps growing across the wrap, so the window fills and rolls instead of emptying at every loop. |
| Detect | Peak, RMS or both. Peak is the largest absolute sample per 32-sample hop; RMS is the square root of mean sample power. |
| Floor | Bottom of the dBFS scale; 0 dBFS is at the top. Values below the floor are clamped. |
| RMS | Draw-time smoothing: one hop, 30, 100 or 300 ms; Peak is not smoothed. |
| View | Linked Stereo, Stereo Overlay or Stereo Split, using the same stored data. |
| Grid | Full, Levels or Off; axis labels and MIDI guide settings remain independent. |
| Freeze | Hold captured audio/MIDI history; audio and MIDI keep passing. |
| Clear | Discard history, including a frozen window. |

Linked Stereo uses the louder channel for Peak and mean L/R power for RMS. It is
not a waveform sum or mono fold-down. Overlay draws the two channels on one axis — labelled `Left Peak`, `Left RMS`, `Right Peak`, `Right RMS` in a small legend with a line in each series' own colour and weight, folded to two rows when the panel is narrow — without a
routine fill; timing selection can add the response highlight described below.
Split draws aligned Left/Right panels. A Peak fill extends to the floor: it is not
a third measurement or a difference band. Equal envelopes do not prove phase identity.

Hidden parameters remain available under REAPER's **Param** menu, including reset
on play and MIDI guides. Right-click the plot/strip for the plugin's own context
menu, rendered through REAPER's native popup-menu API:

| Group | Actions |
|---|---|
| MIDI display | Timing, Velocity gate, Velocity strip (preview). |
| MIDI guides | Off, Plot only, Linked to MIDI. |
| MIDI→audio timing | Show timing row; Calibration unit → Note or Phrase / Gesture; Reset calibration. |
| Calibration threshold | -60, -54, -48, -42, -36, -30 dBFS; changing it starts a new batch. |
| Colors | Reload colors from the shared user file. |
| Tooltips | Off (default), On. |

Window, Floor and RMS open a list; **Detect**, **View** and **Grid** cycle through their
values on a single click and carry no caret.

The menu has no affordance of its own on the plot, so the **control bar says it**. Every
cell is packed from the left — WINDOW … GRID, then FREEZE and CLEAR — and the sentence
`more options: right-click on the plot area` follows the last one, in the bar's own grey.
Nothing moves to make room for it: where the sentence would not fit whole, it is simply
not drawn.

These are additional settings, not duplicates of the control-bar buttons.
**Clear** discards plot history; **Reset calibration** starts a new measurement
batch. They are intentionally separate actions. Menu display/guide changes and
Reload colors preserve history; changing Calibration unit starts a new batch.

**Hover help is off by default.** With **Tooltips → On**, hovering a control, a
note, a response, a timing field or a status field for 0.45 s draws its definition.
With Tooltips off, hovering still highlights the element and still selects the
hovered response — the highlight is an affordance, the tooltip is the explanation.
The definitions in this README describe what the tooltip says, not something drawn
unconditionally. The setting is a hidden parameter (`Hover tooltips`), so it is
saved per instance with the project or the preset.

All MIDI bars, pitch labels, guides and heads use a dedicated
light-blue colour, independent of channel. Note-on heads point up; note-off heads
point down. Note-on guides are continuous and note-off guides are dashed, with
lower opacity than heads.
The bottom legends identify the vertical scales: **dB** on the left (dBFS),
**Vel** on the right when velocity gates are visible. Hover either vertical axis,
a control, a note bar or a visible status field for help after a short dwell.
The first status row starts with **Audio amplitude**; the optional second row
starts with **MIDI→audio**. Both explicitly use the same normal 16-pixel font.
Timing labels are neutral; timing values and their batch medians use the MIDI
colour. These are MIDI-to-audio measurements, not MIDI-only velocity values.
Narrow windows omit
whole audio fields rather than shrink text or truncate a numeric value.
Status `now` is the newest captured hop's Peak; `rms` is that hop's RMS before
plot smoothing; `hold` is the maximum Peak in the visible window. All levels are
dBFS. Freeze holds these captured readings. `L-R` is the latest L Peak minus R
Peak, not a window-average balance or phase measurement. Narrow windows omit
optional fields rather than overlap them.

Pitch labels use MIDI 60 = C4, independently of REAPER's octave-display preference.
Velocity is received event data, not a dBFS prediction.

## Optional velocity gate

Right-click the plot or MIDI strip and choose **MIDI display → Velocity gate**.
**MIDI display → Timing** restores the original event guides; Timing is the default for existing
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

### Velocity strip preview

Choose **MIDI display → Velocity strip (preview)** in the plot/strip context menu
to try note-on/off heads and pitch labels on each velocity plateau. The existing
strip below the plot remains for comparison. **MIDI display → Velocity gate**
restores the plain plateau; **MIDI display → Timing** restores the original time
guides. Existing display values and defaults are unchanged.

The plateau keeps its exact velocity height in every audio panel. Its heads use
exactly the lower strip's glyph, opacity and row-bounded size, computed once per
frame; dense rows reduce or omit both sets together. Vertical guides and arrow
vertices share the same raster column; event timestamps remain unchanged.
Heads and labels are inset
at panel edges to stay visible, including velocity 127. Labels
use the strip's 16-pixel pitch font; short bars or nearby/colliding velocities
omit labels rather than shrink them. Note details remain available by hovering
the original lower strip. Clipped starts, open gates and truncated capture do
not acquire invented note-on/off heads. Guide modes still control the overlay;
**Off** hides it without removing the lower strip.

This is a visual preview, not a second capture, pitch axis or per-note audio
envelope. All notes at the same velocity share the same height, even at different
pitches, so polyphonic overlap can still obscure glyphs. Visual/dense-layout
acceptance remains experimental.

## ALPHA MIDI-to-audio timing

Right-click the plot/strip and choose **MIDI→audio timing → Show timing row**. A second status
row, **MIDI→audio**, appears below the unchanged audio status row; there is no
permanent side panel. The plot keeps its full width and uses 26 pixels less
height. The row shows the response under your pointer, otherwise the latest
trial represented in the current view. **No click is required.** In Phrase /
Gesture mode, any constituent MIDI note selects the aggregate response on hover.
Moving down to the row retains the hovered response so its fields remain
available for inspection.

**All visible, eligible responses show their O/P/Q landmarks automatically:**
O = audio onset, P = early peak, Q = confirmed quiet / response end. O is not
zero; Q is not digital silence or note-off. Each landmark is a small dot on the
measurement point with a badge above it: the letter in dark on the MIDI colour,
outlined, so it stays readable when it falls over an audio trace. The badge moves
below the point when the panel has no room above it, and it never leaves the plot.
With **Tooltips → On**, hovering a landmark shows its value, timing
reference and definition; hovering a response also highlights its MIDI members.
A Q below the display Floor is drawn at the bottom edge without changing its
threshold or time. Historical loop trials cannot annotate a newer MIDI segment.
All three circles and O/P/Q labels use the MIDI colour.

The selected response also has a faint MIDI-coloured gradient **under the audio
profile**, from O to Q. [How a response is highlighted](#how-a-response-is-highlighted)
gives the exact rule: which response, when the fill appears, and how it is shaded.
The highlight represents the combined audio during the selected response, never a
separated voice or individual-note envelope.

### How a response is highlighted

Three separate decisions, in this order.

**1 — Which response.** Unless a trial is pinned, the highlight follows the pointer:
a hovered response wins, otherwise the newest visible one. Clicking a response pins
it; a pinned response is released when it leaves the visible window, when the plot is
clicked away from any response, or when its label in the timing row is clicked. That
selected trial is the subject of everything below.

**2 — Whether the fill appears.** All of these must hold:

- the timing row is on (**MIDI-to-audio timing**);
- both panels fit the window, Split included;
- the selected trial is visible in the window;
- an audio onset was measured for it;
- its response span is measured, **or** it is still running — a running response is
  never given a fabricated end;
- the interval overlaps the visible window.

A response excluded for want of a quiet baseline, or interrupted, has no fill, and
the row says why. A running response is filled up to the captured instant.

**3 — How it is painted.** One pixel column at a time, in the MIDI colour, over the
audio fill: alpha **0.28** at the curve, fading to almost nothing at the panel floor, and
the audio fill is shaded the same way, so the two differ only in the colour they start
from. Stereo and Split paint the interval per panel, over their own fill; Overlay adds a
single linked fill behind both contours and never between them. The fill is painted
before the contours, so the L/R lines stay on top. With an RMS-only detector the fill
runs under the smoothed RMS line instead of Peak.

The same colour also draws the O/P/Q badges and the dot on each measurement point, the
timing values and their medians in the row, and the MIDI bars of the hovered or pinned
response.

With nothing selected, the row is the **batch readout**: `Batch · 7 gestures` and the
four medians with the number of measurements that support each one, e.g.
`Onset +10.7 ms (7)`. Selecting a response switches the same row to
`value (median)` so the two can be compared. The medians exist whether or not a
response is selected; the selection only changes what is shown beside them.

Clicking a point, response or MIDI bar optionally pins that trial. The gesture
label says **Pinned**; click that label to follow the view again, or **click
anywhere on the empty plot** to release it. A pin is not a latch: when the
pinned response leaves the visible window it is released automatically, so the
fill and the row always have a subject in view. Pinned trials outside the window
remain identifiable in the row but do not add points to the new view.
Hover each timing field for its full definition and temporal reference.
Each valid timing value is followed by its eligible **batch median** in
parentheses, e.g. `Onset +6.8 (+10.8) ms`. Both numbers share the displayed unit.
The medians **include the response that is still sounding**, so they move while it
plays: a running trial contributes its elapsed duration, which grows until the
quiet confirmation ends it. Treat the live value as provisional and the value
after the response ends as the measured one.
Parentheses never mean arithmetic mean. Missing or pending current values keep
their explicit state; no zero or median is invented. Hover a timing field for
its median, valid/total count and min/max range; hover **MIDI→audio** for batch
status, skipped events and detection settings.

The row uses a fixed 16-pixel font: narrower windows first abbreviate labels,
then omit whole fields behind **+more**, never truncate a numeric pair. Excluded
trials show the reason rather than four N/A values; they do not hide other valid
trials.

There is no permanent **Details** button: the timing row uses the full available
width. **+more** appears only when whole timing fields do not fit; it opens a
temporary, opaque **Response** popup with all four values, medians and temporal
references, without resizing the plot. There is no separate statistics tab:
batch counts/ranges/settings remain in the status field tooltips and measurement
controls remain under Param. Close with **Close**, **Esc** or an
outside click. Short windows allow scrolling inside the popup; clicks and wheel
input cannot pass through to the controls behind it. The selected response stays
stable while the Response popup is open. Track-name context is available there and by
hovering **MIDI→audio**.

Calibration starts when the timing row is first enabled. Hiding it does not stop
collection or clear the batch. **Reset calibration** in the context menu starts
a new batch without clearing the audio plot. Window changes and plot Clear do
not reset the batch; rate, measurement-parameter or calibration-unit changes do. Reset/settings
requests are consumed on the audio thread; the timing row reports pending changes
if the host is not currently processing audio blocks. Stop, Freeze,
seeks and missing sample-time continuity interrupt unfinished responses rather
than invent complete results. No capture occurs while paused or recording.

### Turning a median into a negative delay

The number is worth more back in the project than in the plot. Two mechanisms are
involved and they are easy to confuse.

**PDC (plugin delay compensation)** is what REAPER does with plugins that *declare*
latency: it delays the other tracks by as much, so everything stays aligned. A sampled
instrument's attack is not declared latency — it is part of the recorded sound, not
something the plugin reports — so PDC never corrects it. That is why the envelope still
starts late after the note-on, on every track, in perfect sync.

**A negative delay** is the lever. REAPER ships the JSFX for it: **Time Adjustment
Delay**, whose own description reads *Time Adjustment Delay or Negative Delay*. Put it on
the instrument's track, set **Delay Amount (ms)** to the negative of the measured median,
and the track runs that much earlier: the MIDI stays on the grid and the attack lands on
the beat. The effect declares the shift to REAPER as plugin delay, so the rest of the
project stays aligned with it.

```text
                    ┌──────────────────────────────────────────┐
                    │  MIDI item ─► VSTi · sampled instrument  │
                    └──────────────────────────────────────────┘
                                          │
                                          │  the attack latency you measured
                                          ▼
                             ┌─────────────────────────┐
                             │  Time Adjustment Delay  │
                             │  Delay Amount = -N ms   │
                             └─────────────────────────┘
                                          │
                                          │  the negative of the median
                                          ▼
                                  ┌──────────────┐
                                  │  BloomScope  │
                                  └──────────────┘
                                          │
                                          │  what is left: the residual
                                          ▼
```

A recipe that keeps the measurement honest:

1. One articulation at a time, keys released, quiet before each trial, and a few dozen
   trials rather than three.
2. Read the **median**, not an average: onsets are skewed by the occasional mistimed
   note. BloomScope shows the valid count and the min/max range beside it; a wide range
   means the patch does not have one delay to correct.
3. Apply the negative of that median, then measure again **with the correction in
   place**. The residual should sit near zero. If it does not, the patch varies with
   velocity or with the microphone mix, and no single value will fix it.
4. One instance per instrument and articulation: the number belongs to the patch, not to
   the library.

The measured value includes everything upstream of BloomScope, so place it immediately
after the instrument. It is not REAPER's recording input offset, which corrects a
different delay — the path in, not the instrument's attack.

Under REAPER **Param**, configure:

| Parameter | Initial value | Meaning |
|---|---|---|
| Calibration unit | Note | Isolated notes or aggregate Phrase / Gesture trials; also available in the plot context menu. Changing unit starts a new batch. |
| Calibration threshold | -60 dBFS | Absolute threshold, independent of display Floor. |
| Peak search window | 500 ms | Maximum observation window after note-on; a completed isolated response can end it earlier. |
| Quiet confirmation | 50 ms | Continuous sub-threshold audio required both before a valid note-on and to confirm quiet after onset. |

Measurements use raw stereo-linked absolute samples, not the plotted RMS
smoothing. They reference received MIDI at this FX position, not verified original
score delivery, host-reported PDC, perceived audibility or speaker latency.

### Note unit

- **Audio onset:** note-on to the first sample at/above threshold, following the quiet baseline.
- **Early peak:** note-on to the highest linked sample within the observation window; ties use the first sample.
- **Response span:** onset to the start of the first confirmed quiet interval.
- **Final tail:** received note-off to confirmed quiet, only if audio had begun, quiet was not yet confirmed at off, and that quiet interval begins at/after off. A single waveform zero crossing does not invalidate it.

A short response already quiet before note-off has no post-off-tail value, not
zero. A response beginning after note-off is explicitly labelled late. A return
above threshold after confirmed quiet, while the trial remains active, is ambiguous.
Duration/tail refer to the first confirmed quiet interval, not a guarantee that
no later echo or sound will occur. Overlapping MIDI gates or a
missing quiet baseline conservatively exclude the trial: there is no per-note
extraction from polyphonic audio. Some partial interrupted trials retain valid
onset or completed-window peak measurements; each statistic has its own eligibility.

### Phrase / Gesture unit

A group of notes is **one aggregate trial**, not a reconstructed single MIDI note.
The first note-on starts the trial after the same quiet baseline. Further note-ons
join the group until **all received MIDI gates are released and audio quiet has
been confirmed**. Short gaps or overlapping release/reverb can therefore merge
separate musical phrases; this is an explicit measurement unit, not automatic
legato recognition. Leave enough silence between intended groups.

- **Audio onset:** first group note-on to the aggregate audio onset.
- **Early peak:** first group note-on to the highest linked sample in the bounded
  initial search window. Later notes can contribute; this is not the full-phrase
  peak or an isolated first-note peak.
- **Response span:** aggregate onset to the final confirmed quiet start; any internal
  quiet intervals are included in the span, not added as active-sound duration.
- **Final tail:** last matched note-off, when every group gate is released, to
  the final quiet start, subject to the same tail eligibility rules as Note mode.

Response span and final tail show **Waiting...** until the group completes. A new note-on
before completion invalidates any provisional final note-off/quiet landmark.
If a new note arrives during quiet, the trial waits for audio to return rather
than prematurely finishing against the previous episode. This wait is bounded
at 5 seconds; missing responses produce partial trials, not invented tails.
Matched note-offs are counted per pitch/channel. Sustain pedals are not decoded:
final off is the last MIDI key release, **not** pedal-up. Audio is always the
combined signal at the effect, potentially including reverb or other sources.
This mode measures **phrase-start alignment, not internal legato transitions**.
An isolated note naturally forms a one-note gesture. Note and gesture statistics
are never mixed; changing unit resets the batch.

In **Gesture** mode a gesture ends at the first **rest in the MIDI**: a new note-on that
finds no key held and at least **Quiet confirmation** of silence since the last release closes
the running gesture and starts a new one, even when the audio never falls below the calibration
threshold. Onset and early peak of that gesture are measured; span and tail are not, because
they need a confirmed quiet end. Without this rule a long release tail merged every following
note into one trial.

The **Calibration threshold** is also in the right-click menu (`-60 … -30 dBFS`), because it is
the setting that decides whether a release tail counts as silence. Changing it starts a new batch.

A note that arrives when the capture does not yet hold enough history to have observed
the required quiet lead-in — the first hops after play starts or after Clear — is accepted
as isolated: missing evidence is not evidence of sound. Past those hops the configured
**Quiet confirmation** must really be present, measured below the **Calibration threshold**.
On a sustaining instrument the release tail often stays above that threshold, so the quiet
is never confirmed and every note is excluded as "No confirmed quiet": raise the threshold
above the tail, or use Gesture mode.

The batch keeps up to 512 trials, with per-metric **median, min/max range and valid
count** across all collected trials, not only visible notes. Once full, further
trials are counted as skipped until Reset. A block MIDI-queue overflow or invalid
out-of-block/out-of-order event offsets make subsequent isolation classification
unsafe and exclude new trials until Reset;
output MIDI still passes unchanged. Reset between trials with keys released and
quiet audio. Assume one patch/articulation and
comparable conditions per batch. No automatic timing correction is performed.
Onset search is bounded to 5 seconds; post-off observation to 30 seconds. A value
shown to 0.1 ms does not establish that level of host-timing accuracy.

### Track-name context

Select exactly one normal track with one BloomScope and run the included
`bloomscope_track_context.lua` Main action. It supplies **only the track name**;
patch and articulation are not inferred. Renaming the track updates the label.
Without the action, track context says the name is unavailable; measurements
still work. Restart the action after recompiling the effect. No startup hook or
MCP connection is required. Its shared-memory region is separate from loop slots
and native probe results, though it uses the same namespace.

This is an ALPHA prototype: dense layout, performance, host/PDC timing-reference
validation and broad instrument coverage remain open. See the test README.

## Colour configuration

MIDI bars, pitch labels, heads, timing guides, velocity gates and **Vel** ticks/labels
share one colour, initially light blue (`#80C8FF`). The two audio sides have their own:
**left green-aqua `#8CD9B2`, right amber `#F2C261`**, drawn as the peak contour, the rms
contour and the shaded area in Stereo, Split and Overlay. The vertical axis line retains
the neutral plot-border colour; 0 and 127 have labels without outward ticks. General
diagnostics retain their warning/readout colours. On/off
shapes, dashed note-off lines and guide opacity still distinguish their roles.

One hex per side is enough. The peak contour is the colour you write; the other tones are
derived from it, so a side can never end up as two colours that disagree with each other.

| Tone | Derived as | Where it is drawn |
|---|---|---|
| peak | the value you write | every contour |
| rms, filled views | 50% of the way to white | Stereo, Split |
| rms, Overlay | × 0.70 | Overlay, so the two rms lines stay distinguishable |
| fill | × 0.42 | the area under the peak, shaded towards the floor |

The fill is not a solid block: it starts at the curve and fades towards the panel
floor. A selected MIDI response is shaded the same way, in the MIDI colour, and
replaces the audio fill only inside its interval.

To customize:

1. Open REAPER's resource directory from the **Options** menu.
2. Create the `Data/bloomscope/` folder if it does not exist.
3. Create or edit `colors.txt` there as a plain UTF-8 text file:

```ini
# BloomScope user colors
midi  = #80C8FF
left  = #8CD9B2
right = #F2C261
```

The full location is `<resource>/Data/bloomscope/colors.txt`. Any subset of the three
keys may be present: an absent key keeps its default, and the derived tones follow the
contour colour. For example, change `right = #F2C261` to `right = #D55E00` for a
vermillion right side.

Use six hexadecimal digits after `#`; spaces, tabs and CRLF are accepted, unknown
keys and whole-line comments are ignored, inline comments after a value are not, and an
invalid value restores that key's default without touching the others.

This is shared user configuration, outside the installed effect sources. It is
not shipped or overwritten by ReaPack, and it is not saved in a project/preset.
Each instance reads it on its first GUI frame. After editing, right-click the
plot/strip and choose **Colors → Reload colors** on each open instance to refresh it.
Reload changes only the palette: no recompile, history reset or MIDI/audio edit.
File I/O runs on the GUI path only, never per audio block or sample.

## Optional Repeat sync helper

Standalone capture handles the wrap itself as far as it can: a note-on arriving at
an intra-block loop wrap keeps the instant it was measured at — the first sample of
the new pass — and keeps sounding across the boundary, so its note-off still pairs
and the bar keeps its real length. A wrap is not a stop. What standalone mode still
cannot know is the loop itself: a note the host delivers *before* the block that
contains the wrap, or a note the host never delivers, cannot be placed. The
optional **Repeat sync helper** supplies that boundary context, not musical loops,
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
capture keeps the pairing across a wrap but cannot know where the loop is: see the
limitation described above. Re-running the same
action stops it. Restart it after recompiling the JSFX; recompilation clears history.

The action binds to one project, track and FX instance. It supports normal tracks'
top-level FX, not master/input/container FX. Project switches, bypass/offline,
invalid audio-device sample rate and non-unit playrate suspend correction. It never
changes audio-device settings. It does not repair previously captured history.
Technical contract: [docs/loop-companion.md](docs/loop-companion.md).

## The horizontal axis is capture time, not project time

Before the transport jumps, capture time and project time are the same number, so a
linear take reads exactly as before. When the position jumps — a Repeat wrap, a locate,
a fresh play — capture time keeps going forward while project time restarts. That is
what makes a rolling window possible: with Repeat the plot fills once and then scrolls,
and older passes stay where they are instead of being filtered out as "in the future".

A jump is drawn as a **break** in the trace, and no silent time is inserted for a pause:
the axis counts played time, not wall time. The beat grid still uses project time, because
beats belong to the project. The x labels are plain seconds; past the first jump they read
as seconds since the capture started.

## Requirements and limits

- **Playback-only acquisition:** no capture while stopped, paused or recording,
  even when input is passing. This is not a stopped-transport live-input monitor.
- **Project playrate 1** is required for timing interpretation. Other rates have
  not been validated; the companion explicitly disables correction for them.
- Audio channels 1/2 are analyzed. MIDI note references are captured on bus 0;
  other MIDI is not visualized. MIDI routing remains instrument-dependent.
- It applies no correction: the measured delay is a reading, not a compensation, and no
  negative offset is set for you. See
  [Turning a median into a negative delay](#turning-a-median-into-a-negative-delay).
- No per-note envelope separation, universal latency/attack/release model,
  negative-delay recommendation, CC lanes or Bars window. Isolated-response
  calibration is an optional ALPHA prototype, not a processing-latency meter. This is not a waveform,
  LUFS or true-peak meter, nor an envelope generator.
- Storage is bounded, and capped histories are flagged. The ring is sized for the 60 s
  window and then clipped to whatever the host's memory allows: at very high sample
  rates it cannot hold the whole window and keeps the longest history it can. The
  status line says `holding N s` whenever the ring holds less than the window.
- Capture is transient: Clear, reset-on-play, rate changes or recompilation can
  discard history. It is not a saved measurement archive.
- Standalone capture cannot know where a loop is: a note the host delivers before the
  block that contains the wrap, or never delivers, cannot be placed. Broad multi-instance stress,
  live loop/rate edits, sample-rate reinitialization, SysEx/nonzero-bus host checks,
  CPU targets and the complete dense/small-window layout matrix remain unverified.
  Passing offline models is not evidence of those host behaviors.

## Feedback and development

- Bugs: https://github.com/solyarisoftware/reaper/issues
- Ideas and design questions: https://github.com/solyarisoftware/reaper/discussions/categories/ideas

Start titles with **BloomScope -** and include version, REAPER/OS, routing and
reproduction steps. Issues and Discussions are the roadmap, not promises of delivery:
what is not verified yet is tracked there, and one pointer is enough —
the [host-validation matrix](https://github.com/solyarisoftware/reaper/issues/35) lists
what has been tested and what has not. See [CHANGELOG.md](CHANGELOG.md) for releases.

MIT licensed; see [../LICENSE](../LICENSE).
