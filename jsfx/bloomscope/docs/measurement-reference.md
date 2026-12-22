# BloomScope measurement reference

> [!NOTE]
> This reference describes the detector and display calculations of the **0.1.12
> ALPHA** release. Start with the workflow, gesture definitions and interface tour
> in the [BloomScope README](../README.md). Nothing in this document implies that an
> open change request has been implemented.

## Timing formulas and validity rules

Let `t_on`, `t_off`, `t_onset`, `t_first` and `t_quiet` be received/detected timestamps
in seconds on the capture clock. All eligible duration differences are multiplied
by 1000; display uses `floor(value_ms + 0.5)` only after calculation.

| Quantity | Millisecond formula | Conditions |
|---|---|---|
| **MIDI Duration** | `1000 × (t_off − t_on)` | First received on to final matched off; open/truncated gates have no invented final duration. |
| **Attack / Onset latency** | `1000 × (t_onset − t_on)` | Received on to first raw Onset-threshold crossing; not perceived onset, physical-key latency or PDC. |
| **Body** | `1000 × (t_body_end − t_onset)` | Ends at off or earlier eligible Quiet. Running ends are provisional; Onset after off has no eligible Body. |
| **Release time** | `1000 × (t_quiet − t_off)` | Requires eligible sound tail and Quiet at/after matched off; not pedal-up. |
| **Rise time** | `1000 × (t_first − t_onset)` | Qualified First peak only, not raw Max peak. |
| **Audio Span / Response span** | `1000 × (t_quiet − t_onset)` | Includes release and internal Gesture gaps, excludes latency. `S` in the current bars. |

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

## Display and measurement branches

```mermaid
flowchart LR
    MIDI["MIDI on/off"] --> GATES["Note/Gesture gate references"]
    GATES --> RESULTS["Eligible timing values + batch medians"]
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

## Amplitude and display calculations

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

## Onset, Quiet and baseline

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

## First peak and Max peak

**First peak:** the dedicated trailing 20 ms linked RMS must rise at least 3 dB from
its onset reference, then fall 3 dB for 10 ms, or form a plateau within 0.5 dB for
100 ms. Search is bounded to 500 ms after Onset by default. The candidate timestamp
is retained, not its confirmation time; smoothing delay is not silently compensated.
No qualified crest means no First, not a substituted Max.

**Max peak:** raw linked maximum over `[Onset, Quiet)` for a completed response,
including later notes and post-off sound. Running values are provisional;
interrupted maxima are observed/incomplete. Quiet-confirmation samples cannot
extend the finalized maximum beyond Quiet.

## Gesture boundaries and MIDI integrity

**Gesture:** first on to final matched off leaving all gates released. Overlaps
and internal audio gaps can belong to one group. An on after a fixed 50 ms with no
keys held starts a new group even if the previous tail continues. A response whose
final off and Quiet are already confirmed can complete before another on arrives.
This MIDI rest is separate from baseline and final Quiet confirmation; a split
invents no final Quiet or Max peak.

**Isolated notes** instead requires isolated gates; overlapping gates or MIDI
integrity loss make per-note attribution unsafe. Repeated notes are paired from the received MIDI
stream; a missing matching event does not acquire an invented start/end. Sustain
pedal can affect the instrument's audio, but it does not turn a received Note Off
into a held MIDI gate in the grouping rule.

## Batch calculations and observation limits

**Batch median:** sort each metric's `n` finalized eligible values `v[0] … v[n−1]`
at full precision. Odd `n`: `v[floor(n/2)]`; even `n`:
`(v[n/2−1] + v[n/2]) / 2`. Round only the result for display. Each metric has its own
count. No eligible values means unavailable. Provisional, baseline-unverified,
non-isolated, context-missing and integrity-failed values do not enter medians.
A clean interruption can retain finalized onset/rise, not a growing span or
unconfirmed release. At an unverified transport jump, a confirmation in the
preceding callback can become unavailable even if its endpoint has an earlier
timestamp. The batch loses only results that depended on the unverified evidence.
Changing measurement settings/unit starts a new batch.

Onset/latest-note waits are bounded to 5 s; post-off observation to 30 s. Storage
holds 512 trials and bounded event history. Further skipped/lost events are
reported. These are limits, not fabricated final endpoints.

The audio ring is sized independently of the visible WINDOW, for up to approximately
60 s plus smoothing preroll, subject to available memory at the current sample rate.
Note/segment/gesture capacities have their own limits. Current rendering follows
the newest acquired instant; retained-history pan is an open feature request, not
an existing way to recover overwritten data.

## Landmark geometry and compatibility

MIDI `on`/`off` are events. Onset, First peak, Max peak and Quiet are audio landmarks,
not interchangeable sampler attack/sustain/release labels. MIDI on/off use up/down
heads in the pitch strip; Timing mode also places heads at the plot boundaries.
Velocity gate mode uses horizontal 0..127 plateaus instead of those boundary heads.
When velocity is shown, 0 and 127 have labels without outward ticks; intermediate
values retain their ticks.

Gesture timing uses a single 12 px lane with distinct MIDI on/off ticks. Pitch
labels, velocity values and phase durations use Arial 12. A narrow Latency label
may move into Body if both labels fit; otherwise narrow phases omit text rather
than stretch time or shrink the font. MIDI Duration and Audio Span remain in
tooltips. These are display dimensions, not timing resolution.

Observed post-off time is distinct from eligible Release. When Quiet is confirmed
in mixed audio, the received off and confirmed Quiet bound a combined-audio
observation. With no Quiet, the live frontier or recorded interruption boundary
bounds a provisional or interrupted observation. Neither substitute is a Quiet
endpoint, and these observations do not change batch eligibility.

Audio points have **O** (Onset), **F** (First peak), **P** (Max peak) and **Q** (Quiet)
black badges with white letters/borders. A thin white leader joins the actual point
to the nearest badge corner. The box can move for readability; the point never moves.
The legend uses the same badges with full white names. Truly coincident First/Max
can share **F/P**. Crowded windows use bounded placement; a resize can improve fit.

**Marker height is not measured peak amplitude.** First/Max symbols identify
measured time on the visible Peak contour. Their height is a graphical projection,
not a replacement for stored RMS/raw amplitude. First remains a 20 ms RMS-envelope
metric and Max a raw linked metric. In Split, the linked time is shared but each
symbol follows its side's Peak contour. Missing/broken Peak segments or RMS-only
view do not acquire an invented Peak marker. Hover recognizes the detached badge
as well as the actual anchor.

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

Existing presets need a settings review: parameter slots are preserved, but the old
peak-window slot now bounds First search, not whole-response Max. Quiet no longer
controls Onset/baseline; the appended Onset threshold defaults to -60 dBFS.

## Color-file details

For setup, see [MIDI colour configuration](../README.md#midi-colour-configuration).

| Tone | Derived as | Use |
|---|---|---|
| peak | the value you write | Audio contour |
| rms, filled views | 50% toward white | Stereo/Split RMS |
| rms, Overlay | × 0.70 | Overlay RMS |
| fill | × 0.42 | Area toward Floor |

Reload colors is GUI-only, not a reset. Six-digit hex, whitespace and CRLF are
accepted; unknown keys and whole-line comments are ignored; inline comments are
not accepted. Invalid values use defaults. A legacy `landmarks` binding remains
parseable but no longer recolors the neutral white badges or legend.

## Instrument and microphone context

The README's sampler and microphone examples are context, not claims of a special
engine integration or measured internal sampler behavior. Official background:

- Native Instruments, Kontakt: https://www.native-instruments.com/pages/kontakt
- Orchestral Tools, SINEplayer: https://www.orchestraltools.com/get-sine
- Orchestral Tools, microphone-position guide (including Tree/Decca Tree and
  Outrigger): https://orchestraltools.helpscoutdocs.com/article/322-which-microphone-positions-should-i-download

A mic mix can include recorded room response, release samples and processing.
BloomScope measures their combined signal at its input; its threshold-based Release
is not an isolated room RT60, separate release-sample duration or sampler ADSR value.

For real-host evidence and its limits, see
[the test documentation](../../../tests/bloomscope/README.md).
