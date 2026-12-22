# Alexander Scriabin's Scales

This collection contains a REAPER `.reascale` file documenting the scales and pitch collections used by composer **Alexander Scriabin** (1872–1915).

> [!NOTE]
> This collection is a work-in-progress proof-of-concept draft.

Scriabin was a Russian composer whose late harmonic language moved progressively away from traditional tonality toward a personal system of synthetic scales and chords. His pitch world revolves around five key collections, arranged from the most symmetric/simple to the most complex:

1. **Whole-tone scale** — 6 notes, 1 mode, 2 transpositions
2. **Octatonic scale** — 8 notes, 2 modes, 3 transpositions
3. **Prometheus/Mystic scale** — 6 notes, 6 modes, 6 transpositions
4. **Acoustic/Lydian dominant** — 7 notes, 7 modes, 12 transpositions
5. **Augmented Hexatonic** — 6 notes, 2 modes, 4 transpositions

The whole-tone and octatonic scales form the two "poles" of Scriabin's harmonic universe. The Prometheus scale is his signature collection. The Acoustic scale is its 7-note parent. The Augmented Hexatonic is a related symmetric color bridging Scriabin's world and Olivier Messiaen's Mode 3.

## Files Included

- **[Alexander-Scriabin-Scales.reascale](Alexander-Scriabin-Scales.reascale)** - REAPER scale file with all five Scriabin scale systems and their rotations
- [Scale descriptions and theoretical background](#scriabins-five-scales) below

## Scriabin's Five Scales

### 1. Whole-Tone Scale

**Intervals:** 2-2-2-2-2-2  
**Notes:** 6 notes | 1 mode | 2 transpositions

One of Scriabin's primary background harmonies, used throughout his late works. The scale is maximally symmetric: rotating it produces the same interval sequence, so there is only 1 mode. It is also Messiaen's Mode 1 (Mode of Limited Transposition). 

Closely related to the Prometheus scale: the Prometheus collection is a whole-tone scale with one pitch raised a semitone (A# → A), which disrupts the symmetry but dramatically expands harmonic resources across transpositions.

**Notes from C:** C D E F# Ab Bb (sharp notation: G#, A#)

| Id | Intervals in Semitones | Mode |
|:---|:----------------------|:-----|
| 1.1 | `2 2 2 2 2 2` | Root (unique) position |

---

### 2. Octatonic Scale

**Intervals:** 1-2-1-2-1-2-1-2 (and rotation)  
**Notes:** 8 notes | 2 modes | 3 transpositions

The other fundamental pole of Scriabin's harmonic language. Also known as the diminished scale, half-whole scale, or Messiaen's Mode 2. Its two modes (half-whole and whole-half) are both included. 

The scale's symmetry every minor third means only 3 distinct transpositions exist before cycling back. Scriabin used octatonic collections extensively alongside whole-tone passages, creating a tension between the two worlds.

| Id | Intervals in Semitones | Mode |
|:---|:----------------------|:-----|
| 2.1 | `1 2 1 2 1 2 1 2` | half-whole |
| 2.2 | `2 1 2 1 2 1 2 1` | whole-half |

**Notes from C (Mode 2.1):** C C# Eb E F# G A Bb  
**Notes from C (Mode 2.2):** C D Eb F F# Ab A B

---

### 3. Prometheus / Mystic Scale

**Intervals:** 2-2-2-3-1-2  
**Notes:** 6 notes | 6 modes | 6 transpositions

Scriabin's signature hexatonic collection, also known as the "Mystic chord" when voiced as ascending fourths: C-F#-Bb-E-A-D. Scriabin called it the "chord of the pleroma." From C the scale gives: C D E F# A Bb (degrees: 1-2-3-#4-6-b7).

#### Relation to Other Scales

**Whole-tone and Acoustic:** The Prometheus scale is a whole-tone scale with one note raised a semitone (A# → A, breaking the symmetry). It is also the Acoustic / Lydian dominant scale (see section 4) with the perfect fifth (G) omitted. Scriabin removed that fifth to exploit the resulting tonal ambiguity.

**Octatonic:** The Prometheus collection acts as a "mediator" between the whole-tone and octatonic harmonic worlds — it shares subsets with both.

Being an asymmetric hexatonic scale, all 5 rotations below produce genuinely distinct interval sequences.

| Id | Intervals in Semitones | Rotation |
|:---|:----------------------|:-----------|
| 3.1 | `2 2 2 3 1 2` | Root position |
| 3.2 | `2 2 3 1 2 2` | Rotation 1 |
| 3.3 | `2 3 1 2 2 2` | Rotation 2 |
| 3.4 | `3 1 2 2 2 2` | Rotation 3 |
| 3.5 | `1 2 2 2 2 3` | Rotation 4 |
| 3.6 | `2 2 2 2 3 1` | Rotation 5 |

---

### 4. Acoustic Scale / Lydian Dominant

**Intervals:** 2-2-2-1-2-1-2  
**Notes:** 7 notes | 7 modes | 12 transpositions

Also known as: Overtone scale, Lydian b7, Mixolydian #4, Bartók scale. From C: C D E F# G A Bb (degrees: 1-2-3-#4-5-6-b7).

#### Scriabin Connection — The Parent Scale of the Prometheus Scale

The Acoustic scale is the 7-note "parent" of Prometheus. Adding back the missing perfect fifth (G) to the Prometheus scale gives exactly the Acoustic scale: C D E F# [G] A Bb. Scriabin's documented use of this scale confirms it as part of his palette.

#### Historical Notes

The term "acoustic scale" was coined by Ernő Lendvai (1955) in his analysis of Béla Bartók, whose name is also attached to it. It appears in Liszt and Debussy in the 19th century, and in Stravinsky, Bartók, and Szymanowski in the 20th. In jazz it was formalized by George Russell (1953) as "Lydian dominant."

#### Equivalence to the Melodic Minor Modes

The 7 rotations of this scale are **IDENTICAL** to the complete set of 7 modes of the ascending melodic minor scale:

| Rotation | Intervals | Mode | Notes from C |
|:---------|:----------|:-----|:-------------|
| Base | `2-2-2-1-2-1-2` | Mode 4: Lydian dominant | C D E F# G A Bb |
| Rot.1 | `2-2-1-2-1-2-2` | Mode 5: Mixolydian b6 | C D E F G Ab Bb |
| Rot.2 | `2-1-2-1-2-2-2` | Mode 6: Locrian #2 | C D Eb F F# Ab Bb |
| Rot.3 | `1-2-1-2-2-2-2` | Mode 7: Altered / Super Locrian | C C# Eb E F# Ab Bb |
| Rot.4 | `2-1-2-2-2-2-1` | Mode 1: Melodic minor (ascending) | C D Eb F G A B |
| Rot.5 | `1-2-2-2-2-1-2` | Mode 2: Dorian b2 | C C# Eb F G A Bb |
| Rot.6 | `2-2-2-2-1-2-1` | Mode 3: Lydian augmented | C D E F# Ab A B |

Being asymmetric and 7-note, all 6 rotations are genuinely distinct — the richest family in this collection.

---

### 5. Augmented Hexatonic Scale

**Intervals:** 3-1-3-1-3-1  
**Notes:** 6 notes | 2 modes | 4 transpositions

Also known as: Symmetrical augmented scale, Minor-third half-step scale. From C: C Eb E G Ab B.  
Built from two augmented triads a semitone apart: {C E Ab} + {B Eb G}.

#### Scriabin Attribution — Caveat

This scale is sometimes listed among Scriabin's harmonic resources, but the attribution is indirect and not firmly documented. It is more directly associated with Franz Liszt (Faust Symphony, 1857) and prominent in Bartók, Schoenberg, Coltrane, and Oliver Nelson. It is included here as a closely related symmetric hexatonic color.

#### Relation to Messiaen's Mode 3

This is a deep formal connection operating on two levels:

1. **Subset (truncation):** Messiaen Mode 3 is the 9-note scale C D Eb E F# G Ab Bb B. Removing the three "passing tones" (D, F#, Bb) leaves exactly C Eb E G Ab B — the Augmented Hexatonic. Messiaen never codified it as a separate mode, likely because it is a subset of his Mode 3.

2. **Shared Symmetry:** Both scales are symmetric every major third (every 4 semitones). Mode 3 is built from THREE groups of [2-1-1]; the Augmented Hexatonic from THREE groups of [3-1]. Both therefore have exactly 4 transpositions before cycling.

Due to perfect 3-fold symmetry, only 1 genuine rotation exists.

| Id | Intervals in Semitones | Rotation |
|:---|:----------------------|:-----------|
| 5.1 | `3 1 3 1 3 1` | Root position |
| 5.2 | `1 3 1 3 1 3` | Rotation 1 |

---

## Quick Reference Table

| Scale | Id | Intervals | Modes | Transpositions |
|:------|:---|:----------|:------|:----------------|
| Whole-tone | 1.1 | `2 2 2 2 2 2` | 1 | 2 |
| Octatonic | 2.1 | `1 2 1 2 1 2 1 2` | 2 | 3 |
| Octatonic | 2.2 | `2 1 2 1 2 1 2 1` | | |
| Prometheus | 3.1-3.6 | `2 2 2 3 1 2` (+ 5 rotations) | 6 | 6 |
| Acoustic | 4.1-4.6 | `2 2 2 1 2 1 2` (+ 6 rotations) | 7 | 12 |
| Aug. Hexatonic | 5.1-5.2 | `3 1 3 1 3 1` (+ 1 rotation) | 2 | 4 |

---

## References

- [Wikipedia - Mystic chord](https://en.wikipedia.org/wiki/Mystic_chord)
- [Wikipedia - Acoustic scale](https://en.wikipedia.org/wiki/Lydian_dominant_scale)
- [Wikipedia - Augmented scale](https://en.wikipedia.org/wiki/Augmented_scale)
- [Wikipedia - Modes of Limited Transposition](https://en.wikipedia.org/wiki/Mode_of_limited_transposition)
- [Olivier Messiaen’s modes](../messiaen/README.md) · [All scale collections](../README.md)

---

## 🙏 Status / How to contribute

Contributions and suggestions are welcome in the [REAPER tools issue tracker](https://github.com/solyarisoftware/reaper/issues).

---
