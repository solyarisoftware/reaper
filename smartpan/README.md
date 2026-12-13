# SmartPan

### An interactive stereo combined panner for REAPER

**Give each input a place on the same ruler.** Drag sideways to move the pair. Drag down to narrow it. Keep going through mono and the left and right inputs trade places. No mode switch, no second knob.

> [!WARNING]
> **[ALPHA](../CONTRIBUTING.md#maturity-levels)** · Try it in a disposable project first. Controls and saved-project compatibility may change. Tested by the author in REAPER on Windows; feedback from other setups is welcome.

![SmartPan in REAPER: recentering a stereo pair, narrowing it, crossing into orange reverse and moving each input independently.](SmartPan.gif)

[Install](#install) · [First minute](#first-minute) · [Mouse guide](#mouse-guide) · [Magnetic snap](#magnetic-snap) · [Behaviour](#behaviour) · [Origins](#origins) · [What’s next?](#possible-directions) · [Changelog](CHANGELOG.md)

## Install

1. In REAPER, choose **Extensions → ReaPack → Import a repository**. Paste:

   ```text
   https://github.com/solyarisoftware/reaper/raw/master/index.xml
   ```

2. Synchronize packages. In **Browse packages**, search for **SmartPan**, choose **Install**, then **Apply**.
3. In the track FX browser, add **JS: SmartPan** after your stereo instrument or recording.

**Without [ReaPack](https://reapack.com/):** download [smartpan.jsfx](https://raw.githubusercontent.com/solyarisoftware/reaper/master/smartpan/smartpan.jsfx). Choose **Options → Show REAPER resource path in explorer/finder**, put the file in `Effects/smartpan/` and refresh the FX browser. No companion files required. Use one installation method, not both.

## First minute

Try a sustained stereo string section. Leave the track pan centered, width at 100%, and allow some headroom. The starting pair already fills the ruler, so **drag down first** to make room. Then drag sideways from the diamond.

```text
                  100L             C             100R
Full pair           L━━━━━━━━━━━━━━◆━━━━━━━━━━━━━━R
Narrow              ────────L━━━━━━◆━━━━━━R────────
Move left           ──L━━━━━━◆━━━━━━R──────────────
Double-click ◆      ────────L━━━━━━◆━━━━━━R────────
```

A balance control can turn down the right microphone when you pan left. Here you can send **both** microphones to the left half of the stage. For example, put L at 80L and R at 20L: the diamond reads **50L** and width reads **30%** of the whole ruler. Double-click the diamond and the pair moves to 30L and 30R, still 30% wide.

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
| Double-click the rail away from the diamond and handles | **RESET** — restore L at 100L and R at 100R. |

The first four pixels select the drag axis. Release and start a new drag to switch axes. Hover over the controls for hints; hover over the footer for modifiers.

**Read the plot:** L and R are input identities, not fixed sides. The diamond is their geometric midpoint, not a measured sound location. The percentage is their separation as a fraction of the full ruler. At mono the handles stack vertically so you can still grab either one. The footer distinguishes **NORMAL**, **MONO** and **REVERSE**; reversed pairs are orange. A narrow window shortens or hides hints.

## Magnetic snap

Ever aimed for mono and landed at 0.5%? SmartPan catches the last small movement on two axes:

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

### Why move two channels together?

Imagine a stereo string recording with a distinct bow attack on the right and a long room reflection on the left. Turn a conventional balance control all the way left and the bow attack on the right channel disappears. With a combined panner, you can bring that attack to the left **without putting it in the same place as the reflection**.

Try the 80L / 20L placement from [First minute](#first-minute). The left input now feeds the speakers in a 90:10 ratio, the right input in a 60:40 ratio. Both lean left, but the two cues remain distinct. Drag the diamond to center: the destinations become 30L / 30R. Their separation stays the same, so you can audition a new seat for the section without rebuilding its width.

That separation is a **control setting**, not a guarantee of perceived size. A wide recording, a close pair and two identical channels will sound different at the same setting. Try the move in the arrangement, not just in solo.

### From the ruler to the samples

This is SmartPan’s own linear law. The [Cubase Stereo Combined Panner](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/mixconsole/mixconsole_stereo_combined_panner_c.html) inspired the linked controls; the equations below describe [this JSFX](smartpan.jsfx), not Steinberg’s DSP.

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

At startup the gains take their target values immediately. Each change ramps both coefficients linearly from their current values over `max(1, floor(sample_rate × 0.005 + 0.5))` samples (240 at 48 kHz). A new target restarts the ramp from the gain reached so far. The table shows settled values.

### What you hear at the limits

| Destinations | Left output | Right output |
|---|---|---|
| Full normal | L | R |
| Both at center | (L + R) / 2 | (L + R) / 2 |
| Both hard left | L + R | Silence |
| Full reverse | R | L |

**Mono and center are different.** With both handles at 40L the signal is mono, but it leans left: `outL = 0.70 × (L + R)` and `outR = 0.30 × (L + R)`. Conversely, a pair at 30L / 30R is centered but still stereo.

**Watch the track meters.** At center each input contributes half its amplitude (−6.02 dB) to each speaker. At one edge, two identical inputs can add 6.02 dB on that side. Opposite-polarity inputs can cancel at mono. Because each input’s gains add to one, `outL + outR = L + R` even during a ramp. This preserves the electrical mono sum, not perceived loudness or stereo power. There is no limiter, artificial widening, delay or depth processing.

## Origins

My thanks to **Ricardo Arzate** of **THE VIRTUAL PODIUM**. Watching [*A Conductor Explains How to Pan Your Orchestra* (3:12)](https://www.youtube.com/watch?v=uZJk7ZtuPzU&t=192s) got me thinking about a practical question: how could I move a whole string section across the stereo field in REAPER without losing either side of the recording?

My starting point was Steinberg’s [Stereo Combined Panner in Cubase](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/mixconsole/mixconsole_stereo_combined_panner_c.html). I liked being able to move two inputs together while keeping the distance between them.

REAPER already has Stereo Pan and Dual Pan, and its stock JSFX include Stereo Field Manipulator. What I couldn’t find among the stock JSFX was this particular workflow: grab either input, move the pair together, then drag straight through mono into reverse, all on the same ruler. That’s why I started writing SmartPan.

I designed SmartPan independently and developed it with the help of an AI coding agent. The design evolved one listening session at a time. When I kept landing at 0.5% instead of mono, for instance, I added magnetic snap. That’s how I plan to keep developing SmartPan: one small change at a time, guided by what happens when I use it to make music.

## Possible directions

I’d like to keep the manual panner useful on its own. These are ideas to explore, not features in the current release or a release schedule.

All four sketches below are **concepts**, not screenshots. The positions and readings are illustrative.

### 1 · Orchestral starting points

Native REAPER presets could give a solo oboe and a violin section different starting spans. A library recorded in place might need no adjustment at all.

```text
LEFT                       CENTER                       RIGHT
 │                            │                            │
 ├────── Violins I ──────┤    │                            │
 │        ├──── Violins II ─────┤                          │
 │                    ├──── Violas ────┤                   │
 │                               ├───── Cellos ─────┤      │
 │                                          ├── Basses ──┤ │
 │               ├─ Flute ─┤                               │
 │                         ├ Oboe ┤                        │
 │                              ├ Clarinet ┤               │
 │                                    ├ Bassoon ┤          │
```

### 2 · See the recording behind the controls

What if the diamond is centered, but most of the sound comes from the left? An optional overlay could compare estimated input and output energy across the panorama. It would be a meter, not a measurement of where a listener hears the players.

```text
┌─────────────────────────────────────────────────────────┐
│   100L                   C                    100R      │
│             ▂▃▅█▇▅▃                                     │
│          ▂▃▅████████▆▄▃▂                                │
│      ▁▂▃████████████████▅▄▃▂▁                           │
│   ───────────L━━━━━━━━━━━◆━━━━━━━━━━━R────────────      │
│                                                         │
│   [ Input ]   [ Output ]   [ Both ]   Correlation +0.74 │
└─────────────────────────────────────────────────────────┘
```

### 3 · Learn a passage, not every note

Play a representative phrase, audition a proposed adjustment and decide whether to keep it. The result would be a fixed placement. A soloist taking a breath should not move the orchestra.

```text
┌─────────────────────────────────────────────────────────┐
│ SOURCE ANALYSIS                 ESTIMATE       TARGET   │
│ Energy center                      42L           25L    │
│ Spread                             64%           40%    │
│ Correlation                      +0.68                  │
│ Mid / Side ratio               +8.2 dB                  │
│                                                         │
│       [ LEARN ]   [ PREVIEW ]   [ APPLY ]   [ REVERT ]  │
└─────────────────────────────────────────────────────────┘
```

### 4 · A shared stage

A companion view could bring several SmartPan instances onto one stage. Move a section sideways for position, resize it for width, or move it back to adjust existing reverb sends. Depth would be opt-in and separate from the panner’s vertical width gesture.

```text
┌──────────────────────────────────────────────────────────────┐
│                            BACK                              │
│        [ Percussion ]        [ Timpani ]      [ Bass Drum ]  │
│                                                              │
│    [ Horns ]         [ Trumpets ]       [ Trombones ]        │
│                                                              │
│              [ Flutes ]       [ Clarinets ]                  │
│                 [ Oboes ]       [ Bassoons ]                 │
│                                                              │
│  [ Violins II ]                         [ Double Basses ]    │
│ [ Violins I ]           [ Violas ]            [ Cellos ]     │
│                                                              │
│                         CONDUCTOR                            │
└──────────────────────────────────────────────────────────────┘
```

## Feedback

[Report a bug](https://github.com/solyarisoftware/reaper/issues/new) with SmartPan and REAPER versions, OS, window size, starting positions and the gesture that produced the result. For alternatives to the current interaction, [start a discussion](https://github.com/solyarisoftware/reaper/discussions).
