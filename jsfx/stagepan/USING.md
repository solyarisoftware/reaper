# Using StagePan

[StagePan](README.md) · [Preset guide](PRESETS.md) · [Technical reference](TECHNICAL.md) · [Changelog](CHANGELOG.md)

StagePan shows the same pair of destinations on two views: the **Stage Arc** around a listener and the **Linear** ruler. Both control exactly the same sound. The [quick start](README.md#quick-start) walks through the first four moves; this page lists every command and gesture.

## What do you want to do?

| I want to… | Do this |
| --- | --- |
| Make an instrument take less space | Drag down on the background from normal stereo. Stop before the handles cross. |
| Move it without changing its width | Drag the white midpoint tick. |
| Bring back some stereo detail | Drag up from normal stereo. If an edge stops you, move closer to center. |
| Move just one microphone | Drag its L or R handle. |
| Make mono at the current position | Shift + double-click the tick. |
| Compare with the original | Double-click an empty area to reset, or use FX bypass to keep your settings. |
| Correct swapped channels | Right-click → **Reverse stereo**. |

Both pictures show the [quick start](README.md#quick-start) after the second move: **80L / 20L**, centered at **50L**.

![Stage Arc view: the listener faces center, with the lit sector from 80L to 20L, midpoint 50L and width 30%.](using-arc.png)

![Linear view: the same 80L / 20L pair on the straight ruler.](using-linear.png)

## Right-click menu

Right-click anywhere on the plot to open the action menu. The active view has a check mark. Where a gesture or shortcut exists, it is shown next to the menu item.

![The right-click menu open over the plot](using-menu.png)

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

## Mouse and keyboard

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

## Reading the display

- **Center** is the white tick, halfway between the handles. It does not measure where you hear the instrument.
- **Width** is the distance between the handles as a percentage of the entire scale. From **80L to 20L**, the handles span 60 of 200 pan points, or **30%**. The highlight marks destinations, not sound boundaries.
- **Original Side gain** is **not a volume meter**. At 30% width, −10.5 dB tells you how much the original differences between the channels have been reduced, not how much quieter the track is.

Stage Arc switches to Linear when the semicircle no longer fits and returns when you enlarge the panel. The view selection is temporary per instance, not a preset or project parameter. **Reset to full stereo** restores full stereo without changing the view.

In a short panel, five ticks mark hard left, halfway left, center, halfway right and hard right. All gestures still work. Make the panel taller to see the full display.

## Magnetic snap

Drag vertically to snap to mono, or move the pair sideways to snap to center. The control holds briefly around the target so a small hand movement won't pull you away. Hold **Alt** for a tiny offset. Individual handle edits and host automation don't snap.

## Stereo order and perspective

Imagine a violin section on your left. Do you want to move the section to your right, swap which players you hear on each side **within** the section, or hear a mirror image of the whole performance?

![Reversed stereo: the left and right inputs in swapped order, with the orange handles](using-reverse.png)

After **Flip perspective** on the **80L / 20L** pair: the left input now lands at **80R** and the right input at **20R**, with orange handles and **REVERSED STEREO** in the status bar. Position and input order moved together.

Right-click the plot. Each example starts at **80L / 20L**: both inputs are left of center, with the left input farther out. Results are listed in **input order** (L / R). Repeat the same action to return to the starting point.

| Action | What changes | Result |
|---|---|---|
| **Mirror position** | Move to the opposite side without swapping input order. | 20R / 80R |
| **Reverse stereo** | Swap the inputs in place to correct reversed channels. | 20L / 80L |
| **Flip perspective** | Reflect the entire image: both position and stereo order. | 80R / 20R |

**Try it on drums.** If the drummer hears the hi-hat on the left and the floor tom on the right, a listener facing the kit expects the opposite. On a centered stereo drum bus, **Flip perspective** and **Reverse stereo** sound the same. Move the kit off center and try again: only **Flip perspective** moves the kit across the stage as well. On an off-center mono signal, it simply moves the sound to the other side.

**For an orchestra**, the Modern presets use the conductor’s view, looking toward the players. To try the opposite left/right layout, flip the stereo orchestra bus **once**, not the bus and its individual tracks. Flipping only the violins leaves the rest of the orchestra where it was. This mirrors the stereo image; it does not move the microphones or recreate the acoustics of sitting among the players.

**Read the status bar as channel order, not a seat in the hall.** StagePan cannot know which way the original recording faces. A brief hint confirms the action. **NORMAL STEREO** means the L input lands left of the R input; **REVERSED STEREO** (orange handles) means the opposite. When both land at the same point, the display reads **CENTERED MONO** or **OFF-CENTER MONO**. Narrow windows shorten these labels to **NORMAL**, **REVERSED** or **MONO**.
