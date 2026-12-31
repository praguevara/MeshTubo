/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "bq.h"
static uint8_t reg[13];
static int64_t ms;
static int pos,inject,kind,fired,unsafe,proof,glitch,writes;
static bool arm,alert,weak,blocked;
static struct bq_state s;
static struct t20_policy p;
static void reset(void) {
	const uint8_t vals[] = {1,0,0,0x46,5,0x24,0x56,0x84,0x4d,0x11,0x42,0,0x41};
	memcpy(reg,vals,13);
}
static bool enabled(void) {
	return arm && (reg[0]&1) && (reg[3]&128) && !(reg[10]&0x10) && !(reg[4]&128);
}
static void endpoint(void) {
	if (++pos==inject) {
		fired++;
		switch(kind) {
		case 0:reset();break;
		case 1:reg[0]=0;alert=true;break;
		case 2:reg[1]=8;alert=true;break;
		case 3:reg[1]=16;alert=true;break;
		case 4:alert=true;break;
		case 5:reg[1]|=4;alert=true;break;
		}
	}
	if (enabled() && (!(reg[3]==168 || reg[3]==178 || reg[3]==198) ||
		reg[4]!=BQ_RUN || memcmp(reg+5,bq_config,7))) unsafe++;
}
static int read8(uint8_t r,uint8_t *v) {
	assert(r<13);endpoint();*v=reg[r];
	if (r==1) reg[r]&=~7; /* RC indication model */
	if (r==2) reg[r]=0;
	endpoint();return 0;
}
static int write8(uint8_t r,uint8_t v) {
	assert(r>=3 && r<12 && !arm);
	endpoint();reg[r]=v;writes++;endpoint();return 0;
}
static int gate(bool enable) {
	endpoint();
	if (enable && alert) {arm=false;endpoint();return 1;}
	arm=enable;
	endpoint();return 0;
}
static int64_t now(void) {return ms;}
static int event(void) {int out=alert;alert=false;return out;}
static int probe(void) {
	assert(!arm && (fired || (reg[4]==0x85 && reg[10]==0x44)));
	proof++;endpoint();ms+=glitch?2000:1000;
	if (blocked) reg[10]=0x40;
	endpoint();return weak ? -1 : 0;
}
static const struct bq_io io={gate,read8,write8,now,event,probe};
static void init(int warm) {
	reset();reg[1]=warm;
	memset(&p,0,sizeof p);memset(&s,0,sizeof s);
	inject=-1;arm=alert=weak=blocked=false;
	writes=proof=glitch=unsafe=fired=pos=ms=0;
	bq_boot(&io,&s);
	assert(!s.fault && s.off_verified && !arm);
}
static void tick(int64_t t,int mv,bool emulator) {
	ms=t;
	bq_sample(&io,&s,&p,t,mv,emulator);
	assert(!unsafe);
	if (!emulator || s.fault) assert(!arm);
}
static void dwell(int64_t start) {
	for (int j=0;j<=12;j++) {
		tick(start+5000*j,3750,true);
		if (s.fault || enabled()!=(j==12)) fprintf(stderr,"trial mode=%d j=%d since=%ld last=%ld fault=%d pos=%d\n",kind,j,s.since,s.last,s.fault,pos);
		assert(!s.fault && enabled()==(j==12));
	}
}
static int trial(int scenario,int where,int mode) {
	init(0);
	if (scenario) {
		for(int j=0;j<12;j++) tick(j*5000,3750,true);
		if(scenario!=1) tick(60000,3750,true);
	}
	if (scenario==4) {
		/* Synthetic mature ring to force 4.00 -> 4.20 transition. */
		p.count=T20_SLOTS;p.last=10080;p.low=3500;
		p.m[0]=3500;p.index=1;s.last=604800000;
	}
	int64_t t = scenario==4?604805000:scenario==1?60000:scenario?65000:0;
	pos=0;inject=where;kind=mode;
	endpoint();
	if (!scenario) {s=(struct bq_state){0};reset();bq_boot(&io,&s);}
	tick(t,scenario==3 ? 4000 : 3750,true);endpoint();
	int n=pos;
	if (where>0) assert(fired==1);
	inject=-1;
	if (mode>=1) {
		tick(t+5000,3750,true);
		assert(!enabled());
		if(mode==5) {
			assert(s.fault && (s.trips&(1u<<BQ_TIMER)));
			reg[1]=0;tick(t+10000,3750,true);assert(!enabled());
		} else {
			assert(!s.fault);reg[0]=1;reg[1]=0;
			if (s.counting) {for(int j=1;j<=12;j++){tick(t+5000+5000*j,3750,true);assert(enabled()==(j==12));}}
			else dwell(t+10000);
		}
	} else {
		tick(t+5000,3750,true);
		if (scenario==3) assert(!enabled());
	}
	return n;
}
int main(void) {
	assert(bq_config[2]==0x98 && bq_config[6]==0xea);
	assert(BQ_STOP==0x85 && 40+10*(BQ_RUN-31)==T20_CHARGE_MA && (bq_config[0]&0x30)==0x20);
	printf("PASS STOP 0x85, RUN 0x%02x (%d mA), nominal 10%% taper, 12 h + 2XTMR, TS automatic.\n", BQ_RUN,T20_CHARGE_MA);
	/* Mask model, TI Tables 6-16 and 6-22. Inject the indicated status
	 * and derive pulses from the mask read back after initialization. */
	init(0);dwell(0);assert(reg[6]==0x57 && reg[12]==0x41);
	int steady=writes;
	for(int i=1;i<=128;i++) {
		uint8_t st=(uint8_t)(1|((i%64)<<1));
		uint8_t change=st^reg[0];
		reg[0]=st;
		reg[2]=(st&0x1e)<<2;
		alert=(((change&0x60) && !(reg[6]&4)) ||
			((st&0x10) && !(reg[6]&2)) || ((st&0x0c) && !(reg[6]&1)) ||
			((st&2) && !(reg[12]&0x40)));
		tick(60000+5000*i,3750,true);
		assert(s.enabled && !s.fault && writes==steady && proof==1);
		assert(s.flags==(st&0x1e)*4);
	}
	reg[6]^=1;ms=705000;bq_sample(&io,&s,&p,ms,3750,true);
	assert(unsafe>0 && !arm && s.fault==BQ_DRIFT);
	for(int i=0;i<4;i++) {
		init(0);dwell(0);reg[12]^=0x10<<i;
		tick(65000,3750,true);assert(!arm && s.fault==BQ_ALERT);
	}
	puts("PASS 128 charge, ILIM, DPM and thermal-regulation combinations, no self-pause or new writes. Mask drift latches off.");
	int count=0,n=0;
	for(int a=0;a<5;a++) {
		int l=trial(a,-1,0);
		for(int i=1;i<=l;i++) trial(a,i,0);
		count+=l;
		if (a==1) n=l;
	}
	printf("PASS %d charger resets around boot, arm, steady run, hold and setpoint changes, immediate PG veto assumed.\n",count);
	reset();arm=true;assert(!enabled() && reg[3]==70 && !(reg[4]&128));
	puts("NEGATIVE CONTROL Without PG veto, held PERMIT and reset registers permit current.");
	for(int mode=1;mode<=5;mode++)
		for(int j=1;j<=n;j++) trial(1,j,mode);
	printf("PASS %d arm positions x PV, hot/cold, COOL, IRQ-only and timer. Four recover after fresh 60 s, timer stays latched.\n",n);
	init(24);tick(0,3750,true);assert(!s.fault && !enabled());
	reg[1]=0;dwell(5000);reg[1]=24;tick(70000,3750,true);assert(s.fault==BQ_SENSOR);
	init(0);dwell(0);tick(71000,3750,true);assert(!s.fault && s.stale && !enabled() && !p.count);
	dwell(76000);tick(136000,3750,true);assert(s.fault==BQ_CLOCK);
	init(0);for(int j=0;j<12;j++) tick(j*5000,3750,true);
	glitch=1;tick(60000,3750,true);assert(!s.fault && s.stale && !enabled());
	init(0);dwell(0);reg[2]=0x80;tick(65000,3750,true);assert(!s.fault && !enabled());
	dwell(70000);reg[1]=12;reg[0]=129;reg[2]=7;tick(135000,3750,true);
	assert(s.trips==((1u<<BQ_SENSOR)|(1u<<BQ_TIMER)|(1u<<BQ_SUPPLY)));
	for (int j=1;j<=17280;j++){reg[1]=0;reg[0]=1;tick(135000+5000*j,3750,true);assert(!arm);}
	puts("PASS boot WARM vs post-config WARM, stale 11 s gap + recovery, duplicate clock, slow transaction, RC flag and 24 h simultaneous hard latch.");
	for (int i=0;i<65536;i++) {
		init(0);dwell(0);reg[0]=i>>8;reg[1]=i&255;
		tick(65000,3750,true);assert(enabled()==((i&0x81df)==0x0100));
	}
	puts("PASS 65,536 STAT0/1 combinations from enabled state.");
	for(int mv=3000;mv<=4250;mv++){
		assert(t20_target(mv,true)==(mv<3650 ? 4200 : mv<3800 ? 4000 : 3900));
		assert(t20_target(mv,false)==4000);
	}
	for(int em=0;em<2;em++) {
		init(0);
		for(int i=0;i<120960;i++){
			tick(50000+5000LL*i,3850,em);
			assert(p.target==4000);
		}
		tick(604850000,3850,em);assert(p.target==3900);
		tick(604855000,3650,em);assert(p.target==4000);
		tick(604860000,3649,em);assert(p.target==4200 && (reg[3]&127)==70);
		tick(604865000,4200,em);assert(!arm && p.high_hold);
		tick(604870000,4101,em);assert(!arm && p.high_hold);
		tick(604875000,4100,em);assert(!arm && !p.high_hold);
		for(int64_t i=604880000;i<1209660000;i+=5000) {
			tick(i,3850,em);
			assert(p.low==3649 && p.target==4200 && !s.fault);
		}
		tick(1209660000,3850,em);assert(p.target==3900);
	}
	puts("PASS 2,502 target cases, two 14-day histories, delayed first sample, minute dip, expiry, 4200/4100 hold, 4.20 V allowlist and default inhibition.");
	for(int j=0;j<2;j++) {
		init(0);for(int i=0;i<12;i++) tick(5000*i,3750,true);
		weak=j;blocked=!j;tick(60000,3750,true);assert(s.fault==BQ_BAT && !arm);
	}
	init(0);for(int i=0;i<20;i++) tick(i*5000,3300,true);assert(!proof && !arm);
	init(0);dwell(0);tick(65000,3800,true);assert(!s.shedding);
	tick(70000,3600,true);assert(s.shedding);tick(75000,3799,true);assert(s.shedding);
	tick(80000,3800,true);assert(!s.shedding);
	puts("PASS low-BAT exclusion, dropped SYS_MODE and failed load challenge, load-shed hysteresis.");
}
