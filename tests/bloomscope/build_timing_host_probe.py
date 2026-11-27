#!/usr/bin/env python3
"""Build a disposable native UI fixture from actual package sources, without DSP."""
from pathlib import Path
import re
import sys

PACKAGE = Path(__file__).resolve().parents[2] / "bloomscope"


def build():
    # Keep production initialization/functions; omit all real callback pipelines.
    source = (PACKAGE / "bloomscope.jsfx").read_text().split("\n@block\n", 1)[0]
    source = source.replace("\n@init\n", "\n")
    source = source.replace("import bloomscope_midi.jsfx-inc", "@init\nimport bloomscope_midi.jsfx-inc", 1)
    source = re.sub(r"(?m)^import (\S+)[ \t]*$",
                    lambda m: (PACKAGE / m[1]).read_text().replace("\n@init\n", "\n"), source)
    source = source.replace("desc:BloomScope\n", "desc:BloomScope timing UI actual-source probe\n", 1)
    source = source.replace("BloomScope_Loop_v1", "BloomScope_Timing_Probe_v1")
    for name in ("mouse_x", "mouse_y", "mouse_cap", "mouse_wheel", "gfx_w", "gfx_h"):
        source = re.sub(r"\b" + name + r"\b", "probe_" + name, source)
    return source + r'''
ui_done = 0; ui_prev_popup = -1; gmem[0] = 0;
function ui_assert(condition) (
  gmem[1] += 1;
  !condition ? ( gmem[32 + gmem[2]] = gmem[1]; gmem[2] += 1; );
  0;
);
function ui_trial(k, on, off, quiet, pitch, segment, count, last) (
  memset(MEM_CAL_TRIAL + k * CAL_FIELDS, 0, CAL_FIELDS);
  cal_put(k, 0, pitch); cal_put(k, 2, 81); cal_put(k, 3, on); cal_put(k, 4, off);
  cal_put(k, 5, on + 0.02); cal_put(k, 6, on + 0.3); cal_put(k, 7, quiet);
  cal_put(k, 8, 0.1); cal_put(k, 9, 0.7);
  cal_put(k, 10, CAL_SEEN | CAL_PEAK_DONE | CAL_QUIET | CAL_OFF | CAL_OFF_SOUND);
  cal_put(k, 11, 1); cal_put(k, 14, 0.1); cal_put(k, 15, 0.08);
  cal_put(k, 16, 0.7); cal_put(k, 17, 0.6); cal_put(k, 18, 500);
  cal_put(k, 19, segment); cal_put(k, 20, count); cal_put(k, 21, last); cal_put(k, 22, 1);
  0;
);
function ui_note(k, on, off, pitch, segment) local(b) (
  b = MEM_MIDI_SNAP + k * MIDI_FIELDS;
  mem[b] = on; mem[b + 1] = off; mem[b + 2] = pitch; mem[b + 3] = 0;
  mem[b + 4] = 81; mem[b + 5] = 1; mem[b + 6] = segment; mem[b + 7] = 1;
  mem[MEM_MIDI_VISIBLE + k] = k > 0;
  0;
);
function ui_fixture() (
  slider13 = 1; slider19 = 1; slider14 = -60; slider15 = 500; slider16 = 50;
  slider2 = 12; slider3 = -60; slider6 = 0; slider12 = 0;
  cal_reset_data(); cal_count = 4;
  ui_trial(0, 1, 2.5, 3, 60, 1, 2, 1.8);
  ui_trial(1, 1, 2.5, 3, 60, 2, 2, 1.8);
  ui_trial(2, 4, 5.5, 6, 64, 2, 1, 4);
  ui_trial(3, 8, 9.5, 10, 62, 2, 1, 8);
  snapshot_calibration();
  snap_midi_n = 6; snap_now_t = 12;
  ui_note(0, 1, 2.5, 60, 1); ui_note(1, 1, 1.9, 60, 2);
  ui_note(2, 1.8, 2.5, 62, 2); ui_note(3, 4, 5.5, 64, 2);
  ui_note(4, 8, 9.5, 62, 2); ui_note(5, 6.5, 7, 60, 2);
  mem[MEM_MIDI_SNAP + 5 * MIDI_FIELDS + 7] = 0;
  mem[MEM_MIDI_VISIBLE + 5] = 0;
  g_midi_visible = 4; g_midi_pitches = 3;
  mem[MEM_MIDI_ROW + 60] = 0; mem[MEM_MIDI_ROW + 62] = 1; mem[MEM_MIDI_ROW + 64] = 2;
  calculate_layout(); g_note_hover = 0;
  #context_track = "Synthetic UI fixture (not an instrument measurement)";
  0;
);
function ui_mouse(frame) (
  ctl_mouse_guarded(); timing_mouse(1, frame);
  0;
);
function ui_open_more() local(width) (
  width = probe_gfx_w; probe_gfx_w = 360; calculate_layout();
  probe_mouse_cap = 0; ui_mouse(1);
  probe_mouse_x = g_cal_more_x + 1; probe_mouse_y = g_cal_row_y + 2; probe_mouse_cap = 1;
  ui_mouse(1);
  probe_gfx_w = width; calculate_layout();
  0;
);
function ui_tests() local(kind, width, height, old_w, old_h, old_value) (
  width = probe_gfx_w; height = probe_gfx_h;
  gmem[0] = 0; gmem[1] = 0; gmem[2] = 0;
  ui_fixture(); probe_mouse_cap = 0; probe_mouse_x = -10; probe_mouse_y = -10;
  ui_mouse(1);
  ui_assert(g_content_right == width);
  ui_assert(g_cal_row_y - g_status_y == STATUS_TEXT_MARGIN);
  old_w = g_plot_w; old_h = g_plot_h;
  slider13 = 0; calculate_layout();
  ui_assert(g_plot_w == old_w && abs(g_plot_h - old_h - TIMING_STATUS_HEIGHT) < 0.01);
  slider13 = 1; calculate_layout();
  ui_assert(cal_find_note(1) == 1); ui_assert(cal_find_note(2) == 1);
  ui_assert(cal_find_note(3) == 2); ui_assert(cal_find_note(4) == 3);
  ui_assert(cal_find_note(5) == -1);
  ui_assert(mem[MEM_CAL_VISIBLE] == 0);
  ui_assert(mem[MEM_CAL_VISIBLE + 1] && mem[MEM_CAL_VISIBLE + 2] && mem[MEM_CAL_VISIBLE + 3]);
  ui_assert(g_cal_selected == 3 && !g_cal_pinned);
  prepare_response_fill(1, 1);
  ui_assert(g_response_fill);
  ui_assert(abs(g_response_fill_left - ev_x_of_time(8.02, snap_now_t, g_plot_w / slider2)) < 0.01);
  ui_assert(abs(g_response_fill_right - ev_x_of_time(10, snap_now_t, g_plot_w / slider2)) < 0.01);
  cal_statistics(); timing_format_value(20, 0); timing_add_median(20, 0);
  ui_assert(strcmp(#timing_value, "+20.0 (+20.0) ms") == 0);
  timing_format_value(2000, 2); timing_add_median(2000, 2);
  ui_assert(strcmp(#timing_value, "2.00 (1.98) s") == 0);
  prepare_response_fill(1, 0); ui_assert(!g_response_fill);
  // Every visible response has landmarks without ever receiving a click.
  kind = 0;
  loop(3,
    ui_assert(cal_landmark(1, kind, 0)); ui_assert(cal_landmark(2, kind, 0)); ui_assert(cal_landmark(3, kind, 0));
    kind += 1;
  );
  cal_landmark(1, 0, 0); probe_mouse_x = g_cal_mark_x; probe_mouse_y = g_cal_mark_y;
  ui_mouse(1);
  ui_assert(g_cal_marker == 1 && g_cal_marker_kind == 0 && g_cal_selected == 1 && !g_cal_pinned);
  timing_hover_content(1, 0);
  ui_assert(strcmp(#help_title, "Audio onset (O)") == 0);
  ui_assert(strcmp(#timing_value, "+20.0 ms") == 0);
  draw_context_help(1); help_since = time_precise() - 1; draw_context_help(1);
  ui_assert(tip_visible);
  cal_landmark(2, 1, 0); probe_mouse_x = g_cal_mark_x; probe_mouse_y = g_cal_mark_y;
  ui_mouse(1);
  ui_assert(g_cal_marker == 2 && g_cal_marker_kind == 1 && g_cal_selected == 2);
  draw_context_help(1); help_since = time_precise() - 1; draw_context_help(1);
  ui_assert(tip_visible);
  // Moving to the new status row retains the hovered gesture for its tooltips.
  probe_mouse_x = g_cal_onset_x + 2; probe_mouse_y = g_cal_row_y + 2;
  ui_mouse(1); ui_assert(g_cal_selected == 2 && g_cal_row_hover == 2);
  draw_context_help(1); help_since = time_precise() - 1; draw_context_help(1); ui_assert(tip_visible);
  probe_mouse_x = g_cal_subject_x + 2; probe_mouse_cap = 1; ui_mouse(1);
  ui_assert(g_cal_pinned && g_cal_selected == 2);
  probe_mouse_cap = 0; probe_mouse_x = -10; ui_mouse(1);
  ui_assert(g_cal_pinned && g_cal_selected == 2);
  probe_mouse_x = g_cal_subject_x + 2; probe_mouse_y = g_cal_row_y + 2; probe_mouse_cap = 1;
  ui_mouse(1); ui_assert(!g_cal_pinned && g_cal_selected == 3);
  probe_mouse_cap = 0; ui_mouse(1);
  ui_assert((g_cal_row_drawn & (1 << 7)) == 0);
  ui_open_more(); ui_assert(g_cal_details == 1);
  ui_assert(g_plot_w == old_w);
  ui_mouse(1); ui_assert(g_cal_details == 1);
  probe_mouse_cap = 0; ui_mouse(1);
  // A modal outside click dismisses without pinning or changing a control.
  ctl_push_values(); ctl_push_texts(); ctl_layout();
  old_value = cbm_value(1); probe_mouse_x = PLOT_LEFT + 10; probe_mouse_y = CTRL_BAR_TOP + 5;
  probe_mouse_cap = 1; probe_mouse_wheel += 120; ui_mouse(1);
  ui_assert(!g_cal_details && g_cal_modal_block);
  ui_assert(cbm_value(1) == old_value && !g_cal_pinned);
  ui_mouse(1); ui_assert(cbm_value(1) == old_value);
  probe_mouse_cap = 0; ui_mouse(1); ui_assert(!g_cal_modal_block && cbm_value(1) == old_value);
  // Test all supported dismissal paths and short-window scrolling.
  ui_open_more();
  timing_popup_key(27); ui_assert(!g_cal_details && g_cal_modal_block);
  probe_mouse_cap = 0; ui_mouse(1);
  g_cal_details = 1; timing_popup_layout();
  probe_mouse_x = g_cal_popup_x + g_cal_popup_w - 40; probe_mouse_y = g_cal_popup_y + 20;
  probe_mouse_cap = 1; ui_mouse(1); ui_assert(!g_cal_details);
  probe_mouse_cap = 0; ui_mouse(1);
  // Adapt labels, never font size or partially clipped numeric fields.
  probe_gfx_w = 640; probe_gfx_h = 360; calculate_layout(); probe_mouse_x = -10; probe_mouse_y = -10;
  ui_mouse(1); timing_row_layout(1, 0);
  ui_assert(g_content_right == 640 && g_cal_row_max_end <= 640 - PLOT_RIGHT + 0.01);
  ui_assert(g_cal_row_compact || ((g_cal_row_drawn & 60) == 60));
  probe_gfx_w = 360; calculate_layout(); ui_mouse(1); timing_row_layout(1, 0);
  ui_assert(g_cal_row_overflow && (g_cal_row_drawn & (1 << 8)));
  ui_assert(g_cal_row_max_end <= 360 - PLOT_RIGHT + 0.01);
  g_cal_details = 1; timing_popup_layout();
  ui_assert(g_cal_popup_max_scroll > 0);
  probe_mouse_x = g_cal_popup_x + 30; probe_mouse_y = g_cal_popup_body + 30; probe_mouse_wheel -= 120;
  ui_mouse(1); ui_assert(g_cal_popup_scroll > 0);
  // The former tab row is now a heading: clicking it cannot switch/reset content.
  old_value = g_cal_popup_scroll;
  probe_mouse_y = g_cal_popup_y + 78; probe_mouse_cap = 1; ui_mouse(1);
  ui_assert(g_cal_details && g_cal_popup_scroll == old_value);
  probe_mouse_cap = 0; ui_mouse(1); timing_popup_key(27); ui_mouse(1);
  probe_gfx_w = width; probe_gfx_h = height; calculate_layout();
  probe_mouse_x = -10; probe_mouse_y = -10; ui_mouse(1); timing_row_layout(1, 0);
  ui_assert((g_cal_row_drawn & 60) == 60 && !g_cal_row_overflow);
  probe_mouse_cap = 0; slider3 = -48; calculate_layout();
  ui_assert(cal_landmark(1, 2, 0));
  ui_assert(abs(g_cal_mark_y - ev_y_of_db_p(-48, 0)) < 0.01);
  probe_mouse_x = g_cal_mark_x; probe_mouse_y = g_cal_mark_y; ui_mouse(1);
  ui_assert(g_cal_marker == 1 && g_cal_marker_kind == 2);
  draw_context_help(1); help_since = time_precise() - 1; draw_context_help(1);
  ui_assert(tip_visible);
  timing_format_value(2000, 2); ui_assert(strcmp(#timing_value, "2.00 s") == 0);
  cal_put(3, 10, CAL_BAD); cal_put(3, 13, 1); snapshot_calibration(); timing_state(3);
  ui_assert(strcmp(#timing_state, "No confirmed quiet before the first note") == 0);
  ui_mouse(0); ui_assert(g_cal_selected == -1 && g_cal_marker == -1);
  prepare_response_fill(1, 0); ui_assert(!g_response_fill);
  ui_fixture();
  gmem[0] = 9226;
  0;
);
@gfx 1200 700
probe_gfx_w = gfx_w; probe_gfx_h = gfx_h;
!ui_done ? ( ui_tests(); ui_done = 1; );
gmem[8] ? ( cal_put(3, 10, CAL_BAD); cal_put(3, 13, 1); ) :
  cal_put(3, 10, CAL_SEEN | CAL_PEAK_DONE | CAL_QUIET | CAL_OFF | CAL_OFF_SOUND);
snapshot_calibration();
probe_mouse_x = mouse_x; probe_mouse_y = mouse_y; probe_mouse_cap = mouse_cap; probe_mouse_wheel = mouse_wheel;
calculate_layout();
prepare_note_markers();
gmem[10] ? (
  cal_landmark(1, 1, 0); probe_mouse_x = g_cal_mark_x; probe_mouse_y = g_cal_mark_y;
);
gfx_r = 0; gfx_g = 0; gfx_b = 0; gfx_a = 1; gfx_rect(0, 0, gfx_w, gfx_h);
// A synthetic outline provides context only; no source acquisition is simulated.
ui_i = 1;
loop(3,
  gfx_r = 0.25; gfx_g = 0.6; gfx_b = 0.45; gfx_a = 1;
  ui_x1 = ev_x_of_time(cal_snap_field(ui_i, 5), snap_now_t, g_plot_w / slider2);
  ui_x2 = ev_x_of_time(cal_snap_field(ui_i, 6), snap_now_t, g_plot_w / slider2);
  ui_x3 = ev_x_of_time(cal_snap_field(ui_i, 7), snap_now_t, g_plot_w / slider2);
  gfx_line(ui_x1, ev_y_of_db_p(-20, 0), ui_x2, ev_y_of_db_p(-3.1, 0));
  gfx_line(ui_x2, ev_y_of_db_p(-3.1, 0), ui_x3, ev_y_of_db_p(-60, 0));
  ui_i += 1;
);
g_cal_details ? timing_popup_key(gfx_getchar());
draw_notes(); ui_mouse(1);
gmem[9] != ui_prev_popup ? (
  g_cal_details = gmem[9] != 0; ui_prev_popup = gmem[9];
);
g_now_peak_db = -20; g_now_rms_db = -24; g_hold_db = -3.1; snap_n = 1;
draw_status(); draw_calibration_markers(1); draw_timing_row(1); draw_context_help(1); draw_timing_popup(1);
// Read-only rendering diagnostics for the external host smoke driver.
gmem[100] = tip_visible; gmem[101] = strlen(#help_identity);
gmem[102] = time_precise() - help_since; gmem[103] = g_cal_marker;
gmem[104] = probe_mouse_cap; gmem[105] = g_cal_row_drawn;
gmem[106] = g_cal_row_overflow; gmem[107] = g_plot_w;
gmem[108] = g_cal_row_y; gmem[109] = g_status_y;
gmem[110] = g_cal_details; gmem[111] = 0; // former tab telemetry, now one Response popup
gfx_r = 1; gfx_g = 1; gfx_b = 1; gfx_a = 1; gfx_x = 10; gfx_y = 8;
sprintf(#ui_result, "SYNTHETIC UI FIXTURE | checks %d | failures %d", gmem[1], gmem[2]); gfx_drawstr(#ui_result);
'''


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build())
    print(out)
