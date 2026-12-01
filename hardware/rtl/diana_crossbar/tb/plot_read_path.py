#!/usr/bin/env python3
"""Plot actual RTL commands beside native-array SPICE responses (no HTML)."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT/'build/verification/read_path'
trace = np.genfromtxt(OUT/'array_trace.csv', delimiter=',', names=True)
path = OUT/'spice/rtl_read_programmed_tt_26p85_step20.csv'
header = path.open().readline().split()
keys = ['time', 'v(WL)', 'v(XDUT.BIAS)', 'v(XDUT.BL1)', 'v(XDUT.REF)', 'v(SENSE1)']
x = np.loadtxt(path, skiprows=1, usecols=[0]+[header.index(k) for k in keys[1:]])
t = x[:, 0]*1e6
control_time = trace['time_ns']*.001
consumes = control_time[trace['column_valid']==1][:2]
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
fig, axes = plt.subplots(5, 1, figsize=(11, 9), sharex=True, layout='constrained')
fig.suptitle('READ_ROW: actual VHDL controls and SKY130 array response\n'
             'Shared bias held at 0.5 V; 4 us row selection / 2 us all-rows-off break', fontsize=14)
axes[0].step(control_time, np.where(trace['row_select']!=0, trace['row_address'], -1), where='post', color='#334155')
axes[0].set(yticks=[-1,0,1], yticklabels=['off','row 0','row 1'], ylabel='Routing', ylim=(-1.3,1.3))
axes[1].plot(t,x[:,1],label='WL read command',color='#94a3b8')
axes[1].plot(t,x[:,2],label='Filtered BIAS',color='#2563eb')
axes[1].set(ylabel='Bias (V)',ylim=(-.02,.55));axes[1].legend(loc='upper right',ncol=2)
axes[2].plot(t,x[:,3]*1000,label='BL1',color='#7c3aed')
axes[2].plot(t,x[:,4]*1000,label='REF',color='#d97706')
axes[2].set(ylabel='Input (mV)',ylim=(-5,1.08*x[t<16.05,3].max()*1000));axes[2].legend(loc='upper right',ncol=2)
axes[3].plot(t,x[:,5],color='#0891b2')
axes[3].axhline(.33,color='#cbd5e1',ls=':');axes[3].axhline(2.97,color='#cbd5e1',ls=':')
axes[3].set(ylabel='Raw SENSE1 (V)',ylim=(-.1,3.5))
axes[4].vlines(consumes,0,1,color='#16a34a',lw=2)
axes[4].scatter(consumes,np.ones(2),color='#16a34a',s=30)
axes[4].set(ylabel='column_valid',xlabel='Time from simulation start (us)',yticks=[0,1],ylim=(-.1,1.3))
for ax in axes:
    ax.set_xlim(0,16.045);ax.grid(alpha=.18)
    ax.axvspan(0,4.015,color='#94a3b8',alpha=.08)
    for q in consumes:ax.axvline(q,color='#16a34a',alpha=.35,ls='--')
axes[0].text(.2,.85,'startup (once)',fontsize=9,color='#64748b')
for q,label in zip(consumes,['consume row 0\nBL1 = HRS','consume row 1\nBL1 = LRS']):
    axes[4].annotate(label,(q,1),xytext=(7,0),textcoords='offset points',va='center',fontsize=9)
fig.savefig(OUT/'read_timing.png',dpi=160)
fig.savefig(OUT/'read_timing.svg')
print(OUT/'read_timing.png')
