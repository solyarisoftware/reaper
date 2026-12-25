# StagePan — Orchestral presets and stereo charts

[StagePan](README.md) · [Choosing a preset](#choosing-a-preset) · [Examples](#practical-examples) · [Charts](#stereo-charts) · [Save your own](#create-and-customize-your-own-presets) · [Updates and recovery](#installation-updates-and-recovery)

## Choosing a preset

**Start with what is actually playing on the track, not the size of your orchestra.** A large score might use just two string patches. A small ensemble might have a track for every player.

Select **JS: StagePan** and choose a name from the FX preset dropdown. Each preset sets only **Left destination** and **Right destination** on that instance. It doesn't load an instrument or change the routing.

| What is on your track? | Try this first |
| --- | --- |
| A dedicated first violin section | `Modern - Strings - Violins I` |
| A smaller first violin section | `Chamber - Strings - Violins I` |
| Violins and violas together | `Ensembles - Strings - High Strings` |
| Cellos and double basses together | `Ensembles - Strings - Low Strings` |
| A complete string orchestra in one patch | `Ensembles - Strings - All Strings` |
| A full choir patch | `Ensembles - Choir - Full Choir` |
| A stereo piano, guitar or synthesizer | [Place it by ear in four moves](README.md#quick-start) |
| A recording that already sits well | Start with bypass. You may not need to move it. |

> [!TIP]
> **Listen in the arrangement.** Compare with bypass at matched level, then check in mono. A close microphone pair may need placement while the tree or room microphones already give you a convincing stage. The same applies to a drum kit and its overheads.

## Three libraries, three workflows

REAPER shows **one shared StagePan preset list**, not three submenus. The first word of each name identifies the library. Mix libraries freely in one project.

| Prefix | Presets | Starting point |
| --- | ---: | --- |
| [Modern](#modern-orchestra) | 104 | Detailed symphonic orchestration |
| [Chamber](#chamber-orchestra) | 15 | Compact seating for fewer players |
| [Ensembles](#ensembles) | 23 | Sketching with section and combined patches |
| **Fresh installation** | **142** | |

### Modern Orchestra

Use the **104 Modern presets** when you can place instruments or sections independently. Both violin sections sit to the left from the conductor's perspective. Try `Modern - Strings - Violins I` at **90L / 20L**. Listen for the spread of the desks, then move the midpoint to taste.

Look under **Plucked** for harps and classical guitar, **Keys** for accordion. Grouped choir and percussion patches are also here: even a detailed arrangement may use one track for those parts.

### Chamber Orchestra

Try the same phrase with `Chamber - Strings - Violins I` at **72L / 28L**. The first violins occupy a narrower span. Does that fit a smaller group better?

The 15 Chamber positions are unchanged from 0.6.2. The layout has five string sections, pairs of woodwinds, two horns, two trumpets, timpani and a shared percussion station. Piano and harp are optional colors. Use the same station for several instruments played in turn by one percussionist.

### Ensembles

Use these 23 presets when the players in a patch move together. **High** and **Low** refer to groups of instruments, not frequency filters. In 0.6.3 the nine High, Low and All presets moved from Modern without changing their destinations.

| Family | In Ensembles only on a fresh install | Also in Modern |
| --- | --- | --- |
| Strings | High Strings, Low Strings, All Strings | — |
| Woodwinds | High Woodwinds, Low Woodwinds, All Woodwinds | Flutes, Oboes, Clarinets, Bassoons |
| Brass | High Brass, Low Brass, All Brass | Horns, Trumpets, Trombones |
| Percussion | — | Pitched Percussion, Unpitched Percussion, Full Percussion |
| Plucked | — | Harps |
| Choir | — | Women's Choir, Men's Choir, Full Choir |

The 14 shared presets have two names for convenience. For example, `Modern - Choir - Full Choir` and `Ensembles - Choir - Full Choir` both recall **77L / 77R**. Choose whichever is easier to find.

## Practical examples

### Three ways to place a string orchestra

**Five separate tracks.** You can move the cellos without moving the basses. Start with one preset per track:

```text
1   Modern - Strings - Violins I
2   Modern - Strings - Violins II
3   Modern - Strings - Violas
4   Modern - Strings - Cellos
5   Modern - Strings - Double Basses
```

**Two patches.** Try these when the library splits the strings by register:

```text
1   Ensembles - Strings - High Strings    90L / 35R
2   Ensembles - Strings - Low Strings     15R / 85R
```

**One complete patch.** Place the recording as a whole:

```text
1   Ensembles - Strings - All Strings     90L / 85R
```

These are **alternatives, not processing stages**. If you've already placed the five sections, applying All Strings to their bus will reposition the result a second time. Only do that if you want to move or narrow the entire group.

The same choice applies to a drum kit, backing vocals or a layered synth. Do you want to move one voice within the group, or the whole group relative to the rest of the mix?

## Stereo charts

Read the charts from left to right, facing the players. **Bar ends** are the two input destinations; the **dot** is their midpoint. Negative numbers mean left, positive mean right. A row is a starting point, not a measured seat. Vertical order does not represent depth.

<a id="modern-orchestra-chart"></a>

### Modern and Ensembles

Both libraries use the same modern American seating layout. The chart shows each shared placement only once. The 113 rows include alternatives, not 113 simultaneous players.

![Symphonic overview with bars for destinations and dots for midpoints.](placement.svg)

<details>
<summary>Show all 113 Modern and Ensembles placements</summary>

[Open the full chart at original size](placement-all.svg)

![All symphonic placements grouped by instrument family, with left and right destinations.](placement-all.svg)

</details>

### Chamber orchestra chart

![Compact Chamber seating from the conductor's perspective.](placement-chamber.svg)

<details>
<summary>Show all 15 Chamber positions and player counts</summary>

Half-width is the distance from the midpoint to either handle in pan points. Its numeric value matches the Width percentage.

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

</details>

## Understanding the placement choices

Check your patch against these groupings. Sample libraries may divide the same players differently.

| Family | High | Low | All |
| --- | --- | --- | --- |
| Strings | Violins I and II, violas | Cellos and double basses | All five sections |
| Woodwinds | Piccolo, flutes including alto flute, oboes, English horn, clarinets | Bass clarinet, bassoons, contrabassoon | Both groups |
| Brass | Horns and trumpets | Trombones, tuba/cimbasso where present | Both groups |

Divisi A/B keep their section's center rather than assuming a desk split. Choir uses one left-to-right SATB layout: Women's Choir groups sopranos and altos; Men's Choir groups tenors and basses. Organ keeps the original stereo image because its position depends on the venue.

## Create and customize your own presets

1. Adjust a placement by ear. In the FX window choose **+ → Save preset…** and use a new name to keep the original.
2. To revise your own preset, adjust the handles and save under that same name. Use **Rename preset** or **Delete preset** to manage your entries.
3. For a backup or another machine, choose **+ → Export preset library (.rpl)**. Save the whole list outside the package folder.

## Installation, updates and recovery

### Installed files

```text
stagepan/
├── stagepan.jsfx
├── stagepan.jsfx.rpl
└── presets/
    ├── StagePan-Orchestra-Modern.RPL
    ├── StagePan-Orchestra-Chamber.RPL
    └── StagePan-Orchestra-Ensembles.RPL
```

`stagepan.jsfx.rpl` contains all **142 factory presets** in Modern, Chamber, Ensembles order. REAPER imports them on first plug-in load. The three separate files contain the same entries for selective recovery. **Don't import them again if all three groups are present.**

### Upgrading from 0.6.2

Look for `Ensembles - Strings - High Strings`. If the group is present, you're done. **151 names instead of 142?** REAPER can keep the nine older Modern names alongside the new ones. There's no need to delete them. Counts exclude personal presets.

If the entire Ensembles group is missing, [import only Ensembles](#recovering-a-missing-library).

<details>
<summary>Technical note: how REAPER updated the factory bank in testing</summary>

On Windows with REAPER 7.86, the difference between the old and new `stagepan.jsfx.rpl` modification times mattered. At 7,201 seconds the list stayed at 128; at 7,202 seconds REAPER added all 23 new names on plug-in load. A further restart kept 151 distinct names. This is an observation, not a guaranteed threshold. Waiting with unchanged files doesn't alter their timestamps.

</details>

### Recovering a missing library

1. Select **JS: StagePan** and back up your list with **+ → Export preset library (.rpl)**.
2. Choose **Options → Show REAPER resource path in explorer/finder**. For a ReaPack installation open `Effects/solyarisoftware reaper/jsfx/stagepan/presets/`, or download the missing file below.
3. With StagePan selected, choose **+ → Import preset library (.rpl)** and open that file once. If REAPER reports different paths, confirm only if both effects are StagePan. Check the dropdown before importing anything else.

| Missing group | Download raw file |
| --- | --- |
| Modern | [StagePan-Orchestra-Modern.RPL](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/presets/StagePan-Orchestra-Modern.RPL) |
| Chamber | [StagePan-Orchestra-Chamber.RPL](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/presets/StagePan-Orchestra-Chamber.RPL) |
| Ensembles | [StagePan-Orchestra-Ensembles.RPL](https://raw.githubusercontent.com/solyarisoftware/reaper/master/jsfx/stagepan/presets/StagePan-Orchestra-Ensembles.RPL) |

### Backup and sharing

ReaPack replaces distributed files, not your native user-preset `.ini`. REAPER keeps the live list separately for each effect identity. Export before moving machines or changing the plug-in path. An export includes imported and personal presets together; check for name conflicts when importing it elsewhere.

<a id="what-a-preset-is"></a>

<details>
<summary>Inside an RPL file</summary>

A REAPER Preset Library is a transport file for one effect, not a live link to the dropdown. This abbreviated example shows one entry:

```text
<REAPER_PRESET_LIBRARY "JS: StagePan [solyarisoftware reaper/jsfx/stagepan/stagepan.jsfx]"
  <PRESET `Modern - Strings - Violins I`
    <base64 payload>
  >
>
```

The payload encodes the JSFX slider state and preset name. Edit placements in StagePan and export a copy rather than editing the installed files. The factory bank uses 128 source definitions plus 14 aliases.

</details>

## Further reading

[Controls and perspective](USING.md) · [Signal processing](TECHNICAL.md) · [Source catalogs](../../resources/placement/README.md) · [Discuss placements](https://github.com/solyarisoftware/reaper/discussions/50)
