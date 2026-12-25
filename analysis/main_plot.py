#!/usr/bin/env python3
"""Render narrow main-study LCP figures from audited summary cells."""
import csv
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'tmp/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
rows=list(csv.DictReader((ROOT/'data/main/derived/main-summary.csv').open()))
lookup={(r['framework'],r['mode'],r['workload'],r['network'],int(r['cpu_target'])):r for r in rows}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':7,'axes.titlesize':8,'xtick.labelsize':6.5,'ytick.labelsize':7,'legend.fontsize':6.8})
out=ROOT/'figures';out.mkdir(exist_ok=True)
for network, ceiling in [('fast',550),('slow',2300)]:
 fig,axes=plt.subplots(3,1,figsize=(2.65,4.55),sharex=True)
 for ax,workload in zip(axes,['content','catalogue','interactive']):
  for fw,color,offset in [('next','#1c4b70',-0.06),('nuxt','#c05a27',0.06)]:
   for cpu,marker,line in [(1,'o','-'),(6,'s','--')]:
    cells=[lookup[(fw,mode,workload,network,cpu)] for mode in ['csr','ssr','ssg','isr']]
    values=[float(c['lcp_median_ms']) for c in cells]
    lo=[v-float(c['lcp_min_ms']) for v,c in zip(values,cells)]
    hi=[float(c['lcp_max_ms'])-v for v,c in zip(values,cells)]
    ax.errorbar([i+offset for i in range(4)],values,yerr=[lo,hi],color=color,marker=marker,linestyle=line,linewidth=.9,markersize=2.7,capsize=1.1,label=f'{fw.title()} {cpu}× target')
  ax.set_title(workload.title(),loc='left',pad=2);ax.set_xlim(-.25,3.25);ax.set_ylim(0,ceiling);ax.grid(axis='y',color='#d8dfe4',linewidth=.4)
 axes[-1].set_xticks(range(4),['CSR','SSR','SSG','Warm\nISR/SWR'])
 fig.supylabel('LCP (ms)',x=.01,fontsize=7)
 handles,labels=axes[0].get_legend_handles_labels()
 fig.subplots_adjust(left=.19,right=.93,top=.9,bottom=.22,hspace=.32)
 fig.legend(handles,labels,loc='lower center',bbox_to_anchor=(.5,.015),ncol=2,frameon=False)
 fig.suptitle(f'{network.title()} network · n=5 per point',y=.99,fontsize=8.5)
 fig.savefig(out/f'main-lcp-{network}-column.png',dpi=350)
 plt.close(fig)
 print(out/f'main-lcp-{network}-column.png')
