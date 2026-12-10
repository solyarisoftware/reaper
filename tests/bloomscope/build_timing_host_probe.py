#!/usr/bin/env python3
"""Actual-source Gesture timing/selection UI probe; explicit synthetic host state.

Namespace BloomScope_Timing_Probe_v1; magic 9819, checks/failures 1/2,
failed indices from 32. No real transport/DSP callback changes. Generate externally.
"""
from pathlib import Path
import re
import sys

PACKAGE = Path(__file__).resolve().parents[2] / "bloomscope"


def build():
    main = (PACKAGE / "bloomscope.jsfx").read_text()
    source = main.split("\n@block\n", 1)[0].replace("\n@init\n", "\n")
    source = source.replace("import bloomscope_midi.jsfx-inc", "@init\nimport bloomscope_midi.jsfx-inc", 1)
    source = re.sub(r"(?m)^import (\S+)[ \t]*$",
                    lambda m: (PACKAGE / m[1]).read_text().replace("\n@init\n", "\n"), source)
    source = source.replace("desc:BloomScope\n", "desc:BloomScope permanent timeline actual-source probe\n", 1)
    source = source.replace("BloomScope_Loop_v1", "BloomScope_Timing_Probe_v1")
    publication = main.split("// Snapshot publication boundary.", 1)[1].split("\n", 1)[1].split("// Accepted frame layout.", 1)[0]
    source += "\nfunction probe_publish_frame() (\n" + publication + "\n0;\n);\n"
    for name in ("mouse_x", "mouse_y", "mouse_cap", "mouse_wheel", "gfx_w", "gfx_h",
                 "srate", "play_state", "samplesblock"):
        source = re.sub(r"\b" + name + r"\b", "probe_" + name, source)
    source = source.replace("\n@init\n", "\n@init\nprobe_srate=8000;probe_play_state=1;probe_samplesblock=64;\n", 1)
    # Observe actual text primitives, preserving native font metrics and painting.
    source = source.replace("gfx_drawstr(", "ui_drawstr(")
    source = source.replace("draw_guide_line(", "ui_guide_line(").replace(
        "function ui_guide_line(", "function draw_guide_line(")
    guide_observer = r'''
function ui_guide_line(x,top,bottom,off) local(k,expected,found) (
  ui_guides&&top==g_cal_row_y ? (
    found=0;k=0;loop(g_cal_count,
      expected=ev_x_of_time(cal_snap_field(k,off ? 4 : 3),snap_now_t,g_plot_w/max(slider2,1));
      abs(x-expected)<0.001 ? found=1;k+=1;
    );
    ui_assert(found&&bottom==g_midi_y);ui_guide_count+=1;
  );
  draw_guide_line(x,top,bottom,off);
);
'''
    source = source.replace("function draw_note_guide(", guide_observer + "\nfunction draw_note_guide(", 1)
    observer = r'''
function ui_assert(condition) (
  gmem[1]+=1;!condition ? (gmem[32+gmem[2]]=gmem[1];gmem[2]+=1;);
  0;
);
function ui_drawstr(text) local(w,h,dark_red) (
  dark_red=abs(gfx_r-139/255)<0.001&&abs(gfx_g-30/255)<0.001&&abs(gfx_b-30/255)<0.001;
  ui_observe&&(dark_red||(gfx_r==0&&gfx_g==0&&gfx_b==0)) ? (
    ui_red_labels+=dark_red;
    dark_red ? ui_assert(match("L* ms",text)||match("B* ms",text)||match("R* ms",text));
    ui_labels+=1;gfx_measurestr(text,w,h);
    ui_assert(gfx_x>=g_plot_x&&gfx_x+w<=g_plot_x+g_plot_w);
    ui_assert(gfx_y>=g_cal_row_y&&gfx_y+h<=g_midi_y);
    ui_assert(g_timing_label_fits);
  );
  gfx_drawstr(text);
);
'''
    source = source.replace("\n@init\n", "\n@init\n" + observer, 1)
    return source + r'''
ui_done=0;gmem[0]=0;gmem[1]=0;gmem[2]=0;
function ui_trial(k,on,off,quiet,pitch,count,last) (
  memset(MEM_CAL_TRIAL+k*CAL_FIELDS,0,CAL_FIELDS);
  cal_put(k,0,pitch);cal_put(k,2,81);cal_put(k,3,on);cal_put(k,4,off);
  cal_put(k,5,on+0.02);cal_put(k,6,on+0.3);cal_put(k,7,quiet);
  cal_put(k,8,0.1);cal_put(k,9,0.7);
  cal_put(k,10,CAL_SEEN|CAL_PEAK_DONE|CAL_QUIET|CAL_OFF|CAL_OFF_SOUND|CAL_FIRST_DONE|CAL_AUDIO_EXCURSION);
  cal_put(k,11,1);cal_put(k,14,0.1);cal_put(k,15,0.08);cal_put(k,16,0.7);cal_put(k,17,0.6);
  cal_put(k,18,500);cal_put(k,19,2);cal_put(k,20,count);cal_put(k,21,last);cal_put(k,22,1);
  cal_put(k,24,on+0.12);cal_put(k,25,0.5);cal_put(k,26,0.5);cal_put(k,27,0.4);
  cal_put(k,28,2);cal_put(k,29,quiet);
  0;
);
function ui_note(k,on,off,pitch) local(b) (
  b=MEM_MIDI_SNAP+k*MIDI_FIELDS;
  mem[b]=on;mem[b+1]=off;mem[b+2]=pitch;mem[b+3]=0;mem[b+4]=81;
  mem[b+5]=1;mem[b+6]=2;mem[b+7]=1;mem[MEM_MIDI_VISIBLE+k]=1;
  mem[b+MIDI_FIELD_GESTURE]=max(1,k);mem[b+MIDI_FIELD_NOTE_ID]=k==1 ? 2 : 1;
  0;
);
function ui_visual_scene() local(i,t,k,on,off,quiet,dt,env) (
  snap_n=1201;snap_written=snap_n;i=0;
  loop(snap_n,
    t=i/100;env=0;k=0;
    loop(3,
      on=cal_snap_field(k,3);off=cal_snap_field(k,4);quiet=cal_snap_field(k,7);dt=t-on;
      dt>=0.02&&t<quiet ? env=max(env,dt<0.3 ? 0.7*(dt-0.02)/0.28 : t<=off ? 0.5 : 0.5*((quiet-t)/(quiet-off))^3);
      k+=1;
    );
    mem[MEM_SNAP_LPK+i]=env;mem[MEM_SNAP_LRMS+i]=env*0.65;
    mem[MEM_SNAP_RPK+i]=env*0.8;mem[MEM_SNAP_RRMS+i]=env*0.5;
    mem[MEM_SNAP_TIME+i]=t;mem[MEM_SNAP_FLAG+i]=i==0;
    mem[MEM_SNAP_BEAT_TIME+i]=t;mem[MEM_SNAP_BEAT+i]=t*2;i+=1;
  );
  0;
);
function ui_fixture() (
  g_cal_selected=-1;g_cal_focus=-1;g_cal_hover=-1;g_cal_details=0;
  slider1=0;slider13=1;slider19=1;slider14=-60;slider21=-60;
  slider15=500;slider16=50;slider17=0;slider20=1;slider22=1;slider23=2;slider2=12;slider3=-60;slider6=0;slider12=0;slider10=2;
  cap_ready=1;cap_freeze=0;cal_reset_data();cal_count=3;
  ui_trial(0,1,2,3,60,2,1.8);ui_trial(1,4,5.5,6,64,1,4);ui_trial(2,8,9.5,10,62,1,8);
  snapshot_calibration();snap_midi_n=4;snap_now_t=12;snap_n=1;snap_midi_seg_n=1;snap_audio_segment=2;snap_written=1;
  mem[MEM_MIDI_SEG_SNAP]=2;mem[MEM_MIDI_SEG_SNAP+1]=0;mem[MEM_MIDI_SEG_SNAP+2]=12;mem[MEM_MIDI_SEG_SNAP+3]=1;
  ui_note(0,1,1.9,60);ui_note(1,1.8,2,62);ui_note(2,4,5.5,64);ui_note(3,8,9.5,62);
  g_midi_visible=4;g_midi_pitches=3;mem[MEM_MIDI_ROW+60]=0;mem[MEM_MIDI_ROW+62]=1;mem[MEM_MIDI_ROW+64]=2;
  g_snapshot_valid=1;g_snapshot_generation=atomic_get(cap_history_generation);g_snapshot_rate=cap_rate;
  g_note_hover=0;g_cal_modal_block=0;g_cal_modal_release=0;timing_prev_left=0;timing_prev_wheel=0;
  probe_mouse_x=-10;probe_mouse_y=-10;probe_mouse_cap=0;probe_mouse_wheel=0;
  g_timing_frame_ready=1;g_cal_seen_epoch=g_cal_epoch;g_cal_stats_rev=-1;
  ui_visual_scene();calculate_layout();prepare_notes();calculate_layout();prepare_note_markers();
  #context_track="Synthetic permanent timeline fixture";
  0;
);
function ui_mouse(frame) (
  timing_input_guard();selection_guard();ctl_mouse_guarded();
  frame ? prepare_peak_marker_projection(1) : g_peak_projection_ready=0;
  prepare_landmark_badges(frame);
  timing_mouse(1,frame);prepare_response_fill(1,frame);
  0;
);
function ui_selection_test() local(x,y,k,old_window) (
  ui_fixture();ui_mouse(1);
  ui_assert(g_cal_selected==-1&&g_timing_groups_drawn==3);
  x=ev_x_of_time(4.5,snap_now_t,g_plot_w/slider2);y=g_plot_y+g_panel_h/2;
  probe_mouse_x=x;probe_mouse_y=y;ui_mouse(1);
  ui_assert(g_cal_hover==1&&g_cal_selected==-1&&g_response_fill&&g_response_subject==1);
  probe_mouse_cap=1;ui_mouse(1);
  ui_assert(g_cal_selected==1&&g_cal_focus==1&&slider1==0);
  ui_assert(match("Gesture 2*",#cal_footer_selection)&&match("*Body*",#cal_footer_selection));
  probe_mouse_cap=0;probe_mouse_x=ev_x_of_time(8.5,snap_now_t,g_plot_w/slider2);ui_mouse(1);
  ui_assert(g_cal_hover==2&&g_cal_selected==1&&g_hover_fill&&g_response_subject==1&&g_hover_subject==2);
  ui_assert(match("Gesture 2*",#cal_footer_selection));
  timing_popup_key(27);ui_mouse(1);ui_assert(g_cal_selected==-1&&strlen(#cal_footer_selection)==0&&slider1==0);
  // Background click clears; a held button cannot replay its edge.
  selection_open(1);probe_mouse_cap=1;probe_mouse_x=ev_x_of_time(7,snap_now_t,g_plot_w/slider2);ui_mouse(1);
  ui_assert(g_cal_selected==-1);probe_mouse_x=ev_x_of_time(4.5,snap_now_t,g_plot_w/slider2);ui_mouse(1);
  ui_assert(g_cal_selected==-1);probe_mouse_cap=0;ui_mouse(1);
  // A rejected frame consumes edges but never selects stale data or draws bars.
  probe_mouse_cap=1;ui_mouse(0);ui_assert(g_cal_selected==-1&&!g_cal_row_data&&g_timing_groups_drawn==0&&!g_response_fill);
  ui_mouse(1);ui_assert(g_cal_selected==-1);probe_mouse_cap=0;ui_mouse(1);
  // Manual Freeze survives selection/deselection; epoch/settings/reset expire it.
  slider1=1;selection_open(1);timing_popup_key(27);ui_assert(slider1==1&&g_cal_selected==-1);slider1=0;
  selection_open(1);atomic_add(cap_lifecycle_epoch,1);selection_guard();ui_assert(g_cal_selected==1);
  slider21=-54;selection_guard();ui_assert(g_cal_selected==-1);slider21=-60;
  selection_open(1);atomic_add(cap_history_generation,1);selection_guard();ui_assert(g_cal_selected==-1);
  ui_fixture();ui_mouse(1);selection_open(1);old_window=slider2;slider2=1;ui_mouse(1);
  ui_assert(g_cal_selected==-1);slider2=old_window;
  ui_fixture();ui_mouse(1);
  0;
);
function ui_publication_test() local(capacity,k,old_written,old_time) (
  ui_fixture();capture_reset();capacity=cap_capacity;cap_capacity=8;
  cap_boundary=0;midi_begin_segment(0);cap_stream_t=0.1;midi_receive(0,144,60,81);
  k=0;loop(8,cap_beat_t=(k+1)/10;cap_beat_b=(k+1)/20;capture_push((k+1)/10,0.2,0.1,0.3,0.15);k+=1;);
  cap_stream_t=0.8;midi_block();cal_count=1;ui_trial(0,0.1,0.5,0.6,60,1,0.1);cal_put(0,19,midi_segment_id);
  probe_publish_frame();ui_assert(frame_ok&&cal_frame_ok&&g_snapshot_valid);
  mem[MEM_CAL_VISIBLE]=1;selection_open(0);old_written=snap_written;old_time=snap_now_t;
  k=8;loop(32,cap_beat_t=(k+1)/10;cap_beat_b=(k+1)/20;capture_push((k+1)/10,0.9,0.4,0.8,0.3);k+=1;);
  cap_stream_t=4;midi_block();probe_publish_frame();
  ui_assert(frame_ok&&cal_frame_ok&&snap_written>old_written&&snap_now_t>old_time);
  ui_assert(snap_written==cap_written&&g_cal_selected==0&&slider1==0);
  capture_reset();probe_publish_frame();ui_assert(g_cal_selected==-1);
  cap_capacity=capacity;capture_reset();ui_fixture();ui_mouse(1);
  0;
);
function ui_bar_test() local(view,width,window,k,x1,x2,w,h,labels,old_midi,old_landmarks) (
  ui_fixture();ui_mouse(1);width=probe_gfx_w;window=slider2;
  timing_audio_intervals(2);timing_audio_caption();
  ui_assert(abs(g_timing_span-1980)<0.001&&abs(g_timing_body-1480)<0.001&&abs(g_timing_release-500)<0.001);
  ui_assert(strcmp(#timing_audio_caption,"Latency 20 ms · Body 1480 ms · Release 500 ms")==0);
  timing_midi_interval(2);ui_assert(strcmp(#timing_gate_caption,"1500 ms")==0);
  cal_put(2,10,cal_field(2,10)|CAL_BASELINE_UNVERIFIED);snapshot_calibration();
  timing_audio_intervals(2);timing_hover_content(2,-1);
  ui_assert(g_timing_latency>=0&&g_timing_body>0&&g_timing_release_observation&&cal_batch_metric(2,0)<0);
  ui_assert(match("*Observed Latency*Lead-in not observed*",#help_body));
  cal_put(2,10,cal_field(2,10)&(65535-CAL_BASELINE_UNVERIFIED));snapshot_calibration();
  timing_phase_value(24.499,TIMING_STATE_COMPLETE);ui_assert(strcmp(#timing_value,"24 ms")==0);
  timing_phase_value(24.5,TIMING_STATE_PROVISIONAL);ui_assert(strcmp(#timing_value,"25* ms")==0);
  timing_phase_value(0,TIMING_STATE_INTERRUPTED);ui_assert(strcmp(#timing_value,"0! ms")==0);
  timing_phase_value(-1,TIMING_STATE_COMPLETE);ui_assert(strcmp(#timing_value,"—")==0);
  ui_assert(timing_segment(8,8.024,g_cal_row_y+2,0,1,0));
  ui_assert(abs(g_timing_x2-g_timing_x1-0.024*g_plot_w/slider2)<=1);
  ui_assert(!timing_segment(9.5,8,g_cal_row_y+2,0,1,0));
  gfx_setfont(1,"Arial",12,0);gfx_measurestr("L25 ms",w,h);
  ui_assert(timing_label("L25 ms",g_plot_x,g_plot_x+w+6,g_cal_row_y+2,0));
  ui_assert(!timing_label("L25 ms",g_plot_x,g_plot_x+w+5.9,g_cal_row_y+2,0));
  ui_assert(!timing_label("L25 ms",g_plot_x+g_plot_w-10,g_plot_x+g_plot_w,g_cal_row_y+2,0));
  #timing_l_label="L25 ms";#timing_b_label="B557 ms";g_timing_latency=25;x1=g_plot_x;
  ui_observe=1;ui_red_labels=0;ui_labels=0;
  ui_assert(timing_body_labels(g_cal_row_y+2,x1,x1+70,x1+70,x1+170,1)==1&&ui_red_labels==0&&ui_labels==2);
  ui_labels=0;
  ui_assert(timing_body_labels(g_cal_row_y+2,x1,x1+10,x1+10,x1+130,1)==2&&ui_red_labels==1&&ui_labels==2);
  g_timing_body_state=TIMING_STATE_INTERRUPTED;#timing_b_label="B557! ms";
  ui_red_labels=0;ui_labels=0;
  timing_body_labels(g_cal_row_y+2,x1,x1+70,x1+70,x1+190,1);
  ui_assert(ui_red_labels==1&&ui_labels==2);
  g_timing_body_state=TIMING_STATE_COMPLETE;#timing_b_label="B557 ms";
  ui_assert(timing_body_labels(g_cal_row_y+2,x1,x1+10,-1,-1,0)==0);
  ui_assert(timing_body_labels(g_cal_row_y+2,x1,x1+10,x1+10,x1+60,0)==0);
  ui_assert(!timing_midi_tick(2,-1,g_cal_row_y+2,0,0));
  ui_observe=1;ui_labels=0;ui_mouse(1);draw_timing_row(1);labels=ui_labels;
  ui_assert(g_timing_groups_drawn==3&&labels>0);
  // Every view/size retains all groups, suppressing text rather than stretching bars.
  view=0;loop(3,
    slider6=view;probe_gfx_w=360;calculate_layout();ui_mouse(1);draw_timing_row(1);
    ui_assert(g_timing_groups_drawn==3&&g_midi_y==g_cal_row_y+TIMING_STRIP_HEIGHT);
    probe_gfx_w=1600;slider2=60;calculate_layout();ui_mouse(1);draw_timing_row(1);
    ui_assert(g_timing_groups_drawn==3);view+=1;
  );
  ui_observe=0;slider6=0;slider2=window;probe_gfx_w=width;calculate_layout();
  // Exact native black-text primitives stay inside the bar lane and plot bounds.
  old_midi=palette_midi_rgb;old_landmarks=palette_landmarks_rgb;
  palette_midi_rgb=0x80C8FF;palette_landmarks_rgb=0xFF7B72;
  palette_timing(0,1);ui_assert(gfx_r==1&&abs(gfx_g-123/255)<0.001);
  palette_timing(1,1);ui_assert(abs(gfx_r-128/255)<0.001&&abs(gfx_g-200/255)<0.001&&gfx_b==1);
  palette_timing(2,1);ui_assert(abs(gfx_r-184/255)<0.001&&abs(gfx_g-184/255)<0.001&&abs(gfx_b-184/255)<0.001);
  ui_assert(status_timing_field("Observed post-off ","839! ms",12,300,2,TIMING_STATE_INTERRUPTED)>12);
  ui_assert(gfx_r==1&&abs(gfx_g-123/255)<0.001&&abs(gfx_b-114/255)<0.001);
  ui_assert(status_timing_field("Body ","476* ms",12,300,1,TIMING_STATE_PROVISIONAL)>12);
  ui_assert(abs(gfx_r-227/255)<0.001&&abs(gfx_g-179/255)<0.001&&abs(gfx_b-65/255)<0.001);
  ui_assert(status_timing_field("Body ","476 ms",12,300,1,TIMING_STATE_COMPLETE)>12);
  ui_assert(abs(gfx_r-128/255)<0.001&&abs(gfx_g-200/255)<0.001&&gfx_b==1);
  palette_midi_rgb=old_midi;palette_landmarks_rgb=old_landmarks;
  // Unknown/excluded groups retain MIDI and selection feedback without fake audio.
  cal_put(2,10,cal_field(2,10)|CAL_BAD);cal_put(2,13,1);snapshot_calibration();ui_mouse(1);selection_open(2);ui_mouse(1);
  ui_assert(g_timing_groups_drawn==3&&g_response_fill);
  ui_assert(match("Gesture 3*Non-isolated*",#cal_footer_selection));
  timing_audio_intervals(2);ui_assert(g_timing_latency<0&&g_timing_span<0&&g_timing_body_end<0);
  ui_assert(g_timing_release==500&&g_timing_release_observation&&g_timing_release_state==TIMING_STATE_COMPLETE&&cal_batch_metric(2,3)<0);
  timing_hover_content(2,-1);ui_assert(match("*combined audio*50 ms quiet lead-in*",#help_body));
  cal_put(2,13,5);snapshot_calibration();ui_mouse(1);
  ui_assert(match("*Context missing*",#cal_footer_selection));
  timing_hover_content(2,-1);ui_assert(match("*bloomscope_loop_companion.lua*",#help_body));
  cal_exclude_boundary(2);cal_close_at_jump(2,cal_field(2,29));snapshot_calibration();ui_mouse(1);
  ui_assert(match("Gesture 3*Interrupted*",#cal_footer_selection));
  timing_hover_content(2,-1);ui_assert(match("*association could not be verified*",#help_body));
  timing_midi_interval(2);ui_assert(!g_timing_gate_closed&&g_timing_gate_duration<0);
  // Segment visibility owns clipping: old intervals cannot paint newer history.
  ui_fixture();snap_midi_seg_n=2;snap_audio_segment=3;snap_written=1202;
  mem[MEM_MIDI_SEG_SNAP+4]=3;mem[MEM_MIDI_SEG_SNAP+5]=8;mem[MEM_MIDI_SEG_SNAP+6]=12;mem[MEM_MIDI_SEG_SNAP+7]=1202;
  ui_assert(!timing_owned_segment(2,8,10,g_cal_row_y+2,1,1,0));
  ui_assert(timing_owned_segment(1,4,6,g_cal_row_y+2,1,1,0));
  ui_fixture();ui_mouse(1);
  0;
);
function ui_density_guides_test() local(k,view,start,width,elapsed) (
  ui_fixture();ui_mouse(1);ui_guides=1;ui_guide_count=0;draw_timing_grid();
  ui_assert(ui_guide_count==6); // first on/final off per group, not four-note internals
  ui_guides=0;width=probe_gfx_w;
  // A response with wide phases exercises individually fitted black captions.
  probe_gfx_w=2100;calculate_layout();ui_trial(0,1,3.3,3.7,60,1,1);cal_put(0,5,1.3);
  snapshot_calibration();ui_mouse(1);ui_observe=1;ui_labels=0;timing_group(0,1);
  ui_assert(ui_labels==3);ui_observe=0;
  // All 128 independently visible groups remain present at a 60 s Window.
  ui_fixture();cal_count=128;k=0;
  loop(128,ui_trial(k,0.05+k*0.08,0.1+k*0.08,0.12+k*0.08,60,1,0.05+k*0.08);k+=1;);
  snapshot_calibration();slider2=60;probe_gfx_w=1600;view=0;
  loop(3,
    slider6=view;calculate_layout();ui_mouse(1);ui_observe=1;start=time_precise();draw_timing_row(1);
    elapsed=time_precise()-start;ui_observe=0;
    ui_assert(g_timing_groups_drawn==128&&g_cal_selected==-1);
    gmem[18+view]=elapsed;view+=1;
  );
  // An entirely absent series and disabled timing never invent bars.
  cal_reset_data();snapshot_calibration();ui_mouse(1);draw_timing_row(1);ui_assert(g_timing_groups_drawn==0);
  slider13=0;draw_timing_row(1);ui_assert(g_cal_selected==-1);
  probe_gfx_w=width;ui_fixture();ui_mouse(1);
  0;
);
function ui_partial_test() (
  ui_fixture();cal_active=2;cal_last_t=9;cal_put(2,11,0);cal_put(2,4,-1);cal_put(2,7,-1);
  cal_put(2,10,CAL_SEEN|CAL_AUDIO_EXCURSION|CAL_FIRST_DONE);snapshot_calibration();
  timing_audio_intervals(2);timing_audio_caption();timing_midi_interval(2);
  ui_assert(g_timing_span<0&&abs(g_timing_body-980)<0.001&&g_timing_body_state==TIMING_STATE_PROVISIONAL);
  ui_assert(g_timing_gate_duration<0&&!g_timing_gate_closed);
  cal_put(2,4,9.5);cal_last_t=10;cal_put(2,10,cal_field(2,10)|CAL_OFF|CAL_OFF_SOUND);snapshot_calibration();
  timing_audio_intervals(2);ui_assert(g_timing_release_state==TIMING_STATE_PROVISIONAL&&g_timing_body_state==TIMING_STATE_COMPLETE&&g_timing_release==500);
  cal_put(2,11,2);cal_put(2,29,9.75);cal_active=-1;snapshot_calibration();timing_audio_intervals(2);
  ui_assert(g_timing_release==250&&g_timing_span<0&&g_timing_release_state==TIMING_STATE_INTERRUPTED&&cal_batch_metric(2,3)<0);
  cal_put(2,10,CAL_OFF);cal_put(2,5,-1);snapshot_calibration();timing_audio_intervals(2);timing_midi_interval(2);
  ui_assert(g_timing_latency<0&&g_timing_body<0&&g_timing_release<0&&g_timing_gate_duration==1500);
  ui_trial(2,8,9.5,9,62,1,8);snapshot_calibration();timing_audio_intervals(2);
  timing_midi_interval(2);
  ui_assert(g_timing_body_end==9&&g_timing_release_end<0&&abs(g_timing_span-980)<0.001&&g_timing_gate_duration==1500);
  ui_assert(timing_midi_tick(2,g_timing_gate_off,g_cal_row_y+2,1,1));
  ui_assert(timing_midi_tick(2,8,g_cal_row_y+2,0,1)&&timing_midi_tick(2,8,g_cal_row_y+2,1,1));
  ui_trial(2,8,9.5,10,62,1,8);cal_put(2,5,9.6);cal_put(2,10,cal_field(2,10)|CAL_LATE);snapshot_calibration();timing_audio_intervals(2);
  ui_assert(g_timing_body_end<0&&g_timing_release_end<0);
  ui_fixture();ui_mouse(1);
  0;
);
function ui_settings_legend_test() local(width,kind) (
  ui_fixture();ui_mouse(1);selection_open(1);timing_open_settings();timing_popup_key(27);
  ui_assert(!g_cal_details&&g_cal_selected==1);ui_mouse(1);ui_mouse(1);
  slider13=0;selection_guard();timing_open_settings();draw_timing_popup(1);
  ui_assert(g_cal_details&&g_cal_popup_drawn&&g_cal_selected==-1);
  timing_setting_change(0,1);ui_assert(slider21==-54&&slider1==0);timing_popup_key(27);
  ui_fixture();ui_mouse(1);draw_plot();draw_calibration_markers(1);
  ui_assert(g_landmark_key_count==4&&g_landmark_first_y==g_legend_next_y0);
  ui_assert(g_landmark_first_x==g_legend_next_x0);
  width=probe_gfx_w;probe_gfx_w=360;slider6=1;calculate_layout();ui_mouse(1);draw_plot();draw_calibration_markers(1);
  ui_assert(g_landmark_key_count==4&&g_landmark_right<=g_plot_x+g_plot_w-6);
  ui_assert(g_landmark_bottom<=g_plot_y+g_panel_h-2);
  slider14=-72;cal_db=-72;snapshot_calibration();landmark_legend_text(3);ui_assert(match("*below Floor*",#mark_letter));
  probe_gfx_w=width;ui_fixture();ui_mouse(1);
  mem[MEM_MIDI_SNAP+2*MIDI_FIELDS+4]=69;note_event_label(2);ui_assert(strcmp(#note_label,"g2 n1 · E4 v69")==0);
  help_note_content(2);ui_assert(strcmp(#help_current,"Gesture 2 · Note 1 · E4 (MIDI 64) · velocity 69")==0);
  mem[MEM_MIDI_SNAP+2*MIDI_FIELDS+7]=0;note_event_label(2);ui_assert(strcmp(#note_label,"E4")==0);
  mem[MEM_MIDI_SNAP+2*MIDI_FIELDS+7]=1;
  #note_label="unchanged";velocity_strip_note(2,0);ui_assert(strcmp(#note_label,"unchanged")==0);
  ui_fixture();ui_mouse(1);
  0;
);
function ui_badge_test() local(k,p,kind,x,y,old_font) (
  ui_fixture();ui_mouse(1);ui_assert(TIMING_BAR_HEIGHT==12&&TIMING_STRIP_HEIGHT==30);
  gfx_setfont(1,"Arial",TIMING_HEADING_FONT,0);gfx_measurestr("Gesture",heading_w,heading_h);
  ui_assert(heading_w<=g_plot_x-8&&heading_h<=TIMING_HEADING_FONT+2);
  ui_assert(MEM_GUI_PACK-MEM_GUI_BADGES==CAL_CAPACITY*8*16);
  ui_assert(MEM_GUI_END<=MEM_CAPTURE_BASE&&MEM_GUI_VELOCITY>MEM_GUI_PACK);
  ui_assert(g_badge_count>0);k=0;
  loop(g_cal_count,
    kind=0;loop(4,
      timing_badge_record(k,kind,0) ? (
        ui_assert(g_badge_corner_x==g_badge_x||g_badge_corner_x==g_badge_x+g_badge_w-1);
        ui_assert(g_badge_corner_y==g_badge_y||g_badge_corner_y==g_badge_y+g_badge_h-1);
        ui_assert(abs(g_badge_raw_x-g_badge_cx)<=0.5&&abs(g_badge_raw_y-g_badge_cy)<=0.5);
        probe_mouse_x=g_badge_x+3;probe_mouse_y=g_badge_y+3;ui_assert(timing_badge_hover_distance(k,kind,0)==0);
      );kind+=1;
    );k+=1;
  );
  old_font=gfx_getfont();timing_badge_geometry(300,100,2,0,0,0);ui_assert(gfx_getfont()==old_font);
  ui_fixture();ui_mouse(1);0;
);
function ui_optional_midi_strip_test() local(original_height,head,gates,n,epoch) (
  ui_fixture();slider12=1;calculate_layout();prepare_note_markers();
  original_height=g_plot_h;head=g_note_marker_h;n=snap_midi_n;epoch=atomic_get(cap_history_generation);
  draw_plot();draw_velocity_gates();draw_velocity_callouts(1,1);gates=g_velocity_gate_count;
  ui_assert(g_midi_h>0&&g_velocity_active&&g_velocity_label_count>0&&head==5);
  slider22=0;calculate_layout();prepare_note_markers();
  g_note_hover=3;prepare_note_hover();draw_plot();draw_velocity_gates();draw_notes();draw_velocity_callouts(1,1);
  ui_assert(g_midi_h==0&&g_plot_h>original_height&&g_velocity_active&&g_note_marker_h==head);
  ui_assert(g_note_hover==0&&g_velocity_gate_count==gates&&g_velocity_label_count>0);
  ui_assert(snap_midi_n==n&&atomic_get(cap_history_generation)==epoch&&slider12==1&&slider10==2);
  slider22=1;calculate_layout();prepare_note_markers();
  ui_assert(g_midi_h>0&&g_plot_h==original_height&&g_velocity_active);
  0;
);
function ui_velocity_callout_test() local(a,b,x,y,width) (
  ui_fixture();slider12=1;slider22=0;
  ui_note(0,4,5.5,60);ui_note(1,4,5.5,62);mem[MEM_MIDI_SNAP+2*MIDI_FIELDS+4]=110;
  calculate_layout();prepare_note_markers();draw_plot();draw_velocity_gates();
  a=MEM_GUI_VELOCITY;b=a+12;x=(mem[a]+mem[a+1])/2;y=mem[a+2];
  plot_callout_rect(x-22,y-45,44,28,CALL_TRACE);
  draw_calibration_markers(1);draw_velocity_callouts(1,1);
  ui_assert(g_velocity_gate_count==4&&mem[a+8]>0&&mem[b+8]>0);
  ui_assert(mem[a]==mem[b]&&mem[a+1]==mem[b+1]&&mem[a+2]==mem[b+2]);
  ui_assert(mem[a+5]>=mem[a]&&mem[a+5]<=mem[a+1]&&mem[b+5]>=mem[b]&&mem[b+5]<=mem[b+1]);
  ui_assert(mem[a+6]+mem[a+8]<=mem[b+6]||mem[b+6]+mem[b+8]<=mem[a+6]||
            mem[a+7]+mem[a+9]<=mem[b+7]||mem[b+7]+mem[b+9]<=mem[a+7]);
  ui_assert(mem[a+6]+mem[a+8]<=x-22||mem[a+6]>=x+22||mem[a+7]+mem[a+9]<=y-45||mem[a+7]>=y-17);
  probe_mouse_x=mem[b+6]+3;probe_mouse_y=mem[b+7]+3;velocity_callout_hover(1);
  ui_assert(g_velocity_hover==2&&g_velocity_hover_count==1);
  draw_context_help(1);ui_assert(match("Gesture 1*Note 2*D4*",#help_current));
  probe_mouse_x=x;probe_mouse_y=y;velocity_callout_hover(1);
  ui_assert(g_velocity_hover==1&&g_velocity_hover_count==2);
  probe_mouse_cap=8;probe_mouse_wheel+=120;velocity_callout_hover(1);ui_assert(g_velocity_hover==2);
  probe_mouse_cap=0;velocity_callout_hover(1);ui_assert(g_velocity_hover==2);
  probe_mouse_cap=8;probe_mouse_wheel-=120;velocity_callout_hover(1);ui_assert(g_velocity_hover==1);
  width=probe_gfx_w;probe_gfx_w=100;probe_mouse_cap=0;
  calculate_layout();prepare_note_markers();draw_plot();draw_velocity_gates();
  probe_mouse_x=(mem[a]+mem[a+1])/2;probe_mouse_y=mem[a+2];draw_velocity_callouts(1,1);
  ui_assert(g_velocity_label_count==0&&g_velocity_hover>0&&g_velocity_hover_count==2);
  probe_gfx_w=width;ui_fixture();ui_mouse(1);
  0;
);
function ui_velocity_label_modes_test() local(mode,view,k,b,x1,x2,y,head,n,epoch) (
  ui_fixture();slider12=1;slider22=0;n=snap_midi_n;epoch=atomic_get(cap_history_generation);
  mode=0;
  loop(3,
    slider23=mode;
    note_format_label(2,mode);
    ui_assert(strcmp(#note_label,mode==0 ? "v81" : mode==1 ? "E4 v81" : "g2 n1 · E4 v81")==0);
    note_event_label(2);ui_assert(strcmp(#note_label,"g2 n1 · E4 v81")==0);
    help_note_content(2);ui_assert(strcmp(#help_current,"Gesture 2 · Note 1 · E4 (MIDI 64) · velocity 81")==0);
    view=0;
    loop(3,
      slider6=view;calculate_layout();prepare_note_markers();
      head=g_note_marker_h;draw_plot();draw_velocity_gates();b=MEM_GUI_VELOCITY;
      x1=mem[b];x2=mem[b+1];y=mem[b+2];
      // Deterministic free-space placement check, separate from the trace-avoidance scene.
      memset(MEM_GUI_CALLOUT_GRID,0,g_call_cols*g_call_rows);
      draw_velocity_callouts(1,1);
      ui_assert(g_velocity_label_count>0&&g_velocity_gate_count==4*g_panels);
      ui_assert(mem[b]==x1&&mem[b+1]==x2&&mem[b+2]==y&&g_note_marker_h==head);
      ui_assert(mem[b+8]>0&&(mode==2 ? mem[b+10]>=0 : mem[b+10]==-1));
      mode!=2 ? ui_assert(abs(mem[b+6]+mem[b+8]/2-(x1+x2)/2)<=0.5);
      probe_mouse_x=mem[b+6]+3;probe_mouse_y=mem[b+7]+1;
      velocity_callout_hover(1);ui_assert(g_velocity_hover==1);
      ui_assert(snap_midi_n==n&&atomic_get(cap_history_generation)==epoch&&slider12==1&&slider22==0);
      view+=1;
    );
    mode+=1;
  );
  ui_fixture();ui_mouse(1);
  0;
);
function ui_tests() (
  ui_badge_test();ui_selection_test();ui_publication_test();ui_bar_test();ui_density_guides_test();ui_partial_test();ui_settings_legend_test();
  ui_optional_midi_strip_test();ui_velocity_callout_test();ui_velocity_label_modes_test();
  gmem[0]=9819;
  0;
);
@gfx 1200 700
probe_gfx_w=gfx_w;probe_gfx_h=gfx_h;
!ui_done ? (palette_load();ui_tests();ui_done=1;);
probe_mouse_x=mouse_x;probe_mouse_y=mouse_y;probe_mouse_cap=mouse_cap;probe_mouse_wheel=mouse_wheel;
calculate_layout();prepare_note_markers();timing_popup_key(gfx_getchar());ui_mouse(1);
gfx_r=0;gfx_g=0;gfx_b=0;gfx_a=1;gfx_rect(0,0,gfx_w,gfx_h);
ctl_push_values();ctl_push_texts();ctl_layout();prepare_response_fill(1,1);
draw_plot();draw_time_axis();draw_velocity_gates();draw_notes();draw_calibration_markers(1);draw_velocity_callouts(1,cbm_open()==0);
cbm_draw();draw_timing_row(1);draw_status();draw_context_help(1);draw_timing_popup(1);
gmem[100]=g_cal_selected;gmem[101]=g_cal_hover;gmem[102]=g_cal_details;
'''


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build())
    print(out)
