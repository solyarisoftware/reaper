# StagePan

**Move and narrow stereo instruments on a virtual stage.** A stereo combined panner for REAPER.

A wide piano sounds great on its own, but now the singer needs room in the center. With StagePan you can narrow the piano and move it left while keeping both sides of the recording in the mix.

![StagePan with both inputs on the left: L at 80L, R at 20L, midpoint tick at 50L and width at 30%.](stagepan.svg)

**Drag down to narrow. Release, then drag the white midpoint tick sideways to move.** Double-click the empty ruler to hear the original again.

[Install](#install) · [Orchestral presets](#orchestral-starting-points) · [Quick start](#quick-start) · [Musical examples](#musical-examples) · [Mouse guide](#mouse-guide) · [FAQ](#faq) · [Technical reference](TECHNICAL.md) · [Feedback](#feedback)

> [!NOTE]
> **[BETA](../../CONTRIBUTING.md#maturity-levels) · 0.4.0** — Presets and parameter order stay compatible throughout the remaining 0.x releases. [Changelog](CHANGELOG.md)

## Install

> [!IMPORTANT]
> The `jsfx/stagepan` package has a new ReaPack identity since the 0.3.0 migration.
> Use the [recommended clean reinstall](../../docs/jsfx-package-migration.md#recommended-clean-reinstall),
> then check and replace instances in existing projects.

1. In REAPER, choose **Extensions → ReaPack → Import a repository** and paste:

   ```text
   https://github.com/solyarisoftware/reaper/raw/master/index.xml
   ```

2. Choose **Synchronize packages**. In **Browse packages**, search for **StagePan**, choose **Install**, then **Apply**.
3. On a stereo track, add **JS: StagePan** after the instrument or recording.

[No ReaPack? Install manually](#manual-installation)

## Orchestral Starting Points

StagePan 0.4.0 includes **113 Modern orchestral presets in one optional library**. ReaPack downloads `StagePan-Orchestra-Modern.RPL`. Import it once from the **+** preset menu. Back up your user presets first.

[Get and import presets](PRESETS.md) · [Compare stereo placements](PRESETS.md#stereo-charts) · [Suggest a preset](https://github.com/solyarisoftware/reaper/discussions/50)

## Quick start

Loop a few bars of stereo strings or piano. Center the track pan, set track width to 100% and leave some headroom. Listen first to the attack, then to the room sound between notes.

1. **Narrow.** Drag down in the plot until **Width** reads **30%**. Release the mouse. The two handles should read **30L** and **30R**. Does the room still sound convincing?
2. **Move.** Drag the white tick left until **Center** reads **50L**. The handles now read **80L** and **20L**, as in the picture above. Bring the rest of the mix back in. Is the melody easier to follow?
3. **Compare position.** Double-click the tick. The pair returns to the center at the **same width**. Listen for what changed when you moved it, rather than when you narrowed it.
4. **Compare width.** Double-click the horizontal ruler away from the handles and midpoint tick. You're back to the original stereo recording.

> [!TIP]
> **Why narrow first?** At full width the handles already touch both edges. A sideways drag keeps the distance between them, so there's nowhere to go. Narrow only as much as the move requires.

### Why not just use balance?

Imagine a stereo piano with the low notes mostly on the left and the high notes mostly on the right. Turn a conventional balance control all the way left and the right input disappears. With StagePan you can move **both** inputs left and still leave some distance between the low and high notes.

If you simply want less of one channel, use balance. If the instrument already sits where you want it, leave it alone.

## Musical examples

Try these by dragging **L** and **R** horizontally, one at a time. **80L** means 80% of the way from center to hard left. **C** means center. The letter on each handle tells you **which input** you're moving, even when both end up on the same side.

| Source | L handle | R handle | Listen for |
|---|---:|---:|---|
| First violins | 90L | 20L | Can you hear the section on the left without losing the spread of the desks? |
| Cellos | 10R | 70R | Does the low end feel too far right? Try moving the tick toward C. |
| Solo flute | 20L | C | Does a wide patch now sound more like a single player? |
| Stereo piano | 60L | 60R | Can you still follow the movement between registers? |
| Acoustic guitar, two microphones | 50L | 10L | Do the two microphones still blend naturally beside the vocal? |
| Synth pad | 40R | 90R | Is there room for a second part on the left? |
| Choir | 75L | 75R | Can you hear the words without losing the hall? |
| Room microphones | 100L | 100R | Start unaltered. Does narrowing help or just make the room smaller? |

![One possible seating layout. Strings cover broad spans, with first violins on the left and cellos on the right. Woodwinds occupy narrower spans.](orchestral-spans.svg)

Each line represents a **separate track**. The white vertical ticks mark the midpoints. These manual examples are listening exercises, not seating rules or a complete preset list. The optional [Orchestral Starting Points](#orchestral-starting-points) library provides named presets. If a library was recorded in place, compare against the original before changing the whole orchestra.

## Mouse guide

| Gesture | Result |
|---|---|
| Drag down from normal stereo | Narrow toward mono. Keep going to reverse the inputs. |
| Drag up | From normal stereo, widen. From reverse, pass back through mono first. |
| Drag the midpoint tick, bar or background sideways | Move both inputs together until one reaches an edge. |
| Drag L or R sideways | Move just that input. The other can still follow automation. |
| **Shift** + drag sideways | Move both, even if you grabbed a handle. |
| Hold **Alt** during a paired or vertical drag | Temporarily bypass magnetic snap. |
| Right-click the plot | Mirror position, center, reverse stereo, collapse to mono or reset. |
| **Alt** + click the midpoint tick | Mirror position across C, keeping width and input order. |
| Double-click the tick | Center the pair without changing width or input order. |
| **Shift** + double-click the tick | Collapse to mono at the current position. Hold Shift for both clicks. |
| Double-click the empty horizontal ruler | Reset to full width, normal order. |

The first few pixels choose the direction. **Release before switching axes.** Hover over the controls for hints.

![One continuous downward drag: the handles start in normal order, meet at mono, then cross into reverse.](gestures.svg)

### Reading the display

- **Center** is the white vertical tick, halfway between the handles. It does not measure where you hear the instrument.
- **Width** is the distance between the handles. The soft highlight shows their span, not where sound starts or stops.
- **Original Side gain** is **not a volume meter**. At 30% width, −10.5 dB tells you how much the original differences between the channels have been reduced, not how much quieter the track is.

In a short panel, five ticks mark hard left, halfway left, center, halfway right and hard right. All gestures still work. Make the panel taller to see the full display.

### Magnetic snap

Drag vertically to snap to mono, or move the pair sideways to snap to center. The control holds briefly around the target so a small hand movement won't pull you away. Hold **Alt** for a tiny offset. Individual horizontal handle edits and host automation don't snap.

### Centered and off-center mono

**Mono describes width, not position.** Shift + double-click the tick at 50L and both inputs meet at 50L. Drag the tick to pan that mono sound. Double-click it to hear centered mono. Listen for notes that thin out or disappear when the two channels combine.

### Reversing the inputs

Orange handles mean **REVERSE**: the right input is now to the left of the left input. Use this to correct swapped channels or deliberately mirror a recording. For antiphonal placement, use **Mirror position** instead: 80L / 20L becomes 20R / 80R. Mirror again to return. A centered pair stays put. If you crossed by accident, drag up through mono or reset.

## Things to know

### What happens to the original stereo image

Keeping both inputs isn't the same as keeping the original sound. StagePan adds no filters, delay or reverb. But if much of the shimmer of the bows or the sound of the hall comes from differences between the microphones, narrowing a string section can make it sound darker or drier. Keep the original recording if you print the result.

**Try the same position with more width.** Compare **80L / 20L** with **100L / C** at a similar listening level. Both put the tick at **50L**, but the second opens the span from 30% to 50%. Does the detail come back? [Why the tone can change even when the mono sum stays the same](TECHNICAL.md#tone-and-phase).

> [!WARNING]
> **Watch the track meters.** Sending two identical inputs to one edge can raise the peak by 6 dB. There is no limiter. Signals of opposite polarity can cancel at mono.

## FAQ

**Why does a centered tick still sound left-heavy?** The two inputs may contain different music or different levels. The tick shows your settings. Trust your ears when placing the instrument.

**Can I make a recording wider or move it farther back?** You can widen a narrowed pair back to its original span at center, but not beyond 100%. Vertical dragging changes width, not depth.

**What about a mono recording?** Use the track pan. There's no stereo spread to adjust.

**Can I automate a move?** Yes. Automate **Left destination** and **Right destination**. Move both by the same amount to keep the width constant. See the [technical reference](TECHNICAL.md) for parameter ranges, smoothing, comparisons with other panners and the mixing equations.

### Manual installation

Without [ReaPack](https://reapack.com/), download [stagepan.jsfx](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/stagepan.jsfx). Choose **Options → Show REAPER resource path in explorer/finder**, put the file in `Effects/jsfx/stagepan/` and refresh the FX browser. The panner needs no companion files to process audio. Download the [optional `.RPL` library](PRESETS.md) if you want named orchestral starting points. Use one installation method for the effect, not both.

## Background

Watching Ricardo Arzate of **THE VIRTUAL PODIUM** explain [how to pan an orchestra](https://www.youtube.com/watch?v=uZJk7ZtuPzU&t=192s) made me wonder how I could move a whole string section in REAPER without muting either input. I liked how [Cubase's Stereo Combined Panner](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/mixconsole/mixconsole_stereo_combined_panner_c.html) let me move both inputs together.

I designed StagePan independently and developed it with the help of an AI coding agent. When I kept landing at 0.5% instead of mono, I added magnetic snap. That's how I like to work: one small change at a time, guided by what I hear when I make music.

## Feedback

[Report a bug](https://github.com/solyarisoftware/reaper/issues/new) with your StagePan and REAPER versions, OS, window size, starting positions and the gesture that produced the result.

[What happens to the tone of your ensemble when you narrow it?](https://github.com/solyarisoftware/reaper/discussions/54) Share a listening comparison.

**Ideas under discussion, not released features:** [Stereo energy overlay](https://github.com/solyarisoftware/reaper/discussions/51) · [StageDistance](https://github.com/solyarisoftware/reaper/discussions/52) · [StageView](https://github.com/solyarisoftware/reaper/discussions/53)
