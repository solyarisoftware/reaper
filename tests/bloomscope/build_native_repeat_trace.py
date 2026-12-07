#!/usr/bin/env python3
"""Issue #46: passive REAPER Repeat callback trace (real host clock and MIDI).

Generate outside the repository and load on an isolated test track. The probe
logs at most 2048 playing blocks in its own gmem namespace and passes MIDI and
audio through. Set gmem[0] to 0 at Stop before starting a new pass.
"""
from pathlib import Path
import sys

NS = 'BloomScope_Native_Repeat_Trace_v1'
STRIDE = 8
START = 16
FIELDS = ('position', 'samples', 'rate', 'on60_count', 'on60_first', 'on60_last',
          'on64_count', 'on64_first')


def build():
    return f'''desc:BloomScope #46 native Repeat callback trace
options:no_meter
options:gmem={NS}
in_pin:left
in_pin:right
out_pin:left
out_pin:right
@block
trace_i = gmem[0];
trace_writing = play_state == 1 && trace_i < 2048;
trace_at = {START} + trace_i * {STRIDE};
trace_n60=0;trace_first60=-1;trace_last60=-1;trace_n64=0;trace_first64=-1;
while (midirecv(offset,msg1,msg2,msg3)) (
  midisend(offset,msg1,msg2,msg3);
  trace_writing && (msg1 & 240) == 144 && msg3 > 0 ? (
    msg2 == 60 ? (
      !trace_n60 ? trace_first60=offset;
      trace_n60+=1;trace_last60=offset;
    );
    msg2 == 64 ? (
      !trace_n64 ? trace_first64=offset;
      trace_n64+=1;
    );
  );
);
trace_writing ? (
  gmem[trace_at]=play_position;gmem[trace_at+1]=samplesblock;gmem[trace_at+2]=srate;
  gmem[trace_at+3]=trace_n60;gmem[trace_at+4]=trace_first60;gmem[trace_at+5]=trace_last60;
  gmem[trace_at+6]=trace_n64;gmem[trace_at+7]=trace_first64;
  gmem[0]=trace_i+1;
);
'''


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build())
    print(out)
