# BloomScope tests

> [!NOTE]
> Native results below apply to the stated versions and setups, not automatically to
> the current release. Keep source/model checks distinct from host acceptance.

## Optional MIDI strip ([#38](https://github.com/solyarisoftware/reaper/issues/38))

The `build_timing_host_probe.py` synthetic fixture verifies that hiding the strip
reclaims plot height, removes strip hover, preserves velocity labels and note
heads, and leaves MIDI history and display/guide settings intact. The extended
probe passed 219 assertions on REAPER 7.86 x64 / Windows 11.

For MIDI gesture IDs, build `build_loop_host_probe.py <external-output-directory>
--gesture-ids` and load `gesture_id_host_probe.jsfx` in a disposable project.
The isolated `BloomScope_Gesture_ID_Probe_v1` namespace reports completion,
assertions and failures at slots 10000–10002. In REAPER 7.86, all 19 assertions
passed (same-sample order, repeated notes, rest boundary, seeks, verified Repeat,
ring eviction and unmatched offs). The timing UI probe passed 293 assertions in
the 0.1.18 release snapshot and 292 after removing the legacy lane heading,
including the shared label, callout placement away from a trace, leader anchors,
Shift-scroll selection over coincident steps, and the three Plot MIDI labels modes
in Stereo, Overlay and Split. Compact labels preserve full strip/tooltip identity
and unchanged step coordinates without leader lines. The separate legacy loop suite
had the same 69 failures on the pre-ID baseline and during the ID change; it is
not a passing acceptance result.

## Gesture timing ([#40](https://github.com/solyarisoftware/reaper/issues/40))

Generate `build_timing_host_probe.py <external-output.jsfx>` and open its FX UI
in a disposable project. The probe flattens the production layout, snapshot,
timing and drawing code. It feeds synthetic accepted trials and segment
snapshots. Read `BloomScope_Timing_Probe_v1` via `gmem`: completion magic is
9819 at slot 0, assertion and failure counts at slots 1/2, failed indices from 32.

BloomScope 0.1.16 passed **214 assertions** on REAPER 7.86 x64 / Windows 11.
Cases include isolated timing, a mixed response with confirmed off/Quiet and no
batch Release, an open tail, an interrupted tail, missing Onset, Quiet before off,
and Onset after off. The calibration probe also checks that the first Note On
on replay is observable but remains excluded from the batch with retained history.
Native font checks cover phase-label fit, a separate dark-red
Latency label plus black Body label, and omission when the fallback cannot fit.
Color checks cover dark-red interrupted bar text and phase/state colors in the footer.
The probe also checks segment ownership, clipped/coincident MIDI endpoints and
selection with synthetic pointer input. This runs the actual EEL2 display code and
native GFX primitives, not a sampler session or a detector-threshold retest. The
older paired-lane results below describe their respective historical versions.

## Acquisition lifecycle ([#41](https://github.com/solyarisoftware/reaper/issues/41))

The 0.1.15 lifecycle checks use a disposable project copy and an instrumented
copy of the plugin. Trace the audio/MIDI/trial counts, acquisition and calibration
reset epochs, segment ID, break flags and accepted GUI snapshot. Use a project with
MIDI and audio, unit playrate, Repeat off and no companion. Run Play → Stop → Play
with both legacy `Reset on play start` values, then toggle Freeze during Play and
through a stopped interval. Issue Clear separately during Play, Stop and Freeze.

Observed on REAPER 7.86 x64 / Windows 11, WASAPI, 48 kHz / 256 samples:

- Both legacy values preserved the acquisition and calibration epochs. On resume,
  history grew on the same clock, the segment ID advanced and the first new hop
  carried a break. Stop interrupted an active trial without confirming Quiet.
- Stop/Play through manual Freeze retained the held snapshot without appending.
  Thaw during Play reset the acquisition once and subsequent blocks appended;
  thaw while stopped left an empty snapshot until playback.
- Clear reset both epochs once in each transport/Freeze state. Accepted GUI
  snapshots showed the reset MIDI/gesture history and empty batch counts. Clear
  while frozen left Freeze on.
- A follow-up native pass confirmed that playback from zero resets acquisition
  and calibration once, whether the cursor moved there while stopped or was
  already there. Replaying at 2 s preserves history. At 48 kHz / 256 the first
  playing callback was one block before zero, which the restart check accommodates.

This run does not bracket pending Quiet at the Stop callback, exercise hover/click
in the host, or verify passthrough with a signal comparison. Existing source/model
checks still cover selection, Repeat/seek, passthrough and detector contracts.

## Standalone transport boundaries ([#46](https://github.com/solyarisoftware/reaper/issues/46))

Generate `build_transport_boundary_host_probe.py <external-output.jsfx>` and open
its FX UI in a disposable, muted, unrouted track. The probe runs the actual
capture, MIDI and calibration modules and the actual batch statistics function
inside REAPER. Read `BloomScope_Transport_Boundary_Probe_v1` via `gmem`; completion
magic is 460113, assertion/failure counters are at 1/2, failed indices from 32,
and the 18 rows start at `100 + scene * 32`. Column names are in `SCENE_FIELDS`.

Baseline observations on REAPER 7.86 x64 / Windows with injected clocks at
**44.1 kHz / 256** and **48 kHz / 384**:

| Injected delivery | Detected boundary | New trial | New batch onset | Batch onset count |
|---|---:|---|---:|---:|
| Linear control | No | Complete, eligible | ~1 ms | 2 |
| New-pass note before wrapped anchor | Yes | Interrupted, still eligible for onset | ~1 ms | 2 |
| New-pass note after wrapped anchor | Yes | Complete, context missing | unavailable | 1 |

Before the anchor, the batch contained only the previous trial. In all six
scenes it retained that trial's 20 ms onset and 30 ms release. In the before-anchor
case, the disputed note was already in the old segment and the next block ended
its trial without final off or Quiet. The anchor preserved captured points and
advanced the acquisition clock, but the disputed onset was admitted to the batch.
The note was injected at offset 128 or 192 respectively, and its audio started
about 1 ms later. This reproduces a classification gap, not actual host delivery
order or sub-block wrap detection.

The first expanded fixture failed **24 of 100 assertions** before the calibration
fix. A short response had even contributed both onset and Release before the
anchor. An older response with a valid onset but Quiet confirmed only in the
suspect callback also retained an unsupported Release. A jump very early in
capture incorrectly reused the startup baseline exception in the inspector.

The patched fixture passed **132 assertions across 18 scenes** at the same two
rate/block pairs. Before-anchor trials qualify as Interrupted with unavailable
audio metrics, and the statistics cache drops already-admitted ambiguous results.
For the older response, its 1 ms onset and received off remain, but the disputed
Quiet, Span and Release do not. Moving Quiet confirmation one callback earlier
preserves the complete response. After-anchor delivery needs fresh evidence even
with little retained history. A pre-anchor note joined to an older Gesture keeps
both MIDI identities without admitting the aggregate measurement. Small host
position jitter within the tolerance leaves linear results unchanged. The separate
Repeat/helper, calibration and UI probes passed **64**, **269** and **163**
assertions respectively, including the Interrupted tooltip and unavailable MIDI
Duration for an unverified association.

### Native playback callback order

`build_native_repeat_trace.py <external-output.jsfx>` records the actual host's
`play_position`, `samplesblock`, rate and Note On offsets in
`BloomScope_Native_Repeat_Trace_v1`. Set slot 0 to zero at Stop before a pass;
slot 0 then counts rows, which begin at `16 + index * 8` in `FIELDS` order.

On REAPER 7.86 x64 / Windows, 44.1 kHz, nominal 256 samples, playrate 1, use a
MIDI-only track with no main send, helper or instrument. Place pitch 60 at the
Repeat start (1.000 s) and pitch 64 at 1.075 s. The trace saw **24 wraps**:

| Loop end / track configuration | Wraps | Before-anchor start notes | Wrapped-anchor start notes |
|---|---:|---:|---:|
| 1.373 s, default FX processing | 9 | 0 | 9 |
| 1.000 s + 16384/44100 s, default FX processing | 8 | 0 | 8 |
| 1.373 s, track anticipative FX disabled | 7 | 0 | 7 |

Every wrapped-anchor start note arrived at offset zero. Off-grid wraps split a
nominal 256-frame block into two callbacks (for example 65 + 191 frames); the
aligned wraps used 256 + 256 frames in the adjacent callbacks. The injected
before-anchor failure therefore did **not** reproduce in this playback setup.
This trace covers normal playback in one host configuration, not every FX chain,
monitoring mode, sample rate or manual seek. It does not justify a blanket rollback
of measurements around each detected wrap.

### Native forward and backward seeks during a release tail

`build_native_seek_probe.py <external-output.jsfx>` runs the actual acquisition
modules and batch-statistics function on real REAPER callbacks, including the
production `ext_noinit` policy. It injects a deterministic project-time amplitude
signal and reads real MIDI from the timeline. On REAPER 7.86 x64 / Windows,
44.1 kHz / 256 samples, playrate 1, use one unrouted track with anticipative FX
and Repeat disabled, no helper, and a fresh probe per direction. The builder
lists MIDI note times. Begin at 1.0 s and seek during playback around 2.0 s.

| Seek target | Old / new acquisition segment | Interrupted trial | Previous completed trial | First trial after seek |
|---|---|---|---|---|
| Forward to 3.0 s | 1 → 2 | 20 ms confirmed onset; Quiet, Span and Release unavailable | 20 ms onset, 50 ms release retained | 20 ms onset, 70 ms release |
| Backward to 1.0 s | 1 → 2 | 20 ms confirmed onset; Quiet, Span and Release unavailable | 20 ms onset, 50 ms release retained | 20 ms onset, 50 ms release |

Both runs kept the received 1.800 s off on the interrupted trial; its observed
end was the last sample of the old segment, not a fabricated Quiet. The capture
clock advanced by one callback (~5.805 ms) at the boundary, even on the backward
seek; captured points were retained and the acquisition epoch stayed unchanged.
Freeze stayed off. The onset batch count was 3 (prior, interrupted with valid
onset, new); the Release count was 2 (prior and new only). This verifies a
post-off tail with a verified lead-in and a quiet re-entry; it does not cover
jump ambiguity during attack or a held gate.

### Native seeks bracketing Quiet confirmation

The second trial receives off at 1.800 s; the injected audio falls below threshold
at 2.500 s. Confirmation requires 50 ms, or 2205 consecutive samples at 44.1 kHz.
Using the same native seek probe and setup, seek forward to 3.000 s and compare
the audio frontier at the last old callback, not the UI cursor or requested time.

| Old audio frontier | Quiet samples at jump | Second trial after seek | Batch Release results |
|---|---:|---|---|
| 2.538322 s | 1690 / 2205 | Interrupted; no confirmed Quiet, Span or Release | 2: 50 and 70 ms (prior and later trials only) |
| 2.573152 s | 2205 / 2205 | Complete; confirmed Quiet at 2.500 s, Span 830 ms, Release 700 ms | 3: 50, 700 and 70 ms |

Prior and post-seek trials agreed in both passes. The early pass retained the
second trial's confirmed 20 ms onset but did not complete its Release across the
boundary, even though the new segment began with 320 ms of silence. The late pass
preserved the already valid Release; confirmation did not move its endpoint to
the jump or to the end of the confirmation interval. These are native playback
cases with real timeline MIDI and a controlled amplitude, not an exhaustive
sweep of callback alignment or a reproduction of pre-anchor Repeat delivery.

After the calibration fix, the same native bracket reproduced the intended
outcome even with **2202 / 2205** quiet samples before the early jump: retain the
20 ms onset and received off, but no confirmed Quiet, Span or Release. When Quiet
had already been confirmed in an earlier callback, the second trial retained
its 830 ms Span and 700 ms Release at the original 2.500 s Quiet endpoint.

### Native seek with a held note: cross-segment MIDI pairing reproduced

On the same host and isolated track, keep pitch 64 held from 1.650 s and seek to
3.000 s around 2.000 s. Play the same pitch again at 3.300–3.450 s. With a native
MIDI item and a scheduled old off at 2.450 s, REAPER supplied a cleanup Note Off
at the new anchor (offset zero). The MIDI recorder used it to close the old
record; the calibration trial was interrupted with no off, Quiet or Release.

For a controlled unmatched off, remove the old pitch-64 timeline note and put
`--gate-source` ahead of the probe. It sends pitch 64 on at 1.650 s with no old off,
then a deliberately unmatched off at project time 3.125 s, velocity 43. Put
`--midi-witness` after the probe. This run observed the new off in segment 2 at
acquisition time 2.140884 s, **125 ms after the boundary**. The production MIDI
recorder used it to close the earlier record in segment 1 (`end_kind == 1`)
instead of retaining an unmatched off in segment 2. The following same-pitch gate
paired within segment 2 normally. Calibration did not use the unmatched off: the
old trial remained Interrupted with no off, Quiet or Release, and both legitimate
Release results stayed at 50 and 70 ms. The downstream witness matched all six
input note events in order, callback position, sample offset and message bytes.
This isolates the reproduced defect to recorded MIDI pairing, not passthrough
or calibration metrics in this scene.

With the local pairing fix, the same native test retained the old gate as
truncated at the segment boundary (`end_kind == 2`), kept the separate unmatched
off in the new segment, and paired the following same-pitch gate only within that
segment. All four recorded rows were visible, including the truncated gate at the
shared segment edge. The witness again matched all six events and calibration
Release results were still 50 and 70 ms. The separate actual-source Repeat probe
passed **64 assertions**, including ten new checks that verify both note pairs and
their durations for the supported helper split. The native timeline case also
passed with REAPER's own offset-zero cleanup off: the old truncated gate and the
new unmatched off share a timestamp but not a segment, all four rows remained
visible, and the witness matched all six events in order and offsets. The MIDI
pairing fix is independent of the calibration eligibility fix above.

Read `BloomScope_Native_Seek_Probe_v1` with the FX UI open; magic 460214 at slot 0,
boundary count at 1, trial count at 2, most recent playing callback's audio
frontier at 16; boundary rows at `32 + index * 16`, trial rows at
`320 + index * 16`, incoming event rows (count at 17) at `768 + index * 8`,
MIDI snapshot rows (count at 18) at `576 + index * 8` and stopped-frame visibility
flags at `704 + index`. Use the builder's field order. The downstream witness uses `BloomScope_Native_Seek_MIDI_Witness_v1`,
count at 0, rows at `16 + index * 8` as host position, offset and three MIDI bytes.

## 0.1.12 compact monochrome display

The actual-source native UI probe checks 12 px lane geometry, private GUI memory,
corner-linked badge anchors/hit regions, font restoration, labels and unchanged
selection/publication. The detector and Repeat probes are independent. The
`test_bloomscope_compact_ui.py` contracts cover fragmented dash phase, shared
raster columns, bounded per-instance scratch and shared pitch/velocity formatting.
These are not a complete dense-layout/performance acceptance claim.


## 0.1.11 permanent timeline and live selection

Every accepted visible group has true-scale AUDIO/MIDI bars on black. Aggregate
first-on/final-off guides and temporal grid are behind the bars; integer-ms black
labels fit inside phases or a whole Body L/S/R summary. S is total Audio Span,
not Body. Narrow labels are omitted rather than clipped, wrapped or stretched.
Click selection is stable and reader-only: publication remains live, hovering
another group does not retarget status details, and manual Freeze is independent.
Excluded/context-missing groups remain selectable without eligible audio metrics.

The revised actual-source UI fixture passed **107 assertions with zero failures**
in REAPER 7.86. It observes native text primitives and font-fit boundaries, checks
all groups without selection, stable click/hover/background/Esc behavior, rejected
frame input, fresh publication during raw-ring wrap, settings/reset/rate ownership,
short/open/interrupted/excluded intervals, all views at 360/1600 px and 60 s Window,
aggregate guides, individually fitted labels and 128 simultaneous visible groups.
One preliminary interrupted-state fixture retained its active-trial pointer after
marking the trial closed; correcting that inconsistent synthetic state removed
its one failure without changing the detector. Earlier click-hold tests are
superseded, not evidence for the new interaction.

Single synthetic timing-strip draw observations for 128 groups were approximately
3.13/4.03/4.74 ms in Stereo/Overlay/Split on the test host. Those are single GUI
observations, not CPU benchmarks, full-frame real-time budgets or stress acceptance.
The unchanged calibration fixture passed **269** native assertions and the joint
Repeat/gap fixture passed **54**. Legend/landmark shapes and detector formulas were
not redesigned. The native fixtures use substituted clocks/pointers, not every
concurrent callback, instrument or rate/buffer combination.

Source checks at this checkpoint: 321 repository pytest cases, 202 BloomScope
unittest cases, 48 arithmetic checks and header/diff lint. Totals overlap. Old
interaction contracts were replaced with live-selection/timeline contracts; totals
should not be compared as a feature-coverage score. Native execution remains
separate. Packaging and deployment are checked separately before publication.

## Repeat calibration and missing baseline provenance (earlier local checkpoint)

Continuous-play jumps now distinguish a discarded lead-in (**Context missing**,
exclusion 5) from observed non-isolated audio (exclusion 1). Both remain ineligible;
no unknown baseline grants measurements or batch admission. Fresh observed audio,
a freshly verified lead-in or the first new on resolves the pending provenance.
Stop/start and initial-capture baseline rules remain unchanged. Reliable Repeat
continuity still requires the explicit Repeat sync helper; no startup hook or
negative-jump heuristic was added.

The new actual-source joint fixture first failed **4 of 54 assertions**, then
passed all **54**, across ten scenes: linear playback, pre-anchor/next-anchor
wrapped note delivery, valid/stale context, forward/backward seeks, genuinely noisy
post-gap audio and recovery after fresh quiet. The UI fixture first failed its four
new checks, then passed all **143**; it checks Context missing identity, footer and
explicit helper/restart guidance. The unchanged detector regression passed all
**269 native assertions**. All fixtures use synthetic clocks on muted disposable
tracks, not a claim of complete live rate/buffer/seek or performance acceptance.

Generate the separately namespaced joint fixture outside the repository:

```bash
python3 tests/bloomscope/build_calibration_wrap_host_probe.py <external-output.jsfx>
```

Namespace `BloomScope_Calibration_Wrap_Probe_v1`; completion magic **983251**,
assertion/failure counters 1/2, failed assertion indices from 32. It embeds the actual
four acquisition modules with explicit host-variable substitutions and never
shares the working companion namespace. The Python contracts first failed two
missing-production-behavior checks, then passed with the implementation.

After deployment, a bounded real-instrument Repeat A/B also passed **14 checks**:
standalone now reports missing-context exclusion 5 while preserving MIDI membership;
valid helper context retains the observed lead-in and yields eligible onset/release.
The working helper's nonce handshake, wrap count and zero-overflow state were checked
independently of the passive observer. Both installed instances were recompiled;
original FX GUIDs, MIDI event hashes, track controls and all parameters except the
intentional helper token were preserved. Temporary routing, tracks and runner action
were removed. No autostart, project save, version bump or publication was performed.
This is a bounded passage test, not every host rate/buffer/seek or articulation.

Source checks: 332 repository pytest cases, 213 BloomScope unittest cases,
48 arithmetic checks and header/diff lint. Command totals overlap; native assertions
are separate. Raw/private A/B receipts remain in the practice repository; synthetic
outcomes alone do not extract historical gesture state.

## Recognized versus isolated Gesture (local, unreleased)

A group rejected for an insufficient pre-on baseline remains explicitly visible
as **Non-isolated**, with its identity, note count and MIDI duration. AUDIO-row
and response hover help explain the fixed raw, linked lead-in independently of
final Quiet confirmation. MIDI-integrity exclusions keep their distinct reason.
Detector code, thresholds, membership and batch-admission rules are unchanged.

The extended actual-source native calibration fixture passed **269 assertions
with zero failures**. Its five new reduced scenes separate a four-note Gesture
after a 775 ms MIDI rest: a one-sample right-channel excursion 20 ms before on
invalidates audio admission despite the quiet left channel; removing, moving or
lowering the excursion restores admission. Changing final Quiet confirmation
from 50 to 1 ms does not fix a short lead-in. These scenes use an explicit 8 kHz
synthetic clock and the unmodified engine; they do not establish every host case.

The native UI regression first failed **7 of 139 assertions**, then passed all
**139** after the reader-only change. It checks full/compact group identity,
MIDI duration, unavailable audio metrics, no batch admission, both hover paths,
narrow-window fit and the separate MIDI-integrity diagnosis. A synthetic owned-FX
snapshot confirms the non-isolated identity is painted rather than just formatted.

A separate passive live capture of the reported passage reproduced all four note
members in one new Gesture while excluding its audio measurements. Its raw audio
and event trace were preserved privately outside the repository. This was a fresh
repetition, not extraction of the old held frame; sampler-dependent values can
vary. Working-instance GUIDs/parameters and the held plot/pitch pixels remained
unchanged. The presentation fix was tested on disposable fixtures, not reloaded
into the working instances, to preserve that held frame.

Checks: 328 repository pytest cases, 209 BloomScope unittest cases, 48 arithmetic
checks and header/diff lint. Command totals overlap; native assertions are separate.
No project save, version bump or publication is implied.

## Local linked timing-bar layout (unreleased)

AUDIO now precedes MIDI: six-pixel red latency, green body and amber release
blocks use accepted stereo-linked timestamps in every view. Duration captions
follow visible endpoints or move below as whole lines. No detector, measurement
eligibility, batch formulas or parameter slots changed.

The actual-source native UI fixture passed **128 assertions with zero failures**
in Windows / REAPER 7.86. New checks cover phase colors independent of channel
overrides, true-scale clipping, an exact native-font fit boundary, independent
whole-caption fallbacks at 360 px in all views, fixed-panel bounds, resize hints,
provisional body/tail intervals, interrupted tails, Quiet before off, late Onset,
excluded responses and real zero latency. One initial fixture assumption failed:
its supposedly too-narrow 160 px viewport still admitted the sample caption;
the explicit non-fitting case now uses 120 px. No production change was needed
for that fixture correction.

Two owned-FX snapshots show inline captions and an AUDIO fallback using synthetic
responses. These fixtures substitute host clocks/pointer dimensions and are not
concurrent-callback, detector-accuracy or complete visual/performance acceptance.
The local source set was subsequently loaded on both working instances; MIDI event
hashes and all BloomScope parameters were preserved. Runtime sampler MIDI CC
values naturally changed during playback and were not restored to stale values.
The project was not saved; no release was published.

Checks: 326 repository pytest cases, 207 BloomScope unittest cases, 48 arithmetic
checks and header/diff lint. Command totals overlap; native assertions are separate.

## 0.1.10 selection-color patch

Selected-response fill uses the MIDI accent independently of landmark colors.
The actual-source native UI fixture passed **92 assertions with zero failures**,
including blue `#80C8FF` fill at unchanged 0.28 opacity, coral `#FF7B72` landmark
styling, and the unchanged unselected-fill branch. The two updated source contracts
first failed against 0.1.9, then passed with the palette call corrected.

Checks: 324 repository pytest cases, 205 BloomScope unittest cases, 48 arithmetic
checks and header/diff lint passed. These command totals overlap. No detector,
measurement or parameter-slot changes were made. Earlier 0.1.9 reports below
describe their own checkpoint.

## 0.1.9 release acceptance

The 0.1.9 UX has no response-details popup or Response/Batch table. Click
holds only visual publication; a second data-area click/Esc resumes. Timing uses a
blue MIDI gate/duration above audio latency/release segments below the time axis.
Landmark keys append to the existing Peak/RMS legend, without an extra band, opaque
landmark badges or crossing leaders. MIDI-strip labels include note-on velocity
as `E4 (69)`; velocity plateaus inside the plot have heads/lines without text.

The actual-source native UI fixture completed **87 assertions with zero failures**
in REAPER 7.86; the repository source/model suite passed **324 pytest cases**,
**205 BloomScope unittest cases**, 48 arithmetic checks and header/diff lint.
Command totals overlap; they are not additive unique-test counts.
The native fixture covers shared-legend anchors/wrapping, below-Floor Quiet,
coincident First/Max keys, strip label formatting, text-free plateau rendering,
rejected joint frames and held capture-risk context, alongside the earlier snapshot
checks. Before the review fixes, five assertions failed in a 69-assertion run.
A separate actual detector/capture diagnostic first reproduced two marker/Peak
representation mismatches: dedicated RMS First versus raw Peak, and the weaker
channel's instantaneous sample at linked Max versus its plotted hop Peak. After
the approved graphics-only projection, an observer of actual `line_series` drawing
primitives passed **78 assertions** across Stereo/Overlay/Split and 900/1099/1600 px
widths. Detector times/amplitudes remained unchanged. Gap/interior/right-edge cases
are covered; out-of-domain markers are hidden rather than clamped to an absent line.
The unchanged detector suite passed **221 native assertions**. These synthetic runs
use explicit host clock substitutions; they do not certify concurrent callbacks.

Three 1760×900 full-canvas screenshots show a deterministic stereo/MIDI scene driven
through actual `cal_sample`/`capture_sample` functions with an 8 kHz synthetic clock.
All three responses supplied eligible onset/release measurements. The custom coral
accent is a user override, not a changed default. Only host preset/window chrome was
cropped. The images illustrate UI, not a sample-library benchmark or broad visual
acceptance. The user's existing instances/project were not recompiled or saved.

## Earlier 0.1.9 click-inspection revision

The interaction now opens a held visual snapshot by clicking a response/member/
landmark, without changing manual Freeze or pausing acquisition. P4 no longer has
Pinned/Unpin/Details controls. Outside click/Esc returns to fresh publication.
Measurement settings remain accessible through the context menu with measurements
disabled and no gestures; that settings-only popup does not hold the view.

The revised native UI fixture completed **51 assertions with zero failures** in
REAPER 7.86. It embeds the production snapshot-publication block with explicit
synthetic clock/pointer substitutions. Acceptance includes all eight audio ranges,
MIDI records/segments, calibration values and median/count cache remaining unchanged
through raw-ring wrap. A separate real-engine synthetic response completes while
publication is held, then exposes its valid release on dismissal. Manual Freeze,
reset/rate/settings invalidation, input suppression and disabled-state settings
access are also covered. The settings-access regression first failed one of 49
assertions, then passed after fixing disabled-state drawing/dismissal.

The source suite at this checkpoint passes **313 repository pytest cases**. Native
clock-driven tests are not proof of every concurrent host callback or PDC behavior.
Before each host run, reset the probe namespace's counters: a compile failure must
not inherit stale success values from a previous probe.

## Earlier 0.1.9 response UI and detector checks

The response work replaces the bounded Early peak with separate First peak and
whole-response Max peak, and replaces live-duration batch values with finalized
per-metric eligibility. Legacy reports below describe their original releases;
they do not establish acceptance of the changed detectors or UI.

On Windows / REAPER 7.86, the updated actual-source calibration fixture completed
**221 assertions with zero failures**. Its 26 steps include a non-hop-aligned
short pulse, an earlier crest confirmed after Quiet, Stop/resume without a batch
reset, an audio rebound without another note-on, independent onset-setting reset,
latest-note/post-off timeouts, and 44.1/48/96/192 kHz crest scenes with different
block partitions. Timeout scenes explicitly use a synthetic 8 kHz clock to keep
the GUI-driven workload bounded; the host audio-device settings were unchanged.
The two newly discovered boundary defects first reproduced as **2 failures in
170 assertions**, then passed after the targeted fixes.

The updated actual-source UI fixture completed **39 assertions with zero failures**:
segment-backed response selection, per-metric medians, click pin/Details, offscreen
modal subject retention, dismissal/input suppression, native viewport/font checks,
direct independent Quiet control, rejected-frame context, audio-only status,
startup-batch exclusion, explicit provisional elapsed-span references and separate
waiting-for-off/latest-audio context. A hover-retained response leaving the plot while the
pointer remains in P4 first reproduced as one failure, then passed after selection
was retargeted to the newest visible response outside a modal. At the 360 px test
width, the bounded worst-case text
`30000.0 ms n=512` measured 89 px against a 117 px value cell. This is native font
and synthetic UI evidence, not a dense real-instrument performance result.

Both fixtures ran on muted disposable tracks with master send disabled. Python
checks separately passed 189 BloomScope unittest cases, 48 arithmetic checks and
308 repository pytest cases at this checkpoint. Source/model checks are not native
JSFX compilation, and some arithmetic cases are also collected by pytest.

Build the updated fixtures explicitly outside the repository:

```bash
python3 tests/bloomscope/build_calibration_host_probe.py <external-output.jsfx>
python3 tests/bloomscope/build_timing_host_probe.py <external-output.jsfx>
```

Calibration namespace: `BloomScope_Calibration_Probe_v1`, completion magic **9719**.
UI namespace: `BloomScope_Timing_Probe_v1`, completion magic **9819**. Both use
cells 1/2 for assertion/failure counters and failing assertion indices from cell 32.
Neither fixture is installed through ReaPack. Do not run them as working effects.

The generated-index guard is intentionally pending: 0.1.9 is unreleased and absent
from `index.xml`. Do not hand-edit that generated file to make the guard pass;
release indexing must validate the final runtime set through the normal CI workflow.

## Running the source/model suite

Run from the repository root; Python 3 standard library is sufficient. Lua 5.4
runs the actual companion action against a small host stub; without Lua those
cases skip explicitly. CI installs Lua and executes them.

```bash
python3 tests/bloomscope/lint_header.py
python3 -m unittest discover -s tests/bloomscope -v
python3 tests/bloomscope/test_bloomscope_math.py
```

The separate arithmetic script uses plain assertion functions and must run in
addition to unittest discovery. It covers hop partitioning, detector math, memory
capacity, history ownership, snapshots, smoothing, grid logic and source wiring.
Its isolated-note metric formulas are experimental arithmetic models, not claims
that automated per-note metrics are implemented in the plugin.

Unittest covers bounded note capture/pairing, loop splitting, actual Lua-action
lifecycle under a stub, source contracts for views/guides/help and public packaging.
The measured standalone first-note loop-wrap reproduction is a passing regression: a
wrap ends the segment but not the notes, so the note keeps its measured onset and its
note-off still pairs. It was an expected failure until that pairing was corrected —
do not turn it back into one by weakening the reproduction.

## Velocity overlay checks

`test_bloomscope_velocity.py` covers the independent 0..127 transform, Split
geometry, window/future-event clipping, open/truncated/unmatched events, per-note
chord values, opt-in menu wiring, snapshot-only rendering and conditional axis
space. These are Python models and actual-source contracts, not native JSFX
execution. Visual acceptance needs Timing/Velocity comparison with a single
note, a phrase and nearby chord velocities, plus all three views, guide modes,
Freeze/Clear, narrow windows and dense MIDI rows.

## Palette checks

`test_bloomscope_palette.py` checks a bounded text-parser model, exact RGB values,
comments/whitespace, invalid values, repeated bindings, GUI-only load/reload,
shared MIDI rendering and the absence of capture-reset or file-writing paths.
These source/model checks do not establish native file-search or graphics behavior;
verify the user override and Reload colors in REAPER before release.

## Local velocity-strip preview — 2026-11-27

The opt-in third MIDI display retains Timing=0 and Velocity gate=1; preview=2
adds pitch labels and on/off heads at each velocity plateau while keeping the
lower strip. Source/model checks cover menu indices, snapshot-only drawing,
real versus clipped/open/truncated events, bounded label scratch/collision
suppression and panel-edge head placement over all 128 velocity values.
The palette default is now light blue, with coral still accepted as an override.

On Windows / REAPER 7.86, the edited effect loaded and an Overlay instrument
playback snapshot showed the duplicated note glyphs above the unchanged lower
strip. Pixel inspection counted 1323 exact RGB 128/200/255 pixels in the sampled
plot/strip region with the light-blue user override. Capture was frozen and
playback stopped; master mute was preserved, and temporary Repeat/cursor changes
were restored. This is a local unreleased smoke check, not broad visual
acceptance: Split, velocity 127, dense chords, other guide modes and performance
still require host checks. Recompilation discarded the earlier capture/batch.

A follow-up local revision computes the marker size once before any MIDI
renderer, so plateau and lower-strip heads use identical row-bounded glyphs.
Both status rows share a 16-pixel font; the audio row starts with Audio amplitude
and omits whole fields at narrow widths. The popup groups MIDI display, MIDI
guides, Gesture timing and Colors, without duplicating control-bar actions.
The updated source/model suite has 186 cases (no expected failures), plus
46 arithmetic checks. An Overlay playback screenshot showed the shared small
heads and both status rows; a native popup screenshot showed the four groups.
Native dispatch of every submenu action and dense/Split/narrow acceptance are
not established by those screenshots.

## Selected-response review — 2026-11-27 (local, unreleased)

The shared guide raster now matches the arrow raster. Before the fix, one
sampled full-screen frame had the off-head vertex at x=1338 and its dashed guide
at x=1337. In a subsequent FX-only frame, both were at client x=179; the head
vertex was on row 277 and the following guide dashes on that same column.

The timing row has explicit normal-font labels and MIDI-coloured point/median
pairs with one unit. O/P/Q circles/letters share the MIDI palette. Batch counts,
ranges, skipped events and detection settings remain in tooltips; Details now
has only the Response content. No calibration formulas or capture buffers changed.

The updated actual-source native UI fixture completed **62 assertions with zero
failures** in REAPER 7.86. Checks include median-pair strings, selection bounds,
invalid-frame fill suppression, popup scrolling/dismissal and the non-interactive
former tab heading. Its temporary track had master send disabled and was muted;
the track and installed probe file were removed afterwards.

A separate muted instrument capture was inspected in Stereo, Split and Overlay.
FX-only snapshots showed the selected response's blue gradient under the audio,
unchanged L/R contour colours, blue timing values/landmarks and a single-unit
median display. Temporary view changes were restored to Stereo; playback stopped,
Freeze remained on, cursor restored and master mute preserved. These sampled
frames do not establish the complete dense/narrow/RMS-only/live-hover matrix or
performance. Source/model checks: 186 unittest cases (no expected failures)
and 46 arithmetic checks. Recompilation discarded the previous history/batch.

## No fixed Details button — 2026-11-27 (local, unreleased)

The timing row no longer reserves or paints a permanent Details button. The
conditional +more field still opens Response when whole value pairs do not fit.
The actual-source native UI fixture passed 63 assertions with zero failures,
including +more opening and existing modal/scroll/dismissal checks. An FX-only
snapshot confirmed the wide row has no Details button. Parameters were preserved
through recompilation; history/batch were cleared. Source/model checks: 165
unittest cases (no expected failures) plus 48 arithmetic checks.

## Generated-index release guard

After `reapack-index --commit`, deployment runs:

```bash
python3 tests/bloomscope/check_indexed_release.py
```

This compares the current version's installed file set and pinned Git runtime
sources with the package being published. It rejects omitted includes and stale
same-version snapshots before pushing the generated index. Package-wide effect
header metadata is excluded from the runtime comparison because ReaPack permits
`@about` updates without a new version. The includes still compare byte-for-byte.
Unit fixtures cover missing velocity/palette files, stale pins and metadata-only
changes. This guard is not JSFX compilation or native-host acceptance.

## Native probe

```bash
python3 tests/bloomscope/build_loop_host_probe.py <external-output-directory>
```

The builder copies actual MIDI/capture/loop EEL2 into a deterministic JSFX driver,
substituting host read-only variable names only. Load the result in REAPER on a
disposable track with master muted, outside any working companion session: it
reserves shared-memory slot 63. No native probe is installed through ReaPack.
Read the completion magic and assertion/failure counters described in
`bloomscope/docs/loop-companion.md`. Generation alone is not an executed test.

## Initial ALPHA host smoke — 2026-11-17

REAPER 7.86/x64 on Windows 11, WASAPI Shared at 48 kHz, isolated disposable
project with master muted. No real sampler or external input was required for
these synthetic tests; they do not establish cross-platform/instrument coverage.

- The published source set loaded, and the actual-source native acquisition/loop
  probe completed **113 assertions with zero failures**.
- Matching companion token/nonce handshake succeeded; after the final recompile,
  one sampled run showed **17 completed splits and zero queue overflows**.
- Stereo audio-only and Overlay/Split with a three-note chord were visually
  inspected. Freeze held the plugin's client/plot/status pixels unchanged while
  transport and passthrough continued. Clear discarded the frozen history; the
  audio-only layout recovered without a permanent empty MIDI strip.
- Before/after observers recorded **1699 matching MIDI messages and matching
  rolling hashes**, including a frozen interval. These are bus-0 tests.
- Nonzero stereo audio passed through; the maximum directly observed sample delta
  between observers was **3.0531133177191805e-16**. This is not a claim of live
  double-precision bit identity, nor a newly repeated rendered-null test.

The tests use synthetic signals, not evidence of every articulation or library's
behavior. Screenshots and disposable host fixtures are not shipped with the package.

## Velocity/palette UI review — 2026-11-26

The full feature set first ships in 0.1.5; the earlier local prototypes shared
0.1.4 with a checkpoint that ReaPack indexed separately.

The maintainer reviewed the local velocity-gate display, MIDI palette and axis
presentation during instrument playback on Windows / REAPER 7.86. A native
client-window snapshot in Overlay confirmed the coral user override as RGB
255/107/107 while the source default was still blue, establishing user-file
lookup for that run. Pixel inspection found the velocity-127 tick and the
0-dBFS top border on the same raster row. The final presentation keeps the
axis line neutral and removes only the 0/127 outward ticks, not their labels.

This is bounded UI/file-lookup evidence, not broad host acceptance. Dense-chord
stress, all velocity/guide/view combinations, native Reload colors without a
history reset, malformed native file cases and the performance matrix still
need dedicated host checks. Full recompiles during review reset history.

## 0.1.6 calibration prototype checks — 2026-11-26

`build_calibration_host_probe.py <external-output.jsfx>` embeds the actual
calibration engine and statistics function, substituting only read-only host
rate/state/block variables. Its separate namespace is
`BloomScope_Calibration_Probe_v1`; completion magic 9166 and assertion/failure
counts use cells 0/1/2; failing assertion numbers start at cell 32. Run it only
as an explicitly disposable FX, not as part of the installed package.

On Windows / REAPER 7.86, the extended native synthetic probe completed **119
assertions with zero failures**. Cases cover a short response quiet before off, a long
post-off tail, audio beginning after off, overlapping gates, an interrupted
trial, two-trial batches with known medians, analysis-queue overflow and a quiet
short response with coincident off/next-on. A waveform zero crossing exactly at
off does not invalidate a real tail. One-sample zeros do not pass quiet
confirmation, and opposite-polarity stereo channels do not cancel. Gesture cases
cover overlapping gates as one trial, final matched release despite stray offs,
new isolated trials after final quiet, internal confirmed quiet episodes,
latest-note response waiting/timeout, final-off waveform zero and unit-switch
batch reset. A confirmed internal quiet interval must remain detectable while
waiting for a newly joined note's response; it labels the gesture as multiple
episodes without rejecting aggregate measurements. Exclusion diagnostics distinguish
held gates, newly overlapping notes and lost analysis events.
These execute native EEL2 from a deterministic GUI driver: they do not prove
real callback ordering, PDC reference accuracy, performance or a library's delay.

The earlier sidebar build compiled and rendered, and the optional context action
supplied the real track name. That sidebar build rendered with a black panel,
enlarged text and a live name/token/nonce handshake in a 1442 x 868
client window, while stopped with the master muted. This empty-batch visual
check does not establish dense-result layout or real-instrument gesture timing.
Non-isolated phrase playback was not reported as clean per-note latency. Probe
tracks were removed and temporary generated sources retained outside the repository. The prototype's dense/short layout,
full selection/reset/freeze matrix, real isolated-library calibration and
long-session capacity behavior still need dedicated host acceptance.

## Timing UI simplification probe

`build_timing_host_probe.py <external-output.jsfx>` flattens the actual package
initialization/includes into a standalone GUI fixture, omitting real DSP callback
pipelines. Mouse inputs and viewport dimensions are rebound for deterministic
hit/fit tests. It uses `BloomScope_Timing_Probe_v1`; cells 0/1/2 contain magic
9226, assertions and failures, with failing assertion indices at cell 32.
Cell 8 selects an excluded final trial; cell 9 opens the popup (0 closed,
1 Batch, 2 Response); cell 10 forces an early-peak hover. Cells 100–104 expose
tooltip visibility, identity length, dwell, marker and buttons; 105–111 expose
painted row fields, overflow, plot width, row positions and popup/tab state.

On Windows / REAPER 7.86, the actual-source fixture completed **55 assertions
with zero failures**: segment-safe binary trial lookup, all visible landmarks
without clicking, O/P/Q and status-field rendered tooltips, optional pin/unpin,
hover retention when moving to the status row, full-width layout with 26-pixel
row reservation, compact/overflow field fitting at native font metrics, popup
edge handling, Esc/Close/outside dismissal, no click/wheel replay through modal
controls, scroll/tab reset, Q clamping above its actual threshold, formatting,
missing-quiet explanation and rejected-frame clearing. Live tooltip readings stay
single paragraphs: the shared renderer treats newline-separated samples as
alternate readings, not a multi-line reserve. The probe checks actual tooltip
visibility so a correct string that is never painted is not a passing result.

A 1200 x 731 native client snapshot showed three simultaneous O/P/Q sets,
grouped MIDI highlighting and the audio status row above the new MIDI-to-audio
row, with all four timing values, Pinned identity and Details. The Stereo plot
width was 1142 pixels, with no sidebar. A second snapshot showed the centered,
opaque Details popup over the unchanged full-width plot, with batch values and
detection settings and no overlapping rows. Native geometry checks also bind
640 x 360 and 360 x 360 viewports; these are not screenshots of resized host
windows. This is synthetic UI evidence, not a measured instrument response or a
dense-session performance claim. Generated probes and screenshots stay outside
Git/ReaPack.

## Host acceptance still needed

Source assertions, Python models and Lua stubs do not compile JSFX or prove host
callback ordering. A release smoke test must load the packaged source set, exercise
audio/MIDI and all three views, Freeze/Clear, and the matching companion handshake.
Full acceptance additionally needs rate reinitialization, SysEx/nonzero-bus routing,
long storage/seek stress, multiple instances/project tabs, CPU measurement and the
complete narrow/dense layout matrix. See the package's documented ALPHA limits and
repository Issues/Discussions for current follow-up work.
