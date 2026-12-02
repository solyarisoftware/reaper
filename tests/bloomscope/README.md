# BloomScope tests

## 0.1.12 compact monochrome display

The actual-source native UI probe checks 12 px lane geometry, private GUI memory,
corner-linked badge anchors/hit regions, font restoration, labels and unchanged
selection/publication. The detector and Repeat probes are independent. The
`test_bloomscope_compact_ui.py` contracts cover fragmented dash phase, shared
raster columns, bounded per-instance scratch and pitch/velocity label separation.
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
guides, MIDI→audio timing and Colors, without duplicating control-bar actions.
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
