import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, pickle, json
from matplotlib.colors import LinearSegmentedColormap
INK='#0b0b0b';MUT='#52514e';C=['#257de0','#f47230','#00b894','#f2a600']
plt.rcParams.update({'font.size':11,'axes.spines.top':0,'axes.spines.right':0,'axes.edgecolor':'#c3c2b7','axes.labelcolor':MUT,'xtick.color':MUT,'ytick.color':MUT,'text.color':INK,'axes.grid':True,'grid.color':'#e1e0d9','grid.linewidth':.7,'axes.titleweight':'bold','axes.titlelocation':'left','figure.facecolor':'white'})
# 1 temperature map
z=np.load('results/Tmap.npz'); g=pickle.load(open('results/geom.pkl','rb')); T=z['T']
cm=LinearSegmentedColormap.from_list('o',['#fff3e8','#f9b98a','#eb6834','#a63a10','#4d1703'])
fig,ax=plt.subplots(2,1,figsize=(13,6.6),constrained_layout=True)
for l,a in enumerate(ax):
    im=a.imshow(T[l].T,extent=(0,100,0,20),origin='lower',cmap=cm,vmin=58,vmax=100,aspect='equal'); a.grid(False)
    a.contour(np.linspace(0.05,99.95,1000),np.linspace(.05,19.95,200),np.nan_to_num(T[l].T,nan=55),levels=[65,70,75,80,85,90],colors='white',linewidths=.6)
    a.set_title(['Top copper (parts side)','Bottom copper'][l]); a.set_xlabel('mm from the connector end'); a.set_ylabel('mm')
for r,t in (('U1','Charger'),('U2','3.3 V regulator'),('D1','Diode'),('J2','Cell plug'),('J1','Panel plug'),('A1','Processor'),('A2','Radio')):
    p=[q for q in g['pads'] if q[0]==r]; x=np.mean([q[3] for q in p])-100;y=np.mean([q[4] for q in p])-100
    i=int(y*10);j=int(x*10); v=np.nanmean([np.nanmean(T[0][max(0,int((q[4]-100)*10)-1):int((q[4]-100)*10)+2,max(0,int((q[3]-100)*10)-1):int((q[3]-100)*10)+2]) for q in p if r!='U1' or q[1]=='11'])
    ax[0].plot(y,x,'o',ms=4,mfc='white',mec=INK); ax[0].annotate('%s %.0f °C'%(t,v),(y,x),xytext={'U1':(8,12),'U2':(6,-18),'D1':(8,-16),'J1':(-60,9)}.get(r,(6,5)),textcoords='offset points',fontsize=10,fontweight='bold',bbox=dict(fc='white',ec='none',alpha=.8,pad=1.2))
cb=fig.colorbar(im,ax=ax,shrink=.8); cb.set_label('°C'); cb.outline.set_visible(False)
fig.suptitle('Hottest case where the cell still charges: 50 °C in the tube, full sun, cell at 3.7 V. Charger holds itself at 100 °C by cutting charge from 200 to %.0f mA'%(z['I']*1e3),fontsize=12.5,x=.01,ha='left'); fig.savefig('results/board-temperature.png',dpi=130); plt.close()
# 2 burst
W=pickle.load(open('results/tran.pkl','rb')); R=json.load(open('results/tran.json'))
fig,ax=plt.subplots(1,2,figsize=(13,5),constrained_layout=True)
bl=['#0d366b','#1c5cab','#3987e5','#86b6ef']
for V,c in zip((3.6,3.4,3.2,3.0),bl):
    t,d=W[('cold -5C',V)]; ax[0].plot(t*1e3,d[:,0],color=c,lw=2)
    if V!=3.0: ax[0].text(2.44,d[(t>1.5e-3)&(t<2.4e-3),0].mean()+(.05 if V==3.6 else -.075 if V==3.4 else .02),'cell %.2f V'%V,ha='right',fontsize=10)
ax[0].text(1.0,1.66,'cell 3.00 V: charger cuts the cell off',fontsize=10); ax[0].set(xlabel='ms (transmit from 0.5 to 2.5 ms)',ylabel='V at the radio supply pin',title='Transmit burst, cell at −5 °C',ylim=(1.5,3.45),xlim=(0,3.2))
Vs=np.array(sorted({r['cell'] for r in R}))
for nm,c in (('warm',C[1]),('cold -5C',C[0])):
    q=[r for r in R if r['case']==nm and not r['dropped']]; q.sort(key=lambda r:r['cell']); ax[1].plot([r['cell'] for r in q],[r['rad_ss'] for r in q],'-o',color=c,lw=2,ms=7,mec='white',label={'warm':'warm cell','cold -5C':'cell at −5 °C'}[nm])
ax[1].axhline(2.2,color=MUT,lw=1.2,ls='--'); ax[1].text(4.05,2.215,'radio needs 2.2 V for full 22 dBm',ha='right',va='bottom',color=MUT)
ax[1].axvspan(2.95,3.05,color='#e1e0d9',alpha=.7,lw=0); ax[1].text(3.07,2.42,'charger cuts off\nduring a burst\nbelow about 3.05 V',color=MUT,va='bottom')
ax[1].set(xlim=(2.95,4.1),ylim=(2.1,3.4),xlabel='cell voltage at rest, V',ylabel='V at the radio while transmitting',title='Radio supply while transmitting'); ax[1].legend(frameon=False,loc='center right')
fig.savefig('results/transmit-burst.png',dpi=130); plt.close()
# 3 PDN
p=np.load('results/pdn.npz'); fig,a=plt.subplots(figsize=(10,5),constrained_layout=True)
a.loglog(p['f'],p['radio'],color=C[0],lw=2,label='radio pin, board only'); a.loglog(p['f'],p['mcu'],color=C[1],lw=2,label='processor pin, board only'); a.loglog(p['f'],p['radio_mod'],color=C[0],lw=1.6,ls='--',label='radio pin with assumed 0.5 µF + 0.1 µF inside the module')
a.axhline(.86,color=MUT,lw=1.2,ls=':'); a.text(1.1e3,.95,'100 mV ripple from a 115 mA step',color=MUT,va='bottom')
a.set(xlabel='Hz',ylabel='ohm',title='Impedance of the 3.3 V supply',ylim=(5e-3,50),xlim=(1e3,1e9)); a.legend(frameon=False,loc='upper left',bbox_to_anchor=(0,.9)); fig.savefig('results/supply-impedance.png',dpi=130); plt.close()
# 4 resistance budget
D=json.load(open('results/dc.json')); g2=lambda s:[v['mohm'] for k,v in D.items() if k.startswith(s)][0]
it=[('Fuse, 2 A (datasheet)',132),('Charger battery switch',115),('Wires and plug, 15 cm',60),('Cell, warm',35),('Protector',54),('All copper: cell to regulator',g2('CELL_P')+g2('BAT')+g2('SYS')+g2('CELL_N')+g2('GND  radio')),('Copper: regulator to radio',g2('3V3  LDO -> radio pin'))]
it.sort(key=lambda x:x[1]); fig,a=plt.subplots(figsize=(10,4.2),constrained_layout=True)
b=a.barh([i[0] for i in it],[i[1] for i in it],color=[C[0]]*(len(it)-1)+[C[1]],height=.6); a.grid(axis='y',visible=False)
for i,(n,v) in enumerate(it): a.text(v+6,i,'%.0f mΩ  (%.0f mV)'%(v,v*.128),va='center')
a.set(xlabel='mΩ (brackets: drop at 128 mA while transmitting)',title='Where the voltage goes between the cell and the radio',xlim=(0,180)); a.tick_params(axis='y',length=0,labelcolor=INK); fig.savefig('results/resistance.png',dpi=130)
