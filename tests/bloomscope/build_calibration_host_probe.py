#!/usr/bin/env python3
"""Build an actual-source 0.1.9 calibration probe for a muted disposable FX.

This executes the real EEL2 engine, not a Python reimplementation. One scene is
run per GUI frame to keep the synthetic workload bounded. No audio is generated.
Completion magic 9719; assertion/failure counters 1/2; failure indices at 32.
"""
from pathlib import Path
import re
import sys

PACKAGE = Path(__file__).resolve().parents[2] / "jsfx" / "bloomscope"


def build():
    source = (PACKAGE / "bloomscope_calibration.jsfx-inc").read_text().split("@init", 1)[1]
    for name, replacement in (("srate", "probe_rate"), ("play_state", "probe_state"),
                              ("samplesblock", "probe_block")):
        source = re.sub(r"\b" + name + r"\b", replacement, source)
    return '''desc:BloomScope response calibration actual-source probe
options:no_meter
options:gmem=BloomScope_Calibration_Probe_v1
@init
probe_rate = 48000; probe_state = 1; probe_block = 64;
probe_scene_index = 0; probe_done = 0;
gmem[0] = 0; gmem[1] = 0; gmem[2] = 0;
slider14 = -60; slider21 = -60; slider15 = 500; slider16 = 50;
slider13 = 1; slider19 = 0;
cap_ready = 1; cap_freeze = 0; MIDI_CAPACITY = 4096; CAP_HOP = 32; cap_n = 0;
''' + source + '''
cal_init(0);
function probe_assert(condition) (
  gmem[1] += 1;
  !condition ? (gmem[32 + gmem[2]] = gmem[1]; gmem[2] += 1;);
  0;
);
function probe_event(seconds, start, status, pitch) local(sample) (
  sample = floor(seconds * probe_rate);
  sample >= start && sample < start + probe_block ?
    cal_queue_event(sample - start, status, pitch, status == 144 ? 96 : 0);
  0;
);
function probe_scene(scene) local(start, i, t, amp, on, off, stop, end, n) (
  probe_rate = scene == 16 ? 96000 : scene == 19 ? 44100 : scene == 20 ? 192000 : 48000;
  probe_block = scene == 19 ? 33 : scene == 20 ? 257 : 64;
  probe_state = 1; cap_freeze = 0; cap_n = 0;
  slider14 = scene == 10 || scene == 17 ? -72 : scene == 11 ? -30 : -60;
  slider21 = -60; slider15 = scene == 5 ? 30 : 500;
  slider16 = scene == 12 ? 100 : 50;
  slider19 = scene == 17 || scene == 18 ? 1 : 0;
  cal_enabled = 1; cal_reset_data(); cal_prev_running = 0;
  on = scene == 6 ? 0 : 0.1;
  off = scene == 9 ? 0.11 : scene == 1 ? 0.7 : scene == 18 ? 0.6 : 0.4;
  stop = scene == 7 ? 0.35 : scene == 11 ? 0.8 : 0;
  end = scene == 1 ? 1.0 : scene == 15 ? 5.3 : scene == 17 ? 1.5 : 0.9;
  start = 0;
  while (start < end * probe_rate) (
    cap_stream_t = start / probe_rate; cap_play_t = cap_stream_t;
    cap_boundary = start == 0; cap_n = floor(start / CAP_HOP);
    stop > 0 && cap_stream_t >= stop ? probe_state = 0;
    cal_block();
    probe_event(on, start, 144, 60); probe_event(off, start, 128, 60);
    scene == 13 ? (probe_event(0.2, start, 144, 62); probe_event(0.5, start, 128, 62););
    scene == 17 ? (probe_event(0.8, start, 144, 62); probe_event(1.1, start, 128, 62););
    scene == 18 ? (probe_event(0.3, start, 144, 62); probe_event(0.4, start, 128, 62););
    scene == 14 && start == 0 ? loop(5000, cal_queue_event(0, 128, 70, 0););
    i = 0;
    loop(probe_block,
      t = (start + i) / probe_rate;
      // Detached attack, stable plateau, then post-off audio quiet.
      amp = t < on + 0.02 ? 0 : t < on + 0.05 ?
        0.1 + (t - on - 0.02) * 20 : t < 0.45 ? 0.7 : 0;
      scene == 1 ? (
        amp = t < 0.12 ? 0 : t < 0.15 ? 0.1 + (t - 0.12) * 20 :
              t < 0.65 ? 0.7 : t < 0.8 ? 0.95 : 0;
      );
      scene == 2 ? (
        amp = t < 0.12 ? 0 : t < 0.15 ? 0.1 + (t - 0.12) * 20 :
              t < 0.17 ? 0.7 : t < 0.2 ? 0.7 - (t - 0.17) * 20 :
              t < 0.3 ? 0.1 : t < 0.35 ? 0.1 + (t - 0.3) * 16 : t < 0.45 ? 0.9 : 0;
      );
      scene == 3 ? amp *= sin(2 * $pi * 1000 * t);
      scene == 4 && t >= 0.22 ? (
        amp = t < 0.25 ? 0.7 + (t - 0.22) * 10 : t < 0.45 ? 1 : 0;
      );
      scene == 8 && t >= 0.2 ? amp = 0;
      scene == 10 && t >= 0.45 && t < 0.7 ? amp = 0.0005;
      scene == 11 && t >= 0.12 ? amp = 0.01;
      scene == 15 ? amp = 0;
      scene == 17 ? (
        amp = t < 0.12 ? 0 : t < 0.45 ? 0.7 : t < 0.82 ? 0.0005 :
              t < 1.2 ? 0.9 : 0;
      );
      scene == 18 ? (
        amp = t < 0.12 ? 0 : t < 0.2 ? 0.6 : t < 0.32 ? 0 : t < 0.7 ? 0.9 : 0;
      );
      // Anti-phase L/R must not cancel either detector.
      cal_sample(amp, -amp);
      i += 1;
    );
    // Check inspector-versus-batch separation while this response is active.
    (scene == 0 || scene == 1 || scene == 7) &&
    start <= 0.3 * probe_rate && start + probe_block > 0.3 * probe_rate ? (
      probe_assert(snapshot_calibration());
      probe_assert(cal_metric(0, 0) >= 0);
      probe_assert(cal_batch_metric(0, 0) < 0 && cal_batch_metric(0, 3) < 0);
      probe_assert(!(cal_snap_field(0, 10) & CAL_PEAK_DONE));
    );
    start += probe_block;
  );
  probe_assert(snapshot_calibration());
  scene == 13 || scene == 14 ? (
    probe_assert(cal_batch_metric(0, 0) < 0);
    scene == 14 ? probe_assert(g_cal_queue_lost == 1) : probe_assert(g_cal_count == 2);
  ) : scene == 15 ? (
    probe_assert(cal_metric(0, 0) < 0);
    probe_assert(cal_snap_field(0, 12) == 4);
  ) : (
    probe_assert(abs(cal_metric(0, 0) - 20) < 0.05);
    scene == 6 ? (
      probe_assert(cal_snap_field(0, 10) & CAL_BASELINE_UNVERIFIED);
      probe_assert(cal_batch_metric(0, 0) < 0);
    ) : probe_assert(abs(cal_batch_metric(0, 0) - 20) < 0.05);
    scene == 5 ? (
      probe_assert(cal_metric(0, 1) < 0);
      probe_assert(cal_snap_field(0, 10) & CAL_FIRST_SEARCH_DONE);
      probe_assert(cal_snap_field(0, 10) & CAL_PEAK_DONE);
    ) : scene != 9 && scene != 17 && scene != 18 ? (
      probe_assert(cal_metric(0, 1) >= 0);
      probe_assert(cal_snap_field(0, 24) >= cal_snap_field(0, 5));
    );
    scene == 0 || scene == 3 || scene == 16 || scene == 19 || scene == 20 ? (
      probe_assert(cal_snap_field(0, 28) == 2);
      probe_assert(cal_snap_field(0, 24) >= 0.14 && cal_snap_field(0, 24) <= 0.19);
      probe_assert(abs(cal_metric(0, 3) - 50) < 0.05);
      probe_assert(abs(cal_metric(0, 2) - 330) < 0.05);
      probe_assert(cal_snap_field(0, 6) < cal_snap_field(0, 7));
    );
    scene == 1 ? (
      probe_assert(cal_snap_field(0, 6) >= 0.65);
      probe_assert(abs(cal_snap_field(0, 9) - 0.95) < 0.000001);
      probe_assert(cal_snap_field(0, 24) < 0.3);
      probe_assert(abs(cal_metric(0, 3) - 100) < 0.05);
    );
    scene == 2 ? (
      probe_assert(cal_snap_field(0, 28) == 1);
      probe_assert(cal_snap_field(0, 24) < 0.25);
      probe_assert(cal_snap_field(0, 6) >= 0.35);
    );
    scene == 4 ? probe_assert(cal_snap_field(0, 24) >= 0.22);
    scene == 7 ? (
      probe_assert(cal_snap_field(0, 10) & CAL_INTERRUPTED);
      probe_assert(!(cal_snap_field(0, 10) & CAL_PEAK_DONE));
      probe_assert(cal_batch_metric(0, 1) >= 0);
      probe_assert(cal_batch_metric(0, 2) < 0 && cal_batch_metric(0, 3) < 0);
      probe_assert(cal_snap_field(0, 29) > 0);
    );
    scene == 8 ? (
      probe_assert(abs(cal_metric(0, 2) - 80) < 0.05);
      probe_assert(cal_metric(0, 3) < 0);
    );
    scene == 9 ? (
      probe_assert(cal_snap_field(0, 10) & CAL_LATE);
      probe_assert(cal_metric(0, 3) < 0);
    );
    scene == 10 ? probe_assert(abs(cal_metric(0, 3) - 300) < 0.05);
    scene == 11 ? (
      probe_assert(!(cal_snap_field(0, 10) & CAL_AUDIO_EXCURSION));
      probe_assert(cal_metric(0, 2) < 0 && cal_metric(0, 3) < 0);
    );
    scene == 12 ? probe_assert(abs(cal_metric(0, 3) - 50) < 0.05);
    scene == 17 ? (
      probe_assert(g_cal_count == 2);
      probe_assert(cal_snap_field(0, 12) == 9);
      probe_assert(cal_batch_metric(0, 0) >= 0 && cal_batch_metric(0, 3) < 0);
      probe_assert(!(cal_snap_field(0, 10) & CAL_PEAK_DONE));
      probe_assert(cal_batch_metric(1, 0) >= 0);
    );
    scene == 18 ? (
      probe_assert(g_cal_count == 1 && cal_snap_field(0, 20) == 2);
      probe_assert(cal_snap_field(0, 10) & CAL_EPISODES);
      probe_assert(abs(cal_metric(0, 3) - 100) < 0.05);
      probe_assert(abs(cal_metric(0, 2) - 580) < 0.05);
    );
  );
  // Running values are never admitted to the aggregate cache.
  n = g_cal_count;
  slider19 = 1 - slider19; cal_block();
  probe_assert(cal_count == 0);
  loop(probe_block, cal_sample(0, 0););
  0;
);
// Targeted regressions: non-hop-aligned pulse and restart without batch reset.
function probe_boundary_segment(stage) local(start, i, sample, amp, end) (
  end = stage == 0 ? 14400 : 21600;
  start = 0;
  while (start < end) (
    cap_play_t = start / probe_rate;
    cap_stream_t = (start + (stage ? 14400 : 0)) / probe_rate;
    cap_boundary = start == 0; cap_n = floor(cap_stream_t * probe_rate / CAP_HOP);
    cal_block();
    stage == 0 ? probe_event(0.1, start, 144, 60) : (
      probe_event(0, start, 144, 62); probe_event(0.25, start, 128, 62);
    );
    i = 0;
    loop(probe_block,
      sample = start + i;
      amp = stage == 0 ? (sample >= 5760 ? 0.7 : 0) : (sample < 14400 ? 0.3 : 0);
      cal_sample(amp, -amp); i += 1;
    );
    start += probe_block;
  );
  0;
);
function probe_boundary_regressions() local(start, i, sample, amp, pass, pulse_end) (
  probe_rate = 48000; probe_block = 64; probe_state = 1;
  cap_freeze = 0; cap_n = 0; slider14 = -60; slider21 = -60;
  slider15 = 500; slider16 = 1; slider19 = 0;
  cal_enabled = 1; pass = 0;
  loop(2,
    cal_reset_data(); cal_prev_running = 0;
    pulse_end = pass == 0 ? 6244 : 7000;
    start = 0;
    while (start < 21600) (
      cap_stream_t = start / probe_rate; cap_play_t = cap_stream_t;
      cap_boundary = start == 0; cap_n = floor(start / CAP_HOP);
      cal_block(); probe_event(0.1, start, 144, 60); probe_event(0.4, start, 128, 60);
      i = 0;
      loop(probe_block,
        sample = start + i;
        amp = sample >= 5760 && sample <= pulse_end ? 0.7 : 0;
        cal_sample(amp, -amp); i += 1;
      );
      start += probe_block;
    );
    probe_assert(snapshot_calibration());
    probe_assert(abs(cal_snap_field(0, 7) - (pulse_end + 1) / probe_rate) < 0.000001);
    pass == 0 ? probe_assert(cal_metric(0, 1) < 0) : (
      // A legitimate earlier crest is retained even if confirmed after Quiet.
      probe_assert(cal_metric(0, 1) >= 0 && cal_metric(0, 1) < cal_metric(0, 2));
      probe_assert(cal_snap_field(0, 24) < cal_snap_field(0, 7));
    );
    pass += 1;
  );
  // Stop a loud response, then start a quieter capture immediately. Completed
  // trial history must survive; only the dedicated smoothing history is reset.
  slider16 = 50; probe_state = 1;
  cal_reset_data(); cal_prev_running = 0;
  probe_boundary_segment(0);
  probe_state = 0; cal_block(); loop(probe_block, cal_sample(0, 0););
  probe_state = 1;
  probe_boundary_segment(1);
  probe_assert(snapshot_calibration());
  probe_assert(g_cal_count == 2);
  probe_assert(cal_snap_field(0, 10) & CAL_INTERRUPTED);
  probe_assert(cal_metric(1, 1) >= 0);
  probe_assert(cal_snap_field(1, 10) & CAL_BASELINE_UNVERIFIED);
  probe_assert(cal_batch_metric(1, 1) < 0);
  0;
);
// Bounded-wait tests use an explicitly synthetic 8 kHz clock to avoid a huge
// single-frame simulation. Real-rate crest tests above use 44.1/48/96/192 kHz.
function probe_extra_scene(kind) local(start, i, t, amp, end, old_quiet) (
  probe_rate = 8000; probe_block = 64; probe_state = 1; cap_freeze = 0; cap_n = 0;
  slider14 = -60; slider21 = -60; slider15 = 500; slider16 = 50;
  slider19 = kind < 2 ? 1 : 0;
  cal_enabled = 1; cal_reset_data(); cal_prev_running = 0;
  end = kind == 1 ? 5.5 : kind == 2 ? 30.6 : 0.9;
  start = 0;
  while (start < end * probe_rate) (
    cap_stream_t = start / probe_rate; cap_play_t = cap_stream_t;
    cap_boundary = start == 0; cap_n = floor(start / CAP_HOP);
    cal_block(); probe_event(0.1, start, 144, 60);
    probe_event(kind == 0 ? 0.6 : 0.4, start, 128, 60);
    kind == 1 ? (probe_event(0.3, start, 144, 62); probe_event(0.6, start, 128, 62););
    i = 0;
    loop(probe_block,
      t = (start + i) / probe_rate;
      amp = kind == 0 ? (t < 0.12 ? 0 : t < 0.2 ? 0.6 : t < 0.3 ? 0 : t < 0.7 ? 0.9 : 0) :
            kind == 1 ? (t >= 0.12 && t < 0.2 ? 0.6 : 0) :
            kind == 2 ? (t >= 0.12 ? 0.7 : 0) : (t >= 0.12 && t < 0.45 ? 0.7 : 0);
      cal_sample(amp, -amp); i += 1;
    );
    start += probe_block;
  );
  probe_assert(snapshot_calibration());
  probe_assert(g_cal_count == 1);
  probe_assert(abs(cal_batch_metric(0, 0) - 20) < 0.05);
  kind == 0 ? (
    probe_assert(cal_snap_field(0, 11) == 1);
    probe_assert(cal_snap_field(0, 10) & CAL_EPISODES);
    probe_assert(abs(cal_snap_field(0, 6) - 0.3) < 0.0002);
    probe_assert(abs(cal_snap_field(0, 9) - 0.9) < 0.000001);
    probe_assert(abs(cal_metric(0, 3) - 100) < 0.05);
  ) : kind == 1 || kind == 2 ? (
    probe_assert(cal_snap_field(0, 12) == (kind == 1 ? 8 : 7));
    probe_assert(cal_batch_metric(0, 2) < 0 && cal_batch_metric(0, 3) < 0);
    probe_assert(!(cal_snap_field(0, 10) & CAL_PEAK_DONE));
  ) : (
    old_quiet = slider14; slider21 = -54;
    cap_boundary = 0; cal_block();
    probe_assert(cal_count == 0 && cal_onset_db == -54);
    probe_assert(slider14 == old_quiet && cal_db == old_quiet && slider16 == 50);
    loop(probe_block, cal_sample(0, 0););
  );
  0;
);
// A long MIDI rest creates a new four-note Gesture even when a late raw
// excursion in only the right channel invalidates its quiet lead-in. Controls
// remove/move/lower that excursion; changing final Quiet confirmation cannot
// repair an insufficient pre-on baseline. No production detector substitution.
function probe_lead_in_regressions() local(kind,start,i,sample,l,r,pulse,lead,expected) (
  probe_rate=8000;probe_block=64;probe_state=1;cap_freeze=0;cap_n=0;
  slider14=-60;slider21=-60;slider15=500;slider19=1;
  kind=0;
  loop(5,
    slider16=kind==2 ? 1 : 50;
    cal_enabled=1;cal_reset_data();cal_prev_running=0;
    pulse=kind==3 ? 7520 : 7840;lead=-1;start=0;
    while(start<38400) (
      cap_stream_t=start/probe_rate;cap_boundary=start==0;cap_n=floor(start/CAP_HOP);
      cal_block();
      probe_event(0.1,start,144,67);probe_event(0.225,start,128,67);
      probe_event(1,start,144,71);probe_event(1.9,start,128,71);
      probe_event(1.8,start,144,69);probe_event(2.6,start,128,69);
      probe_event(2.5,start,144,65);probe_event(3.25,start,128,65);
      probe_event(3.2,start,144,69);probe_event(4,start,128,69);
      i=0;loop(probe_block,
        sample=start+i;
        l=(sample>=960&&sample<7360)||(sample>=8160&&sample<36000) ? 0.2 : 0;
        r=l;
        kind!=1&&sample==pulse ? r=kind==4 ? 0.0005 : 0.002;
        sample==8000 ? lead=cal_prequiet;
        cal_sample(l,r);i+=1;
      );
      start+=probe_block;
    );
    expected=kind==0||kind==2;
    probe_assert(snapshot_calibration());
    probe_assert(g_cal_count==2&&cal_snap_field(1,20)==4);
    probe_assert(cal_snap_field(1,3)==1&&cal_snap_field(1,4)==4);
    probe_assert(cal_snap_field(1,11)==1);
    probe_assert(!!(cal_snap_field(1,10)&CAL_BAD)==expected);
    probe_assert(cal_snap_field(1,13)==(expected ? 1 : 0));
    probe_assert((cal_metric(1,0)<0)==expected);
    probe_assert((cal_batch_metric(1,0)<0)==expected);
    expected ? probe_assert(lead==159&&cal_baseline_samples==400) : probe_assert(lead>=400);
    !expected ? probe_assert(abs(cal_metric(1,0)-20)<0.05);
    gmem[300+kind]=lead*1000/probe_rate;
    kind+=1;
  );
  0;
);
@gfx 600 100
!probe_done ? (
  probe_scene_index < 19 ? probe_scene(probe_scene_index) :
    probe_scene_index == 19 ? probe_boundary_regressions() :
    probe_scene_index < 24 ? probe_extra_scene(probe_scene_index - 20) :
    probe_scene_index == 26 ? probe_lead_in_regressions() : probe_scene(probe_scene_index - 5);
  probe_scene_index += 1;
  probe_scene_index >= 27 ? (probe_done = 1; gmem[0] = 9719;);
);
gfx_r = 1; gfx_g = 1; gfx_b = 1; gfx_a = 1;
gfx_x = 10; gfx_y = 10;
sprintf(#result, "Scene %d/27 | Assertions %d | Failures %d", probe_scene_index, gmem[1], gmem[2]);
gfx_drawstr(#result);
'''


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build())
    print(out)
