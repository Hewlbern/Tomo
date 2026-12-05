import re,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
g=open(sys.argv[1]).read().splitlines(); want=[0.2,1.16,1.48]; segs={w:[] for w in want}
z=0;feat=None;x=y=0
for l in g:
    if l.startswith('; Z_HEIGHT:'): z=round(float(l.split(':')[1]),2)
    if l.startswith('; FEATURE:'): feat=l[10:].strip()
    if l.startswith('G1'):
        mx=re.search(r' X([-\d.]+)',l); my=re.search(r' Y([-\d.]+)',l)
        nx=float(mx.group(1)) if mx else x; ny=float(my.group(1)) if my else y
        if ' E' in l and z in segs and feat not in('Brim','Support','Support interface','Skirt'): segs[z].append((x,y,nx,ny,feat))
        x,y=nx,ny
col={'Outer wall':'#1a7f37','Inner wall':'#2b6cb0','Overhang wall':'#d62728','Bridge':'#e67e22'}
fig,axs=plt.subplots(1,3,figsize=(21,7))
for A,w in zip(axs,want):
    for x0,y0,x1,y1,f in segs[w]: A.plot([x0,x1],[y0,y1],lw=0.5,c=col.get(f,'#888'))
    A.set_aspect('equal'); A.set_title(f'z={w} mm', fontsize=10)
from matplotlib.lines import Line2D
axs[0].legend([Line2D([],[],c=c) for c in col.values()]+[Line2D([],[],c='#888')],list(col)+['infill/gap'],fontsize=8,loc='lower left')
fig.suptitle(sys.argv[3],fontsize=11); fig.tight_layout(); fig.savefig(sys.argv[2],dpi=100)
