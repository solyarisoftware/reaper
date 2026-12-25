# StagePan technical reference

What the two controls do to the samples, what the display shows and where the level and tone limits are. For everyday use and listening, start with the [StagePan README](README.md) and its [quick start](README.md#quick-start).

[Back to the listening guide](README.md#quick-start) · [JSFX source](stagepan.jsfx)

## What this means for your mix

- Move the pair to clear space for another part. Narrow it only as much as needed: room ambience and detail can diminish.
- A centered tick describes the controls, not where the instrument will sound loudest.
- The electrical mono sum stays the same, but perceived loudness can change. StagePan adds no filters, delays or phase rotation.
- Keep the original stereo source. A mono render cannot recover the differences between the microphones.

Follow the [quick start](README.md#quick-start) example below: **80L / 20L** gives **Center 50L**, **Width 30%** and **Original Side gain −10.5 dB**. [See the same settings in both views](USING.md#what-do-you-want-to-do).

## Choosing a panning approach

| Tool | What you control |
|---|---|
| Balance | Attenuate one input relative to the other. |
| [REAPER Stereo Pan](https://www.reaper.fm/userguide/ReaperUserGuide786c.pdf) | Adjust stereo width and pan. |
| [REAPER Dual Pan](https://www.reaper.fm/userguide/ReaperUserGuide786c.pdf) | Pan the two channels independently. |
| Stereo Field Manipulator | Work with the stereo field in Mid/Side terms rather than two input destinations. |
| StagePan | Set both destinations independently or drag them as a pair on the arc or ruler. |

The [Cubase Stereo Combined Panner](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/mixconsole/mixconsole_stereo_combined_panner_c.html) inspired the linked controls. The equations below describe StagePan, not Steinberg's DSP.

## Left and Right destination

| Parameter | Symbol | Range | Default |
|---|---|---|---:|
| 1. Left destination | `pL` | −100 to +100 | −100 |
| 2. Right destination | `pR` | −100 to +100 | +100 |

Negative values are left of center. The parameters follow the **inputs**, even in reverse. Dragging one input along the scale leaves the other free to follow automation. Individual edits and host automation do not use magnetic snap.

Both destinations are continuous as of 0.2.2. For example, mono in place at 80L / 19.5L gives 49.75L on both inputs. Parameter order and preset compatibility are maintained throughout the remaining 0.x releases. New parameters will only be appended.

## Center, width and the display

```text
center       = (pL + pR) / 2
signed width = (pR − pL) / 2
pL           = center − signed width
pR           = center + signed width
```

The display shows absolute width. Positive signed width means NORMAL, zero means MONO and negative means REVERSED. Maximum width is `100 − |center|`. At 70L only 30% fits. A sideways drag stops at the edge instead of squeezing the pair.

### The Stage Arc is a display transform

Stage Arc maps a destination `p` to `θ = πp/200` radians from the upward center line. Arc length is proportional to the pan interval, so a 30% width occupies 30% of the semicircle at any center. This is a display transform, not an acoustic azimuth model. Linear uses the same two input destinations. Neither the listener nor the glow changes the matrix.

## Gains sent to the outputs

For input samples `L` and `R`, convert each destination into the fraction sent to the right output. The rest goes left. These are settled gains:

```text
a = (pL + 100) / 200                  b = (pR + 100) / 200

outL = (1 − a) × L + (1 − b) × R
outR =      a  × L +      b  × R

Example: pL = −80, pR = −20  →  a = 0.10, b = 0.40
outL = 0.90 × L + 0.60 × R
outR = 0.10 × L + 0.40 × R
```

At startup the gains take their targets immediately. Later changes ramp both coefficients linearly over `max(1, floor(sample_rate × 0.005 + 0.5))` samples (5 ms, or 240 samples at 48 kHz). A new target restarts the ramp from the gains reached so far.

## Why placement and width sound different

In plain terms, narrowing reduces the channel difference (Side), while moving adds part of the common signal (Mid) to Side. With `Mid = (L + R) / 2`, `Side = (L − R) / 2`, `c = center / 100` and `w = signed width / 100`:

```text
Mid out  = Mid in
Side out = w × Side in − c × Mid in
```

At **30L / 30R**, output Side is `0.30 × Side in`. At **80L / 20L**, it is `0.30 × Side in + 0.50 × Mid in`. The extra term steers the common signal left. It does not restore the stereo detail attenuated by narrowing.

**Original Side gain** displays `20 × log10(|w|)`. At 100%, 50%, 30% and 0% width this gives 0, −6.02, −10.46 and −∞ dB respectively. Reverse changes the sign, not the displayed magnitude. This is neither a meter of output Side nor a measure of perceived size.

## All the mono options

In StagePan **mono means width zero**: `pL = pR = p`. The position `p` can be anywhere. At `p = 0` the display reads **CENTERED MONO**; at any other value it reads **OFF-CENTER MONO**. Narrow windows shorten both labels to **MONO**.

### How to reach mono and leave it

**Collapse to mono** sets both destinations to the current midpoint. **Center position** instead moves the midpoint to zero while keeping the signed width. For **80L / 20L**, collapse gives **50L / 50L**; centering alone gives **30L / 30R**. Use **Reset to full stereo** to restore the original inputs. [Mouse gestures and shortcuts](USING.md#mouse-and-keyboard)

### What mono sends to the outputs

With both destinations at `p`, `t = (p + 100) / 200`:

```text
outL = (1 − t) × (L + R)
outR =      t  × (L + R)
```

Both outputs carry the same sum `L + R`, only at different levels: that is what places the mono sound. At the center both receive half the sum; at hard left the sum leaves only through the left output.

| Destinations | t | Left output | Right output | Status |
|---|---:|---|---|---|
| Both at center (C / C) | 0.50 | 0.50 × (L + R) | 0.50 × (L + R) | CENTERED MONO |
| Both at 50L | 0.25 | 0.75 × (L + R) | 0.25 × (L + R) | OFF-CENTER MONO |
| Both at 40L | 0.30 | 0.70 × (L + R) | 0.30 × (L + R) | OFF-CENTER MONO |
| Both hard left | 0.00 | L + R | silence | OFF-CENTER MONO |
| Both hard right | 1.00 | silence | L + R | OFF-CENTER MONO |

At zero width the **original Side** is lost, so Original Side gain reads `-inf dB`. Both outputs contain only the input sum, weighted by position. **Output Side** can still be nonzero: `Side out = −c × Mid in`. At 50L, for example, the left output is three times the right. That level difference places the mono sound; it does not recover the original stereo detail.

## Tone and phase

At fixed settings, each input path has the same gain at every frequency. StagePan does not delay either input or rotate its phase. But each output mixes the inputs in different proportions. Where the microphones picked up the same sound with a phase difference, their contributions can partially cancel in an output **before** the handles meet.

For example, at **80L / 20L**, the left output is `0.90L + 0.60R`. For a tone of unit amplitude in each input:

- In phase (`R = L`), the left output amplitude is `1.50`.
- In opposite polarity (`R = −L`), it is `0.30`.

If the phase relationship varies with frequency, the stereo balance of harmonics can change. There is no fixed treble cut. The electrical mono sum still contains exactly the same cancellations as the input sum.

**To check:** take two taps of the same signal, one immediately before StagePan and one immediately after it. Sum each tap to mono with identical gain and no other processing. Invert the polarity of one sum and add them. The result should be silence apart from rounding error. Use level matching for the stereo listening comparison, not for this null test.

## What you hear at the limits

| Destinations | Left output | Right output |
|---|---|---|
| Full normal | L | R |
| Quick start: 80L / 20L | 0.90 × L + 0.60 × R | 0.10 × L + 0.40 × R |
| Both at center | (L + R) / 2 | (L + R) / 2 |
| Full reverse | R | L |

Each input's gains add to one, so `outL + outR = L + R` even during a ramp. This preserves the electrical mono sum, not perceived loudness or stereo power. The law is linear, not constant-power. Identical inputs at one edge can raise the peak by 6.02 dB relative to one input. Equal and opposite inputs cancel at mono. There is no limiter.

> [!IMPORTANT]
> With separate destinations and known settled gains, the matrix can be inverted in exact arithmetic. Near mono this can amplify rounding or recording noise. At mono only the sum remains, wherever the midpoint tick sits. Keep the unprocessed source if you print the result.
