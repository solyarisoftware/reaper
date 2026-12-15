# StagePan

### An interactive stereo combined panner for REAPER

**Give each input a place on the same ruler.** Drag sideways to move the pair. Drag down to narrow it. Keep going through mono and the left and right inputs trade places. No mode switch, no second knob.

> [!NOTE]
> **[BETA](../CONTRIBUTING.md#maturity-levels) · 0.2.0** — Presets and parameter order stay compatible throughout the remaining 0.x releases. Left destination stays first, Right destination second. New parameters will only be appended.

The default drawing area is **800 × 220 px**. Below 110 px high, the ruler and handles stay visible while the readouts disappear. The illustration shows the leftward move in [First minute](#first-minute).

![StagePan 0.2.0: the highlighted span runs from 80L to 20L, centered at 50L with 30% width and −10.5 dB original Side gain.](stagepan.svg)

**[Install](#install)** · [First minute](#first-minute) · [Stereo image](#what-happens-to-the-original-stereo-image) · [Mouse guide](#mouse-guide) · [Magnetic snap](#magnetic-snap) · [DSP](#behaviour) · [Backstory](#backstory) · [Possible directions](#possible-directions) · [Feedback](#feedback) · [Changelog](CHANGELOG.md)

## Why move two channels together?

Imagine a stereo string recording with a distinct bow attack on the right and a long room reflection on the left. Turn a conventional balance control all the way left and the bow attack on the right channel disappears. With a combined panner, you can bring that attack to the left **without putting it in the same place as the reflection**.

**The trade-off is width.** A full-width pair already reaches both edges of the ruler. To move it left, you first have to narrow it. That keeps both inputs in the mix but can make the room sound less spacious. If you like the recorded perspective, start at full width and narrow only as much as the move requires.

## Install

1. In REAPER, choose **Extensions → ReaPack → Import a repository**. Paste:

   ```text
   https://github.com/solyarisoftware/reaper/raw/master/index.xml
   ```

2. Synchronize packages. In **Browse packages**, search for **StagePan**, choose **Install**, then **Apply**.
3. In the track FX browser, add **JS: StagePan** after your stereo instrument or recording.

**Without [ReaPack](https://reapack.com/):** download [stagepan.jsfx](https://raw.githubusercontent.com/solyarisoftware/reaper/master/stagepan/stagepan.jsfx). Choose **Options → Show REAPER resource path in explorer/finder**, put the file in `Effects/stagepan/` and refresh the FX browser. No companion files required. Use one installation method, not both.

**Migrating from SmartPan 0.1.8 or StagePan 0.1.9?** Since 0.1.10, StagePan uses a different ReaPack package: `stagepan/stagepan.jsfx`. Existing projects still reference `smartpan/smartpan.jsfx`. Keep the old file while migrating. Install the new package, then replace each old instance in a project copy, matching both destinations and checking automation. Save and reopen the copy before removing the old file. Keep it if other projects still need it.

## First minute

Try a sustained stereo string section. Leave the track pan centered, width at 100%, and allow some headroom. The starting pair already fills the ruler, so **drag down first** to make room. Then drag sideways from the diamond.

Listen to the room tail as well as the bow attack. Make one change at a time:

| Gesture | Destinations | Diamond | Width | What to listen for |
|---|---|---|---|---|
| Start at full width | 100L / 100R | C | 100% | The original recording, unchanged. |
| Drag down to 30% | 30L / 30R | C | 30% | How much space do you still hear around the strings? |
| Drag the diamond left to 50L | 80L / 20L | 50L | 30% | Both inputs now lean left. Does the section fit the mix? |
| Double-click the diamond | 30L / 30R | C | 30% | Compare placement at the same width. |

Double-click the empty rail to restore the original stereo image. **Centering** keeps the current width; **resetting** restores full width and normal input order.

## What happens to the original stereo image?

**Keeping both inputs in the mix is not the same as keeping the original stereo image.** StagePan preserves the mono sum (`L + R`). Narrowing turns down the differences between the inputs that can carry room sound and spatial detail. Moving the pair off center also creates a level difference between the outputs, so a strong pull to one side can coexist with very little original stereo detail.

In both 30% settings above, the original difference signal contributes **30% of its original amplitude (−10.5 dB)**. That is a gain, not a percentage of information retained or a prediction of perceived size. Two identical inputs have no stereo differences to begin with.

- **Handles apart:** with known gains and exact arithmetic, you can recover both inputs from the two outputs. Near mono, that recovery would also amplify rounding or recording noise. Reversing the handles swaps the orientation; it does not undo narrowing.
- **Handles together, anywhere:** only the sum remains. You cannot recover the original stereo differences from that output. A sound present with equal amplitude and opposite polarity in the two inputs disappears completely.

Check the track meters as you move the pair: the mono sum stays the same, but individual output peaks can rise. Keep the unprocessed source if you print the result.

## Mouse guide

![Gesture diagram: a centered stereo pair at 50% width, both inputs at mono, then the same width with R on the left and L on the right.](gestures.svg)

| Gesture | Result |
|---|---|
| Drag L or R horizontally | Move that input alone. Cross the other handle to reverse the pair. |
| Drag the diamond, bar or background horizontally | Move both inputs together. The pair stops at the first edge. |
| **Shift** + horizontal drag | Move the pair even if you grabbed a handle. Useful when the handles nearly touch. |
| Drag vertically anywhere in the plot | Down moves toward reverse; up moves toward normal. The midpoint stays put. |
| Hold **Alt** during a linked or vertical drag | Bypass magnetic snap while held. |
| Double-click the diamond | **CENTERED** — keep the width and input order. |
| **Shift** + double-click the diamond | **MONO IN PLACE** — bring both inputs to the current midpoint. Hold Shift for both clicks. |
| Double-click the rail away from the diamond and handles | **RESET** — restore L at 100L and R at 100R. |

The first four pixels select the drag axis. Release and start a new drag to switch axes. Hover over the controls for hints; hover over the footer for modifiers.

**Read the plot.** The vertical guides and shaded span mark the two input destinations. Dark areas do not mean silence. L and R travel with their inputs, turning orange in reverse. At mono the handles stack so you can still grab either one. The footer distinguishes centered and off-center mono when space permits.

**Read the status line.** Center is the diamond’s geometric midpoint, not a measured sound location. Width is the separation as a percentage of the full ruler. Original Side gain is the target gain of the original difference signal: `20 × log10(width / 100)` in dB. At 30% it reads −10.5 dB; at mono it reads `-inf dB`. Reverse changes the sign of that signal, not the displayed magnitude. Narrow windows shorten the readout or omit the gain.

These are control settings, not audio meters. This version does not analyze the signal.

**Short panels.** Below 110 pixels of JSFX drawing height (excluding REAPER’s window controls), the segment, handles and diamond remain on a full-width ruler. Five unlabeled ticks mark 100L, 50L, center, 50R and 100R. All gestures still work, including double-clicking the empty space along the horizontal axis to reset. At very small heights, the handle letters disappear rather than shrink. Increase the height to bring back the guides and readouts.

## Magnetic snap

Ever aimed for mono and landed at 0.5%? StagePan catches the last small movement on two axes:

- **Vertical → MONO SNAP:** both inputs meet at the current midpoint, even off center.
- **Horizontal → CENTER SNAP:** the diamond lands at C without changing the width or swapping inputs.

```text
Moving toward zero     +4    +3    +2    +1.5    +1     0
                                         └── snap to 0 ──┘
Moving past zero        0    −1    −2    −3     −4
                        └── stay at 0 ───┘       └─ release
```

The catch zone is ±1.5 points. Once caught, the pair stays locked until you move beyond ±3 points. This small difference keeps hand tremor from pulling you off zero. Drag steadily through the zone to continue into reverse. Hold **Alt** for **SNAP OFF** if you want a tiny offset. Individual horizontal handle edits and host automation do not snap.

## Behaviour

### From the ruler to the samples

This is StagePan’s own linear law. The [Cubase Stereo Combined Panner](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/mixconsole/mixconsole_stereo_combined_panner_c.html) inspired the linked controls; the equations below describe [this JSFX](stagepan.jsfx), not Steinberg’s DSP.

The two automation parameters, **Left destination** `pL` and **Right destination** `pR`, run from −100 (hard left) to +100 (hard right). Input labels travel with the handles, even when they cross.

```text
center       = (pL + pR) / 2
signed width = (pR - pL) / 2
pL           = center - signed width
pR           = center + signed width
```

The plot shows the **absolute** width. Its sign determines the order: positive is NORMAL, zero is MONO, negative is REVERSE. The largest possible width is `100 − |center|`. At 70L, for example, only 30% fits. A sideways drag stops at the edge instead of squeezing the pair.

For input samples `L` and `R`, convert each destination into the fraction sent to the right output. The rest goes left:

```text
a = (pL + 100) / 200                  b = (pR + 100) / 200

outL = (1 − a) × L + (1 − b) × R
outR =      a  × L +      b  × R

Example: pL = −80, pR = −20  →  a = 0.10, b = 0.40
outL = 0.90 × L + 0.60 × R
outR = 0.10 × L + 0.40 × R
```

### Why width and placement sound different

Define `Mid = (L + R) / 2` and `Side = (L − R) / 2`. With `c = center / 100` and `w = signed width / 100`, the same mix becomes:

```text
Mid out  = Mid in
Side out = w × Side in − c × Mid in
```

At **30L / 30R**, the output Side is `0.30 × Side in`. At **80L / 20L**, it is `0.30 × Side in + 0.50 × Mid in`. The extra term comes from steering the common signal left. It does not restore the stereo detail attenuated by narrowing.

### Automation

At startup the gains take their target values immediately. Each change ramps both coefficients linearly from their current values over `max(1, floor(sample_rate × 0.005 + 0.5))` samples (240 at 48 kHz). A new target restarts the ramp from the gain reached so far. The table below shows settled values.

### What you hear at the limits

| Destinations | Left output | Right output |
|---|---|---|
| Full normal | L | R |
| Both at center | (L + R) / 2 | (L + R) / 2 |
| Both at 40L | 0.70 × (L + R) | 0.30 × (L + R) |
| Both hard left | L + R | Silence |
| Full reverse | R | L |

**Mono describes width, not position.** In the three rows where the handles meet, both outputs draw from a single signal, `L + R`. Width is 0% and the original Side gain is −∞ dB, whether the diamond is at center, 40L or hard left. Conversely, 30L / 30R is centered but still passes stereo differences.

**Try off-center mono:** start at 80L / 20L and Shift + double-click the diamond, or drag down until MONO SNAP. Both inputs meet at 50L. Drag the diamond sideways to pan the mono sum, or double-click it to hear centered mono. To restore the original stereo pair, double-click the empty rail instead.

**Watch the track meters.** At center each input contributes half its amplitude (−6.02 dB) to each speaker. At one edge, two identical inputs can add 6.02 dB on that side. Opposite-polarity inputs can cancel at mono. Because each input’s gains add to one, `outL + outR = L + R` even during a ramp. This preserves the electrical mono sum, not perceived loudness or stereo power. There is no limiter, artificial widening, delay or depth processing.

## Backstory

My thanks to **Ricardo Arzate** of **THE VIRTUAL PODIUM**. Watching [*A Conductor Explains How to Pan Your Orchestra* (3:12)](https://www.youtube.com/watch?v=uZJk7ZtuPzU&t=192s) got me thinking about a practical question: how could I move a whole string section across the stereo field in REAPER without muting either input?

My starting point was Steinberg’s [Stereo Combined Panner in Cubase](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/mixconsole/mixconsole_stereo_combined_panner_c.html). I liked being able to move two inputs together while keeping the distance between them.

REAPER already has Stereo Pan and Dual Pan, and its stock JSFX include Stereo Field Manipulator. What I couldn’t find among the stock JSFX was this particular workflow: grab either input, move the pair together, then drag straight through mono into reverse, all on the same ruler. That’s why I started writing StagePan.

I designed StagePan independently and developed it with the help of an AI coding agent. The design evolved one listening session at a time. When I kept landing at 0.5% instead of mono, for instance, I added magnetic snap. That’s how I plan to keep developing StagePan: one small change at a time, guided by what happens when I use it to make music.

## Possible directions

I’d like to keep the manual panner useful on its own. These are ideas to explore, not features in the current release or a release schedule.

The sketches below are **concepts**, not screenshots. The positions and curves are illustrative, not measurements.

### 1 · Orchestral starting points

A small set of native REAPER presets could offer a few starting points: **Solo woodwind** for a narrow seat, **First violins** for a wider left-hand span and **Room pair** for a broad, centered image. Each profile would set just the two destinations. No presets are bundled in 0.2.0. If your library was recorded in place, try full width first.

![Illustrative orchestral spans: wider string sections and narrower woodwinds on a common stereo ruler. White diamonds mark midpoints.](orchestral-spans.svg)

### 2 · See the recording behind the controls

What if the diamond is centered, but most of the sound comes from the left? An optional overlay could compare estimated input and output energy across the panorama. It would be a meter, not a measurement of where a listener hears the players.

The design study below holds the pair at **80L / 20L** in three views. **B · Overlay** is the proposed direction: the dashed blue-violet input and solid mint output share a baseline, so you can compare them without looking away from the handles. A shows the controls alone. C separates the curves for comparison.

![StagePan layout study: A shows the destination span, B overlays simulated input and output curves, and C separates them. All three are centered at 50L with 30% width.](energy-overlay.svg)

Orange would still identify reversed handles. **Freeze** would hold the curves without locking the panner. Analysis would run only on demand, not in the background with the editor closed. None of these analyzer controls are in 0.2.0.

### 3 · Learn a passage, not every note

Play a representative phrase, audition a proposed adjustment and decide whether to keep it. The result would be a fixed placement. A soloist taking a breath should not move the orchestra.

![Source analysis concept: compare the estimated 42L center and 64% spread with a 25L, 40% target, then preview before applying.](source-analysis.svg)

### 4 · StageView — a shared spatial view of your mix

Imagine seeing several StagePan instances from the conductor’s seat. In this proposed companion view, you could drag a section sideways to place it, resize it to set its width, or move it farther back to adjust existing reverb sends.

```text
                  STAGE VIEW
          ┌─────────────────────────┐
          │          Brass          │
Depth ↑   │        Woodwinds        │
  Y   │   │ Violins          Cellos │
          └─────────────────────────┘
               ← StagePan X →
                   Conductor
```

StageView is a concept, not an available plugin. Depth would be optional. In StagePan itself, dragging vertically changes stereo width, not depth.

![Shared stage concept from the conductor’s perspective: first violins selected at front left, woodwinds in the middle, brass and percussion behind.](shared-stage.svg)

## Feedback

[Report a bug](https://github.com/solyarisoftware/reaper/issues/new) with StagePan and REAPER versions, OS, window size, starting positions and the gesture that produced the result. For alternatives to the current interaction, [start a discussion](https://github.com/solyarisoftware/reaper/discussions).
