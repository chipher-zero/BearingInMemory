"""Identical binary DIANA neurones: one shared threshold, gain and leakage law.

Derived from the functional event/controller model; role-specific thresholds removed.

Time is integer nanoseconds. The integrator is deliberately event-driven, unlike
Neural_Node_LFSR.sv's legacy tick-gated whole update. No four-bit synaptic inputs,
analogue cell model, learned angle lookup, or direct estimator enters the network.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict, replace
from pathlib import Path
import json
import numpy as np
try:
    from numba import njit
except ImportError:
    def njit(*args, **kwargs):
        return lambda fn: fn

# Sources: input L, input R, interneurone L, interneurone R.
# Destinations: IL, IR, ML, MR, each with an E/I column pair.
BILATERAL = np.array([[1,0, 0,0, 1,0, 1,0],
                     [0,0, 1,0, 1,0, 1,0],
                     [0,0, 0,0, 0,0, 0,1],
                     [0,0, 0,0, 0,1, 0,0]], dtype=np.int64)
IPSILATERAL = BILATERAL.copy()
IPSILATERAL[0,6] = 0
IPSILATERAL[1,4] = 0

@dataclass(frozen=True)
class Config:
    settle_ns: int = 6_000
    hold_ns: int = 50             # Valid -> release; includes conservative core busy time.
    spike_latency_ns: int = 30   # Functional calculation at valid, reported spike after latency.
    leak_period_ns: int = 1_000_000
    leak_phase_ns: int = 0
    leak_prob: int = 32768
    leak_step: int = 1
    threshold: int = 6
    synaptic_gain: int = 1   # Shared internal multiplier; E/I rails remain single bits.
    floor: int = -16
    seed: int = 44257
    independent_seeds: bool = True
    arbitration: str = 'round_robin'
    topology: str = 'bilateral'
    disable_inhibition: bool = False
    input_mode: str = 'binary_halfwave'
    input_packet_events: int = 8
    input_packet_step_ns: int = 100_000
    frequency_hz: float = 300.0
    spacing_m: float = 0.225
    sound_speed_m_s: float = 343.0
    start_ns: int = 1_000_000
    measurement_start_ns: int = 50_000_000
    measurement_end_ns: int = 250_000_000
    initial_phase_ns: int = 0
    paired_jitter_ns: int = 0
    queue_capacity: int = 4096
    raw_pulse_width_ns: int = 10

    def validate(self):
        if self.topology not in ('bilateral', 'ipsilateral'):
            raise ValueError('Unknown topology')
        if self.input_mode not in ('paired_spikes', 'binary_sound_packets', 'binary_halfwave'):
            raise ValueError('Unknown input mode')
        if self.arbitration not in ('round_robin', 'left_first', 'right_first'):
            raise ValueError('Unknown arbitration')
        if not (0 <= self.leak_prob <= 65536) or not (0 < self.seed < 65536):
            raise ValueError('Invalid leak probability or LFSR seed')
        if not (1 <= self.synaptic_gain <= self.threshold <= 32767):
            raise ValueError('Require 1 <= shared synaptic gain <= shared threshold <= 32767')
        if not self.independent_seeds:
            raise ValueError('Every neurone requires a distinct nonzero LFSR initial state')
        if min(self.settle_ns,self.leak_period_ns,self.frequency_hz,self.queue_capacity) <= 0:
            raise ValueError('Invalid time/rate/capacity')
        if self.hold_ns < self.spike_latency_ns:
            raise ValueError('Release must follow reported neurone result')
        if self.measurement_end_ns <= self.measurement_start_ns:
            raise ValueError('Invalid observation interval')
        if self.leak_step < 0 or self.raw_pulse_width_ns < 1:
            raise ValueError('Invalid leak or pulse width')
        return self

@njit(cache=True)
def advance_lfsr(word):
    feedback = ((word >> 15) ^ (word >> 13) ^ (word >> 12) ^ (word >> 10)) & 1
    return ((word << 1) & 65535) | feedback

@njit(cache=True)
def decay(v, step):
    if v > step:
        return v-step
    if v < -step:
        return v+step
    return 0

@njit(cache=True)
def consume(v, exc, inh, threshold, floor, gain=1):
    """One accepted binary E/I pair; threshold is tested on the event."""
    if not ((exc == 0 or exc == 1) and (inh == 0 or inh == 1)):
        raise ValueError('Excitation and inhibition are single bits')
    value = min(32767, max(-32768, v + gain * (exc - inh)))
    fired = value >= threshold
    if fired:
        value -= threshold
    elif value < floor:
        value = floor
    return value, fired


def stimulus(config: Config, angle_deg: float):
    """Synthetic paired events or binary excitation packets at tone rising crossings.

    Positive theta: right microphone leads, tau = tL-tR > 0. The packet encoder
    is an explicit ideal front-end assumption, not a model of a microphone/ADC.
    """
    tau_ns = round(1e9*config.spacing_m*np.sin(np.deg2rad(angle_deg))/config.sound_speed_m_s)
    delays = (max(tau_ns,0),max(-tau_ns,0))
    rng = np.random.default_rng(config.seed ^ 0x51A7)
    times, kinds, sources = [], [], []
    period = 1e9/config.frequency_hz
    n = max(0,int(np.ceil((config.measurement_end_ns-config.start_ns)/period))+2)
    for cycle in range(n):
        onset = round(config.start_ns+config.initial_phase_ns+cycle*period)
        common_jitter = round(rng.normal(0,config.paired_jitter_ns)) if config.paired_jitter_ns else 0
        for side in (0,1):
            first = onset + delays[side] + common_jitter
            if config.input_mode == 'paired_spikes':
                count = 1
            elif config.input_mode == 'binary_halfwave':
                # Binary excitation pulses while the ideal 300-Hz tone is positive.
                # The pulse generator repeats every input_packet_step_ns within
                # each positive half-cycle; no analogue magnitude enters DIANA.
                count = int(np.ceil((period/2)/config.input_packet_step_ns))
            else:
                count = config.input_packet_events
            for p in range(count):
                t = first+p*config.input_packet_step_ns
                if 0 <= t < config.measurement_end_ns:
                    times.append(t)
                    kinds.append(0 if config.input_mode == 'paired_spikes' else 1)
                    sources.append(side)
    order = np.argsort(np.array(times,dtype=np.int64),kind='stable')
    return (np.asarray(times,dtype=np.int64)[order],
            np.asarray(kinds,dtype=np.int64)[order],
            np.asarray(sources,dtype=np.int64)[order])

@njit(cache=True)
def _simulate(times,kinds,sources,bank,threshold,gain,settle,hold,latency,leak_period,
              leak_phase,leak_prob,leak_step,floor,seed,independent,arb,window0,
              window1,capacity,pulse_width,trace):
    """Next-event engine. Capture is independent of service; only one row is active.

    Same-time ordering: external capture, row valid (event integration), feedback
    capture, leak, row release, next-row selection. Event threshold crossings win
    over coincident leak. Other same-source pulse multiplicities are retained.
    """
    inf = np.int64(9_000_000_000_000_000)
    v = np.zeros(6,dtype=np.int64)
    lfsr = np.empty(6,dtype=np.int64)
    for j in range(6):
        lfsr[j] = ((seed+7919*j-1)%65535)+1 if independent else seed
    qtime = np.zeros(capacity,dtype=np.int64)
    qsrc = np.zeros(capacity,dtype=np.int64)
    head=0; qlen=0; pointer=0; active=-1
    valid_at=inf; release_at=inf
    fb_time=np.full(4,inf,dtype=np.int64)
    counts=np.zeros(6,dtype=np.int64)
    high=np.zeros(6,dtype=np.int64)
    emitted=np.zeros(6,dtype=np.int64)
    serviced=np.zeros(4,dtype=np.int64)
    arrivals=np.zeros(4,dtype=np.int64)
    # rows: count, maximum queue, summed wait, maximum wait, occupied ns, leak updates
    stats=np.zeros(6,dtype=np.int64)
    max_records = 200_000 if trace else 1
    # time, kind: 0=enqueue 1=start 2=valid 3=release 4=spike 5=leak, id, data
    records=np.zeros((max_records,4),dtype=np.int64); nr=0
    ix=0; n=len(times)
    next_leak = leak_phase % leak_period
    # Leak at t=0 is permitted and only advances its LFSR; time grid is global.
    drain_limit=window1+max(10_000_000,capacity*(settle+hold))
    while True:
        ext = times[ix] if ix<n else inf
        leak = next_leak if next_leak < window1 else inf
        t=min(ext,leak,valid_at,release_at,fb_time[0],fb_time[1],fb_time[2],fb_time[3])
        if t == inf:
            break
        if t > drain_limit:
            raise ValueError('Network did not drain within configured finite horizon')
        # Capture every external event, including simultaneous source events.
        while ix<n and times[ix]==t:
            node=sources[ix]; row=-1
            if kinds[ix]==0:
                spike=True
            else:
                v[node],spike=consume(v[node],1,0,threshold,floor,gain)
            if spike:
                ts=t if kinds[ix]==0 else t+latency
                emitted[node]+=1
                if window0<=ts<window1:
                    counts[node]+=1; high[node]+=min(pulse_width,window1-ts)
                if trace:
                    if nr>=max_records: raise ValueError('Trace full')
                    records[nr]=np.array([ts,4,node,v[node]]); nr+=1
                if kinds[ix]==0:
                    row=node
                else:
                    if fb_time[node]!=inf: raise ValueError('Input spike register overwrite')
                    fb_time[node]=ts
            if row>=0:
                if qlen==capacity: raise ValueError('Queue overflow: no event silently dropped')
                slot=(head+qlen)%capacity; qtime[slot]=t; qsrc[slot]=row; qlen+=1
                arrivals[row]+=1; stats[1]=max(stats[1],qlen)
                if trace:
                    if nr>=max_records: raise ValueError('Trace full')
                    records[nr]=np.array([t,0,row,qlen]); nr+=1
            ix+=1
        # Column values are consumed only at the valid instant.
        if t==valid_at:
            if trace:
                if nr>=max_records: raise ValueError('Trace full')
                records[nr]=np.array([t,2,active,0]); nr+=1
            for dst in range(4):
                node=dst+2
                v[node],spike=consume(v[node],bank[active,2*dst],bank[active,2*dst+1],threshold,floor,gain)
                if spike:
                    ts=t+latency
                    emitted[node]+=1
                    if window0<=ts<window1:
                        counts[node]+=1; high[node]+=min(pulse_width,window1-ts)
                    if trace:
                        if nr>=max_records: raise ValueError('Trace full')
                        records[nr]=np.array([ts,4,node,v[node]]); nr+=1
                    if node<4:
                        if fb_time[node]!=inf: raise ValueError('Feedback register overwrite')
                        fb_time[node]=ts
            valid_at=inf
        # Internal feedback traverses exactly the same queue and bank.
        for j in range(4):
            if t==fb_time[j]:
                if qlen==capacity: raise ValueError('Queue overflow: no event silently dropped')
                slot=(head+qlen)%capacity; qtime[slot]=t; qsrc[slot]=j; qlen+=1
                arrivals[j]+=1; stats[1]=max(stats[1],qlen)
                if trace:
                    if nr>=max_records: raise ValueError('Trace full')
                    records[nr]=np.array([t,0,j,qlen]); nr+=1
                fb_time[j]=inf
        if t==leak:
            for j in range(6):
                if lfsr[j]<leak_prob:
                    v[j]=decay(v[j],leak_step)
                lfsr[j]=advance_lfsr(lfsr[j])
                if trace:
                    if nr>=max_records: raise ValueError('Trace full')
                    records[nr]=np.array([t,5,j,v[j]]); nr+=1
            stats[5]+=1; next_leak+=leak_period
        if t==release_at:
            if trace:
                if nr>=max_records: raise ValueError('Trace full')
                records[nr]=np.array([t,3,active,0]); nr+=1
            release_at=inf; active=-1
        if active<0 and qlen:
            oldest=qtime[head]; best=0; best_key=100
            for j in range(qlen):
                slot=(head+j)%capacity
                if qtime[slot]!=oldest: break
                src=qsrc[slot]
                key=(src-pointer)%4 if arb==0 else (src if arb==1 else src^1)
                if key<best_key: best=j; best_key=key
            slot=(head+best)%capacity
            source=qsrc[slot]; qsrc[slot]=qsrc[head]
            wait=t-oldest
            stats[2]+=wait; stats[3]=max(stats[3],wait)
            head=(head+1)%capacity; qlen-=1; active=source; pointer=(source+1)%4
            serviced[source]+=1; stats[0]+=1
            valid_at=t+settle; release_at=valid_at+hold
            # Busy time clipped to the observation window.
            stats[4]+=max(0,min(release_at,window1)-max(t,window0))
            if trace:
                if nr>=max_records: raise ValueError('Trace full')
                records[nr]=np.array([t,1,source,wait]); nr+=1
    return counts,high,emitted,serviced,arrivals,stats,v,lfsr,records[:nr]


def simulate(config: Config, angle_deg: float=0, trace=False, events=None, bank=None):
    config.validate()
    times,kinds,sources=stimulus(config,angle_deg) if events is None else events
    if bank is None:
        bank=(BILATERAL if config.topology=='bilateral' else IPSILATERAL).copy()
        if config.disable_inhibition:
            bank[:,1::2]=0
    bank=np.asarray(bank,dtype=np.int64)
    if bank.shape!=(4,8) or not np.isin(bank,(0,1)).all():
        raise ValueError('Bank must be a 4x8 binary cell matrix')
    if len(times) and (np.diff(times)<0).any(): raise ValueError('Events must be sorted')
    raw=_simulate(times,kinds,sources,bank,config.threshold,config.synaptic_gain,config.settle_ns,config.hold_ns,
                  config.spike_latency_ns,config.leak_period_ns,config.leak_phase_ns,
                  config.leak_prob,config.leak_step,config.floor,config.seed,
                  config.independent_seeds,{'round_robin':0,'left_first':1,'right_first':2}[config.arbitration],
                  config.measurement_start_ns,config.measurement_end_ns,
                  config.queue_capacity,config.raw_pulse_width_ns,trace)
    counts,high,emitted,serviced,arrivals,stats,v,lfsr,records=raw
    assert np.array_equal(serviced,arrivals), 'Undelivered source event'
    return dict(angle_deg=float(angle_deg),itd_us=float(1e6*config.spacing_m*np.sin(np.deg2rad(angle_deg))/config.sound_speed_m_s),
                input_left=int(counts[0]),input_right=int(counts[1]),
                row_source_counts=counts[:4].tolist(),measurement_duration_s=(config.measurement_end_ns-config.measurement_start_ns)/1e9,
                left=int(counts[4]),right=int(counts[5]),balance=int(counts[5]-counts[4]),
                high_time_balance_ms=float((high[5]-high[4])/1e6),
                source_events=arrivals.tolist(),serviced_events=serviced.tolist(),
                max_pending=int(stats[1]),mean_wait_us=float(stats[2]/max(1,stats[0])/1000),
                max_wait_us=float(stats[3]/1000),utilisation=float(stats[4]/(config.measurement_end_ns-config.measurement_start_ns)),
                leak_updates=int(stats[5]),final_membrane=v.tolist(),final_lfsr=lfsr.tolist(),
                emitted=emitted.tolist(),trace=records if trace else None)


def save_config(path, config):
    Path(path).write_text(json.dumps(asdict(config),indent=2)+'\n')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--angle',type=float,default=30)
    p.add_argument('--config',type=Path)
    a=p.parse_args()
    c=Config(**json.loads(a.config.read_text())) if a.config else Config()
    r=simulate(c,a.angle); r.pop('trace')
    print(json.dumps(r,indent=2))
