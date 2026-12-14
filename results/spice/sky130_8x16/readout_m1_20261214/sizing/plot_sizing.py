from pathlib import Path
import json,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/edf-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
D=Path(__file__).resolve().parent
r=json.loads((D/'isolated_tt/results.json').read_text())['cases']
a=[q for q in r if q['load_fF']==50 and q['input']=='18m'];a.sort(key=lambda q:q['m'])
fig,ax=plt.subplots(1,3,figsize=(11,3.8))
xx=np.arange(len(a));labels=[str(q['m']) for q in a];colors=['#16806a']+['#98a6ac']*3+['#b95d38']
ax[0].bar(xx,[q['comparator_plus_receiver_uW'] for q in a],color=colors);ax[0].set_ylabel('Comparator + receiver power (µW)');ax[0].set_title('Power per comparator',fontsize=10)
ax[1].plot(xx,[q['rise_ns'] for q in a],'o-',label='Rising',color='#16638a');ax[1].plot(xx,[q['fall_ns'] for q in a],'s-',label='Falling',color='#b95d38');ax[1].set_ylabel('Time to valid output (ns)');ax[1].set_title('Time to valid output',fontsize=10);ax[1].legend(frameon=False)
for i in [0,1]:ax[i].set_xticks(xx,labels);ax[i].set_xlabel('M6/M7 multiplicity');ax[i].spines[['top','right']].set_visible(False)
for m,color in [(10,'#b95d38'),(1,'#16806a')]:
 q=json.loads((D/f'array_tt_m{m}_c50/results.json').read_text());ax[2].bar(str(m),q['comparator_bank_plus_receivers_mW'],color=color)
ax[2].set_ylabel('16 comparators + receivers (mW)');ax[2].set_xlabel('M6/M7 multiplicity');ax[2].set_title('Complete array: 256/256 pass',fontsize=10);ax[2].spines[['top','right']].set_visible(False)
fig.subplots_adjust(left=.075,right=.99,top=.81,bottom=.22,wspace=.55)
fig.suptitle('Native SKY130 simulations: 1.8 V, TT/26.85 °C, inverter receiver + 50 fF per output',fontsize=10,y=.98)
fig.savefig(D/'sizing_comparison.png',dpi=180,bbox_inches='tight');fig.savefig(D/'sizing_comparison.pdf',bbox_inches='tight')
