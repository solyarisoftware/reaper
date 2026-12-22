# Scale collections for REAPER

Download a scale file for the MIDI Editor or open a collection's guide for the pitch patterns,
examples and sources.

> [!IMPORTANT]
> These collections are installed manually; they are not ReaPack packages.

| Collection | Scale files | What to explore |
| --- | --- | --- |
| [Olivier Messiaen](messiaen/README.md) | [`.reascale`](messiaen/reascales/Olivier-Messiaen-Modes.reascale) · [`ix_scales`](messiaen/ix_scales/README.md) | Seven modes of limited transposition, their rotations and the offline Mode Explorer. |
| [Alexander Scriabin](scriabin/README.md) | [`.reascale`](scriabin/Alexander-Scriabin-Scales.reascale) | The Prometheus (Mystic) scale and related pitch collections. |
| [Claude Debussy](debussy/README.md) | [`.reascale`](debussy/Claude-Debussy-Scales.reascale) | Whole-tone, octatonic, pentatonic, diatonic and acoustic collections. |

## Install a `.reascale` file

1. Open the `.reascale` link above and download the raw file.
2. In REAPER, choose **Options → Show REAPER resource path in explorer/finder** and copy the file into `Data/`.
3. Open a MIDI item and select or load the file using the MIDI Editor’s **Key Snap** menu.

> [!NOTE]
> For **JS: MIDI Snap To Key**, use the separate `.txt` files: see the
> [Messiaen installation guide](messiaen/README.md#install). Those files go in `Data/ix_scales/`, not
> in `Data/` itself. Scriabin and Debussy are supplied as `.reascale` only.

## Shared references

Use the [interval tables](../docs/music-theory/intervals.md) and
[chord formulas](../docs/music-theory/chord-formulas.md) with any collection. These references
are general music theory, not claims about the harmony of a particular composer.

[MIT License](../LICENSE.md) · [Back to REAPER tools](../README.md)
