# BloomScope changelog

## 0.1.19 — 2026-12-10

- Default new instances to Gesture analysis and name the single-note mode Isolated notes.
- Remove the redundant Gesture Timing caption beside the timing lane.

## 0.1.18 — 2026-12-10

- Make the MIDI strip optional, hidden by default, without hiding plot velocity steps. (https://github.com/solyarisoftware/reaper/issues/38)
- Give notes stable gesture-local IDs and full tooltips, including coincident steps via Shift-scroll. (https://github.com/solyarisoftware/reaper/issues/38)
- Choose Velocity, Pitch + velocity (default), or Full callout from the Plot MIDI labels menu. (https://github.com/solyarisoftware/reaper/issues/38)

## 0.1.17 — 2026-12-10

- Simplify the control bar and move Floor, RMS smoothing and Audio grid to the plot menu. (https://github.com/solyarisoftware/reaper/issues/42)
- Mark defaults in the plot menu and start new instances with Audio grid off. (https://github.com/solyarisoftware/reaper/issues/42)

## 0.1.16 — 2026-12-09

- Unify Gesture timing with MIDI endpoint ticks and per-phase duration labels. (https://github.com/solyarisoftware/reaper/issues/40)
- Show mixed, provisional and interrupted observations without changing batch eligibility. (https://github.com/solyarisoftware/reaper/issues/40)
- Start fresh when playback restarts from project zero after Stop.

## 0.1.15 — 2026-12-09

- Start a fresh acquisition after Freeze and clear batch statistics with Clear. (https://github.com/solyarisoftware/reaper/issues/41)
- Preserve history across Stop and Play, with a new segment on resume. (https://github.com/solyarisoftware/reaper/issues/41)

## 0.1.14 — 2026-12-07

- Keep confirmed timing results and withdraw ambiguous measurements after an unverified transport jump. (https://github.com/solyarisoftware/reaper/issues/46)
- End held MIDI gates at the segment boundary without inventing a Note Off or pairing it across the jump.

## 0.1.13 — 2026-12-07

- Show the loaded version at the bottom right and an About tooltip with the GitHub project link and author credit. (https://github.com/solyarisoftware/reaper/issues/39)

## 0.1.12 — 2026-12-02

- Use white corner-linked landmark badges and compact pitch/velocity labels.
- Align 12 px timing bars and guides; show white Body and gray Release.
- Refresh the product page with six real-project examples.

## 0.1.11 — 2026-12-02

- Show every visible group's audio and MIDI timing on a black shared timeline with aggregate endpoint guides.
- Place whole-millisecond durations inside bars, with compact L/S/R summaries and total Audio Span.
- Click selects for status details without holding capture; hover and manual Freeze remain independent.
- Distinguish missing Repeat timing context from non-isolated audio; use the explicit Repeat sync helper for continuity.

## 0.1.10 — 2026-12-01

- Restore blue selection fill independently of landmark colors.

## 0.1.9 — 2026-12-01

- Click holds the view without a details popup; a second click or Esc resumes live. MIDI/audio timing lines share the axis, and all views have legends.
- Distinguish Onset, First peak, Max peak and Quiet with shapes in the existing plot legend, without extra space or crossing label leaders.
- Measure Onset latency, Release time, Rise time and Response span with independent onset/quiet thresholds, including a -72 dBFS quiet option.
- Keep capture context and macro medians in one readable footer; batch statistics exclude provisional and unverified-startup measurements.
- Align First/Max symbols with the displayed Peak contour without changing detector times or measured amplitudes.
- Show pitch and velocity as E4 (69) only in the lower MIDI strip; plot plateaus use lines and triangle heads without text.
- Preserve existing parameter slots; the old peak window now bounds First peak search, while the raw maximum follows the whole response.

## 0.1.8 — 2026-11-29

- Shade the audio area under the peak in Stereo and Split, from the curve towards the floor, the way a selected MIDI response already was.
- Make the left and right audio colours configurable with `left` and `right` in `colors.txt`; the rms and fill tones are derived from each side's contour colour.
- Draw the O/P/Q landmark letters on a dark-outlined MIDI badge instead of 13 px text beside a 1 px ring, so they stay readable over an audio trace.
- Make hover tooltips optional and off by default, with a `Tooltips` entry in the right-click menu; hovering still highlights and selects.
- Release the pin when the pinned response leaves the window, or on a click over empty plot, so the response fill follows the view again.
- Include the running response in the batch medians, so the parenthesised values move while it sounds instead of only when it completes.
- Offer a 60 s window (ladder 1, 2, 5, 10, 20, 30, 60) with a ring sized to whatever `mem[]` allows, and report `holding N s` when the history is shorter than the window.
- A loop wrap no longer orphans a note: it keeps its measured onset and its pending note-off.
- Stamp the history with a monotonic capture clock, so a Repeat wrap no longer empties the window: it fills once and then rolls, whatever the window length.
- Show the batch medians with their counts whenever no response is selected, so the status row is always a statistics readout.
- Accept the first note of a capture as isolated when the capture had not yet observed the required quiet lead-in.
- Close a Gesture at a rest in the MIDI, so a long release tail no longer merges every following note into one trial.
- Put the calibration threshold in the right-click menu instead of leaving it only in REAPER's Param list.
- Document how a response is highlighted: which trial is the subject, when its fill appears, and the exact shading with its alpha ramp.
- Put `more options: right-click on the plot area` in the control bar after the last cell, with every cell packed from the left.
- Overlay carries a legend: each series in its own colour and weight, named `Left Peak`, `Left RMS`, `Right Peak`, `Right RMS`, folded to two rows when narrow.

## 0.1.7 — 2026-11-27

- Light-blue MIDI palette, velocity-strip preview and pixel-aligned shared note-off guides (https://github.com/solyarisoftware/reaper/discussions/33).
- Highlight selected audio responses with a MIDI-coloured gradient while preserving L/R contours (https://github.com/solyarisoftware/reaper/discussions/31).
- Matching normal-font status rows show timing values and batch medians; tooltips retain counts and ranges.
- Group MIDI/timing/color actions in the context menu; replace the fixed Details button with conditional +more.
- Updated product-page demo: 44-second Full HD oboe video with audio.

## 0.1.6 — 2026-11-26

- ALPHA prototype: note or aggregate-gesture calibration with per-response timing and batch statistics.
- Optional track-context action supplies the track name without sampler-specific metadata.
- Automatic timing landmarks with tooltips, a MIDI-to-audio status row and temporary Details popup.

## 0.1.5 — 2026-11-26

- Optional velocity gates add an independent 0–127 axis alongside audio (https://github.com/solyarisoftware/reaper/discussions/33).
- Use a configurable coral-red MIDI palette with history-preserving Reload colors.
- Align note-on heads with the MIDI note bar by shifting them down one pixel.
- Add dB/Vel axis legends and contextual scale help; keep the velocity axis neutral.

## 0.1.4 — 2026-11-26

- Larger status text and contextual tooltips explain captured readings.
- Show actionable Repeat/capture warnings instead of routine helper connectivity.

## 0.1.3 — 2026-11-17

- Initial public ALPHA: stereo Peak/RMS envelope history with optional MIDI note references and an explicit loop companion.
