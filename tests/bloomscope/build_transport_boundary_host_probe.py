#!/usr/bin/env python3
"""Issue #46: standalone Repeat boundary diagnostic using actual JSFX source.

Generate outside the repository. Open the FX UI on a disposable muted track.
The host clock and events are injected; actual REAPER event delivery is not
measured. gmem[0] = 460113 on completion; see SCENE_FIELDS for the receipt.
"""
from pathlib import Path
import sys

from build_calibration_wrap_host_probe import PACKAGE, build as build_wrap_probe

NS = 'BloomScope_Transport_Boundary_Probe_v1'
MAGIC = 460113
SCENE_FIELDS = (
    'rate', 'block', 'note_offset', 'boundary', 'trial_count', 'state',
    'reason', 'exclusion', 'inspector_onset_ms', 'batch_onset_ms',
    'batch_onset_count', 'prior_batch_onset_ms', 'prior_batch_release_ms',
    'trial_segment', 'current_segment', 'quiet_time', 'off_time',
    'batch_count_before_anchor', 'captured_points_before_anchor',
    'captured_points_after_anchor', 'stream_time_before_anchor', 'stream_time_after_anchor',
    'batch_release_count_before_anchor', 'batch_release_count', 'batch_release_ms',
    'batch_onset_median_ms', 'batch_release_median_ms', 'inspector_span_ms', 'note_count',
)


def build():
    prelude, marker, _ = build_wrap_probe().partition('function record(scene)')
    assert marker
    prelude = prelude.replace('BloomScope_Calibration_Wrap_Probe_v1', NS)
    prelude = prelude.replace('BloomScope Repeat calibration actual-source regression probe',
                              'BloomScope #46 transport boundary diagnostic')
    prelude = prelude.replace('test_srate=48000;test_samplesblock=384;test_play_state=1;\n  slider1',
                              'test_srate=probe_rate;test_samplesblock=probe_block;test_play_state=1;\n  slider1')
    timing = (PACKAGE / 'bloomscope_timing.jsfx-inc').read_text()
    stats = timing[timing.index('function cal_statistics()'):timing.index('function track_context_refresh()')]
    return prelude + stats + r'''
// Run the same evidence cases at two rates with different callback lengths.
function scene(index) local(mode,start,frame,anchor,wrap_at,target,lag,off,sound_end,finish,pp,i,amp,b,prev,k,boundary,batch_before,release_before,points_before,points_after,time_before,time_after) (
  mode=index%9;
  probe_rate=index<9 ? 44100 : 48000;
  probe_block=index<9 ? 256 : 384;
  setup(0);g_cal_stats_rev=-1;
  anchor=ceil(0.5*test_srate/test_samplesblock)*test_samplesblock;
  mode==6 ? anchor=test_samplesblock;
  target=anchor+(mode==2||mode==6 ? 1 : -1)*test_samplesblock/2;
  wrap_at=target;lag=floor(test_srate/1000);
  off=target+floor(0.10*test_srate);sound_end=target+floor(0.12*test_srate);
  // Complete a very short response in the suspect callback, so it actually
  // enters the batch before the discontinuity invalidates the association.
  mode==3 ? (
    slider16=1;
    target=anchor-test_samplesblock+8;wrap_at=target;lag=3;
    off=target+11;sound_end=target+20;
  );
  // Older on/off/quiet onset; only the confirmation crosses into the suspect
  // callback in mode 4. Mode 5 confirms one whole callback earlier.
  mode==4||mode==5 ? (
    target=anchor-floor(0.20*test_srate);off=anchor-floor(0.08*test_srate);
    sound_end=anchor-ceil(0.05*test_srate)-(mode==4 ? 1 : test_samplesblock+1);
    wrap_at=anchor;
  );
  // A pre-anchor new member joins an older Gesture. Keep the two note identities
  // but do not publish the aggregate as an isolated response.
  mode==8 ? (
    target=anchor-floor(0.10*test_srate);off=anchor+floor(0.05*test_srate);
    sound_end=off+floor(0.02*test_srate);
  );
  finish=anchor+ceil(0.3*test_srate/test_samplesblock)*test_samplesblock;
  start=0;
  while(start<finish) (
    pp=(3*test_srate-wrap_at+start)/test_srate;
    mode && start>=anchor ? pp-=(mode==7 ? test_samplesblock/(2*test_srate)+0.0004 : 3);
    begin(pp,0);
    // Prior isolated trial with observed on/off/Quiet, far from the boundary.
    mode!=6 ? (
      event(floor(0.10*test_srate),start,144,60,90);
      event(floor(0.15*test_srate),start,128,60,0);
    );
    event(target,start,144,64,90);
    mode==8 ? event(wrap_at,start,144,65,90);
    event(off,start,128,64,0);
    mode==8 ? event(off+1,start,128,65,0);
    atomic_add(midi_revision,1);
    start==anchor ? (boundary=cap_boundary;points_after=cap_n;time_after=cap_stream_t;);
    i=0;loop(test_samplesblock,
      frame=start+i;
      amp=(mode!=6&&frame>=floor(0.12*test_srate)&&frame<floor(0.18*test_srate)) ||
          (frame>=target+lag&&frame<sound_end) ? 0.2 : 0;
      sample(amp);i+=1;
    );
    start+=test_samplesblock;
    start==anchor ? (
      snapshot_calibration();cal_statistics();batch_before=mem[MEM_CAL_STATS];
      release_before=mem[MEM_CAL_STATS+12];points_before=cap_n;time_before=cap_stream_t;
    );
  );
  snapshot_calibration();cal_statistics();prev=0;k=mode==6 ? 0 : 1;b=100+index*32;
  gmem[b]=test_srate;gmem[b+1]=test_samplesblock;gmem[b+2]=target%test_samplesblock;
  gmem[b+3]=boundary;gmem[b+4]=g_cal_count;
  gmem[b+5]=cal_snap_field(k,11);gmem[b+6]=cal_snap_field(k,12);gmem[b+7]=cal_snap_field(k,13);
  gmem[b+8]=cal_metric(k,0);gmem[b+9]=cal_batch_metric(k,0);gmem[b+10]=mem[MEM_CAL_STATS];
  gmem[b+11]=mode==6 ? -1 : cal_batch_metric(prev,0);gmem[b+12]=mode==6 ? -1 : cal_batch_metric(prev,3);
  gmem[b+13]=cal_snap_field(k,19);gmem[b+14]=midi_segment_id;
  gmem[b+15]=cal_snap_field(k,7);gmem[b+16]=cal_snap_field(k,4);
  gmem[b+17]=batch_before;gmem[b+18]=points_before;gmem[b+19]=points_after;
  gmem[b+20]=time_before;gmem[b+21]=time_after;
  gmem[b+22]=release_before;gmem[b+23]=mem[MEM_CAL_STATS+12];gmem[b+24]=cal_batch_metric(k,3);
  gmem[b+25]=mem[MEM_CAL_STATS+1];gmem[b+26]=mem[MEM_CAL_STATS+13];gmem[b+27]=cal_metric(k,2);
  gmem[b+28]=cal_snap_field(k,20);
  check(g_cal_count==(mode==6 ? 1 : 2));
  check(cap_stream_t>time_before&&points_after==points_before&&boundary==(mode!=0&&mode!=7));
  mode!=6 ? (
    check(abs(cal_batch_metric(prev,0)-20)<0.05);
    check(abs(cal_batch_metric(prev,3)-30)<0.05);
  );
  mode==0||mode==5||mode==7 ? (
    check(cal_snap_field(k,11)==1&&cal_batch_metric(k,0)>=0&&cal_batch_metric(k,3)>=0);
    check(mem[MEM_CAL_STATS]==2&&mem[MEM_CAL_STATS+12]==2);
  ) : mode==2||mode==6 ? (
    check(cal_snap_field(k,19)==midi_segment_id&&cal_snap_field(k,13)==5);
    check(cal_metric(k,0)<0&&mem[MEM_CAL_STATS]==(mode==6 ? 0 : 1));
  ) : (
    check(cal_snap_field(k,11)==2&&cal_snap_field(k,12)==3);
    check(cal_metric(k,2)<0&&cal_snap_field(k,7)<0&&cal_batch_metric(k,3)<0);
    check(mem[MEM_CAL_STATS+12]==1&&abs(mem[MEM_CAL_STATS+13]-30)<0.05);
    mode==4 ? (
      check(cal_batch_metric(k,0)>=0&&cal_snap_field(k,4)>=0);
      check(release_before==2&&mem[MEM_CAL_STATS]==2);
    ) : (
      check(cal_snap_field(k,13)==6&&cal_metric(k,0)<0&&cal_batch_metric(k,0)<0);
      check(cal_snap_field(k,4)<0&&mem[MEM_CAL_STATS]==1&&abs(mem[MEM_CAL_STATS+1]-20)<0.05);
      mode==3 ? check(batch_before==2&&release_before==2);
      mode==8 ? check(cal_snap_field(k,20)==2&&cal_snap_field(k,21)>cal_snap_field(k,3));
    );
  );
  0;
);
gmem[0]=0;gmem[1]=0;gmem[2]=0;scene_index=0;
@gfx 650 100
scene_index<18 ? (
  scene(scene_index);scene_index+=1;
  scene_index==18 ? gmem[0]=460113;
);
gfx_r=1;gfx_g=1;gfx_b=1;gfx_a=1;gfx_x=8;gfx_y=8;
sprintf(#result,"Standalone boundary: %d/18 scenes | %d checks | %d failures",scene_index,gmem[1],gmem[2]);
gfx_drawstr(#result);
'''


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build())
    print(out)
