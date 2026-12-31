/* SPDX-License-Identifier: MIT */
#pragma once
#include <stdint.h>
#include <stdbool.h>

#define T20_SLOTS 10080
/* All thresholds refer to the monitor's measured millivolts. These are
 * bench policy choices, not limits for a particular cell or protection IC. */
enum {
	T20_MIN_MV = 3000,
	T20_RESUME_MV = 4100,
	T20_HOLD_AT_MV = 4200,
	T20_MAX_OBSERVED_MV = 4250
};
struct t20_policy {
	uint16_t m[T20_SLOTS], count, index, low, target;
	uint32_t last;
	bool seen, high_hold;
};

static inline uint16_t t20_target(uint16_t low, bool complete)
{
	/* Bench request. The top tier needs a qualified cell and hardware. */
	if (!complete) return 4000;
	if (low < 3650) return 4200;
	return low < 3800 ? 4000 : 3900;
}

static inline bool t20_step(struct t20_policy *p, uint32_t minute, int mv)
{
	if (mv < T20_MIN_MV || mv > T20_MAX_OBSERVED_MV) {
		p->count = p->index = p->low = p->target = 0;
		p->seen = false;
		return false;
	}
	/* The most recent reading controls the hold. A historical low must
	 * never override a currently high input, even within the same minute. */
	if (mv >= T20_HOLD_AT_MV) p->high_hold = true;
	else if (mv <= T20_RESUME_MV) p->high_hold = false;
	if (p->seen && minute == p->last) {
		/* index points at the next write, including at the ring boundary. */
		uint16_t slot = p->index ? p->index - 1 : T20_SLOTS - 1;
		if (mv < p->m[slot]) p->m[slot] = mv;
		if (mv < p->low) {
			p->low = mv;
			p->target = t20_target(p->low, false);
		}
		return true;
	}
	if (p->seen && minute != p->last + 1) p->count = p->index = 0;
	p->last = minute;
	p->seen = true;
	bool expired = p->count == T20_SLOTS && p->m[p->index] == p->low;
	p->m[p->index] = mv;
	p->index = (p->index + 1) % T20_SLOTS;
	if (p->count < T20_SLOTS) ++p->count;
	if (p->count == 1 || mv <= p->low) {
		p->low = mv;
	} else if (expired) {
		p->low = mv;
		for (int i = 0; i < T20_SLOTS; ++i)
			if (p->m[i] < p->low) p->low = p->m[i];
	}
	p->target = t20_target(p->low, false);
	return true;
}
