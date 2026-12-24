# MIDI note numbers and octave names

**Middle C is MIDI note 60.** This chart uses scientific pitch notation (middle C = C4). Some software labels the same key C3 or C5. When comparing a piano roll with a sampler, check how each labels note 60 before transposing anything. Changing the display convention does not change the MIDI event.

## Keyboard map

![MIDI keyboard from C−1 (0) to G9 (127), with middle C highlighted in gold](midi-keyboard.svg)

Read each row from left to right, then continue on the next row. The shaded C keys mark octave boundaries. Black keys use sharps; the table below also gives their flat equivalents. [Open the full-size keyboard](midi-keyboard.svg).

## Note chart

Find the octave in the first column and the note name across the top. Each octave starts at C. For example, row 4 and column F♯/G♭ give **66**. To look up a number, reverse the process: **59** is B3, immediately below C4. Dashes mark numbers outside the MIDI range.

| Octave | C | C♯/D♭ | D | D♯/E♭ | E | F | F♯/G♭ | G | G♯/A♭ | A | A♯/B♭ | B |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| −1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
| 0 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
| 1 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 |
| 2 | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 | 46 | 47 |
| 3 | 48 | 49 | 50 | 51 | 52 | 53 | 54 | 55 | 56 | 57 | 58 | 59 |
| 4 | **60** | 61 | 62 | 63 | 64 | 65 | 66 | 67 | 68 | 69 | 70 | 71 |
| 5 | 72 | 73 | 74 | 75 | 76 | 77 | 78 | 79 | 80 | 81 | 82 | 83 |
| 6 | 84 | 85 | 86 | 87 | 88 | 89 | 90 | 91 | 92 | 93 | 94 | 95 |
| 7 | 96 | 97 | 98 | 99 | 100 | 101 | 102 | 103 | 104 | 105 | 106 | 107 |
| 8 | 108 | 109 | 110 | 111 | 112 | 113 | 114 | 115 | 116 | 117 | 118 | 119 |
| 9 | 120 | 121 | 122 | 123 | 124 | 125 | 126 | 127 | — | — | — | — |

## Comparing display conventions

| MIDI note number | Middle C = C3 | Middle C = C4 (this chart) | Middle C = C5 |
|---:|---|---|---|
| 0 | C−2 | C−1 | C0 |
| 60 | C3 | C4 | C5 |
| 69 | A3 | A4 | A5 |
| 127 | G8 | G9 | G10 |

For this chart, `octave = floor(number / 12) − 1`. The remainder `number mod 12` selects the note column, starting with C at 0. Conversely, `number = 12 × (octave + 1) + column`, where C is column 0 and B is column 11.

## MIDI range versus instrument range

MIDI accepts note numbers 0–127, but a patch may play only a subset. A standard 88-key piano spans A0–C8 (21–108 in this chart). A sampler may also assign keys outside the playing range to articulation switches. Check the patch mapping before setting note limits.

See also: [Interval tables](intervals.md) · [Chord formulas](chord-formulas.md) · [MIDI key number chart and octave conventions](https://computermusicresource.com/midikeys.html).
