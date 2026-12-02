"""Band-limited Gaussian acoustic scenes -> binary positive-excursion pulses.

Clean ears share one source, shifted by the physical ITD. Noise/echo are mixed
as waveforms before encoding. No Poisson surrogate or independent target ears.
"""
from __future__ import annotations
import numpy as np
from optimise_activity import FIXED,run_one

FS=192000
NFFT=65536
STEP_NS=12500
START_NS=1_000_000
END_NS=250_000_000
CASES=[
    ('low_white','White noise, 220-440 Hz'),
    ('full_white','White noise, 220-880 Hz'),
    ('high_white','White noise, 440-880 Hz'),
    ('full_pink','Pink noise, 220-880 Hz'),
    ('snr20','Low-band target + 20 dB background'),
    ('snr10','Low-band target + 10 dB background'),
    ('snr0','Low-band target + 0 dB background'),
    ('echo','Low-band target + opposite-side echo'),
]


def waveform(seed,low,high,pink=False):
    rng=np.random.default_rng(seed)
    f=np.fft.rfftfreq(NFFT,1/FS)
    z=rng.normal(size=len(f))+1j*rng.normal(size=len(f))
    keep=(f>=low)&(f<=high);z[~keep]=0
    if pink:z[keep]/=np.sqrt(f[keep])
    y=np.fft.irfft(z,n=NFFT)
    return y/np.sqrt(np.mean(y*y))


def prepare(seed,case):
    if case=='high_white':low,high,pink=440,880,False
    elif case in ('full_white','full_pink'):low,high,pink=220,880,case=='full_pink'
    else:low,high,pink=220,440,False
    source=waveform(seed,low,high,pink)
    result={'source':source,'times':np.arange(NFFT)/FS,
            'pulses':positive_times(source)}
    if case.startswith('snr'):
        result['background_left']=waveform(seed^0x6D13A9,220,880)
        result['background_right']=waveform(seed^0x31C8F7,220,880)
    return result


def positive_times(y,fs=FS,step_ns=STEP_NS,start_ns=START_NS,end_ns=END_NS):
    """Restart the 8x binary pulse generator at each interpolated rising zero.

    This generalises the existing half-wave tone encoder to arbitrary signals.
    All accepted pulses are single Exc bits. Amplitude is not encoded.
    """
    y=np.asarray(y,dtype=float);positive=y>0
    ix=np.flatnonzero(positive[1:]!=positive[:-1])
    crossings=(ix-y[ix]/(y[ix+1]-y[ix]))/fs*1e9
    rising=crossings[positive[ix+1]];falling=crossings[~positive[ix+1]]
    starts=np.r_[0.,rising] if positive[0] else rising
    ends=np.r_[falling,(len(y)-1)/fs*1e9] if positive[-1] else falling
    count=np.ceil(np.maximum(0,ends-starts)/step_ns).astype(np.int64)
    total=int(count.sum())
    if not total:return np.empty(0,dtype=np.int64)
    offset=np.arange(total)-np.repeat(np.cumsum(count)-count,count)
    result=np.rint(start_ns+np.repeat(starts,count)+offset*step_ns).astype(np.int64)
    return result[(result>=0)&(result<end_ns)]


def shifted(y,times,delay_ns):
    return np.interp(times-delay_ns/1e9,times,y,left=0,right=0)


def events(prepared,case,angle):
    tau=round(.225/343*1e9*np.sin(np.deg2rad(angle)))
    delays=(max(tau,0),max(-tau,0))
    if case in ('low_white','full_white','high_white','full_pink'):
        # Exact time translation of one encoded source, without sample-grid ITD rounding.
        left=prepared['pulses']+delays[0];right=prepared['pulses']+delays[1]
        left=left[left<END_NS];right=right[right<END_NS]
    else:
        y=prepared['source'];t=prepared['times']
        ears=[shifted(y,t,d) for d in delays]
        if case.startswith('snr'):
            amplitude=10**(-int(case[3:])/20)
            ears[0]+=amplitude*prepared['background_left']
            ears[1]+=amplitude*prepared['background_right']
        elif case=='echo':
            # One 3-ms, amplitude-0.35 reflection arriving from the opposite angle.
            for ear,d in enumerate((3_000_000+delays[1],3_000_000+delays[0])):
                ears[ear]+=.35*shifted(y,t,d)
        else:raise ValueError('Unknown scene')
        left,right=[positive_times(ear) for ear in ears]
    times=np.r_[left,right]
    sources=np.r_[np.zeros(len(left),dtype=np.int64),np.ones(len(right),dtype=np.int64)]
    order=np.argsort(times,kind='stable')
    return times[order],np.ones(len(times),dtype=np.int64),sources[order]


def measure_noise(p,bank,angles,schedule,cases,cache=None,row_nodes=None,dest_nodes=None):
    counts=np.zeros((len(cases),len(schedule['seeds']),len(angles),10),dtype=np.int64)
    pending=0;wait=busy=0.;sources=0
    for c,case in enumerate(cases):
        for i,seed in enumerate(schedule['seeds']):
            token=('wave',case,i)
            if cache is not None and token in cache:prepared=cache[token]
            else:
                prepared=prepare(schedule['wave_seeds'][i],case)
                if cache is not None:cache[token]=prepared
            for j,angle in enumerate(angles):
                token=('events',case,i,float(angle))
                if cache is not None and token in cache:stimulus=cache[token]
                else:
                    stimulus=events(prepared,case,angle)
                    if cache is not None and sum(k[0]=='events' for k in cache)<192:cache[token]=stimulus
                raw=run_one(p,bank,stimulus,seed,schedule['leak_fractions'][i],
                            row_nodes=row_nodes,dest_nodes=dest_nodes)
                counts[c,i,j]=raw[0];stats=raw[5]
                pending=max(pending,int(stats[1]));wait=max(wait,float(stats[3]/1000))
                busy+=stats[4]/200_000_000;sources+=int(raw[4].sum())
    return counts,dict(max_pending=pending,max_wait_us=wait,
        mean_busy=float(busy/(len(cases)*len(schedule['seeds'])*len(angles))),
        source_events=sources,all_serviced=True)
