# StagePan

**Move and narrow stereo instruments on a virtual stage.** A stereo combined panner for REAPER.

A wide piano sounds great on its own, but now the singer needs room in the center. With StagePan you can narrow the piano and move it left while keeping both sides of the recording in the mix.

[![StagePan in Stage Arc view: the listener faces center, with the lit sector from 80L to 20L, midpoint 50L and width 30%.](stagepan.svg)](stagepan.svg)

**Drag down on the background to narrow. Then drag the white midpoint tick along the arc to move the pair.** Double-click the empty scale to hear the original again.

**Stage Arc** places you at the listener symbol, facing center. The lit sector shows the span between the two input destinations. Its angle represents pan, not physical direction, distance or loudness. Right-click → **Linear view** for the straight ruler. Both views control exactly the same sound.

[Install](#install) · [Stereo charts and presets](#stereo-charts-and-presets) · [Quick start](#quick-start) · [Musical examples](#musical-examples) · [Using StagePan](USING.md) · [FAQ](#faq) · [Technical reference](TECHNICAL.md) · [Feedback](#feedback)

> [!NOTE]
> **[BETA](../../CONTRIBUTING.md#maturity-levels) · 0.6.2** — Presets and parameter order stay compatible throughout the remaining 0.x releases. [Changelog](CHANGELOG.md)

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
- Start from 128 Modern and Chamber orchestral factory presets and their stereo charts.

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

### Factory presets and manual recovery

With StagePan **0.6.2 or later** installed via ReaPack, open StagePan and check the FX preset dropdown. REAPER loads **128 factory presets** from `stagepan.jsfx.rpl` automatically. If you see both `Modern - Strings - Violins I` and `Chamber - Strings - Violins I`, you normally need no manual import.

**Missing a library?**

1. Choose **Options → Show REAPER resource path in explorer/finder**. Open the following folder inside the resource path:

   ```text
   Effects/solyarisoftware reaper/jsfx/stagepan/presets/
   ```

2. With StagePan selected, click **+** next to the FX preset dropdown. Choose **Export preset library (.rpl)** and save a backup outside the package folder.
3. Choose **+ → Import preset library (.rpl)** and open the missing library from that folder:
   - `StagePan-Orchestra-Modern.RPL` — 113 symphonic placements.
   - `StagePan-Orchestra-Chamber.RPL` — 15 chamber placements.
4. If both are missing, repeat step 3 for the other file. Both appear in the same dropdown. If the files are missing, use the [direct downloads](PRESETS.md).

### Manual installation

Without [ReaPack](https://reapack.com/), download [stagepan.jsfx](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/stagepan.jsfx). Choose **Options → Show REAPER resource path in explorer/finder**, put the file in `Effects/jsfx/stagepan/` and refresh the FX browser. The panner needs no companion files to process audio. For automatic factory presets, save [stagepan.jsfx.rpl](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/stagepan.jsfx.rpl) next to `stagepan.jsfx` without renaming either file. Use one installation method for the effect, not both.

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

For the right-click menu, every mouse gesture, the display readout and stereo order, see the [Using StagePan](USING.md) guide.

## Stereo charts and presets

Every placement is also drawn as a **stereo chart**: a visual map with center, half-width and L/R destinations, shown as bars and dots. The [Modern orchestra chart](PRESETS.md#modern-orchestra-chart) covers the 113 symphonic placements; the [Chamber orchestra chart](PRESETS.md#chamber-orchestra-chart) covers the 15 chamber placements. They are reference charts and starting points, not seating rules.

The charts show the **113 Modern orchestral presets** and **15 Chamber orchestra presets** in the FX preset dropdown. If a library is missing, see [manual recovery](#factory-presets-and-manual-recovery).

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
