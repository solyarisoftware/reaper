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
One standalone first-note loop-wrap reproduction is an intentional expected failure:
valid companion context corrects that case, but standalone capture still does not.
Do not remove the expected failure by weakening the reproduction.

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

## Host acceptance still needed

Source assertions, Python models and Lua stubs do not compile JSFX or prove host
callback ordering. A release smoke test must load the packaged source set, exercise
audio/MIDI and all three views, Freeze/Clear, and the matching companion handshake.
Full acceptance additionally needs rate reinitialization, SysEx/nonzero-bus routing,
long storage/seek stress, multiple instances/project tabs, CPU measurement and the
complete narrow/dense layout matrix. See the package's documented ALPHA limits and
repository Issues/Discussions for current follow-up work.
