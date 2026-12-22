# Olivier Messiaen Modes

Version **0.6.0**

Play and edit Olivier Messiaen’s **seven modes of limited transposition** in [REAPER](https://www.reaper.fm/). Start with a short melody, try a different bass note, or find out which chords you can play without leaving a mode.

> [!TIP]
> **Play in REAPER:** [Install the scale files](#install) or go to [Quick start](#quick-start) if you already have them.<br>
> **Explore without REAPER:** [Download Mode Explorer](#mode-explorer) and open it in your browser.

> [!IMPORTANT]
> **Installed Version 0.5 or earlier (2024)?** Re-download **Version 0.6.0**. It fixes two scale definition errors: **Mode 6.4** (wrong pitches in both the `.reascale` file and the `ix_scales` `.txt` files) and the **Mode 7.2** degree label (`.reascale` only). Follow the [update instructions](CHANGELOG.md#updating-your-reaper-files). Preset names and numbering are unchanged.

## Who was Olivier Messiaen?

Olivier Messiaen (1908–1992) was a French composer and organist. He heard colours in combinations of sounds and spent years listening to birds, writing down their songs and weaving them into his music.

He was also fascinated by symmetry. A rhythm could sound the same read backwards. A scale could land on the same set of notes when shifted up by less than an octave. In his 1944 treatise *Technique de mon langage musical*, Messiaen described seven scales with this second property: his **modes of limited transposition**.

You can hear one of their possibilities right in REAPER. How many different major chords can you play without changing the scale? Try [Mode 2](modes/mode_2.md) and listen to what happens when you let one of those chords linger.

## What is a mode of limited transposition?

Play **C–D♭–E♭**. Now start on that last note and play the same two steps again: **E♭–E–F♯**. Keep going and you have Mode 2.

| | First group | Second | Third | Fourth |
|---|---|---|---|---|
| Notes | C–D♭–E♭ | E♭–E–F♯ | F♯–G–A | A–B♭–C |
| Steps in semitones | `1 2` | `1 2` | `1 2` | `1 2` |

Messiaen called these *symmetrical groups* ([Chapter XVI](docs/research/messiaen_reading_guide.md)). The last note of each group is the first of the next. Play that shared note only once. Each group adds two steps: a half step (`1`) and a whole step (`2`). In this guide, **repeating group** means the shortest pattern of steps that fills the octave when repeated.

Move the whole scale up three semitones, from C to E♭. You land at the start of the next group and play the same set of keys, one octave apart where needed. Only three different sets are possible: start on C, D♭ or D with the same `1 2` pattern. That early return is what *limited transposition* means.

<details>
<summary>Terms used in this guide</summary>

- **Mode** — one of Messiaen’s seven families, numbered 1 to 7.
- **Collection** — one concrete set of allowed pitches. Seven modes yield 33 collections in all; octaves count as one, and so do enharmonic names such as C♯ and D♭.
- **Transposition** — one of the limited versions of a mode obtained by moving every pitch by the same interval. Messiaen labels the distinct versions I, II, … with the original position as I; because the collection repeats, the labels wrap around.
- **Rotation** — where you begin reading a repeating pattern of steps. This project gives each distinct rotation a preset: `.1` is the reference pattern, `.2` moves the first interval to the end, and so on.
- **Preset** — the REAPER menu entry `mode.rotation` (for example `2.1`). The suffix selects a rotation, **not** Messiaen’s transposition number.
- **Root** — REAPER’s reference note, written before the slash (`C / 2.1`). It places the pattern on the keyboard; it does not decide the tonal centre or the note a melody must start on.
- **Degree** — one position in a scale or interval pattern, such as the second degree of Mode 2.

</details>

## Mode Explorer

See the notes on a keyboard and a chromatic circle. Start with a REAPER root and preset to identify the transposition, or choose a transposition to find every equivalent setting.

> [!NOTE]
> **Mode Explorer is in alpha.** The interface may change. The tool works offline as a single HTML file, without REAPER or a web server.

<img src="img/mode_explorer.png" alt="Mode Explorer showing Mode 2, transposition I" width="720">

1. Right-click **[Download Mode Explorer](https://raw.githubusercontent.com/solyarisoftware/reaper/master/scales/messiaen/tools/mode_explorer.html)** and choose **Save link as…**. If you see HTML code, go back and save the link instead.
2. Save it as `mode_explorer.html` (not `.txt`).
3. Double-click the file to open it in your browser. If you already downloaded the repository, open `scales/messiaen/tools/mode_explorer.html`.

Start at `C / 2.1`. In **Symmetrical groups**, select D♭. The setting changes to `D♭ / 2.2`, but the same piano keys stay highlighted. [Read the user guide](tools/README.md).

## Quick start

[Install the scale files](#install) first. Both formats contain the same 22 presets. The files define the allowed pitches; the tool decides what happens when you play or draw a note outside the scale.

| To… | Use | Files |
|---|---|---|
| Snap notes while editing in the MIDI Editor | Key Snap | [Olivier-Messiaen-Modes.reascale](reascales/Olivier-Messiaen-Modes.reascale) |
| Move incoming notes into the scale as you play | ReaControlMIDI → Snap to scale | The same `.reascale` file |
| Silence out-of-scale keys (**Block**) or redirect them to nearby pitches (**Remap**) | JS: MIDI Snap To Key | [ix_scales](ix_scales/) — one `.txt` per preset |

The MIDI Editor and JS: MIDI Snap To Key are independent: their settings do not sync, and the editor does not filter live input. To try C and preset `2.1` and check what you hear, follow [Check it’s working](#check-its-working).

## First listen

Keep **C** and **`2.1`** selected. Play or draw these five notes slowly, holding the last one a little longer:

```text
C   D♭   E♭   E   G
```

Now play the same phrase over a low C. Repeat it over a low E♭ instead. Does the last G sound equally settled both times?

You’ve just explored two ways of hearing the same **mode**. For now, think of a mode as a family of scales with a distinctive pattern of distances between notes. You can use those notes one at a time for a melody or together for chords. REAPER’s **root** tells the preset where to lay out the pattern. It doesn’t tell you which note to start on or what to play in the bass.

### Try a different pattern

Keep C selected, switch to **`2.2`** and play the second line. Use the same rhythm for both.

```text
2.1    C   D♭   E♭   E   G
2.2    C   D    E♭   F   A♭
```

Listen to the first step. C to D♭ is a **half step** (one semitone): the very next piano key, black or white. C to D is a **whole step** (two semitones). The two scales alternate half and whole steps, but begin differently. The five-note phrase skips one scale note before its last note. Both presets belong to Mode 2.

## The seven modes

Select a mode number in the table for its complete preset and transposition charts. In REAPER, choose a **mode** from the menu, then a **preset** within it. The first number tells you the mode: `3.1`, `3.2` and `3.3` all belong to Mode 3. Start with `.1` in each family and keep C as your reference while you compare them.

| Mode | Presets | Notes per octave | What to listen for |
|---|---|---:|---|
| [1](modes/mode_1.md) | `1.1` | 6 | The whole-tone scale. Every step is the same size. |
| [2](modes/mode_2.md) | `2.1`–`2.2` | 8 | The octatonic scale. Short and long steps alternate. |
| [3](modes/mode_3.md) | `3.1`–`3.3` | 9 | Play C–D–E♭–E. Repeat that four-note shape from E. |
| [4](modes/mode_4.md) | `4.1`–`4.4` | 8 | Play C–D♭–D, then listen to the wider jump to F. |
| [5](modes/mode_5.md) | `5.1`–`5.3` | 6 | Compare C–D♭–F with Mode 4. What happens when you leave out D? |
| [6](modes/mode_6.md) | `6.1`–`6.4` | 8 | Two whole steps, then two half steps. Compare with Mode 2. |
| [7](modes/mode_7.md) | `7.1`–`7.5` | 10 | Almost every piano key is available. Listen for the gaps where E and B♭ would be. |

> [!TIP]
> **Want to keep playing?** Jump to the [root and preset tables](#which-root-and-preset-should-i-use-for-a-given-transposition) or the [listening guide](guides/usage_and_influences.md). To understand why some modes have more presets than others, start with the two versions of Mode 2 you just played.

## How the seven modes are built

Read each box as a group of **steps**, not note names or scale degrees. Each number tells you how many semitones to move from the previous note. The last step takes you to the octave. The table shows the `.1` preset of each mode.

| Mode | Repeating group | One octave in semitones | Groups | Notes |
|---|---|---|---:|---:|
| [1](modes/mode_1.md) | `2` | `2` `2` `2` `2` `2` `2` | 6 | 6 |
| [2](modes/mode_2.md) | `1 2` | `1 2` `1 2` `1 2` `1 2` | 4 | 8 |
| [3](modes/mode_3.md) | `2 1 1` | `2 1 1` `2 1 1` `2 1 1` | 3 | 9 |
| [4](modes/mode_4.md) | `1 1 3 1` | `1 1 3 1` `1 1 3 1` | 2 | 8 |
| [5](modes/mode_5.md) | `1 4 1` | `1 4 1` `1 4 1` | 2 | 6 |
| [6](modes/mode_6.md) | `2 2 1 1` | `2 2 1 1` `2 2 1 1` | 2 | 8 |
| [7](modes/mode_7.md) | `1 1 1 2 1` | `1 1 1 2 1` `1 1 1 2 1` | 2 | 10 |

**Try both rotations in the MIDI Editor.** Keep **Key Snap** on and the root at C. Draw a new ascending line for each preset. Notice which note comes after C:

| Preset | One octave | First three notes | Transposition |
|---|---|---|---|
| `2.1` | `1 2` `1 2` `1 2` `1 2` | C–D♭–E♭ | I |
| `2.2` | `2 1` `2 1` `2 1` `2 1` | C–D–E♭ | III |

Both patterns cover three semitones per group. The middle note changes. To keep the original collection instead, use `2.2` with root D♭: you now start on the second note of the original line.

## Rotation vs. transposition

In `C / 2.2`, **C** is the root, **2** is the mode and **.2** selects the second rotation. Does that mean you are playing Mode 2, transposition II? No — with root C you get **III**. Here is why the two numbers differ.

| | Rotation | Transposition |
|---|---|---|
| What do you change? | Where you start reading the steps | The pitch of every note by the same amount |
| One step in Mode 2 | Read `1 2` as `2 1` | Move C–D♭–E♭ up one semitone to D♭–D–E |
| How do you count? | Starting degrees: `.1`, `.2`, … | Semitones above the reference collection: I = +0, II = +1, … |

> [!IMPORTANT]
> **Root and preset together determine the collection.** The preset gives you a pattern of steps. The root tells you which key to start on. The Roman numeral identifies the resulting collection within that mode.

In the MIDI Editor or **JS: MIDI Snap To Key**, keep the preset and change the root to transpose the pattern. Changing the preset while keeping the root puts a different rotation on the same key. To hear the difference, draw or play a new line after each change.

## Why 22 presets for 33 transpositions?

**Keep preset `2.1` and move the root up one semitone at a time.** Read each row from its root. Watch where **C** appears, regardless of octave.

| Root | Shift | Transposition | Notes with preset `2.1` |
|---|---:|---|---|
| C | +0 | I | **C** D♭ E♭ E F♯ G A B♭ |
| D♭ | +1 | II | D♭ D E F G A♭ B♭ B |
| D | +2 | III | D E♭ F F♯ A♭ A B **C** |
| E♭ | +3 | I again | E♭ E F♯ G A B♭ **C** D♭ |

The fourth row uses the same keys as the first. That gives **three distinct collections**. But only **two contain C**: I and III. Every preset in this project includes its root, so those are the only two you can get with root C. They are exactly the two choices you tried above: `C / 2.1` and `C / 2.2`.

Across all seven modes, **22** collections contain C. The same count holds for any other root. By changing the root you can reach all **33** collections.

Take **one** repeating group. **Count the steps** to find how many rotations you can select. **Add the steps** to find how many semitones it takes to return to the same collection, and therefore how many distinct transpositions there are. Mode 3 has three steps, but they span `2 + 1 + 1 = 4` semitones.

| Mode | Repeating group | Notes | Distinct rotations | Distinct transpositions |
|---|---|---:|---:|---:|
| [1](modes/mode_1.md) | `2` | 6 | 1 | 2 |
| [2](modes/mode_2.md) | `1 2` | 8 | 2 | 3 |
| [3](modes/mode_3.md) | `2 1 1` | 9 | 3 | 4 |
| [4](modes/mode_4.md) | `1 1 3 1` | 8 | 4 | 6 |
| [5](modes/mode_5.md) | `1 4 1` | 6 | 3 | 6 |
| [6](modes/mode_6.md) | `2 2 1 1` | 8 | 4 | 6 |
| [7](modes/mode_7.md) | `1 1 1 2 1` | 10 | 5 | 6 |
| **Total** | | | **22** | **33** |

## Does each rotation create a new mode?

**Not in Messiaen’s catalogue.** A rotation changes where you begin reading a cycle of intervals. A mode, in this guide, is one of Messiaen’s seven families. The two presets `2.1` and `2.2` are both ways to play Mode 2.

Why the confusion? Think of the white keys. Reading them from C gives the Ionian interval pattern; reading them from D gives the Dorian pattern. All seven starting notes give different patterns. But starting a melody on D alone does not make it sound Dorian.

Now read the eight notes of **Mode 2, first transposition** from each possible starting point:

| Start on | C | D♭ | E♭ | E | F♯ | G | A | B♭ |
|---|---|---|---|---|---|---|---|---|
| First step (semitones) | 1 | 2 | 1 | 2 | 1 | 2 | 1 | 2 |
| Matching preset | `2.1` | `2.2` | `2.1` | `2.2` | `2.1` | `2.2` | `2.1` | `2.2` |

Eight starting notes, **two interval patterns, one collection**. From C and E♭ you hear the same sequence of steps. From D♭ the cycle begins with a whole step instead of a half step. Messiaen treats all these readings as the same mode in the same transposition. In example 316 he compares two starting degrees; in 317 different voices start on different degrees at the same time.

### Three things to try in Mode 2

Each cell shows the transposition you get by combining the root on the left with the preset at the top. Start each experiment at **`C / 2.1`**.

| REAPER root | `2.1` (half–whole) | `2.2` (whole–half) |
|---|:---:|:---:|
| C | **I** | III |
| D♭ | II | **I** |
| D | III | II |
| E♭ | **I** | III |

1. **Read down.** Change only the root to D♭. Every note moves up one semitone: I becomes II.
2. **Read across.** Keep C and switch to `2.2`. The first step is now a whole step. You get III, the same keys as `D / 2.1`, read from C.
3. **Follow the bold I.** Switch to `D♭ / 2.2`. Both controls changed, but the allowed keys stayed the same. If you just want to start a melody on D♭, leave `C / 2.1` selected and play D♭ first.

**Listen over a low C.** Play E–G–B♭ above it with `2.1`, then F–A♭–B with `2.2`. The bass stays put while each upper voice rises a semitone. Now play only C–E♭–F♯–A. Those four notes belong to both collections. A preset controls which notes are available, not which note sounds like home.

<a id="from-reaper-to-messiaen"></a>

## With root C, which transposition does my preset give me?

Take the **C row** from the Mode 2 table above: I, III. You will find the same pair in **row 2** below. This table does the same lookup for all seven modes, always with root C.

Check the preset in the MIDI Editor or the **Scale File** name in **JS: MIDI Snap To Key**. For `4.2`, follow row **4** to column **.2**. The result is **VI**: Mode 4, transposition VI.

- **`.1`, `.2`, …** are rotations. A blank cell means there is no such preset for that mode.
- **I, II, …** identify collections. By convention, `.1` on C is always I.
- **Other transpositions** need a different root. Every preset includes its root, so with root C you can only select collections containing C.

For example, read across **Mode 2**. With C, `2.1` gives I and `2.2` gives III. Transposition II contains no C. The last column shows how to play it: change the root to D♭ and select `2.1`.

| Mode | `.1` | `.2` | `.3` | `.4` | `.5` | Other transpositions — example settings |
|---|---|---|---|---|---|---|
| [1](modes/mode_1.md) | I |  |  |  |  | II → `D♭ / 1.1` |
| [2](modes/mode_2.md) | I | III |  |  |  | II → `D♭ / 2.1` |
| [3](modes/mode_3.md) | I | III | II |  |  | IV → `E♭ / 3.1` |
| [4](modes/mode_4.md) | I | VI | V | II |  | III → `D / 4.1` · IV → `E♭ / 4.1` |
| [5](modes/mode_5.md) | I | VI | II |  |  | III → `D / 5.1` · IV → `E♭ / 5.1` · V → `E / 5.1` |
| [6](modes/mode_6.md) | I | V | III | II |  | IV → `E♭ / 6.1` · VI → `F / 6.1` |
| [7](modes/mode_7.md) | I | VI | V | IV | II | III → `D / 7.1` |

> [!TIP]
> **No extra presets are needed.** The 22 presets cover all 33 transpositions. The last column gives one setting for each remaining collection. Select a mode number to see every alternative.

These tables are calculated from the interval patterns, not reproduced from the treatise. Roman numerals label collections, not scale degrees or chords.

<details>
<summary>Why are the Roman numerals not in numerical order?</summary>

Take Mode 4. Its group `1 1 3 1` spans six semitones. Starting on each successive degree of the original collection puts you 0, 1, 2 or 5 semitones above C. To put each rotation back on C, move the whole collection **down** by that distance.

| Preset | Start in collection I | Shift back to C | Equivalent upward shift | Result |
|---|---|---:|---:|---|
| `4.1` | C | 0 | 0 | I |
| `4.2` | D♭ | −1 | +5 | VI |
| `4.3` | D | −2 | +4 | V |
| `4.4` | F | −5 | +1 | II |

Down one semitone and up five give the same keys because the collection repeats every six semitones. Since I means zero shift, +5 gives VI. See [the general calculation](docs/theory/mathematical_foundations.md#calculate-a-transposition-from-a-preset).

</details>

<a id="from-messiaen-to-reaper"></a>

## Which root and preset should I use for a given transposition?

**Keep the `.1` preset of your mode and move the root up one semitone for each successive transposition.** Start on C for I.

| Transposition | Root with preset `.1` |
|:---:|:---:|
| I | C |
| II | D♭ |
| III | D |
| IV | E♭ |
| V | E |
| VI | F |

Stop at II for Mode 1, III for Mode 2, IV for Mode 3 and VI for Modes 4–7. The next semitone brings you back to I.

For **Mode 2, transposition II**, try `D♭ / 2.1`. Here is how to use that setting:

- **Drawing notes in the MIDI Editor:** enable **Key Snap**, choose D♭ (C♯) as the root and select `2.1` in the Messiaen `.reascale` menu.
- **Playing a track:** insert **JS: MIDI Snap To Key** before the instrument. Set **Root Note** to D♭ (C♯), choose the `ix_scales` file starting with `2.1` in **Scale File**, and select **Block** to hear only notes in the collection.

### Equivalent settings in Mode 2

Pick a row, choose one note as the root and use the preset above it. For example, in row II, `D♭ / 2.1` and `D / 2.2` allow the same keys.

| Transposition | `2.1` | `2.2` |
|---|---|---|
| I | C, E♭, F♯, A | D♭, E, G, B♭ |
| II | D♭, E, G, B♭ | D, F, A♭, B |
| III | D, F, A♭, B | C, E♭, F♯, A |

Read all the notes across a row to get the complete collection. Equivalent settings mean the same allowed pitches, not necessarily the same [MIDI Transpose behaviour](guides/transpose_experiments.md).

**Full preset and root tables:** [Mode 1](modes/mode_1.md) · [Mode 2](modes/mode_2.md) · [Mode 3](modes/mode_3.md) · [Mode 4](modes/mode_4.md) · [Mode 5](modes/mode_5.md) · [Mode 6](modes/mode_6.md) · [Mode 7](modes/mode_7.md)

## Install

These are scale definitions, not a plugin. This collection contains two kinds of plain text file. Each one has **its own destination** inside REAPER’s resource folder:

- the **`.reascale`** file goes in the **`Data`** folder;
- the **22 `ix_scales` `.txt` files** go in the **`Data/ix_scales`** folder.

**JS: MIDI Snap To Key** and **ReaControlMIDI** come with REAPER: there is nothing else to install.

### 1. Find REAPER’s resource folder

In REAPER, choose **Options → Show REAPER resource path in explorer/finder**. A file manager window opens on a folder containing `REAPER.ini`, a `Data` folder and other subfolders. Keep that window open: it is your destination.

### 2. Copy the files to the right folders

| File in this collection | Copy it here, inside the resource folder | What it enables |
|---|---|---|
| `reascales/Olivier-Messiaen-Modes.reascale` | `Data` | the 22 entries in the MIDI Editor’s scale menu and in ReaControlMIDI |
| all 22 `.txt` files in `ix_scales/` | `Data/ix_scales` | the 22 **Scale File** choices in JS: MIDI Snap To Key |

Do **not** copy the repository folders themselves, and do not copy `ix_scales/README.md`. Copy only the files listed above. If files with the same names already exist there, back them up first.

When you are done, the relevant part of REAPER’s resource folder looks like this:

```text
REAPER resource folder/
  Data/
    Olivier-Messiaen-Modes.reascale
    ix_scales/
      1.1 - 2 2 2 2 2 2.txt
      ...
```

`Data` and `Data/ix_scales` are normal REAPER folders, not files created by this project. REAPER already uses `Data` for scales such as `sample.reascale`. If `ix_scales` is missing, create it inside `Data`.

Where is the resource folder normally? These are the default locations:

| System | Default REAPER resource folder |
|---|---|
| Windows | `C:\Users\<name>\AppData\Roaming\REAPER` (also written `%APPDATA%\REAPER`) |
| macOS | `/Users/<name>/Library/Application Support/REAPER` |
| Linux | `/home/<name>/.config/REAPER` (or `$XDG_CONFIG_HOME/REAPER`) |

You do not have to guess: **Options → Show REAPER resource path in explorer/finder** always opens the folder REAPER is actually using, even if you moved it or use a portable installation.

> [!TIP]
> **Why two folders?** REAPER reads `.reascale` files from `Data` automatically, so the mode appears in the scale menu without browsing for it. **JS: MIDI Snap To Key** instead reads only the `.txt` files inside `Data/ix_scales`; it ignores `.reascale` files. Copying each file to its own folder makes both tools work.

### 3. Select the scale in REAPER

- **MIDI Editor:** open a MIDI item, then in the scale menu next to **Key Snap** choose **root C → Messiaen Mode 2 → 2.1** (or `2.1 - …`). Enable **Key Snap**. If the Messiaen menu is not listed, restart REAPER or use **Load…** in the same menu and pick `Data/Olivier-Messiaen-Modes.reascale`.
- **JS: MIDI Snap To Key:** add the effect before your instrument on the track (or as an Input FX). Set **Root Note** to **C**, choose the scale file starting with `2.1` in **Scale File**, and pick **Block** or **Remap** in **Mode**.

### Check it’s working

With root **C** and preset **2.1**, play or draw C♯ and then D.

- In the MIDI Editor with Key Snap on, only the pitches of C / `2.1` are available while drawing or moving notes.
- With JS: MIDI Snap To Key in **Block** mode you hear one attack (C♯); in **Remap** mode you hear C♯ twice.

If nothing changes, check that the root is C, the preset is `2.1`, **Key Snap** is enabled and the effect is before your instrument on the right MIDI channel.

![Messiaen modes in the REAPER MIDI Editor](img/screenshot.png)

## More about Messiaen’s modes

**[Exploring Messiaen’s modes](docs/README.md)** — Start with [rotation and transposition](docs/theory/rotations_and_transpositions.md), compare [diatonic and symmetric modes](docs/theory/diatonic_and_symmetric_modes.md), or [derive the preset tables](docs/theory/mathematical_foundations.md). For sources, see the [reading guide to Messiaen’s treatise](docs/research/messiaen_reading_guide.md) and the [Cockos forum history](docs/research/cockos_forum_history.md).

- [Harp glissandi in Messiaen’s modes](guides/harp_glissandi.md) — Which modes fit a single pedal setting? Try three MIDI examples and compare a harp glissando with a full octatonic run.
- [Recording and editing](guides/recording_and_editing.md) — Choose between Input FX and Track FX.
- [Scale formats](guides/reascale_format.md) — Build a scale by hand and compare two ways to label degrees.
- [Transpose experiments](guides/transpose_experiments.md) — Why did two different nine-note runs produce the same six pitches in REAPER? Compare the MIDI results and try the test files.
- [Chords in modes](guides/chords_in_modes.md) — Explore chord suggestions from Lokasenna’s Theory Helper and check them against the scale.
- [Chord formulas](../../docs/music-theory/chord-formulas.md) and [interval tables](../../docs/music-theory/intervals.md) — Shared references for translating between degrees and semitones.
- [Listening guide](guides/usage_and_influences.md) — Compare whole-tone and octatonic passages and explore further listening.
- [Validate the scale files](tools/README.md#validate-the-scale-files) — Check both formats with Python.
- [Changelog](CHANGELOG.md) — Release history, corrections and update instructions.

## References

Olivier Messiaen, *Technique de mon langage musical* (Alphonse Leduc, 1944). The [scanned edition](https://monoskop.org/images/5/50/Messiaen_Olivier_The_Technique_of_My_Musical_Language.pdf) combines John Satterfield’s English translation of the text (1956) with the musical examples in French.

- **Chapter XVI, §3**, vol. I, p. 59; vol. II, p. 50 (PDF pp. 56 and 125). Examples 312–315 count transpositions; 316–317 change starting degrees within the first transposition.
- **Chapter XVI, §§4–5**, vol. I, pp. 60–62. See examples 329–333 for Mode 3 and 341–349 for truncations and Modes 4 and 5.
- **Chapter XVII, §1**, vol. I, p. 64. Examples 358–361 explore the relationship between a collection and the tonal centre a listener hears.

[REAPER forum discussion](https://forum.cockos.com/showthread.php?p=2807260#post2807260) · [Mode of limited transposition on Wikipedia](https://en.wikipedia.org/wiki/Mode_of_limited_transposition)

Rick Beato’s introductory YouTube video:

[![Rick Beato's introductory YouTube video](https://img.youtube.com/vi/nCXxV7eDEPc/0.jpg)](https://www.youtube.com/watch?v=nCXxV7eDEPc)

## Status / How to contribute

The scale files are checked against the interval patterns. The [chord collection](guides/chords_in_modes.md) and the comparison of [Transpose behaviour](guides/transpose_experiments.md) are works in progress.

Contributions and suggestions are welcome. Please [open an issue in REAPER tools](https://github.com/solyarisoftware/reaper/issues) with your REAPER version, root, rotation and the notes you expected to hear.

[Back to top](#olivier-messiaen-modes) · [All scale collections](../README.md)

---
