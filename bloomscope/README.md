# BloomScope

*See how your instrument's sound unfolds in relation to MIDI notes.*

> [!WARNING]
> **ALPHA** — test on a disposable project before relying on measurements.
> Timing is an engineering observation, not perceived onset, sampler ADSR or host PDC.
> Cross-platform and performance acceptance remain incomplete.
> Maturity levels: [CONTRIBUTING.md](../CONTRIBUTING.md#maturity-levels).

![BloomScope 0.1.12: a real phrase in Overlay, with neutral AUDIO/MIDI timing bars and horizontal velocity gates](images/bloomscope-0112-overview.png)

**The notes stop. The sound does not necessarily stop with them.** BloomScope puts
received MIDI gates and the instrument's combined audio envelope on one timeline,
so you can inspect that relationship rather than guess it.

- See **Peak and RMS**, not individual waveform oscillations.
- Read **Latency, Audio Span and Release** alongside MIDI Duration.
- Keep every visible Gesture's AUDIO/MIDI bars in view, not only the selected one.
- Compare Left/Right in Overlay or Split, or use one linked Stereo envelope.
- Select a Gesture for details without stopping capture; **Freeze** is separate.

BloomScope passes audio and MIDI through unchanged. It does not separate voices,
measure loudness in LUFS or apply an automatic timing correction. Without MIDI,
it remains an audio-only envelope viewer.

## Start here

1. Import this ReaPack repository and install **BloomScope**:

   https://github.com/solyarisoftware/reaper/raw/master/index.xml

2. Put it **after the instrument and upstream FX you want to measure**, before the
   track fader. Those FX, mic mixes and release samples affect what it observes.
3. Start playback with **Freeze off**. Enable **MIDI→audio timing** from the
   right-click menu, then choose **Gesture** for overlapping gates or **Note** for
   an isolated gate.
4. For measurements across Repeat, select exactly one track containing one
   BloomScope and run **`bloomscope_loop_companion.lua`** from the Main Action List.
   Restart the helper after recompiling the FX; it does not repair earlier history.

Only audio channels 1/2 and received MIDI bus-0 note references are analyzed. Some
instruments consume MIDI: an empty MIDI strip does not mean zero latency. Check
pass-through/output routing. Capture runs while **playing**, not while stopped,
paused or recording; use project playrate 1.

<details>
<summary>Manual installation and routing</summary>

Copy `bloomscope.jsfx` and all `bloomscope_*.jsfx-inc` into one folder under REAPER's
resource `Effects/` directory. Never mix versions. ReaPack-qualified and manual
paths can coexist: the project must reference the intended installation.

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
processing to finish before audio processing. REAPER 7.86 is the ALPHA host target.
Plugins, sample libraries, licenses and audio-device configuration are separate.

</details>

## Six real examples

These **0.1.12** images come from a real instrument/MIDI project in REAPER. They are
not generated curves, reconstructed envelopes or sample-library benchmarks. The
examples were acquired in a temporary project copy, then frozen for comparison.
Only the plugin canvas is shown. The overlapping-gate detail is a crop enlarged
2× for readability; the other images retain the full canvas. No curve, timestamp
or numeric label was repainted. Landmarks use white corner-linked badges on black;
Body is white, Release is opaque gray, and L/R retain green/amber contours.

### 1. A phrase: keep audio and MIDI in view

The opening Overlay image shows three completed groups and a clipped, still-partial
next response at the right edge; its missing endpoints are not finalized. Green/amber contours separate
Left and Right; blue horizontal gates show velocity. All three AUDIO/MIDI timelines
remain visible, with white Body and gray Release. The status bar shows batch medians;
click a group for its details without stopping acquisition.

### 2. An isolated attack: one gate, one response

![BloomScope 0.1.12 Stereo: an isolated D4 gate after the preceding phrase, with onset latency and a post-off tail](images/bloomscope-0112-isolated.png)

The right-hand D4 is an isolated MIDI gate in this capture. Its Onset is measured
from the received on, not from physical key movement or an estimated sampler delay.
The surrounding phrase remains visible for context; **Stereo** shows one linked
envelope. Compare like-for-like articulations, velocities, CC states and mic mixes.

### 3. Overlapping gates: a Gesture is not a per-note envelope

![Real overlapping MIDI gates grouped as one Gesture, with white Body, gray Release and blue MIDI duration](images/bloomscope-0112-overlap.png)

The three note gates overlap and belong to one Gesture. MIDI Duration spans first
on to final matched off; it is not the sum of note lengths. The audio curve is the
combined output, not three separately recovered voices. Internal legato transitions
are not independently measured.

### 4. Release: the MIDI off is not the end of sound

![RMS-only 2-second view of the same isolated response, with gray Release beyond the blue MIDI gate](images/bloomscope-0112-release.png)

The gray section starts at the matched MIDI off and ends at eligible confirmed
Quiet. The MIDI gate ends earlier. **Audio Span** covers Onset through Quiet,
including release; a confirmed quiet interval is not necessarily digital zero.
This is the same isolated-attack capture at a **2 s Window with RMS-only display**.
Only presentation changed: the Onset/Quiet measurement profile and the reported
Latency, Span and Release remain unchanged.

### 5. Left and Right: same time, different contours

![The same real phrase in Split, with Left above Right, matching landmark keys and shared AUDIO/MIDI timing](images/bloomscope-0112-split.png)

**Split** keeps Left above Right on identical time and dBFS scales. These are the
same frozen samples as the opening Overlay image. Contour heights differ, but
Latency/Span/Release remain **stereo-linked** measurements in every View.
First/Max symbols follow each side's visible Peak contour at the linked timestamp.

### 6. Repeat: preserve the first response of the new pass

![The same real capture in Stereo, including the two-note Gesture at the start of the next Repeat pass](images/bloomscope-0112-repeat.png)

This capture crosses an approximately 50-second Repeat boundary with the explicit
helper active. The first group of the new pass keeps both MIDI notes and
eligible AUDIO intervals. The horizontal axis is **capture time**, continuing across
the wrap, not the reset project cursor.

Without valid loop context, a host jump can interrupt a trial or discard its quiet
lead-in. **Context missing** means evidence was lost, not that the input was proven
noisy. Use the helper and recapture; never treat missing context as zero latency.

## Read the timeline

| Element | Meaning |
|---|---|
| Red **Latency** | Received first on → detected Onset. This is waiting, not sound already present. |
| White **Body** | Onset → final off, capped at an earlier eligible Quiet. A pre-release display interval, not detected ADSR. |
| Gray **Release** | Eligible final off → confirmed Quiet. |
| Blue **MIDI** | First received on → final matched off of the group. |
| **S: Audio Span** | Onset → Quiet: Body plus Release, excluding Latency. |

Black labels stay inside true-scale bars. If latency/release sections are too short
for text, the white Body can carry a summary such as **`L15 S2910 R560 ms`**. `L`, `S`, `R`
mean Latency, Audio Span and Release; the trailing `ms` applies to all three.
**Do not add them:** Span already includes Release. The summary's S value does not
claim that the Body section alone lasts that long.

AUDIO/MIDI bars share a compact **12 px** height. Pitch labels, velocity values and
in-bar durations use **Arial 12**. Known velocity is written above its horizontal
0..127 gate in the plot; the lower MIDI strip shows pitch only.

Durations are displayed as **integer milliseconds**. Calculations and medians keep
full precision; only the final readout is rounded. A narrow bar keeps its real width
and omits text rather than stretching, clipping numbers or shrinking the font.
Hover supplies full values; click selects for status details.

- **`—`**: unavailable, not zero.
- **`*`**: provisional, not a confirmed endpoint or finalized batch value.
- **Continuation chevron**: clipped/open interval, not an invented off or Quiet.
- **Non-isolated**: recognized group, but unsafe audio attribution.
- **Context missing**: a time jump discarded the lead-in; audio metrics stay excluded.

Only the group's first-on/final-off guides extend through the timing timeline.
Individual notes and velocities remain in the lower pitch strip. In overlapping
observations, the later group owns the overlap; no timestamp is moved to make room.

## Hover, select, Freeze

**Hover** temporarily highlights a group and can show a tooltip. It does not change
a persistent selection. **Click** selects for identity, state and full duration
readouts in the status bar; it does **not** hold frame publication. Click empty
background or press **Esc** to clear selection and restore the general readouts.

**Freeze** explicitly stops acquisition while passthrough continues. Selecting or
deselecting never changes Freeze or transport. Non-isolated/context-missing groups
can be highlighted without granting them valid measurements.

Capture context remains visible when selected details replace optional Peak/RMS/
Window-max readouts. Tooltips retain batch information. Narrow status bars keep
identity/state and retain full values in the tooltip. Tooltips are optional and
off by default.

Reset/rate/batch changes or a group leaving visible history clear selection rather
than retargeting it. Closing the settings popup preserves selection; changing
measurement settings starts a new batch. Recompilation discards transient capture.

## Controls and colors

| Control | Use |
|---|---|
| **Window** | Choose visible history, up to 60 s; changing it preserves capture. |
| **Detect** | Peak, RMS or both. Display only, not a different measurement profile. |
| **Floor** | Bottom of the dBFS display, not Onset/Quiet threshold. |
| **RMS** | Graphical hop/30/100/300 ms smoothing, separate from the First detector. |
| **View** | Linked Stereo, two-channel Overlay or aligned Split. |
| **Grid** | Full, Levels or Off; MIDI guides remain independent. |
| **Freeze / Clear** | Stop acquisition / discard history, including frozen history. |

Right-click for timing, Note/Gesture, MIDI guides/display, colors, tooltips and
**Measurement settings**. Settings remain available without notes or with timing
disabled. Velocity gate/strip preview uses an independent 0..127 scale, not dBFS or
predicted loudness. Chords do not sum velocities. Note labels use MIDI 60 = C4;
dense/colliding labels may be omitted, with hover still available. When velocity
is shown, 0 and 127 have labels without outward ticks.

User colors live at `<resource>/Data/bloomscope/colors.txt`:

```ini
midi = #80C8FF
left = #8CD9B2
right = #F2C261
```

Use **Colors → Reload colors** without recompiling or clearing history. This file
is not shipped or overwritten by ReaPack and is not saved in a project/preset. `midi` also colors selection. Landmarks are fixed white on black, independent of
selection and the fixed red/white/gray timing phases. A legacy `landmarks` binding
remains parseable but no longer recolors the neutral badges/legend. Left/Right
RMS and fills derive from their contour colors.

<details>
<summary>Complete timing formulas and validity rules</summary>

Let `t_on`, `t_off`, `t_onset`, `t_first` and `t_quiet` be received/detected timestamps
in seconds on the capture clock. All eligible duration differences are multiplied
by 1000; display uses `floor(value_ms + 0.5)` only after calculation.

| Quantity | Millisecond formula | Conditions |
|---|---|---|
| **MIDI Duration** | `1000 × (t_off − t_on)` | First received on to final matched off; open/truncated gates have no invented final duration. |
| **Onset latency** | `1000 × (t_onset − t_on)` | Received on to first raw threshold crossing; not perceived onset, physical-key latency or PDC. |
| **Body** | `1000 × (t_body_end − t_onset)` | Ends at off or earlier eligible Quiet. Running ends are provisional; Onset after off has no eligible Body. |
| **Release time** | `1000 × (t_quiet − t_off)` | Requires eligible sound tail and Quiet at/after matched off; not pedal-up. |
| **Rise time** | `1000 × (t_first − t_onset)` | Qualified First peak only, not raw Max peak. |
| **Audio Span / Response span** | `1000 × (t_quiet − t_onset)` | Includes release and internal Gesture gaps, excludes latency. `S` in the bars. |

Body is a display interval, not ADSR or a batch metric. With off pending, its end
can be captured now provisionally. An active Span can use
`1000 × (captured_now − t_onset)` provisionally; interruption without confirmed Quiet
cannot turn observed end into a final Span. An active observed release tail is also
provisional until eligible Quiet, and never enters finalized medians early.

Quiet before off or Onset after off produces **unavailable release**, not a negative
or zero duration. No qualifying First means unavailable Rise. Missing endpoints
are tested before formatting, not coerced to zero. Peaks need not precede off;
`Max peak → off` is not a separately detected Decay phase.

For an eligible completed response with Onset before off and Quiet after off:
`Audio Span = Body + Release` and `MIDI Duration = Latency + Body`, before display
rounding. Independently rounded readouts need not satisfy those identities exactly.

Example: on 1.000 s, Onset 1.024 s, First 1.100 s, off 1.500 s and Quiet 1.900 s
produce MIDI **500 ms**, Latency **24 ms**, Rise **76 ms**, Body **476 ms**, Release
**400 ms** and Audio Span **876 ms**. A 50 ms quiet-confirmation wait finishes at
1.950 s but does not move Quiet or add 50 ms to Release.

</details>

<details>
<summary>Complete amplitude, detector and batch calculations</summary>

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
    RESULTS --> VIEW["Plot + timeline + status"]
    DISPLAY --> VIEW
```

The display and measurement branches have different roles; graphical RMS smoothing
does not change the First detector. This is a conceptual flow, not a promise about
callback ordering or PDC accuracy.

For samples `L[i]`, `R[i]`, hop size `H = 32` and sample rate `fs`:

| Quantity | Calculation |
|---|---|
| Left/right hop Peak | `max(abs(channel[i]))` over the 32-sample hop. |
| Left/right hop RMS | `sqrt(sum(channel[i]^2) / H)`. |
| Linked displayed Peak | `max(left_hop_peak, right_hop_peak)`. |
| Linked displayed RMS | `sqrt((left_hop_rms^2 + right_hop_rms^2) / 2)`, not mono fold-down. |
| Graphical RMS smoothing | Mean of the last `N` hop RMS amplitudes; `N = max(1, floor(ms × fs / 32000 + 0.5))`. Startup uses its actual count; gaps reset it. |
| dBFS amplitude | `20 × log10(amplitude)`; zero has the finite -180 dBFS readout floor. |
| Raw Onset/Quiet input | `max(abs(L[i]), abs(R[i]))`, independent of graphical RMS. |
| Threshold amplitude | `10^(threshold_dBFS / 20)`. |
| First detector envelope | `max(sqrt(mean(L^2)), sqrt(mean(R^2)))` over `ceil(0.020 × fs)` trailing samples, evaluated every 32 samples. |
| Response Max peak | Maximum raw linked sample over the observed response; earliest equal maximum. Final only for a completed eligible response. |
| Window max | Maximum displayed hop Peak in visible owned history, not since startup or selected-response Max. |
| Peak now / RMS now | Latest accepted hop's linked Peak/RMS; no graphical smoothing on RMS now. |
| L/R difference | Latest-hop Left Peak dBFS minus Right Peak dBFS; not average balance or phase. |

**Onset/Quiet defaults:** independent -60 dBFS thresholds. The linear threshold is
0.001; -72 dBFS is approximately 0.000251. These are amplitude thresholds, not
measured noise floors. Lower Quiet can lengthen an observation or prevent confirmation.
Floor and graphical smoothing never change these detector thresholds.

**Quiet:** start of a continuous sub-threshold run confirmed after
`max(1, ceil(Quiet_confirmation_ms × fs / 1000))` samples; default confirmation 50 ms.
The confirmation delay is not part of release. Quiet is not digital silence. If
Onset is reached but the response never leaves the quiet classification, no Quiet,
Span or Release endpoint is invented.

**Baseline:** no held MIDI gates and `ceil(50 × fs / 1000)` continuously quiet samples
below Onset threshold on both raw channels. Independent of Quiet threshold and
confirmation. Insufficient startup evidence is **Baseline unverified**, excluded
from batch statistics. A fresh time jump can lose evidence and become **Context missing**.

**First peak:** the dedicated trailing 20 ms linked RMS must rise at least 3 dB from
its onset reference, then fall 3 dB for 10 ms, or form a plateau within 0.5 dB for
100 ms. Search is bounded to 500 ms after Onset by default. The candidate timestamp
is retained, not its confirmation time; smoothing delay is not silently compensated.
No qualified crest means no First, not a substituted Max.

**Max peak:** raw linked maximum over `[Onset, Quiet)` for a completed response,
including later notes and post-off sound. Running values are provisional;
interrupted maxima are observed/incomplete. Quiet-confirmation samples cannot
extend the finalized maximum beyond Quiet.

**Gesture:** first on to final matched off leaving all gates released. Overlaps
and internal audio gaps can belong to one group. An on after a fixed 50 ms with no
keys held starts a new group even if the previous tail continues. This MIDI rest is
separate from baseline and final Quiet confirmation; a split invents no final Quiet
or Max peak. **Note** instead requires isolated gates; overlapping gates or MIDI
integrity loss make per-note attribution unsafe.

**Batch median:** sort each metric's `n` finalized eligible values `v[0] … v[n−1]`
at full precision. Odd `n`: `v[floor(n/2)]`; even `n`:
`(v[n/2−1] + v[n/2]) / 2`. Round only the result for display. Each metric has its own
count. No eligible values means unavailable. Provisional, baseline-unverified,
non-isolated, context-missing and integrity-failed values do not enter medians.
A clean interruption can retain finalized onset/rise, not a growing span or
unconfirmed release. Changing measurement settings/unit starts a new batch.

Onset/latest-note waits are bounded to 5 s; post-off observation to 30 s. Storage
holds 512 trials and bounded event history. Further skipped/lost events are
reported. These are limits, not fabricated final endpoints.

</details>

<details>
<summary>Landmarks, display geometry and compatibility</summary>

MIDI `on`/`off` are events. Onset, First peak, Max peak and Quiet are audio landmarks,
not interchangeable sampler attack/sustain/release labels. MIDI on/off use up/down
heads in the pitch strip; Timing mode also places heads at the plot boundaries.
Velocity gate mode uses horizontal 0..127 plateaus instead of those boundary heads.

Audio points have **O** (Onset), **F** (First peak), **P** (Max peak) and **Q** (Quiet)
black badges with white letters/borders. A thin white leader joins the actual point
to the nearest badge corner. The box can move for readability; the point never moves.
The legend uses the same badges with full white names. Truly coincident First/Max
can share **F/P**. Crowded windows use bounded placement; a resize can improve fit.

**Marker height is not measured peak amplitude.** First/Max symbols identify
measured time on the visible Peak contour. Their height
is a graphical projection, not a replacement for stored RMS/raw amplitude. First
remains a 20 ms RMS-envelope metric and Max a raw linked metric. In Split, the linked
time is shared but each symbol follows its side's Peak contour. Missing/broken Peak
segments or RMS-only view do not acquire an invented Peak marker. Hover recognizes
the detached badge as well as the actual anchor.

Onset's symbol retains the raw threshold-crossing amplitude. Quiet uses its threshold;
below-Floor Quiet is labeled off-scale, not clamped into a false Floor-level symbol.
Truly equal First/Max times can share one key; equal pixel columns alone do not merge them.

The vertical axis is dBFS amplitude, 0 dBFS at the top and selected Floor at the bottom.
Display clamps out-of-range heights. Capture time advances across Repeat; pauses do
not insert wall-clock silence, while seeks/gaps break traces. Historical beat anchors
are host block-start observations; crossings are bounded interpolations, not a tempo map.

Peak/RMS/landmark legend keys use the actual colors/weights and wrap when needed.
A window too small for readable panels gives a resize hint, not a silently changed View.
If memory cannot hold the selected history, shorter retained time is stated.

| Tone | Derived as | Use |
|---|---|---|
| peak | the value you write | Audio contour |
| rms, filled views | 50% toward white | Stereo/Split RMS |
| rms, Overlay | × 0.70 | Overlay RMS |
| fill | × 0.42 | Area toward Floor |

Reload colors is GUI-only, not a reset. Six-digit hex, whitespace and CRLF are
accepted; unknown keys and whole-line comments are ignored; inline comments are
not accepted. Invalid values use defaults.

Existing presets need a settings review: parameter slots are preserved, but the old
peak-window slot now bounds First search, not whole-response Max. Quiet no longer
controls Onset/baseline; the appended Onset threshold defaults to -60 dBFS.

</details>

## Limits, helpers and feedback

BloomScope measures the **combined audio at its FX-chain position**: chords, overlapping
notes, release samples, room sound and upstream FX contribute. It cannot extract
reliable per-voice envelopes or every internal legato transition. Threshold timing
is not perceptual onset, speaker latency, host PDC or sampler ADSR.

The explicit Repeat helper binds one normal track with one top-level BloomScope.
Re-running it stops it; restart after recompilation. No startup hook is installed.
The optional `bloomscope_track_context.lua` supplies only a track name, not patch or
articulation metadata. Neither action changes audio-device settings.

For the helper protocol and technical acceptance boundaries:
[docs/loop-companion.md](docs/loop-companion.md).
For source/model versus native checks:
[tests/bloomscope/README.md](../tests/bloomscope/README.md).
Windows 11 / REAPER 7.86 is the tested host; complete rate/buffer, dense/long-history,
multi-instance, SysEx/nonzero-bus and CPU acceptance remain incomplete.

Plots, batches and selection are transient, not a persistent measurement archive.
Freeze stores a setting, not graph history in the saved project. Recompile/reset/rate
changes can discard capture. No valid helper can recover MIDI never received or
retroactively repair earlier standalone history. Warning absence is not accuracy certification.

- Bugs: https://github.com/solyarisoftware/reaper/issues
- Ideas: https://github.com/solyarisoftware/reaper/discussions/categories/ideas
- Repository: https://github.com/solyarisoftware/reaper
- Donations: https://www.paypal.com/donate/?hosted_button_id=AEV3EVJEUFM32

Start reports with **BloomScope -** and include version, REAPER/OS, routing, settings,
expected/actual behavior and reproduction. Stars and donations are voluntary and
buy no priority or support. MIT licensed; see [LICENSE](../LICENSE).
