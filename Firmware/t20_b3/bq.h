/* SPDX-License-Identifier: MIT
 * MeshTubo. One owner for controller registers, including read-to-clear flags.
 * No normal-use charging enable. Run requires an explicit emulator profile.
 */
#pragma once
#include "charge.h"

/* The fallback is a distinct image. No runtime current edits or silent
 * retries after charge overcurrent. */
#ifndef T20_CHARGE_MA
#define T20_CHARGE_MA 100
#endif
#if T20_CHARGE_MA != 100 && T20_CHARGE_MA != 80
#error "Only the 100 and 80 mA emulator profiles are defined"
#endif
enum { BQ_ADDR = 0x6a, BQ_ID_REG = 12, BQ_I = 4, BQ_V = 3,
       BQ_STOP = 0x85, BQ_RUN = (T20_CHARGE_MA==100 ? 0x25 : 0x23), BQ_GPO = 0x80,
       BQ_PERIOD = 5000, BQ_EXPIRE = 10000, BQ_DWELL = 60000,
       BQ_SAMPLE_BUDGET = 1800, BQ_BAT_TEST = 0x44, BQ_SYS = 10 };
enum bq_fault {
	BQ_OK, BQ_ID, BQ_IO, BQ_VERIFY, BQ_DRIFT, BQ_SENSOR,
	BQ_TIMER, BQ_SUPPLY, BQ_ADC, BQ_REQUEST, BQ_GATE,
	BQ_CLOCK, BQ_BAT, BQ_ALERT, BQ_STALE = 253, BQ_PAUSE = 254
};
struct bq_io {
	/* Gate/interrupt callbacks return 0 success, +1 interlock, -1 HW error. */
	int (*gate)(bool permit);
	int (*read)(uint8_t reg, uint8_t *v);
	int (*write)(uint8_t reg, uint8_t v);
	int64_t (*now)(void);
	int (*event)(void);
	int (*load_test)(void);
};
struct bq_state {
	enum bq_fault fault;
	uint8_t status0, status1, flags, vcode;
	bool status_valid, configured, off_verified, enabled, booted;
	bool seen, counting, voltage_hold, stale, shedding, rx_shed;
	int64_t first, last, since;
	uint32_t trips;  /* bit n = hard reason n, retained through later reads */
};
/* Tables 6-14..6-21, TI SLUSF69A. Automatic TS, timer 12h + 2XTMR,
 * watchdog 160s, 200 mA input, hot 45/cold 5, warm disabled.
 * 06[2:0] suppresses charge phase, ILIM and DPM IRQ pulses only.
 * Read status and flags. Do not mask PG loss or TS changes. */
static const uint8_t bq_config[] = { 0x21, 0x57, 0x98, 0x4a, 0, 0x40, 0xea };
static inline enum bq_fault bq_verify(const struct bq_io *io, uint8_t reg,
				      uint8_t expected, bool set)
{
	uint8_t v;
	if (set && io->write(reg, expected)) return BQ_IO;
	if (io->read(reg, &v)) return BQ_IO;
	return v == expected ? BQ_OK : (set ? BQ_VERIFY : BQ_DRIFT);
}
static inline enum bq_fault bq_id(const struct bq_io *io)
{
	uint8_t id;
	if (io->read(BQ_ID_REG, &id)) return BQ_IO;
	/* Field description conflicts with reset caption. No speculative writes. */
	if ((id & 15) != 1) return BQ_ID;
	/* TI Table 6-22. TREG masked. TS, BAT, PG and VIN OVP unmasked.
	 * Do not assume a hidden configuration writer or a silent interrupt. */
	return (id & 0xf0)==0x40 ? BQ_OK : BQ_ALERT;
}
static inline void bq_latch(struct bq_state *s, enum bq_fault why)
{
	if (why > BQ_OK && why < BQ_STALE) {
		s->trips |= 1u << why;
		if (!s->fault) s->fault = why;
	}
}
static inline enum bq_fault bq_status(const struct bq_io *io, struct bq_state *s)
{
	uint8_t a=0, b=0, f=0;
	s->status_valid = false;
	/* Capture each destructive read before any subsequent access can fail. */
	int ba = io->read(0, &a);
	int bb = io->read(1, &b);
	if (!bb) {
		s->status1 = b;
		if (b & 4) bq_latch(s,BQ_TIMER);
		if (b & 0xc0) bq_latch(s,BQ_SUPPLY);
		if ((b & 3) || (s->configured && (b & 0x18)==0x18)) bq_latch(s,BQ_SENSOR);
	}
	int bf = io->read(2, &f);
	if (!ba) {
		s->status0 = a;
		if (a & 0x80) bq_latch(s,BQ_SENSOR);
	}
	if (!bf) {
		s->flags |= f;
		if (f & 7) bq_latch(s,BQ_SUPPLY);
	}
	if (ba || bb || bf) bq_latch(s,BQ_IO);
	else s->status_valid = true;
	int ev = io->event();
	if (ev < 0) bq_latch(s,BQ_ALERT);
	if (s->fault) return s->fault;
	return (!(a & 1) || (b & 0x18) || (f & 0x80) || ev) ? BQ_PAUSE : BQ_OK;
}
/* Low first, no write on an unknown device. Even on a gate error attempt
 * an independent CHG_DIS command. Do not retry charge on a hard trip. */
static inline void bq_stop(const struct bq_io *io, struct bq_state *s, enum bq_fault why)
{
	bq_latch(s,why);
	/* A late /INT could be the timer. Read STAT1 before an intentional
	 * CE edge if the bus remains usable. Stalled transfers are covered by
	 * the independent software timer in the target adapter. */
	if (s->enabled && why!=BQ_IO && why!=BQ_ID && why!=BQ_STALE)
		(void)bq_status(io,s);
	bool gate_ok = io->gate(false)==0;
	if (!gate_ok) bq_latch(s,BQ_GATE);
	s->counting = s->enabled = s->off_verified = false;
	s->configured = false;
	enum bq_fault e = bq_id(io);
	if (e && e!=BQ_ALERT) { bq_latch(s,e); return; }
	bq_latch(s,e);
	/* A late timer trip must survive even a failed or partial transition. */
	(void)bq_status(io,s);
	enum bq_fault dis = bq_verify(io,BQ_I,BQ_STOP,true);
	enum bq_fault veto = bq_verify(io,BQ_V,40,true);
	bq_latch(s,dis);
	bq_latch(s,veto);
	s->off_verified = gate_ok && !dis && !veto;
}
static inline void bq_boot(const struct bq_io *io, struct bq_state *s)
{
	if (io->gate(false)) bq_latch(s,BQ_GATE);
	enum bq_fault e = bq_id(io);
	if (!e) e = bq_status(io,s);
	if (e==BQ_PAUSE) e = BQ_OK; /* WARM is legal under reset TS codes */
	if (!e) e = bq_verify(io,BQ_I,BQ_STOP,true);
	if (!e) e = bq_verify(io,BQ_V,40,true);
	if (e || s->fault) { bq_stop(io,s,e); return; }
	s->booted = s->off_verified = true;
}
static inline enum bq_fault bq_frame(const struct bq_io *io, struct bq_state *s,
				    uint8_t current, uint8_t voltage)
{
	enum bq_fault e = bq_verify(io,BQ_I,current,false);
	for (uint8_t j=0; !e && j<sizeof bq_config; ++j)
		e = bq_verify(io,j+5,bq_config[j],false);
	if (e) return e;
	e = bq_status(io,s);
	enum bq_fault v = bq_verify(io,BQ_V,voltage,false);
	return v ? v : e;
}
static inline enum bq_fault bq_fresh(const struct bq_io *io, struct bq_state *s)
{
	int64_t t = io->now();
	if (t < s->last) return BQ_CLOCK;
	if (t - s->last >= BQ_SAMPLE_BUDGET) return BQ_STALE;
	int ev = io->event();
	return ev < 0 ? BQ_ALERT : (ev ? BQ_PAUSE : BQ_OK);
}
static inline void bq_gap(struct t20_policy *p, struct bq_state *s)
{
	s->stale = s->shedding = s->rx_shed = true;
	s->seen = s->counting = false;
	p->count = p->index = p->low = p->target = 0;
	p->seen = false;
	/* Neither a delayed read nor a restart of history cancels a hold. */
}
/* Provisional bench screen. The external fixture must guarantee a load
 * large enough to drain ALL hold-up, and prevent any other source feeding
 * SYS. No comparator or software voltage test establishes cell identity. */
static inline enum bq_fault bq_prove_bat(const struct bq_io *io, struct bq_state *s)
{
	enum bq_fault e = bq_verify(io,BQ_SYS,BQ_BAT_TEST,true);
	int result = e ? -1 : io->load_test();
	enum bq_fault held = bq_verify(io,BQ_SYS,BQ_BAT_TEST,false);
	enum bq_fault restore = bq_verify(io,BQ_SYS,bq_config[BQ_SYS-5],true);
	enum bq_fault status = bq_status(io,s);
	if (restore) return restore;
	if (e==BQ_IO || held==BQ_IO) return BQ_IO;
	if (status) return status; /* PV removal can itself clear SYS_MODE */
	if (e || held || result) return BQ_BAT;
	return bq_fresh(io,s);
}
static inline enum bq_fault bq_cycle(const struct bq_io *io, struct bq_state *s,
				     struct t20_policy *p, int mv, bool emulator)
{
	enum bq_fault e = bq_id(io);
	if (e) return e;
	bool init = !s->configured;
	if (init) {
		if (io->gate(false)) return BQ_GATE;
		e = bq_status(io,s);
		if (e && e!=BQ_PAUSE) return e;
		if ((s->status1 & 0x18)==0x18) return BQ_PAUSE;
		enum bq_fault setup = bq_verify(io,BQ_I,BQ_STOP,true);
		for (uint8_t j=0; !setup && j<sizeof bq_config; ++j)
			setup = bq_verify(io,j+5,bq_config[j],true);
		if (setup) return setup;
		s->configured = true;
	} else {
		e = bq_frame(io,s,s->enabled?BQ_RUN:BQ_STOP,s->vcode);
		if (e && e!=BQ_PAUSE) return e;
	}

	bool eligible = emulator && !e && !s->stale && mv > 3300 &&
		!s->voltage_hold && !p->high_hold;
	if (!eligible) s->counting = false;
	else if (!s->counting) {
		s->since = io->now();
		s->counting = true;
	}
	bool want = eligible && s->last >= s->since && s->last-s->since >= BQ_DWELL;
	if (p->target!=3900 && p->target!=4000 && p->target!=4200) return BQ_REQUEST;
	uint8_t frame = (p->target-3500)/10 | (want ? BQ_GPO : 0);
	if (!init && s->enabled==want && frame==s->vcode) {
		e = bq_fresh(io,s);
		if (e) return e;
		int gate = io->gate(want);
		if (gate) return gate>0 ? BQ_PAUSE : BQ_GATE;
		s->off_verified = !want;
		return bq_fresh(io,s);
	}
	if (io->gate(false)) return BQ_GATE;
	s->enabled = false;
	e = bq_verify(io,BQ_I,BQ_STOP,true);
	if (e) return e;
	e = bq_verify(io,BQ_V,frame,true);
	if (e) return e;
	e = bq_frame(io,s,BQ_STOP,frame);
	if (e==BQ_PAUSE && !want) s->counting = false;
	else if (e) return e;
	if (want) {
		e = bq_prove_bat(io,s);
		if (e) return e;
		e = bq_frame(io,s,BQ_STOP,frame);
		if (e) return e;
		e = bq_verify(io,BQ_I,BQ_RUN,true);
		if (e) return e;
		e = bq_frame(io,s,BQ_RUN,frame);
		if (e) return e;
		e = bq_fresh(io,s);
		if (e) return e;
		int gate = io->gate(true);
		if (gate) return gate>0 ? BQ_PAUSE : BQ_GATE;
		e = bq_frame(io,s,BQ_RUN,frame);
		if (e) return e;
	}
	s->enabled = want;
	s->vcode = frame;
	s->off_verified = !want;
	return bq_fresh(io,s);
}
static inline void bq_sample(const struct bq_io *io, struct bq_state *s,
			     struct t20_policy *p, int64_t start_ms, int mv, bool emulator)
{
	s->status_valid = s->off_verified = s->stale = false;
	s->flags = 0;
	if (!s->booted) bq_latch(s,BQ_ID);
	if (start_ms < 0 || (s->seen && start_ms<=s->last)) bq_latch(s,BQ_CLOCK);
	if (s->fault) { bq_stop(io,s,s->fault); return; }
	if (s->seen && start_ms-s->last >= BQ_EXPIRE) {
		bq_gap(p,s);
		bq_stop(io,s,BQ_STALE);
		return;
	}
	if (!s->seen) {
		s->first = start_ms;
		s->shedding = s->rx_shed = true;
	}
	s->last = start_ms;
	s->seen = true;
	if (!t20_step(p,(uint32_t)(start_ms/60000),mv)) {
		bq_stop(io,s,BQ_ADC);
		return;
	}
	p->target = t20_target(p->low,p->count==T20_SLOTS &&
		start_ms-s->first >= (int64_t)T20_SLOTS*60000);
	if (mv>=p->target) s->voltage_hold = true;
	else if (mv<=p->target-100) s->voltage_hold = false;
	if (mv<=3500) s->rx_shed = true;
	else if (mv>=3650) s->rx_shed = false;
	if (mv<=3600) s->shedding = true;
	else if (mv>=3800) s->shedding = false;
	enum bq_fault e = bq_cycle(io,s,p,mv,emulator);
	if (e==BQ_STALE) bq_gap(p,s);
	if (e) bq_stop(io,s,e);
}
