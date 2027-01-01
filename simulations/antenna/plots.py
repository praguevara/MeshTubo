"""Draws the figures from results/."""
import json,os,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
o=json.load(open('results/sweep.json'));J=lambda n:json.load(open(f'results/{n}.json')) if os.path.exists(f'results/{n}.json') else None
B,O,A,V='#257de0','#f47230','#00b894','#6a4ce2';T='#191919';S='#666666'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'axes.edgecolor':'#cccccc','axes.labelcolor':S,'xtick.color':S,'ytick.color':S,'text.color':T,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#ececec','axes.axisbelow':True,'figure.dpi':130})
tot=lambda r:r['real']
# 1 position / type
f,a=plt.subplots(figsize=(8,4.8))
for k,d,c,l in(('sleeve_d','d',B,'Sleeve dipole'),('whip_d','dw',O,'Stripped coax, no sleeve')):
    a.plot(o[d],[r['tot'] for r in o[k]],color=c,lw=2,label=l)
for n,x,c in(('sleeve-top',140,B),('sleeve-20mm',20,B),('stripped-130mm',130,O),('stripped-30mm',30,O),('stripped-top',222,O)):
    r=J(n)
    if r: a.plot(x,tot(r),'o',ms=9,color=c,mec='w',mew=2,zorder=5)
a.plot([],[],'o',ms=8,color=S,label='Same case in openEMS')
a.set_xlabel('Gap between board and lowest part of the antenna (mm)');a.set_ylabel('Average gain at the horizon, with mismatch (dBi)')
a.set_title('Put a sleeve dipole at the top of the pipe',loc='left',fontweight='bold');a.legend(frameon=False,loc='lower left');a.set_ylim(-11,5);a.set_xlim(0,235)
f.tight_layout();f.savefig('results/antenna-position.png');plt.close(f)
# 2 post height
f,a=plt.subplots(figsize=(8,4.8));q=o['post'];p=sorted(map(int,q['16']))
a.axvspan(336,497,color='#f3f3f3',zorder=0);a.text(416,5.0,'antenna height',ha='center',color=S)
for k,c in(('16',B),('30',O),('60',A)): a.plot(p,[q[k][str(v)]['worst'] for v in p],color=c,lw=2,label=f'{k} mm from pipe to post')
a.set_xlabel('Top of the metal post above the bottom of the pipe (mm)');a.set_ylabel('Gain toward the worst direction (dBi)')
a.set_title('Keep the post top below 300 mm',loc='left',fontweight='bold');a.legend(frameon=False,loc='lower left');a.set_ylim(-9,6)
f.tight_layout();f.savefig('results/post-height.png');plt.close(f)
# 3 horizon, with the panel fitted
H=json.load(open('results/posts.json'));f=plt.figure(figsize=(5.1,6.05));a=f.add_axes([.12,.17,.76,.76],projection='polar');ph=np.radians(np.arange(0,361,5))
for k,c,l in(('post 40 mm, ends at 240',B,'Tied to a post that ends below the antenna'),('tall mast, on standoffs',O,'On standoffs beside a tall mast')): h=H[k]['horizon'];a.plot(ph,np.r_[h,h[0]],color=c,lw=2,label=l)
a.set_rlim(-10,8);a.set_rticks([-10,-5,0,5]);a.set_rlabel_position(20);a.set_thetagrids([0,90,180,270],['','Panel side','','Post side'])
f.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,.0));f.savefig('results/horizon.png',dpi=150);plt.close(f)
# 4 bluetooth
n=[('bluetooth-test-board','Module at the edge of a larger test board'),('bluetooth-board','This board, as drawn'),('bluetooth-long-keepout','This board, keep-out 37 mm instead of 20 mm'),('bluetooth-node','This board in the pipe with the cell'),('bluetooth-coax-near','Same, 868 coax pressed near the antenna'),('bluetooth-copper-under','Copper under the antenna')]
r=[J(k) for k,_ in n];e=[-10*np.log10(v['eff']['2.44']) for v in r];m=[-v['mis'] for v in r];y=np.arange(len(n))[::-1]
f,a=plt.subplots(figsize=(8.6,4.2));a.barh(y,e,.55,color=B,label='Lost as heat',edgecolor='w',lw=1.5);a.barh(y,m,.55,left=e,color=O,label='Lost to detuning',edgecolor='w',lw=1.5)
for yy,u,v in zip(y,e,m): a.text(u+v+.4,yy,f'{u+v:.1f} dB',ha='left',va='center')
a.set_yticks(y,[v for _,v in n]);a.tick_params(axis='y',colors=T,length=0);a.set_xlim(0,33);a.grid(axis='y',visible=False);a.set_xlabel('Bluetooth loss at 2.44 GHz (dB)')
a.set_title('Bluetooth: the keep-out does its job',loc='left',fontweight='bold');a.legend(frameon=False,loc='upper right')
f.tight_layout();f.savefig('results/bluetooth.png');plt.close(f)
