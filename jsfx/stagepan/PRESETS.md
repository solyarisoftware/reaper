# StagePan — Preset Libraries

[StagePan](README.md) · [What a preset is](#what-a-preset-is) · [Modern Orchestra](#modern-orchestra) · [Chamber Orchestra](#chamber-orchestra) · [Create your own presets](#create-and-customize-your-own-presets) · [Stereo charts](#stereo-charts) · [Source catalogs](../../resources/placement/README.md)

**Two stereo charts:** [Modern orchestra (113)](#modern-orchestra-chart) · [Chamber orchestra (15)](#chamber-orchestra-chart)

## What a preset is

A **StagePan preset** is a named snapshot of the two settings of the StagePan JSFX: **Left destination** and **Right destination**. In REAPER these are ordinary **FX presets**: they appear in the preset dropdown of the FX window and are recalled independently for each StagePan instance. Recalling one sets those two sliders; it does not change routing, the project or the other tracks.

The `.RPL` files distributed here are REAPER Preset Library files for the StagePan JSFX only: import them with StagePan selected.

You do not need to know the file format to use presets: install or download a library, import it once, then recall entries from the dropdown. The rest of this section explains where the files live and how they relate to REAPER.

REAPER keeps the live list in its **native preset store**, outside this package: one file per effect in `presets/` under the REAPER resource path. Imported presets and your own saved presets both live there, and the dropdown reads that list. They are keyed to the effect identity, so package updates and reinstallations leave them alone, while moving the effect to another path or another machine needs an export and an import.

A **`.RPL` file** (REAPER Preset Library) is an import/export container holding **one effect's preset list**. It is plain text: a first line naming the effect,

```text
<REAPER_PRESET_LIBRARY "JS: StagePan [solyarisoftware reaper/jsfx/stagepan/stagepan.jsfx]">
```

followed by one block per preset, named in its first line:

```text
  <PRESET `Modern - Strings - Violins I`
    <base64 payload>
  >
```

The payload is the preset state encoded as base64 (for a JSFX, the slider values in order). One `.RPL` holds one effect and as many presets as it has blocks. It is a **transport file, not the live list**:

- **+ → Import preset library (.rpl)** copies the presets contained in the file into REAPER's native store. It adds them to the list; it does not replace the list already there.
- **+ → Export preset library (.rpl)** writes the current list from the native store into a new file — imported and custom presets together — for backup or for another machine.
- A `.RPL` is not meant to be edited by hand: the payload is encoded. Change the positions in the FX window, save the preset, then export a copy if you need one.
- ReaPack downloads the distributed `.RPL` files into the package folder and can replace them on an update. It never imports them and never touches the native preset store: importing a library is a step you do once.

## Modern Orchestra

**113 optional placement presets in one library**, available from **0.4.0**. Modern uses the conductor’s perspective with both violin sections on the left. The seven groups are Strings (25), Woodwinds (25), Brass (20), Percussion (21), Keys (6), Plucked (7) and Choir (9). Look for harps and classical guitar under Plucked, accordion under Keys.

### Get the file

**ReaPack:** install or update StagePan to 0.4.0 or later. Synchronization downloads the preset library. It does not import it into REAPER's native preset list. Choose **Options → Show REAPER resource path in explorer/finder**, then open:

```text
Effects/solyarisoftware reaper/jsfx/stagepan/presets/StagePan-Orchestra-Modern.RPL
```

**Manual download:** [Download raw file — StagePan-Orchestra-Modern.RPL](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/presets/StagePan-Orchestra-Modern.RPL). Keep the `.RPL` extension.

### Import the library

1. Select **JS: StagePan**. Use **+ → Export preset library (.rpl)** to back up any user presets outside the package folder.
2. Choose **+ → Import preset library (.rpl)** and open `StagePan-Orchestra-Modern.RPL` once. If REAPER asks about different paths, confirm only if both effects are StagePan.
3. Open the native dropdown and choose `Modern - Strings - Violins I`. Expect **L 90L, R 20L**. Double-click the empty ruler to compare with full stereo.

REAPER shows **one shared StagePan preset list** in the native dropdown: a flat list, not separate submenus for each instrument group. Names follow `Modern - Group - Instrument`.

## Chamber Orchestra

**15 optional placement presets in a second library**, available from **0.6.0**. Chamber starts from a compact small-orchestra layout: five string sections, two woodwinds per family, two horns, two trumpets, timpani and one shared percussion station. Piano and harp are optional colors. It uses the conductor’s perspective with both violin groups on the left, like Modern. The six groups are Strings (5), Woodwinds (4), Brass (2), Percussion (2), Keys (1) and Plucked (1).

### Get the Chamber file

**ReaPack:** install or update StagePan to 0.6.0 or later. Synchronization downloads the second preset library. It does not import it into REAPER's native preset list. Under the REAPER resource path, open:

```text
Effects/solyarisoftware reaper/jsfx/stagepan/presets/StagePan-Orchestra-Chamber.RPL
```

**Manual download:** [Download raw file — StagePan-Orchestra-Chamber.RPL](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/presets/StagePan-Orchestra-Chamber.RPL). Keep the `.RPL` extension.

### Import the Chamber library

1. Select **JS: StagePan**. Use **+ → Export preset library (.rpl)** to back up any user presets outside the package folder.
2. Choose **+ → Import preset library (.rpl)** and open `StagePan-Orchestra-Chamber.RPL` once. If REAPER asks about different paths, confirm only if both effects are StagePan.
3. Open the native dropdown and choose `Chamber - Strings - Violins I`. Expect **L 72L, R 28L**. Double-click the empty ruler to compare with full stereo.

The Chamber presets are added to the same StagePan preset list as Modern; nothing already saved or imported is replaced. Names follow `Chamber - Group - Instrument`. The 15 placements are in the [Chamber orchestra chart](#chamber-orchestra-chart).

## Create and customize your own presets

1. Set the two positions you want: start from a new instance (full stereo), or recall a `Modern - …` or `Chamber - …` preset from the dropdown and adjust it.
2. In the FX window, open the preset **+** menu and choose **Save preset…**, then give it a name. The new entry appears in the dropdown; the original preset stays available.
3. From the same menu, **Rename preset** and **Delete preset** manage your own entries. To change a value, adjust the handles and save again under the same name.

Your presets live in REAPER's native preset store, outside the ReaPack package: package updates and reinstallations do not touch them, and both libraries share the same StagePan list (see [What a preset is](#what-a-preset-is)).

**Backup and sharing.** For a portable copy or backup, choose **+ → Export preset library (.rpl)** and save it outside the ReaPack-managed package folder. **+ → Import preset library (.rpl)** adds the presets contained in the file to the list — it does not replace it. Importing an export over a list that already has the same names can produce conflicts: check the dropdown after importing.

The installed `.RPL` files are import files, not a live link to the preset list. REAPER keeps imported and custom presets in its own native preset store. If you edit a separate copy of a `.RPL`, those changes will not appear in the dropdown unless you import that copy. Back up before re-importing and check for name conflicts.

Avoid editing the installed `StagePan-Orchestra-Modern.RPL` or `StagePan-Orchestra-Chamber.RPL` in place: a ReaPack update can replace them. ReaPack updates the distributed file, not your native user-preset `.ini`. The presets already saved in REAPER stay as they are.

[Discuss these presets](https://github.com/solyarisoftware/reaper/discussions/50).

## Stereo charts

### Modern orchestra chart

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

### Chamber orchestra chart

![Chamber stereo placements, conductor view. Bars show left and right destinations; dots show midpoints.](placement-chamber.svg)

| Group | Preset | Center | Half-width | L → R | Starting point for |
| --- | --- | ---: | ---: | ---: | --- |
| Strings | Violins I | -50 | 22 | -72 → -28 | Five-player section, outer left |
| Strings | Violins II | -23 | 17 | -40 → -6 | Four-player section, inner left |
| Strings | Violas | +8 | 15 | -7 → +23 | Three-player section, inner right |
| Strings | Cellos | +32 | 13 | 19 → 45 | Two-player section, right |
| Strings | Double Bass | +54 | 9 | 45 → 63 | Single player, outer right |
| Woodwinds | Flutes | -17 | 8 | -25 → -9 | Two-player station |
| Woodwinds | Oboes | -5 | 7 | -12 → 2 | Two-player station |
| Woodwinds | Clarinets | +8 | 7 | 1 → 15 | Two-player station |
| Woodwinds | Bassoons | +21 | 8 | 13 → 29 | Two-player station |
| Brass | Horns | -31 | 11 | -42 → -20 | Two-player station, left |
| Brass | Trumpets | +27 | 9 | 18 → 36 | Two-player station, right |
| Percussion | Timpani | +4 | 12 | -8 → 16 | Dedicated player, near center |
| Percussion | Shared Percussion Station | +40 | 10 | 30 → 50 | One player, interchangeable instruments |
| Keys | Piano | +43 | 19 | 24 → 62 | Optional ensemble color |
| Plucked | Harp | -40 | 17 | -57 → -23 | Optional ensemble color |

Use these on separately placeable, direct stereo sources. A woodwind station works for a pair patch or a single player; several samples of the same percussion player start from the same station. A wide or already seated room source may work best unchanged. As with Modern, these are starting points, not measured coordinates or seating rules: compare at matched level with bypass, including in mono.
