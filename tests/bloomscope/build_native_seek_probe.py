#!/usr/bin/env python3
"""Issue #46: run actual acquisition code on native host callbacks during a seek.

Generate outside the repository. In a disposable, unrouted project, place Note
On/Off pairs at project seconds 1.20/1.35, 1.65/1.80 and 3.30/3.45. Leave the
FX UI open. Start at 1.0, seek around 2.0 to 1.0 or 3.0, then stop after the
next complete gesture. Use a fresh instance per run. No physical input or
instrument is needed: project-time audio is injected into the acquisition copy.
"""
import argparse
from pathlib import Path

from build_calibration_wrap_host_probe import PACKAGE

NS = 'BloomScope_Native_Seek_Probe_v1'
WITNESS_NS = 'BloomScope_Native_Seek_MIDI_Witness_v1'
BOUNDARY_FIELDS = ('old_project_start', 'new_project_start', 'old_stream_start',
                   'new_stream_start', 'captured_points', 'capture_samples',
                   'old_segment', 'new_segment', 'active_trial_before_jump',
                   'expected_project_start', 'consecutive_quiet_samples_before_jump',
                   'required_quiet_samples', 'last_trial_flags_before_jump',
                   'last_trial_state_before_jump')
TRIAL_FIELDS = ('pitch', 'flags', 'state', 'reason', 'exclusion', 'segment',
                'on', 'onset', 'off', 'quiet', 'observed_end', 'inspector_onset_ms',
                'batch_onset_ms', 'batch_span_ms', 'batch_release_ms')
MIDI_FIELDS = ('on', 'end', 'pitch', 'channel', 'velocity', 'end_kind', 'segment', 'has_on')
EVENT_FIELDS = ('host_position', 'sample_offset', 'acquisition_time', 'segment',
                'status', 'data1', 'data2')


def build():
    modules = '\n'.join(
        (PACKAGE / f'bloomscope_{module}.jsfx-inc').read_text().split('@init', 1)[1]
        for module in ('midi', 'capture', 'calibration', 'loop')
    )
    main = (PACKAGE / 'bloomscope.jsfx').read_text()
    block, sample = main.split('\n@block\n', 1)[1].split('\n@gfx ', 1)[0].split('\n@sample\n', 1)
    send = '  midisend(midi_offset, midi_msg1, midi_msg2, midi_msg3);'
    assert block.count(send) == 1
    block = block.replace(send, send + '\n' +
                          '  diag_receive(midi_offset, midi_msg1, midi_msg2, midi_msg3);')
    sample = sample.replace('cal_sample(spl0, spl1);', '''diag_t = play_position + cap_s / max(srate,1);
diag_amp = ((diag_t >= 1.22 && diag_t < 1.40) || (diag_t >= 1.67 && diag_t < 2.50) ||
            (diag_t >= 3.32 && diag_t < 3.52)) ? 0.2 : 0;
cal_sample(diag_amp, -diag_amp);''').replace('capture_sample(spl0, spl1);', 'capture_sample(diag_amp, -diag_amp);')
    timing = (PACKAGE / 'bloomscope_timing.jsfx-inc').read_text()
    stats = timing[timing.index('function cal_statistics()'):timing.index('function track_context_refresh()')]
    return f'''desc:BloomScope #46 native seek diagnostic
options:no_meter
options:gmem={NS}
in_pin:left
in_pin:right
out_pin:left
out_pin:right
@init
ext_noinit=1; // Match the production transport lifecycle.
slider1=0;slider2=10;slider7=0;slider8=0;slider11=0;slider13=1;
slider14=-60;slider15=500;slider16=50;slider17=0;slider19=1;slider21=-60;
''' + modules + '\n' + stats + r'''
loop_init(0);midi_init(MEM_LOOP_END);cal_init(MEM_MIDI_END);
MEM_CAPTURE_BASE=MEM_CAL_END;capture_init();g_cal_stats_rev=-1;
gmem[0]=0;gmem[1]=0;gmem[2]=0;gmem[16]=0;gmem[17]=0;gmem[18]=0;
function diag_receive(offset,status,data1,data2) local(etype,b) (
  etype=status&240;
  play_state==1 && gmem[17]<64 && midi_bus==0 &&
  (etype==128 || etype==144 || (etype==176 && (data1==120 || data1==123))) ? (
    b=768+gmem[17]*8;
    gmem[b]=play_position;gmem[b+1]=offset;gmem[b+2]=cap_stream_t+offset/max(srate,1);
    gmem[b+3]=midi_segment_id;gmem[b+4]=status;gmem[b+5]=data1;gmem[b+6]=data2;
    gmem[17]+=1;
  );
  0;
);
@block
diag_previous_pos=cap_last_pp;diag_previous_stream=cap_stream_t;
diag_expected=cap_last_pp+cap_last_block/max(srate,1);
diag_previous_state=cap_prev_state;diag_previous_segment=midi_segment_id;
diag_previous_trial=cal_active;diag_previous_below=cal_below;
diag_previous_flags=cal_count>0 ? cal_field(cal_count-1,10) : -1;
diag_previous_trial_state=cal_count>0 ? cal_field(cal_count-1,11) : -1;
''' + block + r'''
play_state==1 && diag_previous_state==1 && cap_boundary && gmem[1]<16 ? (
  diag_base=32+gmem[1]*16;
  gmem[diag_base]=diag_previous_pos;gmem[diag_base+1]=play_position;
  gmem[diag_base+2]=diag_previous_stream;gmem[diag_base+3]=cap_stream_t;
  gmem[diag_base+4]=cap_n;gmem[diag_base+5]=cap_stream_n;
  gmem[diag_base+6]=diag_previous_segment;gmem[diag_base+7]=midi_segment_id;
  gmem[diag_base+8]=diag_previous_trial;gmem[diag_base+9]=diag_expected;
  gmem[diag_base+10]=diag_previous_below;gmem[diag_base+11]=cal_quiet_samples;
  gmem[diag_base+12]=diag_previous_flags;gmem[diag_base+13]=diag_previous_trial_state;
  gmem[1]+=1;
);
@sample
''' + sample + r'''
play_state==1 && cap_s==samplesblock ? gmem[16]=play_position+samplesblock/max(srate,1);
@gfx 450 100
snapshot_calibration() ? (
  cal_statistics();
  gmem[3]=cap_n;gmem[4]=midi_segment_id;gmem[5]=cap_stream_n;
  gmem[6]=slider1;gmem[7]=g_cal_epoch;gmem[8]=cap_rate;
  gmem[9]=mem[MEM_CAL_STATS];gmem[10]=mem[MEM_CAL_STATS+12];
  diag_k=0;loop(min(g_cal_count,16),
    diag_b=320+diag_k*16;
    gmem[diag_b]=cal_snap_field(diag_k,0);gmem[diag_b+1]=cal_snap_field(diag_k,10);
    gmem[diag_b+2]=cal_snap_field(diag_k,11);gmem[diag_b+3]=cal_snap_field(diag_k,12);
    gmem[diag_b+4]=cal_snap_field(diag_k,13);gmem[diag_b+5]=cal_snap_field(diag_k,19);
    gmem[diag_b+6]=cal_snap_field(diag_k,3);gmem[diag_b+7]=cal_snap_field(diag_k,5);
    gmem[diag_b+8]=cal_snap_field(diag_k,4);gmem[diag_b+9]=cal_snap_field(diag_k,7);
    gmem[diag_b+10]=cal_snap_field(diag_k,29);gmem[diag_b+11]=cal_metric(diag_k,0);
    gmem[diag_b+12]=cal_batch_metric(diag_k,0);gmem[diag_b+13]=cal_batch_metric(diag_k,2);
    gmem[diag_b+14]=cal_batch_metric(diag_k,3);
    diag_k+=1;
  );
  gmem[2]=g_cal_count;gmem[0]=460214;
);
snapshot_midi() ? (
  // Read visibility only in stopped receipts, when the audio snapshot is stable.
  !play_state ? (
    snap_now_t=cap_now_t;snap_audio_segment=cap_now_segment;snap_written=cap_written;
    prepare_notes();
  );
  diag_k=0;loop(min(snap_midi_n,16),
    diag_f=0;loop(8,
      gmem[576+diag_k*8+diag_f]=note_field(diag_k,diag_f);diag_f+=1;
    );
    gmem[704+diag_k]=!play_state ? mem[MEM_MIDI_VISIBLE+diag_k] : -1;
    diag_k+=1;
  );
  gmem[18]=snap_midi_n;
);
gfx_r=1;gfx_g=1;gfx_b=1;gfx_a=1;gfx_x=8;gfx_y=8;
sprintf(#result,"Native seek: %d boundaries, %d trials",gmem[1],gmem[2]);
gfx_drawstr(#result);
'''


def gate_source():
    """Upstream voice the timeline cannot associate with its own note-off."""
    return r'''desc:BloomScope #46 held-gate stimulus
options:no_meter
@init
ext_noinit=1;
function emit_at(t,status,velocity) local(offset) (
  offset=floor((t-play_position)*srate+0.5);
  offset>=0 && offset<samplesblock ? midisend(offset,status,64,velocity);
  0;
);
@block
while(midirecv(offset,msg1,msg2,msg3)) ( midisend(offset,msg1,msg2,msg3); );
play_state==1 ? (
  // Deliberately no old-segment off. The different release velocity identifies
  // the new-segment event independently of any host-injected cleanup message.
  emit_at(1.65,144,90);
  emit_at(3.125,128,43);
);
'''


def midi_witness():
    return f'''desc:BloomScope #46 downstream MIDI witness
options:no_meter
options:gmem={WITNESS_NS}
@init
ext_noinit=1;gmem[0]=0;
@block
while(midirecv(offset,msg1,msg2,msg3)) (
  midisend(offset,msg1,msg2,msg3);
  etype=msg1&240;
  play_state==1 && gmem[0]<64 && midi_bus==0 &&
  (etype==128 || etype==144 || (etype==176 && (msg2==120 || msg2==123))) ? (
    b=16+gmem[0]*8;
    gmem[b]=play_position;gmem[b+1]=offset;gmem[b+2]=msg1;gmem[b+3]=msg2;gmem[b+4]=msg3;
    gmem[0]+=1;
  );
);
'''


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--gate-source', action='store_true')
    mode.add_argument('--midi-witness', action='store_true')
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    make = gate_source if args.gate_source else midi_witness if args.midi_witness else build
    args.out.write_text(make())
    print(args.out)
