# REAPER tools

My public REAPER tools, published as a **ReaPack repository** — install once, and REAPER keeps
them up to date.

## Install

In REAPER: *Extensions → ReaPack → Import a repository*, paste this URL, then synchronize:

```
https://github.com/solyarisoftware/reaper/raw/master/index.xml
```

Manual install, if you prefer: copy the `.jsfx` **and** its `.jsfx-inc` companions into the same
folder inside your REAPER resource directory (`Effects/<category>/` on Windows).

## Packages

| Package | Maturity | ReaPack category | What it does |
|---|---|---|---|
| [CCScope](ccscope/) | ![status: BETA](https://img.shields.io/badge/status-BETA-blue) | `ccscope` | Oscilloscope for MIDI CC: scrolling graph and fader bars, per channel, with performance metrics |
| [PolyTrills](polytrills/) | ![status: ALPHA](https://img.shields.io/badge/status-ALPHA-yellow) | `polytrills` | Turns held notes into trills — one note passes through, four give two parallel trills — with a rate in notes per second and a gesture calibrated on measured performances |
| [SmartPan](smartpan/) | ![status: ALPHA](https://img.shields.io/badge/status-ALPHA-yellow) | `smartpan` | Place a stereo pair on one ruler. Drag through mono into reverse, with magnetic snap at mono and center. |
| [BloomScope](bloomscope/) | ![status: ALPHA](https://img.shields.io/badge/status-ALPHA-yellow) | `bloomscope` | The **envelope** of a sampled instrument, not its waveform: stereo Peak/RMS history with the MIDI notes on the same timeline, so a patch's `Onset latency` can be inspected when choosing a timing offset, alongside its `Release time`. The combined sound, not one curve per note |

Maturity is a promise bound to the version number — ALPHA `0.0`–`0.1`, BETA `0.2`–`0.9`,
STABLE `1.0` and above — not a claim of quality: what each level allows you to assume is in
[CONTRIBUTING.md](CONTRIBUTING.md#maturity-levels). An ALPHA is a preliminary version, so
**expect bugs**: try it on a project you can throw away, and each package's README lists what
it does not do and what has not been verified yet.

Each package keeps its documentation next to its sources — README, changelog, screenshots:

- [`ccscope/`](ccscope/) — [README](ccscope/README.md) · [changelog](ccscope/CHANGELOG.md)
- [`polytrills/`](polytrills/) — [README](polytrills/README.md) · [changelog](polytrills/CHANGELOG.md) · [gesture corpus](polytrills/corpus/README.md)
- [`smartpan/`](smartpan/) — [gesture guide](smartpan/README.md) · [changelog](smartpan/CHANGELOG.md)
- [`bloomscope/`](bloomscope/) — [README](bloomscope/README.md) · [changelog](bloomscope/CHANGELOG.md) · [screenshots](bloomscope/images/) · [loop companion](bloomscope/docs/loop-companion.md)

Issues and discussions are the roadmap for each package; no separate roadmap file is kept.

## How this repository is organised

This is a ReaPack repository, so **the folder tree is the package taxonomy**: `ccscope/` is
installed as `Effects/ccscope/<file>` and appears under the *ccscope* category in ReaPack, and a
file placed in `MIDI/foo/` would land in `Effects/MIDI/foo/` under the *MIDI/foo* category. One
folder level per category level — not a copy of REAPER's resource tree. The `index.xml` at the
root is generated from the files' metadata headers by
[reapack-index](https://github.com/cfillion/reapack-index) running in GitHub Actions — do not
edit it by hand.

Each package lives in its own folder, with everything it needs: the sources, the includes it
imports (which resolve relative to it), and its own documentation.

## Feedback and contributions

- **Bug:** open an issue with reproduction steps and expected versus actual behaviour.
- **Idea or workflow need:** start a discussion in **Ideas**.
- **Defined feature or change request:** open an enhancement issue with completion criteria.

Start titles with the tool name, such as `CCScope - …`. Open topics are not promises of
implementation or delivery dates. Testing, documentation and code contributions are welcome.

Full guidelines: [CONTRIBUTING.md](CONTRIBUTING.md).

## Related repositories

The scale collections are separate projects, each with its own documentation:

- [Claude-Debussy-Scales](https://github.com/solyarisoftware/Claude-Debussy-Scales)
- [Alexander-Scriabin-Scales](https://github.com/solyarisoftware/Alexander-Scriabin-Scales)
- [Olivier-Messiaen-Modes](https://github.com/solyarisoftware/Olivier-Messiaen-Modes)

## Support

**IF YOU LIKE THE PROJECT, PLEASE ⭐️STAR THIS REPOSITORY TO SHOW YOUR SUPPORT!**

A star costs nothing, and it is the only signal GitHub shows to whoever is looking for a tool
like this one: the count is what makes a repository look alive.

If you want to go further, there is a donate button in the **Sponsor** menu of this repository:

- **[Donate with PayPal](https://www.paypal.com/donate/?hosted_button_id=AEV3EVJEUFM32)**

Donations are entirely voluntary and help cover investigation, development, testing and
documentation. You do not need to donate to report a bug, propose an improvement or join a
discussion. A donation does not guarantee implementation, priority, a delivery date or support.
It is not a purchase: nothing is unlocked and nothing changes in the license. The minimum is 5 EUR, for a practical reason — below that the
PayPal fee takes most of it. The same button funds the other open-source work of mine
(dxconvey, the scale collections), so one pointer covers all of it.

## License

[MIT](LICENSE) — Copyright (c) 2025-2026 Giorgio Robino.
