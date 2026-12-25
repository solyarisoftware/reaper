# StagePan

**Place stereo instruments where they belong in your mix.** A combined stereo panner for REAPER.

Your first violins sound beautiful on their own, but they stretch across the entire orchestra. You want them on the left without losing half the section. Or perhaps a wide stereo piano is competing with a singer in the center.

StagePan lets you narrow the recording and move both inputs together. You choose where each channel goes. No filters, delays or artificial ambience.

[![Stage Arc: the highlighted span runs from 80L to 20L, with the white tick at 50L and Width at 30%.](stagepan.svg)](stagepan.svg)

[Quick start](#quick-start) · [Install](#install) · [Musical examples](#musical-examples) · [Choose a preset](PRESETS.md#choosing-a-preset) · [FAQ](#faq) · [Documentation](#documentation) · [Feedback](#feedback)

> [!NOTE]
> **[BETA](../../CONTRIBUTING.md#maturity-levels) · 0.6.3** — Preset compatibility and parameter order are maintained throughout the remaining 0.x releases. [Changelog](CHANGELOG.md)

<a id="quick-start"></a>

## Quick start — place a stereo instrument in four moves

[Install StagePan](#install) if needed. Add **JS: StagePan** after your stereo instrument or on a stereo recording. Start at full stereo, with the track pan centered and track width at 100%. Loop a few bars of strings or piano. Listen to the attack, then to the room between notes.

1. **Narrow.** Drag down on the empty background until **Width** reads **30%**. Release. The handles now read **30L / 30R**. Can you still hear the space around the players?
2. **Move.** Drag the white midpoint tick left until **Center** reads **50L**. The handles read **80L / 20L**, as in the picture. Bring the rest of the mix back in. Is the melody easier to follow?
3. **Compare position.** Double-click the tick. The instrument returns to center at the **same width**. Listen for what moving alone changed.
4. **Compare width.** Double-click the empty arc or ruler, away from the handles and tick. You're back to the original **100L / 100R**. Did narrowing cost you detail or movement you want to keep?

> [!TIP]
> **Why narrow first?** At full width the handles already touch both edges. A sideways drag keeps the distance between them, so there's nowhere to go. Narrow only as much as the move requires.

> [!WARNING]
> **Leave headroom.** Sending two identical inputs to one edge can raise the peak by 6 dB. There is no limiter. Opposite-polarity content can cancel at mono. Watch the meters and compare at matched level.

The **Stage Arc** shows pan, not physical direction or distance. Prefer a straight ruler? Right-click the plot and select **Linear view**. Both views control the same sound. [All gestures and menu commands](USING.md)

## Install

1. In REAPER, choose **Extensions → ReaPack → Import a repository** and paste:

   ```text
   https://github.com/solyarisoftware/reaper/raw/master/index.xml
   ```

2. Choose **Synchronize packages**. In **Browse packages**, search for **StagePan**, choose **Install**, then **Apply**.
3. Add **JS: StagePan** to a stereo track. Open the FX preset dropdown to try a starting position, or [place the instrument by ear](#quick-start).

<a id="factory-presets-and-manual-recovery"></a>

A fresh installation includes **142 factory presets**. [Missing a library?](PRESETS.md#recovering-a-missing-library) · [Upgrading from 0.6.2?](PRESETS.md#upgrading-from-062)

<a id="manual-installation"></a>

<details>
<summary>Installing manually without ReaPack?</summary>

Choose **Options → Show REAPER resource path in explorer/finder**. Save [stagepan.jsfx](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/stagepan.jsfx) in `Effects/jsfx/stagepan/`. For automatic presets, save [stagepan.jsfx.rpl](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/stagepan.jsfx.rpl) next to it without renaming either file. Refresh the FX browser. The JSFX alone processes audio. Use one installation method, not both.

</details>

<details>
<summary>Upgrading from a version earlier than 0.3.0?</summary>

The move to `jsfx/stagepan` changed the ReaPack package identity. Follow the [clean reinstall instructions](../../docs/jsfx-package-migration.md#recommended-clean-reinstall), then check and replace instances in existing projects.

</details>

## Why StagePan?

A balance control turns one channel down relative to the other. On a stereo piano, the low notes might be mostly on the left and the high notes mostly on the right. Balance hard left and the right input disappears. StagePan can bring **both** inputs left while leaving space between the registers.

I built StagePan for orchestral placement, inspired by the [Cubase Stereo Combined Panner](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/mixconsole/mixconsole_stereo_combined_panner_c.html) and [Ricardo Arzate's orchestral demonstration](https://www.youtube.com/watch?v=uZJk7ZtuPzU&t=192s). The JSFX was developed with the help of an AI coding agent.

## Musical examples

Try the first two rows on separate tracks. Drag **L** and **R** one at a time, or recall `Modern - Strings - Violins I` and `Modern - Strings - Cellos`. **80L** means 80% of the way from center to hard left. **C** means center. The handle letters identify the **inputs**, even when both land on the same side.

| Source | L handle | R handle | Listen for |
|---|---:|---:|---|
| First violins | 90L | 20L | Can you hear the section on the left without losing the spread of the desks? |
| Cellos | 15R | 75R | Is the low end too far right? Move the tick toward C. |
| Solo flute | 20L | C | Does a wide patch now sound more like a single player? |
| Stereo piano | 60L | 60R | Can you still follow the movement between registers? |
| Acoustic guitar, two microphones | 50L | 10L | Do the microphones still blend naturally beside the vocal? |
| Synth pad | 40R | 90R | Is there room for a second part on the left? |
| Full choir | 77L | 77R | Can you hear the words without losing the hall? |
| Room microphones | 100L | 100R | Does narrowing help or just make the room smaller? |

These are listening exercises, not all named presets. [Compare the stereo charts](PRESETS.md#stereo-charts)

> [!TIP]
> **Not every recording needs repositioning.** Try bypass first, especially with orchestral tree or room microphones, drum overheads and stereo piano. If the recording already sits well, leave it alone.

<a id="stereo-charts-and-presets"></a>

## Orchestral presets and stereo charts

Choose **Modern** for detailed sections, **Chamber** for a compact seating layout or **Ensembles** for combined patches. Mix them in the same project. The charts show the two destinations as a bar and their midpoint as a dot, not the physical extent of the sound.

[Choose a preset by source](PRESETS.md#choosing-a-preset) · [Compare three string arrangements](PRESETS.md#practical-examples) · [Suggest a preset](https://github.com/solyarisoftware/reaper/discussions/50)

## What StagePan does not do

StagePan doesn't separate players inside a recording, simulate room depth, pan in surround or expand beyond the original stereo width. It doesn't compensate for loudness changes. The view selection is temporary per instance, not a project or preset setting.

## FAQ

**Why not just use the track pan?**

For a mono recording, do. REAPER also offers Stereo Pan and Dual Pan. StagePan lets you see and drag the span as a pair, edit either end, snap to center or mono, and reverse the inputs in one view. [Compare approaches](TECHNICAL.md#choosing-a-panning-approach)

**Why can't I move a full-width instrument sideways?**

One handle would have to move past the edge. Drag down on the background first, release, then move the tick.

**Why does a centered instrument still sound left-heavy?**

The tick shows the midpoint of the settings. The inputs may carry different music or different levels. Trust your ears.

<a id="what-happens-to-the-original-stereo-image"></a>

**Why does narrowing change the tone?**

Some bow detail or room ambience may live in the differences between the microphones. Compare **80L / 20L** with **100L / C** at matched level. Both center on **50L**, but the second opens the width from 30% to 50%. Does the detail return? [Tone and phase](TECHNICAL.md#tone-and-phase)

**Why did the level increase?**

Both inputs can reinforce each other in one output. Reduce the level before StagePan if needed. **Original Side gain** is not a volume meter. [How the gains work](TECHNICAL.md#gains-sent-to-the-outputs)

<a id="centered-and-off-center-mono"></a>

**How do I make mono at a specific position?**

Shift + double-click the tick to collapse the pair in place. Drag the tick to position it. Double-click the tick alone to center it. [Mono options](TECHNICAL.md#all-the-mono-options)

**Can I automate movement and width?**

Automate **Left destination** and **Right destination**. Move both equally in the same direction to keep width constant, or equally in opposite directions to keep the center fixed.

**Can I make a source wider or farther away?**

Drag up from normal stereo to reopen a narrowed pair. Center it to recover the full width. Vertical dragging changes width, not depth.

## Documentation

- [Using StagePan](USING.md) — gestures, snap, stereo order and perspective.
- [Preset guide](PRESETS.md) — layouts, charts, custom presets and recovery.
- [Technical reference](TECHNICAL.md) — signal flow, level, phase and equations.
- [Changelog](CHANGELOG.md) — changes by version.

## Feedback

[Report a bug](https://github.com/solyarisoftware/reaper/issues/new) with your StagePan and REAPER versions, OS, window size, starting positions and gesture. [Share a listening comparison](https://github.com/solyarisoftware/reaper/discussions/54).

**Ideas under discussion, not released features:** [Stereo energy overlay](https://github.com/solyarisoftware/reaper/discussions/51) · [StageDistance](https://github.com/solyarisoftware/reaper/discussions/52) · [StageView](https://github.com/solyarisoftware/reaper/discussions/53)
