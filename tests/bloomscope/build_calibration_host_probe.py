#!/usr/bin/env python3
"""Build an actual-source calibration probe; run explicitly in a disposable FX."""
from pathlib import Path
import re
import sys

PACKAGE = Path(__file__).resolve().parents[2] / "bloomscope"


def build():
    source = (PACKAGE / "bloomscope_calibration.jsfx-inc").read_text().split("@init", 1)[1]
    for name, replacement in (("srate", "probe_rate"), ("play_state", "probe_state"),
                              ("samplesblock", "probe_block")):
        source = re.sub(r"\b" + name + r"\b", replacement, source)
    timing = (PACKAGE / "bloomscope_timing.jsfx-inc").read_text()
    stats = "function cal_statistics()" + timing.split("function cal_statistics()", 1)[1].split("function cal_note_matches", 1)[0]
    return '''desc:BloomScope calibration actual-source probe
options:no_meter
options:gmem=BloomScope_Calibration_Probe_v1
@init
probe_rate = 48000; probe_state = 1; probe_block = 64;
probe_done = 0; gmem[0] = 0; gmem[1] = 0; gmem[2] = 0;
slider14 = -60; slider15 = 500; slider16 = 50; slider13 = 1;
cap_ready = 1; cap_freeze = 0; MIDI_CAPACITY = 4096;
''' + source + '''
cal_init(0);
g_cal_stats_rev = -1;
''' + stats + '''
function probe_assert(condition) (
  gmem[1] += 1;
  !condition ? ( gmem[32 + gmem[2]] = gmem[1]; gmem[2] += 1; );
  0;
);
function probe_scene(scene) local(start, i, t, amp, off_sample) (
  cal_enabled = 1; probe_state = 1; cap_freeze = 0; slider19 = 0;
  cal_reset_data(); cal_prev_running = 0;
  start = 0;
  while (start < (scene == 5 || scene == 7 ? 57600 : 38400)) (
    cap_play_t = start / probe_rate; cap_stream_t = cap_play_t;
    cap_boundary = start == 0;
    scene == 4 && start >= 14400 ? probe_state = 0;
    cal_block();
    scene == 6 && start == 0 ? (
      probe_j = 0; loop(5000, cal_queue_event(0, 128, 60, 0); probe_j += 1;);
    );
    start <= 4800 && start + probe_block > 4800 ? cal_queue_event(4800 - start, 144, 60, 96);
    off_sample = scene == 2 ? 5280 : scene == 7 ? 28800 : 19200;
    start <= off_sample && start + probe_block > off_sample ? cal_queue_event(off_sample - start, 128, 60, 0);
    scene == 5 || scene == 7 ? (
      start <= 28800 && start + probe_block > 28800 ? cal_queue_event(28800 - start, 144, 62, 96);
      start <= 43200 && start + probe_block > 43200 ? cal_queue_event(43200 - start, 128, 62, 0);
    );
    scene == 3 ? (
      start <= 6720 && start + probe_block > 6720 ? cal_queue_event(6720 - start, 144, 62, 96);
      start <= 19680 && start + probe_block > 19680 ? cal_queue_event(19680 - start, 128, 62, 0);
    );
    i = 0;
    loop(probe_block,
      t = (start + i) / probe_rate;
      amp = t < 0.12 ? 0 : t < 0.15 ? 0.1 + (t - 0.12) * 20 :
            t < (scene == 1 || scene == 4 ? 0.45 : 0.20) ? 0.7 : 0;
      (scene == 5 || scene == 7) && t >= 0.6 ? (
        amp = t < 0.63 ? 0 : t < 0.66 ? 0.1 + (t - 0.63) * 20 : t < 0.7 ? 0.7 : 0;
      );
      // A one-sample zero must never complete quiet confirmation.
      scene == 1 && (start + i == 7680 || start + i == 19200) ? amp = 0;
      cal_sample(amp, -amp);
      i += 1;
    );
    start += probe_block;
  );
  probe_assert(snapshot_calibration());
  cal_statistics();
  scene == 6 ? (
    probe_assert(g_cal_count == 1);
    probe_assert(g_cal_queue_lost == 1);
    probe_assert(cal_snap_field(0, 13) == 3);
    probe_assert(cal_metric(0, 0) < 0);
    probe_assert(mem[MEM_CAL_STATS] == 0);
    cal_reset_data(); probe_assert(cal_queue_lost == 0);
  ) : scene == 5 || scene == 7 ? (
    probe_assert(g_cal_count == 2);
    probe_assert(mem[MEM_CAL_STATS] == 2);
    probe_assert(abs(mem[MEM_CAL_STATS + 1] - 25) < 0.03);
    probe_assert(abs(mem[MEM_CAL_STATS + 5] - 55) < 0.03);
    probe_assert(abs(mem[MEM_CAL_STATS + 9] - 75) < 0.03);
    probe_assert(mem[MEM_CAL_STATS + 12] == 0);
  ) : scene == 3 ? (
    probe_assert(g_cal_count == 2);
    probe_assert(cal_metric(0, 0) < 0);
    probe_assert(cal_metric(1, 1) < 0);
    probe_assert(cal_snap_field(0, 13) == 4);
    probe_assert(cal_snap_field(1, 13) == 2);
  ) : (
    probe_assert(g_cal_count == 1);
    probe_assert(abs(cal_metric(0, 0) - 20) < 0.03);
    scene == 4 ? (
      probe_assert(cal_metric(0, 1) < 0);
      probe_assert(cal_metric(0, 2) < 0);
      probe_assert(cal_snap_field(0, 10) & CAL_INTERRUPTED);
    ) : (
      probe_assert(abs(cal_metric(0, 1) - 50) < 0.03);
      probe_assert(abs(cal_metric(0, 2) - (scene == 1 ? 330 : 80)) < 0.03);
      scene == 1 ? probe_assert(abs(cal_metric(0, 3) - 50) < 0.03) : probe_assert(cal_metric(0, 3) < 0);
      scene == 2 ? probe_assert(cal_snap_field(0, 10) & CAL_LATE);
    );
  );
  0;
);
function probe_phrase_event(sample, start, status, pitch) (
  sample >= start && sample < start + probe_block ? cal_queue_event(sample - start, status, pitch, status == 144 ? 96 : 0);
  0;
);
function probe_phrase(scene) local(start, i, t, amp, flags) (
  cal_enabled = 1; probe_state = 1; cap_freeze = 0; slider19 = 1;
  cal_reset_data(); cal_prev_running = 0;
  start = 0;
  while (start < (scene == 4 ? 307200 : 76800)) (
    cap_play_t = start / probe_rate; cap_stream_t = cap_play_t; cap_boundary = start == 0;
    cal_block();
    probe_phrase_event(4800, start, 144, 60);
    probe_phrase_event(9600, start, 144, 62);
    probe_phrase_event(14400, start, 128, 60);
    probe_phrase_event(19200, start, 128, 62);
    // A stray off must not replace the group's final matched off.
    probe_phrase_event(21600, start, 128, 70);
    scene == 0 || scene == 3 ? (
      probe_phrase_event(43200, start, 144, 64);
      probe_phrase_event(52800, start, 128, 64);
    );
    scene == 1 || scene == 4 ? (
      probe_phrase_event(16800, start, 144, 65);
      probe_phrase_event(26400, start, 128, 65);
    );
    i = 0;
    loop(probe_block,
      t = (start + i) / probe_rate;
      amp = t < 0.12 ? 0 : t < 0.15 ? 0.1 + (t - 0.12) * 20 : t < 0.50 ? 0.7 : 0;
      scene == 1 || scene == 4 ? (
        amp = t < 0.12 ? 0 : t < 0.20 ? 0.6 : 0;
        scene == 1 && t >= 0.40 && t < 0.65 ? amp = 0.8;
      );
      scene == 2 ? (
        amp = t < 0.12 ? 0 : t < 0.18 ? 0.6 : t < 0.30 ? 0 : t < 0.50 ? 0.8 : 0;
      );
      (scene == 0 || scene == 3) && t >= 0.9 ? (
        amp = t >= 0.92 && t < 1.2 ? 0.5 : 0;
      );
      // Zero at final off, followed by sound, is not a quiet envelope.
      scene == 3 && start + i == 19200 ? amp = 0;
      cal_sample(amp, -amp); i += 1;
    );
    start += probe_block;
  );
  probe_assert(snapshot_calibration()); cal_statistics();
  probe_assert(g_cal_mode == 1);
  probe_assert(g_cal_count == (scene == 0 || scene == 3 ? 2 : 1));
  probe_assert(cal_snap_field(0, 20) == (scene == 1 || scene == 4 ? 3 : 2));
  probe_assert(cal_snap_field(0, 22) == 1);
  probe_assert(!(cal_snap_field(0, 10) & CAL_BAD));
  probe_assert(abs(cal_metric(0, 0) - 20) < 0.03);
  probe_assert(abs(cal_snap_field(0, 4) - (scene == 1 || scene == 4 ? 0.55 : 0.4)) < 0.0001);
  scene == 4 ? (
    probe_assert(cal_snap_field(0, 12) == 8);
    probe_assert(cal_metric(0, 2) < 0 && cal_metric(0, 3) < 0);
  ) : (
    probe_assert(cal_snap_field(0, 11) == 1);
    probe_assert(abs(cal_metric(0, 2) - (scene == 1 ? 530 : 380)) < 0.03);
    probe_assert(abs(cal_metric(0, 3) - 100) < 0.03);
    scene == 1 || scene == 2 ? probe_assert(cal_snap_field(0, 10) & CAL_EPISODES);
  );
  scene == 0 || scene == 3 ? (
    probe_assert(abs(cal_metric(0, 1) - 50) < 0.03);
    probe_assert(cal_snap_field(1, 20) == 1);
    probe_assert(mem[MEM_CAL_STATS] == 2);
  );
  // Unit changes begin a new batch, never mixing note/gesture statistics.
  slider19 = 0; cal_block();
  probe_assert(cal_count == 0 && cal_mode == 0);
  // Complete the synthetic callback before the next scene's snapshot.
  loop(probe_block, cal_sample(0, 0););
  0;
);
@gfx 420 100
!probe_done ? (
  gmem[0] = 0; gmem[1] = 0; gmem[2] = 0;
  probe_scene(0); probe_scene(1); probe_scene(2); probe_scene(3); probe_scene(4); probe_scene(5); probe_scene(6); probe_scene(7);
  probe_phrase(0); probe_phrase(1); probe_phrase(2); probe_phrase(3); probe_phrase(4);
  probe_done = 1; gmem[0] = 9166;
);
gfx_r = 1; gfx_g = 1; gfx_b = 1; gfx_a = 1;
gfx_x = 10; gfx_y = 10;
sprintf(#result, "Assertions: %d | failures: %d", gmem[1], gmem[2]);
gfx_drawstr(#result);
'''


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build())
    print(out)
