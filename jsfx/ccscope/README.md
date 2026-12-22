# CCScope — MIDI CC oscilloscope and fader tester

> [!NOTE]
> **BETA** — the behaviour is defined and documented, and the parameter numbering is frozen for
> the `0.x` line: a parameter is appended, never reordered, so presets keep their numbering.
> Behaviour still changes between releases, and every change is a line in the
> [changelog](CHANGELOG.md). Maturity levels: [CONTRIBUTING](../../CONTRIBUTING.md#maturity-levels).

A JSFX for REAPER 6.37 or newer. It shows what a MIDI controller actually sends: the shape of
the movement over time, one fader bar per active CC, and how fast and how regularly each CC
transmits — on each MIDI channel separately.

![CCScope tracing four faders and a switch: step traces, dashed holds for the value still held, bars and live metrics](ccscope.gif)

Recorded in REAPER with **CC 1 and CC 11 on channel 1**: one colour per CC, the graph and the
fader bars updating live, the three metric columns changing with the movement, and the hover
panels explaining a reading. The static screenshot used by ReaPack is
[`ccscope.png`](ccscope.png).

## What it does

- **Two display modes**: a scrolling time graph (1–30 s window, labelled axis) and one fader bar
  per active CC with its current value.
- **A literal graph**: a mark is an event the controller sent, and the line between two marks is
  the value held in between — a step, never a diagonal through values that were never sent. After
  the last event the held value continues dashed, because there the drawing is an inference, and
  it keeps being drawn -- from the left edge -- after that event scrolls out of the window. A
  circle marks every received event in all three DOTS modes, even in dense streams; markers
  are never replaced by vertical ticks. **Points only** draws no step or tail. Only the step
  is decimated, and the status line says by how much.
- **Per (CC, channel)**: the same CC number on different channels is shown and measured as its
  own row — same hue per CC, a different shade per channel. The CC filter and the channel filter
  are independent and combine: one CC, one channel, or one CC on one channel.
- **Three measurements per row**, over exactly the last second: **Messages**, **Motion**,
  **Timing**. Resting on a visible metric explains its reading on screen.
- **Rows below or beside the plot**, so a window that is wide and short can still show every
  pair. In a narrow window the labels go first and the status line says what does not fit.
- **FREEZE** stops acquisition (MIDI keeps passing through) so a reading can be examined;
  **CLEAR** wipes history and metrics.
- **A status line under everything** says what the plugin is observing — `Waiting`,
  `Receiving`, `Idle` or `Frozen` — with the streams, channels and messages per second of the
  current selection, and the warnings when rows or the beside layout do not fit. The state word
  brightens while messages are arriving and dims when nothing has ever come. The package version
  sits at the right edge.
- **A control bar instead of REAPER's sliders** — `CC`, `CH`, `WIN`, `DOTS`, `ROWS`, `FREEZE`,
  `CLEAR` at the top of the canvas. Click a cell to open its list, the wheel steps the value, a
  right click restores the default. The parameters stay automatable, saved in presets and listed
  under **Param**.

### Colours and names: the CC table

There is no palette to choose. `ccscope_cc_table.jsfx-inc` — installed next to this
file — is the table, and it is meant to be edited: one line per CC, a colour and a
short name.

```
cc_fallback( 0, 0xff4d4d);          // one slot of the ladder, slot 0..15
cc_entry(  1, 0xff4d4d, "mod");     // CC 1, every channel, called "mod"
cc_entry_ch(11, 4, 0xff0000);      // CC 11, channel 4 only, exactly that red
```

Every CC from 0 to 127 is listed, so you can find the line instead of remembering
the number. `-1` leaves a CC on the ladder, the sixteen colours in the first block,
by `(cc - 1) mod 16`: the ladder is the same set the table assigns from, so an
unlisted CC cannot end up looking like a listed one. The sixteen were measured to be
far apart on a black background and bright enough to read as a line one pixel wide.

The channels of one CC are four shades of its colour — base, darker, lighter and
muted. A shade moves luminance in linear light and never below a floor, because
multiplying the red, green and blue channels directly buries a blue in the
background. A channel named with `cc_entry_ch()` is drawn exactly as written, with no
shade.

Editing the file does nothing until the effect is reloaded (bypass and unbypass it):
the table is read once, at start-up, and reloading restarts the event ring, so the
last seconds of history are lost with it.

The name is what the status line calls the stream when there is exactly one, and what
the rows would call it; an empty name reads as `CCnn`.

#### Setting your own colours

**Where the file is.** It sits next to `ccscope.jsfx` in the folder REAPER loads the effect
from — `Effects/<category>/` inside the resource directory, which REAPER opens with *Options →
Show REAPER resource path in explorer/finder*. A ReaPack install puts it in `Effects/solyarisoftware reaper/jsfx/ccscope/`; a
manual copy can be anywhere under `Effects/`, and if you keep both, REAPER lists both.

**Which line to write.** Three ways to give a CC a colour, in increasing order of how much you
want to say:

| you want | write | what happens |
|---|---|---|
| one colour for a CC, every channel | `cc_entry(74, 0x2dd4bf, "cutoff");` | the other three channels are shades of it |
| that exact colour on one channel | `cc_entry_ch(11, 4, 0x00ff00);` | wins over the CC line and is drawn as written, with no shade |
| to move a whole family of CCs | edit the `cc_fallback()` block | every CC left at `-1` follows its slot |

**Two things to know before choosing a colour.** The sixteen ladder colours are measured to be at
least dE00 15 apart on black, which is what separates "two colours" from "two shades"; a colour
you write yourself has no such company, so two CCs can end up looking alike — the row label is the
identity, never the colour. And a dark custom colour fights the channel shade: the darker variant
is floored at relative luminance 0.12 (contrast 3.4 on black), so it is lifted towards white and
can come out *brighter* than the base. When the exact colour of a channel matters, write it with
`cc_entry_ch()` rather than relying on a shade.

> [!IMPORTANT]
> **Updating the plugin.** ReaPack reinstalls a package's files on every update and does not notice
> that one of them was edited — the request for per-file protection is still open at
> [cfillion/reapack#48](https://codeberg.org/cfillion/reapack/issues/48) — so a table edited inside
> a ReaPack-managed folder is replaced by the next update. Keep your tuned copy in your own folder
> under `Effects/`: the ten files (the effect and its nine includes), in a folder ReaPack does not
> own. That table survives every update, and the stock one stays free to change.

### The status line

One line under the canvas, in four states:

| state | when | what it means |
|---|---|---|
| `Waiting` | no pair of the selection holds any data | nothing has been received yet, or `CLEAR` wiped it |
| `Receiving` | at least one pair has a message in the rolling last second | the selection is speaking |
| `Idle` | pairs hold data, none in the last second | it spoke, then went quiet |
| `Frozen` | `FREEZE` is engaged | acquisition is paused; what you see is not a current observation |

The state word brightens as it goes from `Waiting` to `Receiving` and turns amber on `Frozen`, so
the answer to "is anything coming?" is visible before the wording is read. Colour never carries a
state on its own; the word always says it too.

Two numbers follow: **streams** (pairs with a message in the last second), **channels** (distinct
channels among them) and **msg/s** (their total). All three describe the **selection**, so with a
CC filter or a channel filter they describe the filtered set, not everything arriving at the
track. They are computed every 100 ms, never per rendered frame.

When the window cannot hold everything, fields are dropped in a fixed order: first the version at
the right edge, then the note after the state, then the channel count, then the stream count. The
two warnings — `showing N of M pairs` and `rows beside need a wider window` — are never dropped.
`CLEAR` returns the state to `Waiting`, because nothing has been received since.

Two limits worth knowing: the per-pair metrics buffer holds 500 events in the one-second window,
so a pair transmitting faster than that saturates at 500 msg/s and the aggregate sums those
saturated values; and a selection larger than the rows on screen is exactly what the
`showing N of M` warning is for.

### What the numbers mean

| | what it says |
|---|---|
| **Messages** | received MIDI CC messages in the last second, including repeated identical values — not distinct values or physical movements |
| **Motion** | sum of absolute CC value changes associated with messages in the last second, in CC units/s; rated slow, moderate, brisk, fast. This is MIDI value travel, not physical fader speed; intentional movement, noise and jumps can all contribute |
| **Timing** | raw consecutive message intervals as **p50/p95 in ms**, with **n** intervals; hover for min/max, coincident timestamp percentage and explicitly secondary gap-filtered jitter. There is no Timing quality grade |

All three use the rolling **last second**, independently of the plot's **WIN**. **FREEZE**
keeps the same instant for the rows and their help, not a new wall-clock reading.

- **Messages** has no quality scale. Ten identical messages count as ten, but add no Motion.
  More messages do not establish finer value resolution or better hardware.
- **Motion** measures travel in 7-bit CC units (values 0–127), not percent. For example,
  60 → 65 → 70 → 75 contributes 15 units; 60 → 70 → 60 contributes 20, despite ending
  where it started. The first-ever message contributes zero; later deltas can refer to a
  previous message outside the one-second window. `0 u/s` means no measured value travel,
  not necessarily a motionless physical fader.
- **Timing** keeps **zero intervals and long pauses**. Both endpoints must be in the
  closed window `[now - 1 s, now]`. It walks acquisition order, not sorted timestamps:
  negative timestamps and out-of-window events break adjacency; a negative delta is
  excluded and its current event starts the next interval. Timestamp zero is valid.
  p50 is the median and p95 the 95th percentile. For sorted eligible intervals `d[1..n]`, **p50** is `d[ceil(0.50*n)]` and **p95** is
  `d[ceil(0.95*n)]` (nearest rank, no interpolation). `n/a` means no eligible interval;
  one interval is shown, but small **n** is weak evidence. The row reads
  `10.0/10.0ms n=99` for 100 messages spaced 10 ms apart.
- **Coincident** is the percentage of raw intervals equal to zero: `100 * zero_count / n`.
  It means equal **host-observed timestamps**, not physical simultaneity or a device fault.
  Ten batches of ten messages spaced 100 ms apart have 99 intervals: 90 zeros and 9 pauses.
  They show p50/p95 `0.0/100.0ms`, coincident `90.9%`, despite the same 100 Messages as the
  uniformly spaced example. Repeated identical values can give Motion zero in either case.
- **Secondary filtered jitter**, available in Timing help only, is population standard
  deviation after keeping raw intervals `<= 4 * min(raw)`. Its own **n** is the accepted
  count; fewer than four give `n/a`. If the minimum is zero, only zeros pass, so filtered
  jitter can be zero even with large raw pauses. This heuristic must not hide those pauses
  in the primary raw statistics. It can exclude intentional gestures as well as gaps.

Only Motion has a descriptive scale (not a grade): **slow** ≤15, **moderate** >15 to 40,
**brisk** >40 to 70, **fast** >70 CC units/s, selected by the displayed integer.

Timing describes the received stream, not the isolated contribution of the device,
transport or host. It is **not latency, a guaranteed bound or a hardware-quality grade**.
Devices that send only when values change also vary their spacing with the gesture. Motion
cannot distinguish intentional gestures from noise or jumps. No incoming messages do not
establish that a stationary fader is noise-free.

Timing refreshes for each drawn row at the frame's one-second cutoff; help uses that row's
complete cached reading, not a new computation on hover. The buffer retains at most **500
messages per pair** (at most 499 intervals); faster streams can be under-represented. Freeze
pins the cutoff and stops acquisition/pruning, so the reading and its help remain a snapshot.

Labels, values with their units and descriptive words are all **left-aligned** at fixed
positions, in both layouts and compact tiers. Changing the number of digits never moves
another field; each pair still occupies one row.

### Row identity and value

Hover **CCnn/CHnn** for stream identity: `CC00/CH01` means controller number 0 on MIDI
channel 1. CC numbers range from 0 to 127; channels from 1 to 16. Leading zeroes are only
formatting. Label, bar and value share a CC base color with a channel shade; colors and
shades can repeat, so the text identifies the pair. None of these identifies a physical device.

Hover the **colored number or its bar** for the same stored-value explanation. It is a
7-bit MIDI value, 0–127, not percent or physical fader position. Idle and Freeze retain the
stored value; Clear resets it to zero without confirming that the device sent zero. Even
at zero the bar keeps a small visible stub. These targets remain available when the metric
fields report no activity or only show Messages.

### Reading hover help

Help uses **16 px text**, an **18 px title** and an **opaque black background**, wrapping
within a panel up to 520 logical pixels wide. A compact live-reading section is followed by
**Description:** and the general explanation; only the space needed by its possible states
is reserved, rather than a fixed block of empty lines.

Rest on a row identity, colored value/bar or metric cell for about **400 ms**. Moving to a
different pair or subject restarts the wait; leaving the target dismisses help immediately.
The number and its bar share one subject and a stable anchor; the gap between them is not a target. Each panel is anchored to its cell, not the
moving pointer, and shows its current reading, definition/unit and descriptive scale. The
count-only layout exposes **Messages** only. The consolidated **no activity** sentence is also
a Messages target: it explains zero messages without inventing Motion or Timing readings.
`n/a` has its own insufficient-data explanation. Gaps and blank right-hand space are not targets;
the sample count belongs to Timing in every tier that shows it. **`n` counts intervals,
not messages**; the secondary filtered count can be smaller than the raw count. Open control-bar lists
suppress help.

Help wraps and stays inside the canvas, choosing above or below the cell according to space.
Its geometry stays fixed per metric at a fixed viewport as values and categories change.
If the full explanation cannot fit, a compact definition/current meaning points back to this
README instead of showing the complete legend. If even that cannot fit (including canvases
narrower than 252 logical pixels), no panel is drawn.

## The hardware it was written for

![A four-fader MIDI controller](controller.jpg)

Four faders and four switches, each fader on its own CC (1, 11, 17, 21) — the device this plugin
was written for. Photo and review are mine —
[Amazon.it](https://www.amazon.it/dp/B0FT2DSFHN).

It answers a question a MIDI logger does not: **how fast, and how regularly, does this
controller actually send?** That is `Messages` per CC and per channel, and it is what makes the
plugin useful beyond faders — to check a rate limit in a JSFX of your own, for example.

## Install

> [!IMPORTANT]
> The `jsfx/ccscope` package has a new ReaPack identity; the code version is unchanged.
> Use the [recommended clean reinstall](../../docs/jsfx-package-migration.md#recommended-clean-reinstall),
> preserving customized CC tables and then checking old project instances.

Via ReaPack: *Extensions → ReaPack → Import a repository*, paste
`https://github.com/solyarisoftware/reaper/raw/master/index.xml`, then synchronize. The package
is in the `ccscope` category. Install it from ReaPack rather than copying `ccscope.jsfx`
alone: the plugin is one conductor plus its `.jsfx-inc` companions, and a missing include is a
plugin that will not load.

## Feedback, roadmap and history

- **Bugs and defined changes** — [issues](https://github.com/solyarisoftware/reaper/issues):
  a bug report with reproduction steps, or an `enhancement` issue with completion criteria.
- **Ideas and design questions** — [Discussions › Ideas](https://github.com/solyarisoftware/reaper/discussions/categories/ideas).
  That is where the roadmap is: what is being considered, what was decided and why. How to
  report is in [Discussion #16](https://github.com/solyarisoftware/reaper/discussions/16), the
  full guidelines in [CONTRIBUTING.md](../../CONTRIBUTING.md).
- **Forum** — the plugin started in the REAPER forum thread
  [CCScope — MIDI CC oscilloscope](https://forum.cockos.com/showthread.php?t=304766), announced
  at 0.7.4 in [post #21](https://forum.cockos.com/showpost.php?p=2972028&postcount=21).
- **History** — [CHANGELOG.md](CHANGELOG.md), one line per notable change.
- **Proposal, not implemented** —
  [Device testing](docs/device-testing.md): possible Hold/Sweep sessions for hardware
  evaluation, discussed in [Discussion #11](https://github.com/solyarisoftware/reaper/discussions/11).
