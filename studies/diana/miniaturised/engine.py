"""Bit-bounded 6-bit membrane / 8-bit LFSR version of the final event engine.

Python has no native int6 type: membrane writes explicitly encode signed six
bits in int8 containers. Every write is checked before narrowing, so wrapping
cannot silently hide an overflow. The event intermediate has one guard bit.
The controller, queue, timing, source capture and observation are unchanged.
"""
import numpy as np
from numba import njit
from studies.diana.lfsr_width.engine_8bit import advance_lfsr

@njit(cache=True)
def signed6(value):
    if value < -32 or value > 31:
        raise ValueError('Six-bit membrane overflow before storage')
    packed = value & 63
    return np.int8(packed-64 if packed >= 32 else packed)

@njit(cache=True)
def consume(v, exc, inh, threshold, floor, gain=1):
    if not (1 <= gain <= threshold <= 31 and -32 <= floor <= 0):
        raise ValueError('Parameters exceed six-bit RTL range')
    if not ((exc == 0 or exc == 1) and (inh == 0 or inh == 1)):
        raise ValueError('Excitation and inhibition are single bits')
    value = int(v) + gain * (exc-inh)
    if value < -64 or value > 63:
        raise ValueError('Seven-bit intermediate overflow')
    fired = value >= threshold
    if fired:
        value -= threshold
    elif value < floor:
        value = floor
    return signed6(value), fired

@njit(cache=True)
def decay(v, step):
    if not 1 <= step <= 31:
        raise ValueError('Leak step exceeds six-bit RTL range')
    value = int(v)
    if value > step:
        value -= step
    elif value < -step:
        value += step
    else:
        value = 0
    return signed6(value)

@njit(cache=True)
def _simulate(times,kinds,sources,bank,thresholds,gain,settle,hold,latency,leak_period,
              leak_phase,leak_prob,leak_step,floor,seed,independent,arb,window0,
              window1,capacity,pulse_width,trace,max_row_events,row_nodes=None,dest_nodes=None):
    """Next-event engine. Capture is independent of service; only one row is active.

    Same-time ordering: external capture, row valid (event integration), feedback
    capture, leak, row release, next-row selection. Event threshold crossings win
    over coincident leak. Other same-source pulse multiplicities are retained.
    Optional maps connect physical rows/column pairs to logical neurone IDs.
    LFSR states follow logical neurones; round-robin arbitration follows rows.
    """
    inf = np.int64(9_000_000_000_000_000)
    nsource=bank.shape[0]
    ndest=bank.shape[1]//2
    nnode=ndest+2
    row_to_node=np.arange(nsource,dtype=np.int64)
    if row_nodes is not None:
        row_to_node=row_nodes
    dest_to_node=np.arange(2,nnode,dtype=np.int64)
    if dest_nodes is not None:
        dest_to_node=dest_nodes
    node_to_row=np.full(nnode,-1,dtype=np.int64)
    for row in range(nsource):
        node_to_row[row_to_node[row]]=row
    v = np.zeros(nnode,dtype=np.int8)
    lfsr = np.empty(nnode,dtype=np.uint8)
    for j in range(nnode):
        lfsr[j] = ((seed+7919*j-1)%255)+1 if independent else seed
    qtime = np.zeros(capacity,dtype=np.int64)
    qsrc = np.zeros(capacity,dtype=np.int64)
    head=0; qlen=0; pointer=0; active=-1
    valid_at=inf; release_at=inf
    fb_time=np.full(nsource,inf,dtype=np.int64)
    counts=np.zeros(nnode,dtype=np.int64)
    high=np.zeros(nnode,dtype=np.int64)
    emitted=np.zeros(nnode,dtype=np.int64)
    serviced=np.zeros(nsource,dtype=np.int64)
    arrivals=np.zeros(nsource,dtype=np.int64)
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
        leak = next_leak if (next_leak < window1 or active>=0 or qlen>0 or np.min(fb_time)<inf) else inf
        t=min(ext,leak,valid_at,release_at,np.min(fb_time))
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
                v[node],spike=consume(v[node],1,0,thresholds[node],floor,gain)
            if spike:
                ts=t if kinds[ix]==0 else t+latency
                emitted[node]+=1
                if window0<=ts<window1:
                    counts[node]+=1; high[node]+=min(pulse_width,window1-ts)
                if trace:
                    if nr>=max_records: raise ValueError('Trace full')
                    records[nr]=np.array([ts,4,node,v[node]]); nr+=1
                if kinds[ix]==0:
                    row=node_to_row[node]
                else:
                    feedback_row=node_to_row[node]
                    if fb_time[feedback_row]!=inf: raise ValueError('Input spike register overwrite')
                    fb_time[feedback_row]=ts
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
            for dst in range(ndest):
                node=dest_to_node[dst]
                v[node],spike=consume(v[node],bank[active,2*dst],bank[active,2*dst+1],thresholds[node],floor,gain)
                if spike:
                    ts=t+latency
                    emitted[node]+=1
                    if window0<=ts<window1:
                        counts[node]+=1; high[node]+=min(pulse_width,window1-ts)
                    if trace:
                        if nr>=max_records: raise ValueError('Trace full')
                        records[nr]=np.array([ts,4,node,v[node]]); nr+=1
                    feedback_row=node_to_row[node]
                    if feedback_row>=0:
                        if fb_time[feedback_row]!=inf: raise ValueError('Feedback register overwrite')
                        fb_time[feedback_row]=ts
            valid_at=inf
        # Internal feedback traverses exactly the same queue and bank.
        for j in range(nsource):
            if t==fb_time[j]:
                if qlen==capacity: raise ValueError('Queue overflow: no event silently dropped')
                slot=(head+qlen)%capacity; qtime[slot]=t; qsrc[slot]=j; qlen+=1
                arrivals[j]+=1; stats[1]=max(stats[1],qlen)
                if trace:
                    if nr>=max_records: raise ValueError('Trace full')
                    records[nr]=np.array([t,0,j,qlen]); nr+=1
                fb_time[j]=inf
        if t==leak:
            for j in range(nnode):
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
                key=(src-pointer)%nsource if arb==0 else (src if arb==1 else src^1)
                if key<best_key: best=j; best_key=key
            slot=(head+best)%capacity
            source=qsrc[slot]; qsrc[slot]=qsrc[head]
            wait=t-oldest
            stats[2]+=wait; stats[3]=max(stats[3],wait)
            head=(head+1)%capacity; qlen-=1; active=source; pointer=(source+1)%nsource
            serviced[source]+=1; stats[0]+=1
            if stats[0]>max_row_events: raise ValueError('Row-event budget exceeded; possible self-sustaining recurrence')
            valid_at=t+settle; release_at=valid_at+hold
            # Busy time clipped to the observation window.
            stats[4]+=max(0,min(release_at,window1)-max(t,window0))
            if trace:
                if nr>=max_records: raise ValueError('Trace full')
                records[nr]=np.array([t,1,source,wait]); nr+=1
    return counts,high,emitted,serviced,arrivals,stats,v,lfsr,records[:nr]

