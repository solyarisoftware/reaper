#!/usr/bin/env python3
"""Actual-source Repeat/calibration integration regression; synthetic host clock.

Generate outside the repository. Namespace BloomScope_Calibration_Wrap_Probe_v1;
magic 983251, checks/failures at 1/2, failed indices from 32, scenes from 100.
This fixture never shares the working companion namespace or changes transport.
"""
from pathlib import Path
import re
import sys

PACKAGE = Path(__file__).resolve().parents[2] / "jsfx" / "bloomscope"


def build():
    source = "\n".join(
        (PACKAGE / f"bloomscope_{module}.jsfx-inc").read_text().split("@init", 1)[1]
        for module in ("midi", "capture", "calibration", "loop")
    )
    for name in ("srate", "samplesblock", "play_state", "play_position", "beat_position"):
        source = re.sub(r"\b" + name + r"\b", "test_" + name, source)
    return """desc:BloomScope Repeat calibration actual-source regression probe
options:no_meter
options:gmem=BloomScope_Calibration_Wrap_Probe_v1
@init
test_srate=48000;test_samplesblock=384;test_play_state=1;
slider1=0;slider7=0;slider11=0;slider13=1;slider14=-60;slider15=500;slider16=50;slider19=1;slider21=-60;
""" + source + r'''
function check(condition) (
  gmem[1]+=1;!condition ? (gmem[32+gmem[2]]=gmem[1];gmem[2]+=1;);
  0;
);
function setup(token) (
  test_srate=48000;test_samplesblock=384;test_play_state=1;
  slider1=0;slider7=0;slider11=token;
  slider13=1;slider14=-60;slider15=500;slider16=50;slider19=1;slider21=-60;
  loop_token=0;loop_seen_heartbeat=-1;loop_config=-1;loop_splits=0;
  loop_init(0);midi_init(MEM_LOOP_END);cal_init(MEM_MIDI_END);MEM_CAPTURE_BASE=MEM_CAL_END;
  capture_init();cal_enabled=1;cal_prev_running=0;
  0;
);
function context(stale) local(b) (
  slider11>0 ? (
    b=(slider11%64)*32;
    gmem[b]=1;gmem[b+1]=slider11;gmem[b+2]=loop_nonce+stale;gmem[b+3]=1;
    gmem[b+4]=0;gmem[b+5]=3;gmem[b+6]=test_srate;gmem[b+7]=0;gmem[b+8]=1;
    gmem[b+9]+=1;gmem[b+10]=time_precise();gmem[b]=2;
  );
  0;
);
function begin(pp,stale) (
  test_play_position=pp;test_beat_position=pp*1.2;
  context(stale);capture_block(slider1);cal_block();loop_block();
  atomic_add(midi_revision,1);midi_block();loop_limit_segment();
  0;
);
function event(frame,start,msg,pitch,vel) local(offset) (
  offset=frame-start;
  offset>=0&&offset<test_samplesblock ? (
    cal_queue_event(offset,msg,pitch,vel);loop_receive(offset,msg,pitch,vel);
  );
  0;
);
function sample(amp) (
  loop_sample_boundary();cal_sample(amp,-amp);capture_sample(amp,-amp);loop_sample_boundary();
  0;
);
function record(scene) local(b,k,f) (
  snapshot_calibration();b=100+scene*64;gmem[b]=g_cal_count;gmem[b+1]=loop_splits;
  k=0;loop(min(g_cal_count,3),
    gmem[b+2+k*8]=cal_snap_field(k,20);gmem[b+3+k*8]=cal_snap_field(k,10);
    gmem[b+4+k*8]=cal_snap_field(k,11);gmem[b+5+k*8]=cal_snap_field(k,12);
    gmem[b+6+k*8]=cal_snap_field(k,13);gmem[b+7+k*8]=cal_metric(k,0);
    gmem[b+8+k*8]=cal_metric(k,3);k+=1;
  );
  0;
);
function wrap_scene(scene) local(start,frame,pp,amp,on1,on2,off1,off2,finish,i,valid,r) (
  setup(scene==2||scene==4||scene==9 ? 127 : 0);
  // Before-anchor delivery and next-anchor delivery are different host cases.
  on1=scene>=3 ? 3840 : 4096;
  on2=on1+floor(0.6779513889*test_srate);
  off1=on1+floor(0.9826388889*test_srate);off2=on1+floor(1.474826389*test_srate);
  finish=on1+floor(2.1*test_srate);start=0;
  while(start<finish) (
    pp=3-on1/test_srate+start/test_srate;
    scene>0&&pp>=3 ? pp-=3;
    begin(pp,scene==9);
    event(on1,start,144,62,81);event(on2,start,144,65,88);
    event(off1,start,128,62,0);event(off2,start,128,65,0);
    atomic_add(midi_revision,1);
    i=0;loop(test_samplesblock,
      frame=start+i;
      amp=frame-on1>=960&&frame-on1<floor(1.9*test_srate) ? 0.2 : 0;
      sample(amp);i+=1;
    );
    start+=test_samplesblock;
  );
  record(scene);valid=scene==0||scene==2||scene==4;
  scene==1 ? (
    // Unknown wrap context must not turn an interruption into an eligible trial.
    check(g_cal_count==2&&cal_snap_field(0,20)==1&&cal_snap_field(1,20)==1);
    check(cal_snap_field(0,11)==2&&cal_snap_field(0,12)==3);
    check(cal_snap_field(1,13)==1&&cal_metric(1,0)<0);
    check(cal_batch_metric(0,3)<0&&cal_batch_metric(1,0)<0);
  ) : (
    check(g_cal_count==1&&cal_snap_field(0,20)==2);
    check(cal_snap_field(0,11)==1);
    valid ? (
      check(!(cal_snap_field(0,10)&CAL_BAD));
      check(cal_snap_field(0,13)==0);
      check(abs(cal_metric(0,0)-20)<0.05);
      check(cal_metric(0,3)>=0&&cal_batch_metric(0,3)>=0);
    ) : (
      check(cal_snap_field(0,10)&CAL_BAD);
      check(cal_snap_field(0,13)==5); // unknown after a gap, not proven noisy
      check(cal_metric(0,0)<0&&cal_batch_metric(0,3)<0);
    );
  );
  check(loop_splits==(scene==2||scene==4 ? 1 : 0));
  scene==2||scene==4 ? (
    // Verified Repeat must still pair both received notes on the new pass.
    check(midi_n==2);
    r=MEM_MIDI_RECORD;check(mem[r+2]==62&&mem[r+5]==1&&mem[r+7]==1);
    check(abs((mem[r+1]-mem[r])-(off1-on1)/test_srate)<0.00000001);
    r+=MIDI_RECORD_STRIDE;check(mem[r+2]==65&&mem[r+5]==1&&mem[r+7]==1);
    check(abs((mem[r+1]-mem[r])-(off2-on2)/test_srate)<0.00000001);
  );
  0;
);
function seek_scene(scene) local(block,start,pp,on,frame,amp,i,exclusion) (
  setup(127);block=0;
  loop(10,
    begin(1+block*test_samplesblock/test_srate,0);
    block==0 ? event(0,0,144,60,90);
    atomic_add(midi_revision,1);i=0;loop(test_samplesblock,sample(0.2);i+=1;);
    block+=1;
  );
  pp=scene==6 ? 1.5 : 0.5;
  on=scene==7 ? 96 : scene==8 ? 4800 : 0;
  start=0;
  while(start<on+24000) (
    begin(pp+start/test_srate,0);
    event(on,start,144,64,80);event(on+14400,start,128,64,0);
    atomic_add(midi_revision,1);
    i=0;loop(test_samplesblock,
      frame=start+i;
      amp=scene==7||frame>=on+960 ? (frame<on+19200 ? 0.2 : 0) : 0;
      sample(amp);i+=1;
    );
    start+=test_samplesblock;
  );
  record(scene);exclusion=scene==7 ? 1 : scene==8 ? 0 : 5;
  check(g_cal_count==2&&cal_snap_field(0,12)==3);
  check(cal_snap_field(1,13)==exclusion);
  check(loop_splits==0); // a seek inside the loop is never a Repeat wrap
  scene==8 ? check(cal_metric(1,0)>=0&&cal_batch_metric(1,3)>=0) :
    check(cal_metric(1,0)<0&&cal_batch_metric(1,3)<0);
  0;
);
gmem[0]=0;gmem[1]=0;gmem[2]=0;scene_index=0;
@gfx 650 100
scene_index<10 ? (
  scene_index>=5&&scene_index<=8 ? seek_scene(scene_index) : wrap_scene(scene_index);
  scene_index+=1;scene_index==10 ? gmem[0]=983251;
);
gfx_r=1;gfx_g=1;gfx_b=1;gfx_a=1;gfx_x=8;gfx_y=8;
sprintf(#result,"Repeat calibration: %d/10 scenes | %d checks | %d failures",scene_index,gmem[1],gmem[2]);
gfx_drawstr(#result);
'''


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build())
    print(out)
