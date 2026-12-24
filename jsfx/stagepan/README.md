# StagePan

**Move and narrow stereo instruments on a virtual stage.** A stereo combined panner for REAPER.

A wide piano sounds great on its own, but now the singer needs room in the center. With StagePan you can narrow the piano and move it left while keeping both sides of the recording in the mix.

[![StagePan in Stage Arc view: the listener faces center, with the lit sector from 80L to 20L, midpoint 50L and width 30%.](stagepan.svg)](stagepan.svg)

**Drag down on the background to narrow. Then drag the white midpoint tick along the arc to move the pair.** Double-click the empty scale to hear the original again.

**Stage Arc** places you at the listener symbol, facing center. The lit sector shows the span between the two input destinations. Its angle represents pan, not physical direction, distance or loudness. Right-click → **Linear view** for the straight ruler. Both views control exactly the same sound.

[Install](#install) · [Stereo charts and presets](#stereo-charts-and-presets) · [Quick start](#quick-start) · [Musical examples](#musical-examples) · [Using StagePan](#using-stagepan) · [FAQ](#faq) · [Technical reference](TECHNICAL.md) · [Feedback](#feedback)

> [!NOTE]
> **[BETA](../../CONTRIBUTING.md#maturity-levels) · 0.6.0** — Presets and parameter order stay compatible throughout the remaining 0.x releases. [Changelog](CHANGELOG.md)

## Why StagePan

A stereo recording has two channels: usually two microphones, or the left and right sides of a piano or a string section. A normal balance control turns one channel down as you move toward the other side: push a piano hard left and you lose its right side. For a stereo instrument that is often too much to lose.

A **combined stereo panner** moves and narrows the pair while keeping both channels alive. You can bring a wide strings patch in from the left, keep its stereo spread, or narrow it so the singer has room in the center. This is what [Ricardo Arzate of THE VIRTUAL PODIUM](https://www.youtube.com/watch?v=uZJk7ZtuPzU&t=192s) demonstrates when he pans an orchestra.

Cubase calls this a [Stereo Combined Panner](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/mixconsole/mixconsole_stereo_combined_panner_c.html): two linked controls that keep their relative distance when you move them, can be narrowed or flipped, and work as one range panner. REAPER has **Stereo Pan** (pan and width) and **Dual Pan** (two independent pan knobs), so the same positions are available — but it has no combined panner of this kind: one control where you drag the pair together, narrow through mono, cross into reversed inputs, snap to mono or center and see the span.

I wanted that control for orchestral placement, so I designed and built StagePan as a JSFX from scratch (developed with the help of an AI coding agent). It does one job: set the two destinations and show them. No filters, reverb, depth or spatial rendering are involved. The [technical reference](TECHNICAL.md) has the equations and [how StagePan compares with other panning approaches](TECHNICAL.md#choosing-a-panning-approach).

## What StagePan does — and what it does not do

**It does**

- Move the two inputs together with one drag, or move one input at a time.
- Narrow the pair, collapse to mono at any position, and continue past mono into reversed inputs.
- Mirror position, reverse stereo, flip perspective, center the pair and reset to full stereo from the right-click menu.
- Snap to mono or center while dragging, with **Alt** to bypass the snap.
- Automate **Left destination** and **Right destination** as two host parameters.
- Show the result on the Stage Arc or the linear ruler, with Center, Width and Original Side gain readouts.
- Start from optional Modern and Chamber orchestral preset libraries and their stereo charts.

**It does not**

- Add reverb, delay, filters, EQ, width enhancement or depth. It only moves and narrows the two inputs; depth is a separate idea ([StageDistance](https://github.com/solyarisoftware/reaper/discussions/52)).
- Make a pair wider than its original 100% width.
- Replace the track pan for a mono recording. Use the track pan for mono sources.
- Limit peaks or compensate level automatically: two identical inputs at one edge can add up to 6 dB. Watch the track meter and leave headroom.
- Choose placements for you. Presets and examples are starting points.
- Save the view choice (Stage Arc or Linear) in the project or in a preset; it is temporary per instance.
- Pan in surround or 3D.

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

### Manual installation

Without [ReaPack](https://reapack.com/), download [stagepan.jsfx](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/stagepan.jsfx). Choose **Options → Show REAPER resource path in explorer/finder**, put the file in `Effects/jsfx/stagepan/` and refresh the FX browser. The panner needs no companion files to process audio. Download the [optional `.RPL` libraries](PRESETS.md) if you want named orchestral and chamber starting points. Use one installation method for the effect, not both.

## Quick start

Loop a few bars of stereo strings or piano. Center the track pan, set track width to 100% and leave some headroom. Listen first to the attack, then to the room sound between notes.

1. **Narrow.** Drag down on the empty background until **Width** reads **30%**. Release the mouse. The two handles should read **30L** and **30R**. Does the room still sound convincing?
2. **Move.** Drag the white tick left until **Center** reads **50L**. The handles now read **80L** and **20L**, as in the picture above. Bring the rest of the mix back in. Is the melody easier to follow?
3. **Compare position.** Double-click the tick. The pair returns to the center at the **same width**. Listen for what changed when you moved it, rather than when you narrowed it.
4. **Compare width.** Double-click the arc or ruler away from the handles and midpoint tick. You're back to the original stereo recording.

> [!TIP]
> **Why narrow first?** At full width the handles already touch both edges. A sideways drag keeps the distance between them, so there's nowhere to go. Narrow only as much as the move requires.

> [!WARNING]
> **Watch the track meters.** Sending two identical inputs to one edge can raise the peak by 6 dB. There is no limiter. Signals of opposite polarity can cancel at mono.

## Stereo charts and presets

Every placement is also drawn as a **stereo chart**: a visual map with center, half-width and L/R destinations, shown as bars and dots. The [Modern orchestra chart](PRESETS.md#modern-orchestra-chart) covers the 113 symphonic placements; the [Chamber orchestra chart](PRESETS.md#chamber-orchestra-chart) covers the 15 chamber placements. They are reference charts and starting points, not seating rules.

The charts come with **two optional preset libraries**: **113 Modern orchestral presets** in `StagePan-Orchestra-Modern.RPL` and **15 Chamber orchestra presets** in `StagePan-Orchestra-Chamber.RPL`. ReaPack downloads both `.RPL` files. Import either library once from the **+** preset menu; both share one StagePan preset list. Back up your user presets first.

[Get and import presets](PRESETS.md) · [Chamber Orchestra](PRESETS.md#chamber-orchestra) · [Create your own presets](PRESETS.md#create-and-customize-your-own-presets) · [Compare stereo placements](PRESETS.md#stereo-charts) · [Suggest a preset](https://github.com/solyarisoftware/reaper/discussions/50)

## Musical examples

Try these by dragging **L** and **R** along the scale, one at a time. **80L** means 80% of the way from center to hard left. **C** means center. The letter on each handle tells you **which input** you're moving, even when both end up on the same side.

| Source | L handle | R handle | Listen for |
|---|---:|---:|---|
| First violins | 90L | 20L | Can you hear the section on the left without losing the spread of the desks? |
| Cellos | 15R | 75R | Does the low end feel too far right? Try moving the tick toward C. |
| Solo flute | 20L | C | Does a wide patch now sound more like a single player? |
| Stereo piano | 60L | 60R | Can you still follow the movement between registers? |
| Acoustic guitar, two microphones | 50L | 10L | Do the two microphones still blend naturally beside the vocal? |
| Synth pad | 40R | 90R | Is there room for a second part on the left? |
| Full choir | 77L | 77R | Can you hear the words without losing the hall? |
| Room microphones | 100L | 100R | Start unaltered. Does narrowing help or just make the room smaller? |

**[Compare all 113 Modern presets in the stereo charts](PRESETS.md#stereo-charts)** · [Download and import the library](PRESETS.md)

Try `Modern - Strings - Violins I` and `Modern - Strings - Cellos` on separate tracks to hear the first two examples together. The table also includes manual exercises, not just presets. If a recording already has a convincing stereo image, compare with bypass before changing it.

## Using StagePan

### Right-click menu

Right-click anywhere on the plot to open the action menu. The active view has a check mark. Where a gesture or shortcut exists, it is shown next to the menu item.

| Menu item | What it does | Shortcut |
| --- | --- | --- |
| **Mirror position** | Move the pair to the opposite side without swapping input order. | Alt + click the midpoint tick |
| **Reverse stereo** | Swap the two inputs in place, to correct reversed channels. | — |
| **Flip perspective** | Mirror both position and stereo order, as if you moved to the other side. | — |
| **Center position** | Center the pair without changing its width or input order. | Double-click the midpoint tick |
| **Collapse to mono** | Bring both inputs to the same point at the current position. | Shift + double-click the midpoint tick |
| **Stage Arc view** / **Linear view** | Switch between the semicircle and the straight ruler. | — |
| **Reset to full stereo** | Return to full width and normal input order. | Double-click an empty area of the arc or ruler |

The preset menu of the FX window is a different menu: **+ → Save preset…**, **Rename preset**, **Delete preset**, **Import preset library (.rpl)** and **Export preset library (.rpl)** are REAPER's preset commands. See the [preset guide](PRESETS.md).

### Mouse and keyboard

| Gesture | Result |
|---|---|
| Drag down on the background from normal stereo | Narrow toward mono. Keep going to reverse the inputs. |
| Drag up on the background | From normal stereo, widen. From reverse, pass back through mono first. |
| Drag the tick or span along the scale, or drag the background sideways | Move both inputs together until one reaches an edge. |
| Drag L or R along the scale | Move just that input. The other can still follow automation. |
| **Shift** + drag along the scale | Move both, even if you grabbed a handle. |
| Hold **Alt** during a paired or vertical drag | Temporarily bypass magnetic snap. |
| Right-click the plot | Open the action menu (see above). |
| **Alt** + click the midpoint tick | Mirror position across C, keeping width and input order. |
| Double-click the tick | Center the pair without changing width or input order. |
| **Shift** + double-click the tick | Collapse to mono at the current position. Hold Shift for both clicks. |
| Double-click the empty arc or ruler | Reset to full width, normal order. |

The first few pixels choose the direction. **Release before switching axes.** Hover over the controls for hints.

In Linear view, one continuous downward drag crosses mono:

![One continuous downward drag: the handles start in normal order, meet at mono, then cross into reverse.](gestures.svg)

### Reading the display

- **Center** is the white tick, halfway between the handles. It does not measure where you hear the instrument.
- **Width** is the distance between the handles. The soft highlight shows their span, not where sound starts or stops.
- **Original Side gain** is **not a volume meter**. At 30% width, −10.5 dB tells you how much the original differences between the channels have been reduced, not how much quieter the track is.

Stage Arc switches to Linear when the semicircle no longer fits and returns when you enlarge the panel. The view selection is temporary per instance, not a preset or project parameter. Reset restores full stereo without changing the view.

In a short panel, five ticks mark hard left, halfway left, center, halfway right and hard right. All gestures still work. Make the panel taller to see the full display.

### Magnetic snap

Drag vertically to snap to mono, or move the pair sideways to snap to center. The control holds briefly around the target so a small hand movement won't pull you away. Hold **Alt** for a tiny offset. Individual handle edits and host automation don't snap.

## Stereo order and perspective

Imagine a violin section on your left. Do you want to move the section to your right, swap which players you hear on each side **within** the section, or hear a mirror image of the whole performance?

Right-click the plot. Each example starts at **80L / 20L**: both inputs are left of center, with the left input farther out. Results are listed in **input order** (L / R). Repeat the same action to return to the starting point.

| Action | What changes | Result |
|---|---|---|
| **Mirror position** | Move to the opposite side without swapping input order. | 20R / 80R |
| **Reverse stereo** | Swap the inputs in place to correct reversed channels. | 20L / 80L |
| **Flip perspective** | Reflect the entire image: both position and stereo order. | 80R / 20R |

**Try it on drums.** If the drummer hears the hi-hat on the left and the floor tom on the right, a listener facing the kit expects the opposite. On a centered stereo drum bus, **Flip perspective** and **Reverse stereo** sound the same. Move the kit off center and try again: only **Flip perspective** moves the kit across the stage as well. On an off-center mono signal, it simply moves the sound to the other side.

**For an orchestra**, the Modern presets use the conductor’s view, looking toward the players. To try the opposite left/right layout, flip the stereo orchestra bus **once**, not the bus and its individual tracks. Flipping only the violins leaves the rest of the orchestra where it was. This mirrors the stereo image; it does not move the microphones or recreate the acoustics of sitting among the players.

**Read the status bar as channel order, not a seat in the hall.** StagePan cannot know which way the original recording faces. A brief hint confirms the action. **NORMAL STEREO** means the L input lands left of the R input; **REVERSED STEREO** (orange handles) means the opposite. When both land at the same point, the display reads **CENTERED MONO** or **OFF-CENTER MONO**. Narrow windows shorten these labels to **NORMAL**, **REVERSED** or **MONO**.

## FAQ

**1.** *Can StagePan make the sound louder or cancel notes?*  
StagePan has no limiter and no automatic level compensation. When two identical inputs meet at one edge, the peak can rise by up to 6 dB; content of opposite polarity can cancel when narrowed to mono. Watch the track meter, leave headroom before hard-panning or collapsing, lower the source or track if needed, and compare with bypass at matched level, also in mono. Automatic compensation is not implemented.


**2.** *Why not just use balance?*  
Imagine a stereo piano with the low notes mostly on the left and the high notes mostly on the right. Turn a conventional balance control all the way left and the right input disappears. With StagePan you can move **both** inputs left and still leave some distance between the low and high notes.

If you simply want less of one channel, use balance. If the instrument already sits where you want it, leave it alone.


**3.** *How is it different from REAPER's Stereo Pan or Dual Pan?*  
REAPER can already place the two channels with **Stereo Pan** (pan and width) and **Dual Pan** (two independent knobs). StagePan adds a combined panner: move the pair with one gesture while keeping its span, drag one side alone, snap to mono or center, cross into reversed inputs and see the span on a ruler or Stage Arc. It is inspired by Cubase's Stereo Combined Panner. [Choosing a panning approach](TECHNICAL.md#choosing-a-panning-approach) compares the approaches and gives the equations.


<a id="what-happens-to-the-original-stereo-image"></a>

**4.** *What happens to the original stereo image?*  
Keeping both inputs isn't the same as keeping the original sound. StagePan adds no filters, EQ, delay or phase rotation. But if much of the shimmer of the bows or the sound of the hall comes from differences between the microphones, narrowing a string section can make it sound darker or drier; where microphones picked up the same sound with a phase difference, partial cancellation can occur in one output even before the handles meet, and there is no fixed treble cut. Keep the original recording if you print the result.

**Try the same position with more width.** Compare **80L / 20L** with **100L / C** at a similar listening level. Both put the tick at **50L**, but the second opens the span from 30% to 50%. Does the detail come back? [Why the tone can change even when the mono sum stays the same](TECHNICAL.md#tone-and-phase).


**5.** *Why do placement and width sound different?*  
Moving the pair shifts where the common signal goes; narrowing reduces the difference between left and right. They are two separate changes: moving adds some of the common (Mid) signal to the stereo difference (Side), while narrowing scales the difference down. The **Original Side gain** tells you how much of the original channel difference remains, not how loud the track is. [How placement and width work](TECHNICAL.md#why-placement-and-width-sound-different).


**6.** *Can I automate a move?*  
Yes. Automate **Left destination** and **Right destination**. Move both by the same amount to keep the width constant. See the [technical reference](TECHNICAL.md) for parameter ranges, smoothing, comparisons with other panners and the mixing equations.


<a id="centered-and-off-center-mono"></a>

**7.** *How do I make a centered or off-center mono?*  
**Mono describes width, not position.** Drag down to 0% width for mono at the current center, or Shift + double-click the tick (or right-click → **Collapse to mono**) to collapse both inputs at the current midpoint. Drag the tick or the background sideways to move that mono sound; double-click the tick (or right-click → **Center position**) to center it. Listen for notes that thin out or disappear when the two channels combine; right-click → **Reset to full stereo** or double-click an empty area brings back the full pair. [All the mono options](TECHNICAL.md#all-the-mono-options) lists every route and what each position sends to the outputs.


**8.** *What about a mono recording?*  
Use the track pan. There's no stereo spread to adjust.


**9.** *Can I make a recording wider or move it farther back?*  
You can widen a narrowed pair back to its original span at center, but not beyond 100%. Vertical dragging changes width, not depth.


**10.** *Why does StagePan come with preset libraries and musical examples?*  
StagePan is a tool, not an automatic mixer: Modern and Chamber are starting points for orchestral placements, and the examples help train the ear and show how the two handles relate to real sources. Layouts, microphone setups and recordings differ, so adjust by ear and compare with bypass at matched level. The libraries are optional, and you can save your own presets; see the [preset guide](PRESETS.md).


**11.** *What are the stereo charts?*  
Two maps of the preset placements — [Modern (symphonic)](PRESETS.md#modern-orchestra-chart) and [Chamber](PRESETS.md#chamber-orchestra-chart) — showing each preset’s center, half-width and left/right destinations. Use them to compare positions and to choose a starting point; adjust by ear and compare with bypass. [See both stereo charts](PRESETS.md#stereo-charts).


**12.** *Why does a centered tick still sound left-heavy?*  
The two inputs may contain different music or different levels. The tick shows your settings. Trust your ears when placing the instrument.

## Feedback

[Report a bug](https://github.com/solyarisoftware/reaper/issues/new) with your StagePan and REAPER versions, OS, window size, starting positions and the gesture that produced the result.

[What happens to the tone of your ensemble when you narrow it?](https://github.com/solyarisoftware/reaper/discussions/54) Share a listening comparison.

**Ideas under discussion, not released features:** [Stereo energy overlay](https://github.com/solyarisoftware/reaper/discussions/51) · [StageDistance](https://github.com/solyarisoftware/reaper/discussions/52) · [StageView](https://github.com/solyarisoftware/reaper/discussions/53)
