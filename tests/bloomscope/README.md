# BloomScope tests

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
