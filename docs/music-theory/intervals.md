# Interval tables

Count semitones from a starting note. See [MIDI note numbers and octave names](midi-note-numbers.md) to look up a pitch. For example, from MIDI 60 (C), `+4` gives MIDI 64 (E) and `−4` gives MIDI 56 (A♭). Both spans are major thirds, in opposite directions.

## Reading the tables

- **Semitones** gives the signed MIDI offset. The sign indicates direction, not quality. For example, both `5` and `-5` describe a perfect fourth (`P4`) in these tables.
- **Interval Symbol** combines quality and number. `P` means perfect, `M` major, `m` minor, `A` augmented and `d` diminished. Case matters: `m3` spans three semitones, `M3` four.
- **Interval Name** spells out the symbol. The number counts letter names inclusively: C–D–E makes a third, whether the last note is E♭ or E.
- **Numeric Shorthand** uses a major or perfect interval as the baseline. A trailing `-` lowers its size by one semitone; `+` raises it by one. Thus `3-` means a minor third and `5-` a diminished fifth. These are local conventions, not [`.reascale` labels](../../scales/messiaen/guides/reascale_format.md).
- **Common Name / Description** gives a familiar term or describes the span. For compound intervals it shows how to build on an octave.
- **Whole Steps + Half Steps** gives the unsigned distance. `W` is two semitones and `H` is one, so `2W + 1H` means five semitones in either direction.

### Enharmonic equivalents

In twelve-tone equal temperament (12-TET), C–F♯ and C–G♭ both span six semitones ascending. The first is an augmented fourth (`A4`), the second a diminished fifth (`d5`). MIDI note numbers alone cannot tell you which spelling was intended. The tables list common names and selected alternatives, not every possible spelling. For example, the three-semitone row lists `m3` (C–E♭), but `A2` (C–D♯) is also possible.

### Steps and offsets

A sequence of step sizes is different from a list of offsets from a fixed root. Each step begins where the previous one ends. For example, in the [repeating groups of Messiaen’s Mode 2](../../scales/messiaen/README.md#how-the-seven-modes-are-built), preset `2.1` repeats `1 2` four times. From MIDI 60, the first group takes you to 61 and then 63. Start the next group at 63, not back at 60.

## Ascending intervals

| Semitones | Interval Symbol | Interval Name | Numeric Shorthand | Common Name / Description | Whole Steps + Half Steps |
|---:|---|---|---|---|---|
| 0 | P1 | Perfect Unison | 1 | Unison | 0 |
| 1 | m2 | Minor Second | 2- | Half step | 1H |
| 2 | M2 | Major Second | 2 | Whole step | 1W |
| 3 | m3 | Minor Third | 3- | A tone and a half | 1W + 1H |
| 4 | M3 | Major Third | 3 | Two whole tones | 2W |
| 5 | P4 | Perfect Fourth | 4 | Two and a half tones | 2W + 1H |
| 6 | A4/d5 | Augmented Fourth / Diminished Fifth | 4+/5- | Tritone | 3W |
| 7 | P5 | Perfect Fifth | 5 | Three and a half tones | 3W + 1H |
| 8 | m6/A5 | Minor Sixth / Augmented Fifth | 6-/5+ | Four whole tones | 4W |
| 9 | M6 | Major Sixth | 6 | Four and a half tones | 4W + 1H |
| 10 | m7 | Minor Seventh | 7- | Five whole tones | 5W |
| 11 | M7 | Major Seventh | 7 | Five and a half tones | 5W + 1H |
| 12 | P8 | Perfect Octave | 8 | Six whole tones | 6W |
| 13 | m9 | Minor Ninth | 9- | Octave + half step | 6W + 1H |
| 14 | M9 | Major Ninth | 9 | Octave + whole step | 7W |
| 15 | m10 | Minor Tenth | 10- | Octave + minor third | 7W + 1H |
| 16 | M10 | Major Tenth | 10 | Octave + major third | 8W |
| 17 | P11 | Perfect Eleventh | 11 | Octave + perfect fourth | 8W + 1H |
| 18 | A11/d12 | Augmented Eleventh / Diminished Twelfth | 11+/12- | Octave + tritone | 9W |
| 19 | P12 | Perfect Twelfth | 12 | Octave + perfect fifth | 9W + 1H |
| 20 | m13/A12 | Minor Thirteenth / Augmented Twelfth | 13-/12+ | Octave + minor sixth | 10W |
| 21 | M13 | Major Thirteenth | 13 | Octave + major sixth | 10W + 1H |
| 22 | m14 | Minor Fourteenth | 14- | Octave + minor seventh | 11W |
| 23 | M14 | Major Fourteenth | 14 | Octave + major seventh | 11W + 1H |
| 24 | P15 | Perfect Fifteenth | 15 | Double octave | 12W |

## Descending intervals

| Semitones | Interval Symbol | Interval Name | Numeric Shorthand | Common Name / Description | Whole Steps + Half Steps |
|---:|---|---|---|---|---|
| 0 | P1 | Perfect Unison | 1 | Unison | 0 |
| -1 | m2 | Minor Second | 2- | Down a half step | 1H |
| -2 | M2 | Major Second | 2 | Down a whole step | 1W |
| -3 | m3 | Minor Third | 3- | Down a tone and a half | 1W + 1H |
| -4 | M3 | Major Third | 3 | Down two whole tones | 2W |
| -5 | P4 | Perfect Fourth | 4 | Down two and a half tones | 2W + 1H |
| -6 | A4/d5 | Augmented Fourth / Diminished Fifth | 4+/5- | Down three whole tones | 3W |
| -7 | P5 | Perfect Fifth | 5 | Down three and a half tones | 3W + 1H |
| -8 | m6/A5 | Minor Sixth / Augmented Fifth | 6-/5+ | Down four whole tones | 4W |
| -9 | M6 | Major Sixth | 6 | Down four and a half tones | 4W + 1H |
| -10 | m7 | Minor Seventh | 7- | Down five whole tones | 5W |
| -11 | M7 | Major Seventh | 7 | Down five and a half tones | 5W + 1H |
| -12 | P8 | Perfect Octave | 8 | Down six whole tones | 6W |
| -13 | m9 | Minor Ninth | 9- | Down an octave + a half step | 6W + 1H |
| -14 | M9 | Major Ninth | 9 | Down an octave + whole step | 7W |
| -15 | m10 | Minor Tenth | 10- | Down an octave + minor third | 7W + 1H |
| -16 | M10 | Major Tenth | 10 | Down an octave + major third | 8W |
| -17 | P11 | Perfect Eleventh | 11 | Down an octave + perfect fourth | 8W + 1H |
| -18 | A11/d12 | Augmented Eleventh / Diminished Twelfth | 11+/12- | Down an octave + tritone | 9W |
| -19 | P12 | Perfect Twelfth | 12 | Down an octave + perfect fifth | 9W + 1H |
| -20 | m13/A12 | Minor Thirteenth / Augmented Twelfth | 13-/12+ | Down an octave + minor sixth | 10W |
| -21 | M13 | Major Thirteenth | 13 | Down an octave + major sixth | 10W + 1H |
| -22 | m14 | Minor Fourteenth | 14- | Down an octave + minor seventh | 11W |
| -23 | M14 | Major Fourteenth | 14 | Down an octave + major seventh | 11W + 1H |
| -24 | P15 | Perfect Fifteenth | 15 | Down two octaves | 12W |
