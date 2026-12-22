# StagePan — Modern Orchestra

[StagePan](README.md) · [Import](#import-the-library) · [Stereo charts](#stereo-charts) · [Source catalog](../../resources/placement/README.md)

**113 optional placement presets in one library**, available from **0.4.0**. Modern uses the conductor’s perspective with both violin sections on the left. The seven groups are Strings (25), Woodwinds (25), Brass (20), Percussion (21), Keys (6), Plucked (7) and Choir (9). Look for harps and classical guitar under Plucked, accordion under Keys.

## Get the file

**ReaPack:** install or update StagePan to 0.4.0 or later. Synchronization downloads the preset library. It does not import it into REAPER's native preset list. Choose **Options → Show REAPER resource path in explorer/finder**, then open:

```text
Effects/solyarisoftware reaper/jsfx/stagepan/presets/StagePan-Orchestra-Modern.RPL
```

**Manual download:** [Download raw file — StagePan-Orchestra-Modern.RPL](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/presets/StagePan-Orchestra-Modern.RPL). Keep the `.RPL` extension.

## Import the library

1. Select **JS: StagePan**. Use **+ → Export preset library (.rpl)** to back up any user presets outside the package folder.
2. Choose **+ → Import preset library (.rpl)** and open `StagePan-Orchestra-Modern.RPL` once. If REAPER asks about different paths, confirm only if both effects are StagePan.
3. Open the native dropdown and choose `Modern - Strings - Violins I`. Expect **L 90L, R 20L**. Double-click the empty ruler to compare with full stereo.

REAPER shows **one shared StagePan preset list**, not submenus. Names follow `Modern - Group - Instrument`. ReaPack updates the file, **not your native user-preset `.ini`**. Back up before re-importing and check for name conflicts.

[Discuss these presets](https://github.com/solyarisoftware/reaper/discussions/50).

## Stereo charts

These are starting points, not seating rules or sample libraries. Compare against the original if a source already has useful recorded placement. High / Low describes the intended instrument group, not a frequency filter; check that the patch contains those instruments. A family preset is for an already combined source, not a second placement on a bus of individually positioned tracks.

| Family | High | Low | All |
| --- | --- | --- | --- |
| Strings | Violins I and II, violas | Cellos and double basses | All five string sections |
| Woodwinds | Piccolo, flutes including alto flute, oboes/English horn, clarinets | Bass clarinet, bassoons, contrabassoon | Both defined groups |
| Brass | Horns and trumpets | Trombones, tuba/cimbasso where present | Both defined groups |

These are the bank's conventions; manufacturers can use different groupings. Divisi A/B keep their section's center rather than assuming a left/right desk split. Choir uses one SATB left-to-right arrangement; Women's/Men's Choir means S+A/T+B within it, not a universal standalone-choir layout. Organ keeps the original stereo image by default because its acoustic position depends on the venue.

The additional E-flat clarinet, alto and tenor saxophones, euphonium, Wagner tuba, contrabass trombone and glass harmonica are individual options. They do not change the membership of the combined presets above or the percussion ensembles.

![Stereo placement overview, conductor view. Bars show left and right destinations; dots show midpoints.](placement.svg)

[View all 113 presets and their L/R values](placement-all.svg). Rows include alternatives, not extra players. The vertical order does not represent depth.

![All 113 stereo placements, grouped by instrument group](placement-all.svg)
