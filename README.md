# REAPER tools

Open-source JSFX tools for REAPER, distributed through **ReaPack**. Place stereo sources, see
how sampled instruments respond to MIDI, turn held notes into trills, and inspect MIDI CC.

**[Install in REAPER](#install)** · [Use JSFX in another DAW](#use-jsfx-in-another-daw)

## Packages

| Package | Maturity | What it does |
|---|---|---|
| [StagePan](stagepan/README.md) | ![status: BETA](https://img.shields.io/badge/status-BETA-blue) | Narrow and move a stereo source without fading out one of its two inputs. |
| [BloomScope](bloomscope/README.md) | ![status: ALPHA](https://img.shields.io/badge/status-ALPHA-yellow) | See when a sampled instrument's sound starts and how long it lasts relative to the MIDI notes. |
| [PolyTrills](polytrills/README.md) | ![status: ALPHA](https://img.shields.io/badge/status-ALPHA-yellow) | Turn the MIDI notes you hold into trills. |
| [CCScope](ccscope/README.md) | ![status: BETA](https://img.shields.io/badge/status-BETA-blue) | See what your MIDI controller sends, by CC and channel. |

Try ALPHA tools in a test project before relying on them. These are [project maturity
levels](CONTRIBUTING.md#maturity-levels), not ReaPack pre-release flags.

## Install

Install [ReaPack](https://reapack.com/) first if it is not already in REAPER.

1. In REAPER, open **Extensions → ReaPack → Import repositories** and paste this URL:

   ```text
   https://github.com/solyarisoftware/reaper/raw/master/index.xml
   ```

2. Open **Extensions → ReaPack → Browse packages**. Search for the tool by name, right-click
   it, choose **Install**, then click **Apply**.
3. In REAPER's track FX browser, search for the installed tool by name and add it to the track.

To update installed tools, use **Extensions → ReaPack → Synchronize packages**. For manual
installation without ReaPack, see the relevant package README above.

## Use JSFX in another DAW

A `.jsfx` file is source code, not a VST3, CLAP or AU plug-in. You can try loading it in another
DAW with [Joep Vanlier's ysfx fork](https://github.com/JoepVanlier/ysfx). ReaPack is not needed.

1. Download a [ysfx build](https://github.com/JoepVanlier/ysfx/releases) for your OS and a format
   your DAW supports: VST3, CLAP or AU on macOS. Install it and rescan the DAW's plug-ins if needed.
2. Save the raw [stagepan.jsfx](https://raw.githubusercontent.com/solyarisoftware/reaper/master/stagepan/stagepan.jsfx)
   file. StagePan has no companion files. For packages that use `.jsfx-inc` files, download the
   repository archive and keep those files next to the matching `.jsfx`.
3. Add **ysfx-s FX** to a stereo audio track. In its window, click **Load** and select `stagepan.jsfx`.
   Play stereo audio, drag down to narrow the pair, then drag sideways to place it.

Compatibility outside REAPER has not been verified for these tools. MIDI routing depends on the
DAW and plug-in format; PolyTrills, for example, needs its MIDI output routed to an instrument.
BloomScope's optional Lua actions are REAPER-only and do not run in ysfx.

## Feedback and contributions

- Bugs and defined feature requests: [Issues](https://github.com/solyarisoftware/reaper/issues).
- Ideas and open design questions: [Ideas](https://github.com/solyarisoftware/reaper/discussions/categories/ideas).

Start the title with the tool name, such as `CCScope - …`. For a report about another DAW,
include the OS, DAW version, plug-in format, ysfx version and tool version. See
[CONTRIBUTING.md](CONTRIBUTING.md) for what to include in a report and how to contribute.

## Related repositories

These companion repositories contain `.reascale` files: scale and mode definitions you can
load in REAPER's MIDI editor to explore the pitch collections used by each composer. They are
not JSFX plug-ins and are not installed by this ReaPack repository.

| Collection | What it contains |
|---|---|
| [Claude Debussy's Scales](https://github.com/solyarisoftware/Claude-Debussy-Scales) | Whole-tone, octatonic, pentatonic, diatonic and acoustic collections, with examples from Debussy's music. |
| [Alexander Scriabin's Scales](https://github.com/solyarisoftware/Alexander-Scriabin-Scales) | The Prometheus (Mystic) scale and related pitch collections, with interval patterns and rotations. |
| [Olivier Messiaen's Modes](https://github.com/solyarisoftware/Olivier-Messiaen-Modes) | All seven Modes of Limited Transposition, with their distinct rotations and notes on MIDI editing. |

To try a collection, download its `.reascale` file, copy it into `Data/` in your REAPER resource
folder, and load it from the **Key snap** scale menu in the MIDI editor. Each repository explains
its scales and how they are organised.

## Support

If these tools are useful to you, you can star the repository or
[donate via PayPal](https://www.paypal.com/donate/?hosted_button_id=AEV3EVJEUFM32) (minimum 5 EUR).
Donations are optional and help fund this work. They do not unlock features, change the license
or guarantee implementation, priority, a delivery date or support.

## License

[MIT](LICENSE) — Copyright (c) 2025-2026 Giorgio Robino.
