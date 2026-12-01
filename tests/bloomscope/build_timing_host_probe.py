#!/usr/bin/env python3
"""Actual-source click-inspection UI fixture; synthetic clocks, no real DSP.

Completion magic 9819; assertion/failure counts 1/2, failed indices from 32.
The production snapshot-publication block is embedded unchanged apart from
explicit host clock/pointer substitutions. Generated fixtures stay outside Git.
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
                    lambda match: (PACKAGE / match[1]).read_text().replace("\n@init\n", "\n"), source)
    source = source.replace("desc:BloomScope\n", "desc:BloomScope click inspection actual-source probe\n", 1)
    source = source.replace("BloomScope_Loop_v1", "BloomScope_Timing_Probe_v1")
    publication = main.split("// Snapshot publication boundary.", 1)[1].split("\n", 1)[1].split("// Accepted frame layout.", 1)[0]
    source += "\nfunction probe_publish_frame() (\n" + publication + "\n0;\n);\n"
    for name in ("mouse_x", "mouse_y", "mouse_cap", "mouse_wheel", "gfx_w", "gfx_h",
                 "srate", "play_state", "samplesblock"):
        source = re.sub(r"\b" + name + r"\b", "probe_" + name, source)
    source = source.replace("\n@init\n", "\n@init\nprobe_srate=8000; probe_play_state=1; probe_samplesblock=64;\n", 1)
    return source + r'''
ui_done=0; gmem[0]=0; gmem[1]=0; gmem[2]=0;
function ui_assert(condition) (
  gmem[1]+=1;
  !condition ? (gmem[32+gmem[2]]=gmem[1]; gmem[2]+=1;);
  0;
);
function ui_trial(k,on,off,quiet,pitch,count,last) (
  memset(MEM_CAL_TRIAL+k*CAL_FIELDS,0,CAL_FIELDS);
  cal_put(k,0,pitch); cal_put(k,2,81); cal_put(k,3,on); cal_put(k,4,off);
  cal_put(k,5,on+0.02); cal_put(k,6,on+0.3); cal_put(k,7,quiet);
  cal_put(k,8,0.1); cal_put(k,9,0.7);
  cal_put(k,10,CAL_SEEN|CAL_PEAK_DONE|CAL_QUIET|CAL_OFF|CAL_OFF_SOUND|CAL_FIRST_DONE|CAL_AUDIO_EXCURSION);
  cal_put(k,11,1); cal_put(k,14,0.1); cal_put(k,15,0.08);
  cal_put(k,16,0.7); cal_put(k,17,0.6); cal_put(k,18,500);
  cal_put(k,19,2); cal_put(k,20,count); cal_put(k,21,last); cal_put(k,22,1);
  cal_put(k,24,on+0.12); cal_put(k,25,0.5); cal_put(k,26,0.5); cal_put(k,27,0.4);
  cal_put(k,28,2); cal_put(k,29,quiet);
  0;
);
function ui_note(k,on,off,pitch) local(b) (
  b=MEM_MIDI_SNAP+k*MIDI_FIELDS;
  mem[b]=on; mem[b+1]=off; mem[b+2]=pitch; mem[b+3]=0;
  mem[b+4]=81; mem[b+5]=1; mem[b+6]=2; mem[b+7]=1;
  mem[MEM_MIDI_VISIBLE+k]=1;
  0;
);
function ui_visual_scene() local(i,t,k,on,off,quiet,dt,env) (
  // Synthetic drawing data only, not a second detector-accuracy test.
  snap_n=1201;snap_written=snap_n;
  i=0;loop(snap_n,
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
  g_cal_details ? timing_popup_close();g_inspection_valid ? inspection_close();
  slider1=0; slider13=1; slider19=1; slider14=-60; slider21=-60;
  slider15=500; slider16=50; slider17=0; slider20=1;
  slider2=12; slider3=-60; slider6=0; slider12=0;
  sliderchange(slider14); sliderchange(slider21); sliderchange(slider19);
  cap_ready=1; cap_freeze=0;
  cal_reset_data(); cal_count=3;
  ui_trial(0,1,2,3,60,2,1.8); ui_trial(1,4,5.5,6,64,1,4); ui_trial(2,8,9.5,10,62,1,8);
  snapshot_calibration(); snap_midi_n=4; snap_now_t=12; snap_n=1;
  snap_midi_seg_n=1; snap_audio_segment=2; snap_written=1;
  mem[MEM_MIDI_SEG_SNAP]=2; mem[MEM_MIDI_SEG_SNAP+1]=0;
  mem[MEM_MIDI_SEG_SNAP+2]=12; mem[MEM_MIDI_SEG_SNAP+3]=1;
  ui_note(0,1,1.9,60); ui_note(1,1.8,2,62); ui_note(2,4,5.5,64); ui_note(3,8,9.5,62);
  g_midi_visible=4; g_midi_pitches=3;
  mem[MEM_MIDI_ROW+60]=0; mem[MEM_MIDI_ROW+62]=1; mem[MEM_MIDI_ROW+64]=2;
  g_snapshot_valid=1; g_snapshot_generation=atomic_get(cap_history_generation); g_snapshot_rate=cap_rate;
  g_note_hover=0; g_cal_modal_block=0; g_cal_modal_release=0; timing_prev_left=0;
  #context_track="Synthetic click-inspection fixture";
  ui_visual_scene();calculate_layout();
  0;
);
function ui_mouse(frame) (
  timing_input_guard();inspection_guard();ctl_mouse_guarded();
  frame ? prepare_peak_marker_projection(1) : g_peak_projection_ready=0;
  timing_mouse(1,frame);
  0;
);
function ui_snapshot_hash() local(k,f,h) (
  h=snap_n+snap_now_t+snap_written+snap_audio_segment;
  k=0; loop(snap_n,
    h+=(k+1)*(plot_lpk(k)+2*plot_lrms(k)+3*plot_rpk(k)+4*plot_rrms(k)+
      5*plot_time(k)+6*plot_break(k)+7*plot_beat_time(k)+8*plot_beat(k)); k+=1;
  );
  k=0;loop(snap_midi_n,f=0;loop(MIDI_FIELDS,h+=(k+1)*(f+1)*note_field(k,f);f+=1;);k+=1;);
  k=0;loop(snap_midi_seg_n,f=0;loop(MIDI_SEGMENT_FIELDS,h+=(k+1)*(f+1)*note_segment(k,f);f+=1;);k+=1;);
  k=0;loop(g_cal_count,f=0;loop(CAL_FIELDS,h+=(k+1)*(f+1)*cal_snap_field(k,f);f+=1;);k+=1;);
  k=0;loop(16,h+=(k+1)*mem[MEM_CAL_STATS+k];k+=1;);
  h;
);
// The real publication boundary must not overwrite any reader-owned copy while
// raw capture wraps. This uses a deliberately tiny synthetic eight-slot ring.
function ui_snapshot_test() local(capacity,k,old_time,old_written,old_midi,old_value,hash) (
  ui_fixture(); capture_reset(); capacity=cap_capacity; cap_capacity=8;
  cap_boundary=0; midi_begin_segment(0); cap_stream_t=0.1;
  midi_receive(0,144,60,81);
  k=0; loop(8,cap_beat_t=(k+1)/10;cap_beat_b=(k+1)/20;capture_push((k+1)/10,0.2,0.1,0.3,0.15); k+=1;);
  cap_stream_t=0.8; midi_block();
  cal_count=1; ui_trial(0,0.1,-1,-1,60,1,0.1);
  cal_put(0,19,midi_segment_id); cal_put(0,6,0.4);
  cal_put(0,10,CAL_SEEN|CAL_AUDIO_EXCURSION|CAL_FIRST_DONE);
  cal_put(0,11,0); cal_active=0; cal_last_t=0.8;
  probe_publish_frame();
  ui_assert(frame_ok&&cal_frame_ok&&g_snapshot_valid);
  old_time=snap_now_t; old_written=snap_written; old_midi=snap_midi_n; old_value=plot_lpk(0);
  cal_statistics(); hash=ui_snapshot_hash();
  inspection_open(0); ui_assert(!g_cal_details&&g_inspection_valid&&slider1==0);
  cap_stream_t=0.9; midi_receive(0,128,60,0);
  cap_stream_t=1; midi_receive(0,144,62,81);
  k=8; loop(32,cap_beat_t=(k+1)/10;cap_beat_b=(k+1)/20;capture_push((k+1)/10,0.9,0.4,0.8,0.3); k+=1;);
  cap_stream_t=4; midi_block();
  cal_put(0,4,0.9); cal_put(0,7,1); cal_put(0,6,0.95);
  cal_put(0,10,CAL_SEEN|CAL_FIRST_DONE|CAL_AUDIO_EXCURSION|CAL_OFF|CAL_OFF_SOUND|CAL_QUIET|CAL_PEAK_DONE);
  cal_put(0,11,1); cal_active=-1; cal_last_t=4;
  probe_publish_frame();
  ui_assert(g_inspection_frame_held&&frame_ok&&cal_frame_ok);
  cal_statistics(); ui_assert(ui_snapshot_hash()==hash);
  ui_assert(cap_written>old_written&&cap_now_t>old_time);
  ui_assert(snap_written==old_written&&snap_now_t==old_time&&plot_lpk(0)==old_value);
  ui_assert(snap_midi_n==old_midi&&note_field(0,5)==0);
  ui_assert(cal_snap_field(0,11)==0&&cal_metric(0,3)<0);
  ui_assert(cal_field(0,11)==1&&midi_n>old_midi);
  inspection_close();probe_publish_frame();
  ui_assert(!g_inspection_frame_held&&snap_written==cap_written&&snap_now_t==cap_now_t);
  ui_assert(snap_midi_n==midi_n&&note_field(0,5)==1);
  ui_assert(abs(cal_metric(0,3)-100)<0.01&&slider1==0);
  // An ordinary lifecycle event does not invalidate independent copies.
  inspection_open(0); atomic_add(cap_lifecycle_epoch,1); inspection_guard();
  ui_assert(!g_cal_details&&g_inspection_valid);
  capture_reset(); inspection_guard(); ui_assert(!g_cal_details&&!g_inspection_valid);
  probe_publish_frame(); inspection_open(0); probe_srate=16000; inspection_guard();
  ui_assert(!g_inspection_valid);probe_srate=8000;
  probe_publish_frame(); inspection_open(0); slider21=-54; inspection_guard();
  ui_assert(!g_inspection_valid&&slider1==0);slider21=-60; sliderchange(slider21);
  cap_capacity=capacity; capture_reset(); ui_fixture();
  0;
);
// Drive the real detector and capture functions through a complete response
// while publication is held. No synthetic cal_put completion in this case.
function ui_measurement_continues_test() local(start,i,sample,amp,hash) (
  ui_fixture();capture_reset();cal_reset_data();cal_enabled=1;cal_prev_running=0;
  start=0;
  while(start<3200) (
    cap_stream_t=start/probe_srate;cap_s=0;cap_freeze=slider1;cap_boundary=start==0;
    cap_beat_t=cap_stream_t;cap_beat_b=2*cap_stream_t;
    midi_block();cal_block();
    start<=800&&start+probe_samplesblock>800 ? (
      midi_receive(800-start,144,60,81);cal_queue_event(800-start,144,60,81);
    );
    start<=1600&&start+probe_samplesblock>1600 ? (
      midi_receive(1600-start,128,60,0);cal_queue_event(1600-start,128,60,0);
    );
    i=0;loop(probe_samplesblock,
      sample=start+i;amp=sample>=960&&sample<2000 ? 0.7 : 0;
      cal_sample(amp,-amp);capture_sample(amp,-amp);i+=1;
    );
    start+probe_samplesblock==1280 ? (
      probe_publish_frame();cal_statistics();hash=ui_snapshot_hash();inspection_open(0);
      ui_assert(g_inspection_valid&&cal_snap_field(0,11)==0);
    );
    g_inspection_valid ? probe_publish_frame();
    start+=probe_samplesblock;
  );
  ui_assert(cal_field(0,11)==1&&(cal_field(0,10)&CAL_QUIET));
  ui_assert(cal_snap_field(0,11)==0&&ui_snapshot_hash()==hash&&slider1==0);
  inspection_close();probe_publish_frame();cal_statistics();
  ui_assert(abs(cal_metric(0,3)-50)<0.01&&mem[MEM_CAL_STATS+12]==1);
  ui_fixture();ui_mouse(1);
  0;
);
function ui_timing_strip_test() local(expected,old_window) (
  ui_fixture();ui_mouse(1);
  mem[MEM_MIDI_SNAP+2*MIDI_FIELDS+4]=69;note_event_label(2);ui_assert(strcmp(#note_label,"E4 (69)")==0);
  mem[MEM_MIDI_SNAP+2*MIDI_FIELDS+4]=81;
  mem[MEM_MIDI_SNAP+7]=0;note_event_label(0);ui_assert(strcmp(#note_label,"C4 (—)")==0);mem[MEM_MIDI_SNAP+7]=1;
  #note_label="unchanged";velocity_strip_note(2,0);ui_assert(strcmp(#note_label,"unchanged")==0);
  g_cal_selected=2;timing_row_layout(1,0);
  ui_assert(strcmp(#timing_gate_caption,"Duration 1500.0 ms")==0);
  ui_assert(g_cal_row_y==g_time_y+TIME_AXIS_HEIGHT);
  ui_assert(g_midi_y==g_cal_row_y+TIMING_STRIP_HEIGHT);
  ui_assert(timing_segment(8,9.5,g_cal_row_y+9,1,1));
  ui_assert(abs(g_timing_x1-ev_x_of_time(8,snap_now_t,g_plot_w/slider2))<0.001);
  ui_assert(abs(g_timing_x2-ev_x_of_time(9.5,snap_now_t,g_plot_w/slider2))<0.001);
  ui_assert(abs(gfx_r-((palette_midi_rgb>>16)&255)/255)<0.001);
  old_window=slider2;slider2=20;calculate_layout();
  ui_assert(timing_segment(8,8.024,g_cal_row_y+32,0,1));
  expected=0.024*g_plot_w/20;
  ui_assert(abs(g_timing_x2-g_timing_x1-expected)<0.001);
  ui_assert(!timing_segment(9.5,8,g_cal_row_y+32,0,1));
  ui_assert(timing_segment(-10,30,g_cal_row_y+9,1,0));
  ui_assert(g_timing_x1==g_plot_x&&g_timing_x2==g_plot_x+g_plot_w);
  cal_put(2,10,CAL_SEEN|CAL_FIRST_DONE|CAL_AUDIO_EXCURSION);cal_put(2,11,0);
  snapshot_calibration();timing_row_layout(1,0);
  ui_assert(strcmp(#timing_gate_caption,"Open gate · off pending")==0);
  slider2=old_window;calculate_layout();
  inspection_open(0);timing_open_settings();ui_assert(g_inspection_valid&&g_cal_details);
  timing_popup_key(27);ui_assert(g_inspection_valid&&!g_cal_details);
  timing_popup_key(27);ui_assert(!g_inspection_valid);
  ui_fixture();ui_mouse(1);
  0;
);
function ui_projection_geometry_test() local(t,ya,yb,cols) (
  ui_fixture();cols=floor(g_plot_w);memset(MEM_COLS_PEAK,-1,cols);memset(MEM_COLS_BRK,0,cols);
  mem[MEM_COLS_PEAK+10]=0.2;mem[MEM_COLS_PEAK+20]=0.8;
  t=snap_now_t-(g_plot_w-15.25)*slider2/g_plot_w;
  ya=ev_y_of_db_p(ev_db_of_amp(0.2),0);yb=ev_y_of_db_p(ev_db_of_amp(0.8),0);
  ui_assert(plot_peak_y_at_time(t,0));
  ui_assert(abs(g_peak_project_y-(ya+(yb-ya)*0.525))<0.001);
  mem[MEM_COLS_BRK+20]=1;ui_assert(!plot_peak_y_at_time(t,0));
  ui_assert(!plot_peak_y_at_time(snap_now_t-slider2-0.1,0));
  mem[MEM_COLS_PEAK+10]=2;t=snap_now_t-(g_plot_w-10)*slider2/g_plot_w;
  ui_assert(plot_peak_y_at_time(t,0)&&abs(g_peak_project_y-g_panel_y0)<0.001);
  mem[MEM_COLS_PEAK+cols-1]=0.3;
  t=snap_now_t-(g_plot_w-(cols-0.5))*slider2/g_plot_w;
  ui_assert(!plot_peak_y_at_time(t,0));
  t=snap_now_t-(g_plot_w-(cols-1))*slider2/g_plot_w;
  ui_assert(plot_peak_y_at_time(t,0));
  ui_fixture();ui_mouse(1);
  0;
);
function ui_selection_color_test() local(old_midi,old_landmarks,x) (
  ui_fixture();ui_mouse(1);g_cal_selected=1;
  g_response_fill=1;g_response_fill_left=g_plot_x;g_response_fill_right=g_plot_x+g_plot_w;
  old_midi=palette_midi_rgb;old_landmarks=palette_landmarks_rgb;
  palette_midi_rgb=0x80C8FF;palette_landmarks_rgb=0xFF7B72;
  x=ev_x_of_time(5,snap_now_t,g_plot_w/slider2);
  ui_assert(plot_response_column_owned(x));
  fill_audio_column(x,g_plot_y+10,g_plot_y+g_panel_h,0.3,0.4,0.5,0.55,0);
  ui_assert(abs(gfx_r-128/255)<0.00001&&abs(gfx_g-200/255)<0.00001&&gfx_b==1&&gfx_a==0.28);
  ui_assert(palette_landmarks_rgb==0xFF7B72);
  g_response_fill=0;fill_audio_column(x,g_plot_y+10,g_plot_y+g_panel_h,0.3,0.4,0.5,0.55,0);
  ui_assert(gfx_r==0.3&&gfx_g==0.4&&gfx_b==0.5&&gfx_a==0.55);
  palette_landmarks(1);ui_assert(gfx_r==1&&abs(gfx_g-123/255)<0.00001&&abs(gfx_b-114/255)<0.00001);
  palette_midi_rgb=old_midi;palette_landmarks_rgb=old_landmarks;ui_fixture();ui_mouse(1);
  0;
);
function ui_tests() local(width,height,kind,value,text_w,text_h) (
  width=probe_gfx_w; height=probe_gfx_h;
  ui_fixture(); probe_mouse_cap=0; probe_mouse_x=-10; probe_mouse_y=-10; ui_mouse(1);
  ui_assert(cal_find_note(0)==0&&cal_find_note(1)==0);
  ui_assert(cal_find_note(2)==1&&cal_find_note(3)==2);
  cal_statistics(); ui_assert(mem[MEM_CAL_STATS]==3);
  ui_assert(abs(mem[MEM_CAL_STATS+1]-20)<0.01&&abs(mem[MEM_CAL_STATS+13]-500)<0.01);
  kind=0; loop(4,ui_assert(cal_landmark(0,kind,0));kind+=1;);
  cal_landmark(0,0,0); probe_mouse_x=g_cal_mark_x; probe_mouse_y=g_cal_mark_y;
  ui_mouse(1); ui_assert(g_cal_hover==0&&g_cal_selected==0&&!g_cal_details);
  probe_mouse_cap=1; ui_mouse(1);
  ui_assert(!g_cal_details&&g_inspection_valid&&g_cal_selected==0&&slider1==0);
  probe_mouse_cap=0;ui_mouse(1);
  ui_assert(g_inspection_valid&&!g_cal_details);
  // The next plot click resumes, not another modal/hold; held edges cannot replay.
  cal_landmark(1,0,0);probe_mouse_x=g_cal_mark_x;probe_mouse_y=g_cal_mark_y;
  probe_mouse_cap=1;ui_mouse(1);
  ui_assert(!g_inspection_valid&&!g_cal_details&&g_cal_modal_block&&slider1==0);
  ui_mouse(1);ui_assert(!g_inspection_valid);
  probe_mouse_cap=0;ui_mouse(1);ui_mouse(1);
  // Manual Freeze belongs to the user, not the inspection lifecycle.
  slider1=1; inspection_open(1); timing_popup_key(27);
  ui_assert(!g_inspection_valid&&slider1==1); slider1=0; ui_mouse(1); ui_mouse(1);
  probe_gfx_w=360; probe_gfx_h=360; calculate_layout(); ui_mouse(1);
  ui_assert(g_cal_row_y<g_status_y&&g_plot_x+g_plot_w<=360.01);
  gfx_setfont(1,"Arial",13,0);gfx_measurestr("30000.0 ms",text_w,text_h);
  ui_assert(text_w<=g_plot_w/2-6);gmem[110]=text_w;gmem[111]=g_plot_w/2-6;
  timing_open_settings();timing_popup_layout();
  ui_assert(g_cal_popup_x>=0&&g_cal_popup_x+g_cal_popup_w<=360);
  timing_popup_key(27); ui_mouse(1); ui_mouse(1);
  probe_gfx_w=640; calculate_layout(); ui_mouse(1); ui_assert(g_plot_x+g_plot_w<=640.01);
  probe_gfx_w=900; probe_gfx_h=420; calculate_layout(); ui_mouse(1); ui_assert(g_panels_fit);
  slider6=0;calculate_layout();draw_channel_legend(0,1,1);
  ui_assert(strcmp(#legend_peak_name,"Linked Peak")==0&&strcmp(#legend_rms_name,"Linked RMS")==0);
  slider6=2;calculate_layout();ui_assert(g_panels==2);
  draw_channel_legend(0,1,0);ui_assert(strcmp(#legend_peak_name,"Left Peak")==0);
  draw_channel_legend(1,0,1);ui_assert(strcmp(#legend_rms_name,"Right RMS")==0);slider6=0;
  probe_gfx_w=width; probe_gfx_h=height; calculate_layout(); ui_fixture(); ui_mouse(1);
  // Settings must work in the default disabled state with no MIDI or trials.
  slider13=0;cal_reset_data();snapshot_calibration();snap_midi_n=0;g_midi_visible=0;
  timing_open_settings();ui_mouse(1);
  ui_assert(g_cal_details&&!g_inspection_valid&&slider1==0);
  draw_timing_popup(1);ui_assert(g_cal_popup_drawn);
  timing_setting_change(0,1);ui_assert(slider21==-54&&slider13==0&&slider1==0);
  slider21=-60;sliderchange(slider21);
  timing_popup_key(27);ui_fixture();ui_mouse(1);
  // Settings remain available without a response and survive their batch reset.
  timing_open_settings(); ui_assert(g_cal_details&&!g_inspection_valid&&g_cal_details_subject==-1);
  timing_setting_change(1,-1); ui_assert(slider14==-66&&slider21==-60);
  cal_reset_data(); snapshot_calibration(); ui_mouse(1);
  ui_assert(g_cal_details&&!g_inspection_valid&&g_cal_details_epoch==g_cal_epoch);
  timing_popup_key(27); slider14=-60; sliderchange(slider14); ui_fixture(); ui_mouse(1);
  ui_snapshot_test();ui_measurement_continues_test();ui_timing_strip_test();ui_projection_geometry_test();ui_selection_color_test();
  ui_mouse(0);draw_status();ui_assert(match("*Updating*",#cal_footer_context));
  ui_assert(!g_cal_row_data&&match("*updating*",#cal_row_message));
  ui_fixture();ui_mouse(1);draw_plot();draw_calibration_markers(1);
  ui_assert(g_landmark_key_count==4&&g_landmark_first_y==g_legend_next_y0);
  ui_assert(g_landmark_first_x==g_legend_next_x0&&g_plot_y==CTRL_BAR_TOP+CTRL_BAR_HEIGHT+CTRL_BAR_GAP);
  probe_gfx_w=360;slider6=1;calculate_layout();prepare_peak_marker_projection(1);draw_plot();draw_calibration_markers(1);
  ui_assert(g_landmark_key_count==4&&g_landmark_bottom<=g_plot_y+g_panel_h-2&&g_landmark_right<=g_plot_x+g_plot_w-6);
  slider14=-72;cal_db=-72;snapshot_calibration();calculate_layout();ui_mouse(1);draw_calibration_markers(1);
  ui_assert(g_landmark_key_count==4&&g_landmark_bottom<=g_plot_y+g_panel_h-2&&g_landmark_right<=g_plot_x+g_plot_w-6);
  landmark_legend_text(3);ui_assert(match("*below Floor*",#mark_letter));
  cal_put(0,6,cal_field(0,24));snapshot_calibration();g_cal_selected=0;draw_landmark_legend(1);
  ui_assert(g_landmark_key_count==3&&g_landmark_bottom<=g_plot_y+g_panel_h-2);
  probe_gfx_w=width;ui_fixture();ui_mouse(1);inspection_open(0);
  loop_status=3;timing_row_layout(1,0);draw_status();
  ui_assert(match("*Repeat range too short*",#cal_footer_context));
  ui_assert(match("*Repeat range too short*",#cal_footer_compact));
  loop_status=0;inspection_close();
  ui_fixture(); ui_mouse(1);
  cal_put(2,10,CAL_SEEN|CAL_AUDIO_EXCURSION|CAL_FIRST_DONE); cal_put(2,11,0); cal_put(2,7,-1);
  cal_active=2; cal_last_t=9; snapshot_calibration();
  timing_format_value(cal_metric(2,2),2); timing_metric_reference(2,2);
  ui_assert(match("*provisional*",#timing_value)&&match("*captured now*",#timing_reference));
  ui_assert(cal_batch_metric(2,2)<0);
  ui_fixture(); ui_mouse(1);
  gmem[0]=9819;
  0;
);
@gfx 1200 700
probe_gfx_w=gfx_w; probe_gfx_h=gfx_h;
!ui_done ? (palette_load();ui_tests();ui_visual_scene();ui_done=1;);
probe_mouse_x=mouse_x; probe_mouse_y=mouse_y; probe_mouse_cap=mouse_cap; probe_mouse_wheel=mouse_wheel;
calculate_layout(); prepare_note_markers();
(g_cal_details||g_inspection_valid) ? timing_popup_key(gfx_getchar());ui_mouse(1);
gfx_r=0;gfx_g=0;gfx_b=0;gfx_a=1;gfx_rect(0,0,gfx_w,gfx_h);
ctl_push_values();ctl_push_texts();ctl_layout();
g_now_peak_db=-20;g_now_rms_db=-24;g_hold_db=-3.1;
prepare_response_fill(1,1);draw_plot();draw_time_axis();
draw_velocity_gates();draw_notes();draw_calibration_markers(1);cbm_draw();draw_timing_row(1);draw_status();draw_timing_popup(1);
gmem[100]=g_cal_selected;gmem[101]=g_inspection_valid;gmem[102]=g_cal_details;
// Verdict stays in gmem; no probe caption covers the production legend.
'''


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build())
    print(out)
